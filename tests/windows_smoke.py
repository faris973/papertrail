"""Exercise a staged or installed runtime through the desktop launch protocol."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

runtime = Path(sys.argv[1]).resolve() / "runtime"
photo = Path(sys.argv[2]).read_bytes()
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, PAPERTRAIL_DATA=tmp)
    for attempt in range(2):
        with subprocess.Popen([runtime/'python.exe', '-B', '-X', 'utf8', '-u', 'desktop.py'],
                              cwd=runtime, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True) as child:
            try:
                port = int(child.stdout.readline())
                url = f'http://127.0.0.1:{port}'
                with urllib.request.urlopen(url, timeout=10) as response:
                    token = re.search('name="papertrail-token" content="([^"]+)"', response.read().decode())[1]

                def api(route, data=None):
                    req = urllib.request.Request(url+'/api/'+route, headers={'X-Papertrail-Token':token},
                                                 data=json.dumps(data).encode() if data else None)
                    with urllib.request.urlopen(req, timeout=120) as response:
                        return json.load(response)

                if not attempt:
                    api('upload', {'name':'test.jpg', 'data':base64.b64encode(photo).decode()})
                    end = time.monotonic()+180
                    while api('status')['running']:
                        if time.monotonic()>end:
                            raise TimeoutError('Photo import timed out')
                        time.sleep(.4)
                status = api('status')
                assert not status['errors'] and not status['warnings'], status
                assert api('search?q=car&mode=visual')[0]['name']=='test.jpg'
                print('PASS: offline desktop search', attempt+1, flush=True)
            finally:
                child.stdin.close()
                assert child.wait(timeout=30)==0
