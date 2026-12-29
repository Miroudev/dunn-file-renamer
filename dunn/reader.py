"""Bound the lifetime and working set of a separate parser process."""
import multiprocessing as mp
import time
import psutil
from .documents import extract, Skip


def _serve(channel):
    while True:
        try:
            path = channel.recv()
        except EOFError:
            return
        try:
            result = '+' + extract(path)
        except Skip as exc:
            result = '-' + str(exc)
        except Exception:
            result = '-Unreadable file'
        channel.send_bytes(result.encode('utf8'))


class Reader:
    def __init__(self):
        self.worker = None

    def close(self):
        if self.worker is not None:
            self.pipe.close()
            if self.worker.is_alive():
                self.worker.terminate()
            self.worker.join()
            self.worker.close()
            self.worker = None

    def __call__(self, path):
        if path.suffix.lower() not in ('.docx', '.pdf'):
            return extract(path)
        if self.worker is None:
            ctx = mp.get_context('spawn')
            self.pipe, child = ctx.Pipe()
            self.worker = ctx.Process(target=_serve, args=(child,), daemon=True)
            self.worker.start()
            child.close()
            self.process = psutil.Process(self.worker.pid)
        try:
            self.pipe.send(path)
            start = time.monotonic()
            while not self.pipe.poll(.05):
                if time.monotonic() - start > 12 or self.process.memory_info().rss > 384 * 1024**2:
                    self.close()
                    raise Skip('Parser resource limit')
            response = self.pipe.recv_bytes(16384).decode('utf8')
        except (OSError, EOFError, psutil.Error, UnicodeError):
            self.close()
            raise Skip('Unreadable file')
        if not response.startswith('+'):
            raise Skip(response[1:])
        return response[1:]
