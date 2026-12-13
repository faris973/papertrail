"""Loopback service owned by the Windows tray process."""
import os
from pathlib import Path
import sys
import ctypes
import msvcrt
import time
import threading
from http.server import ThreadingHTTPServer

def main():
    os.environ['PAPERTRAIL_MODELS'] = str(Path(__file__).resolve().parent / 'models')
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    os.environ['PYTHONUTF8'] = '1'
    os.environ.setdefault('PAPERTRAIL_DATA', str(Path(os.environ['LOCALAPPDATA']) / 'Papertrail' / 'Library'))
    import app
    app.db().close()
    with ThreadingHTTPServer(('127.0.0.1', 0), app.Handler) as server:
        def stop_on_close():
            # A blocking stdin read can hold a Windows runtime lock during DLL imports.
            # Check for the parent closing the pipe without consuming input.
            pipe = ctypes.c_void_p(msvcrt.get_osfhandle(sys.stdin.fileno()))
            while ctypes.windll.kernel32.PeekNamedPipe(pipe, None, 0, None, None, None):
                time.sleep(0.25)
            app.SHUTDOWN.set()
            app.CANCEL.set()
            server.shutdown()

        app.start_background_services()
        threading.Thread(target=stop_on_close, daemon=True).start()
        print(server.server_port, flush=True)
        server.serve_forever(poll_interval=0.2)
        while app.STATE['running']:
            time.sleep(0.1)

if __name__ == '__main__':
    main()
