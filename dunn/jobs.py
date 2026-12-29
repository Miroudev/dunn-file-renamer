"""Workers pass immutable inputs and results through a queue. No Tk calls here."""
import sqlite3
import uuid
from contextlib import closing
from pathlib import Path
from .files import History, Skip, preview
from .documents import suggest
from .reader import Reader


def inspect_folder(folder, events):
    reader = Reader()
    try:
        paths = []
        for path in folder.iterdir():
            if len(paths) >= 20000:
                raise Skip('Over 20,000 folder entries. Choose a smaller folder.')
            paths.append(path)
        files = sorted(p for p in paths if not p.is_dir())
        reserved = {p.name.casefold() for p in paths}
        events.put(('start', len(files)))
        unavailable = None

        def ask(text):
            if unavailable:
                raise Skip(unavailable)
            return suggest(text)

        for path in files:
            try:
                token, stem = preview(path, reserved, ask, reader)
                events.put(('row', path, token, stem, 'Ready'))
            except Skip as exc:
                if 'Ollama' in str(exc):
                    unavailable = str(exc)
                events.put(('row', path, None, '', str(exc)))
            except Exception:
                events.put(('row', path, None, '', 'Unreadable file'))
    except (OSError, Skip) as exc:
        events.put(('error', str(exc)))
    finally:
        reader.close()
        events.put(('end',))


def file_error(exc):
    if isinstance(exc, Skip):
        return str(exc)
    if isinstance(exc, FileNotFoundError):
        return 'File missing'
    if isinstance(exc, FileExistsError):
        return 'Name taken'
    if isinstance(exc, PermissionError):
        return 'Locked or access denied'
    return exc.strerror or 'File operation failed'


def change_files(database, jobs, undo, events):
    batch = uuid.uuid4().hex
    try:
        history = History(database)
        with closing(history.db):
            for index, job in enumerate(jobs):
                try:
                    if undo:
                        history.undo(job)
                    else:
                        history.rename(batch, *job)
                except (OSError, Skip) as exc:
                    events.put(('result', index, file_error(exc)))
                else:
                    events.put(('result', index, None))
    except sqlite3.Error:
        events.put(('error', 'Journal error. Restart Dunn to reconcile the last operation.'))
    finally:
        events.put(('end',))
