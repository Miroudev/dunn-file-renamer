import os
import re
import sqlite3
import stat
import unicodedata
from pathlib import Path
from .documents import Skip, extract, suggest


def identity(path):
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode) or getattr(s, 'st_file_attributes', 0) & (1024 | 4096):
        raise Skip("Unsupported link")
    if s.st_nlink != 1:
        raise Skip("Multiple hard links")
    return str((s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns))


def check(stem):
    if (not stem or len(stem) > 120 or stem != stem.strip(' .') or
            re.search(r'[<>:"/\\|?*]', stem) or
            any(unicodedata.category(c).startswith('C') for c in stem) or
            re.fullmatch(r'CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]',
                         stem.split('.')[0].rstrip(), re.I)):
        raise Skip("Invalid filename")


def preview(path, reserved, model=suggest, reader=extract):
    token = identity(path)
    stem = model(reader(path))
    if identity(path) != token:
        raise Skip("Changed during analysis")
    check(stem)
    candidate = stem
    i = 1
    while (candidate + path.suffix).casefold() in reserved:
        i += 1
        candidate = f'{stem[:110]}_{i}'
    reserved.add((candidate + path.suffix).casefold())
    return token, candidate


def move(src, dst, token):
    if os.name != 'nt':
        raise Skip("Requires Windows")
    if src.parent != dst.parent or src.suffix != dst.suffix:
        raise Skip("Unsafe destination")
    if identity(src) != token:
        raise Skip("File changed")
    if os.path.lexists(dst):
        raise Skip("Name taken")
    # Windows rename fails if a destination appears after the check.
    os.rename(src, dst)


class History:
    def __init__(self, database):
        self.db = sqlite3.connect(database)
        self.db.execute("""CREATE TABLE IF NOT EXISTS moves(
            id INTEGER PRIMARY KEY, batch TEXT, src TEXT, dst TEXT, token TEXT, state TEXT)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS batches(
            batch TEXT PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
        self.db.execute("CREATE INDEX IF NOT EXISTS move_batch ON moves(batch,id)")
        for key, src, dst, token, state in self.db.execute(
                "SELECT id,src,dst,token,state FROM moves WHERE state IN ('pending','undoing')").fetchall():
            # Reconcile only the exact file identity. Never move a file on startup.
            undo = state == 'undoing'
            expected = Path(src if undo else dst)
            try:
                completed = identity(expected) == token
            except (OSError, Skip):
                completed = False
            self.state(key, ('undone' if completed else 'done') if undo
                       else ('done' if completed else 'failed'))

    def state(self, key, status):
        with self.db:
            self.db.execute('UPDATE moves SET state=? WHERE id=?', (status, key))

    def rename(self, batch, path, token, stem):
        check(stem)
        target = path.with_name(stem + path.suffix)
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO batches(batch) VALUES(?)', (batch,))
            key = self.db.execute("INSERT INTO moves VALUES(NULL,?,?,?,?,'pending')",
                                  (batch, str(path), str(target), token)).lastrowid
        try:
            move(path, target, token)
        except (Skip, OSError):
            self.state(key, 'failed')
            raise
        self.state(key, 'done')
        return target

    def latest(self):
        return self.db.execute("""SELECT id,src,dst,token FROM moves
            WHERE state='done' AND batch=(SELECT batch FROM moves WHERE state='done'
            ORDER BY id DESC LIMIT 1) ORDER BY id DESC""").fetchall()

    def latest_batch(self):
        row = self.db.execute("SELECT batch FROM moves WHERE state='done' ORDER BY id DESC LIMIT 1").fetchone()
        return row[0] if row else None

    def batches(self, page=0, size=6):
        return self.db.execute("""SELECT m.batch, MIN(src), datetime(b.created,'localtime'),
            SUM(state='done'), SUM(state='undone'), SUM(state='failed')
            FROM moves m LEFT JOIN batches b ON b.batch=m.batch
            GROUP BY m.batch ORDER BY MAX(m.id) DESC LIMIT ? OFFSET ?""",
            (size, page*size)).fetchall()

    def details(self, batch, page=0, size=50):
        return self.db.execute("""SELECT src,dst,state FROM moves WHERE batch=?
            ORDER BY id LIMIT ? OFFSET ?""",(batch,size,page*size)).fetchall()

    def undo(self, row):
        key, src, dst, token = row
        with self.db:
            updated = self.db.execute("""UPDATE moves SET state='undoing'
                WHERE id=? AND state='done' AND batch=? AND src=? AND dst=? AND token=?""",
                (key,self.latest_batch(),src,dst,token))
            if updated.rowcount != 1:
                raise Skip("History changed")
        try:
            move(Path(dst), Path(src), token)
        except (Skip, OSError):
            self.state(key, 'done')
            raise
        self.state(key, 'undone')
