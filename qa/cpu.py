"""Force CPU inference for this fictional workload only. Verify placement per file."""
import http.client
import json
from pathlib import Path
from statistics import median
import tempfile
import time
from unittest.mock import patch
import psutil
from dunn.documents import MODEL
from dunn.files import preview
from dunn.reader import Reader
from .fixtures import make

request = http.client.HTTPConnection.request


def cpu_request(conn, method, url, body=None, *args, **kwargs):
    if url == '/api/chat':
        data=json.loads(body)
        data['options']['num_gpu']=0
        body=json.dumps(data)
    return request(conn, method, url, body, *args, **kwargs)


def placement():
    conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=10)
    try:
        conn.request('GET','/api/ps')
        models=json.loads(conn.getresponse().read(1048576))['models']
        record=next(m for m in models if m['name']==MODEL)
        if record['size_vram'] != 0:
            raise RuntimeError('CPU placement not verified')
        return record['size']
    finally:
        conn.close()


def run():
    durations=[]
    sizes=[]
    read=Reader()
    with tempfile.TemporaryDirectory() as tmp, patch.object(http.client.HTTPConnection,'request',cpu_request):
        files=[make(i,Path(tmp)) for i in range(1,101)]
        try:
            reserved=set()
            for i,path in enumerate(files,1):
                start=time.perf_counter()
                preview(path,reserved,reader=read)
                durations.append(time.perf_counter()-start)
                sizes.append(placement())
                if i==1 or not i%20:
                    print(i,round(sum(durations),2),'seconds, 0 VRAM',flush=True)
        finally:
            read.close()
    print('First, median, total seconds',durations[0],median(durations),sum(durations))
    print('Max model bytes',max(sizes),'Physical RAM',psutil.virtual_memory().total)


if __name__=='__main__':
    run()
