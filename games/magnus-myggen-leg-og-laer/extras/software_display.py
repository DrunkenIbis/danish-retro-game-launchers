#!/usr/bin/env python3
"""Own a private authenticated 640x480 X server and CPU presentation window."""
import argparse
import os
from pathlib import Path
import select
import signal
import struct
import subprocess
import tempfile
import time


def terminate(proc, group=False):
    if proc is None or proc.poll() is not None:
        return
    try:
        if group: os.killpg(proc.pid, signal.SIGTERM)
        else: proc.terminate()
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        if group: os.killpg(proc.pid, signal.SIGKILL)
        else: proc.kill()
        proc.wait(timeout=5)
    except ProcessLookupError:
        proc.wait(timeout=5)


def inner_depth(env):
    value=env.get('MM1_INNER_DEPTH','24')
    if value not in ('8','24'):raise ValueError('MM1_INNER_DEPTH must be 8 or 24')
    return value


def run(xvfb, viewer, command):
    if not command:
        raise ValueError('Missing game command')
    for binary in (xvfb, viewer):
        if not Path(binary).is_file() or not os.access(binary, os.X_OK):
            raise ValueError('Missing executable: '+binary)
    outer=os.environ.copy()
    depth=inner_depth(outer)
    root=Path(outer.get('MM1_RUNTIME_DIR') or outer.get('TMPDIR') or outer.get('XDG_RUNTIME_DIR') or str(Path.home()/'.cache/mm1'))
    root.mkdir(parents=True,exist_ok=True)
    interrupted=0
    def stop(signum,frame):
        nonlocal interrupted
        interrupted=signum
    previous={sig:signal.signal(sig,stop) for sig in (signal.SIGTERM,signal.SIGINT)}
    server=presenter=child=None
    child_env=None
    try:
        with tempfile.TemporaryDirectory(prefix='mm1-display-',dir=root) as td:
            auth=Path(td)/'Xauthority'
            def field(data): return struct.pack('!H',len(data))+data
            cookie=os.urandom(16)
            auth.write_bytes(struct.pack('!H',65535)+field(b'')+field(b'')+field(b'MIT-MAGIC-COOKIE-1')+field(cookie))
            auth.chmod(0o600)
            r,w=os.pipe()
            try:
                server=subprocess.Popen([xvfb,'-displayfd',str(w),'-screen','0','640x480x'+depth,'-nolisten','tcp','-noreset','-auth',str(auth)],pass_fds=(w,))
                os.close(w);w=-1
                deadline=time.monotonic()+15
                number=b''
                while b'\n' not in number and time.monotonic()<deadline and not interrupted:
                    if select.select([r],[],[],.1)[0]:
                        chunk=os.read(r,64)
                        if not chunk:break
                        number+=chunk
                        if len(number)>64:break
                n=number.decode().strip()
                if not n.isdigit() or interrupted:
                    raise RuntimeError('Private X server startup failed/interrupted')
            finally:
                os.close(r)
                if w>=0:os.close(w)
            inner=':'+n
            child_env=dict(outer,DISPLAY=inner,XAUTHORITY=str(auth),MM1_DESKTOP_SIZE='640x480',MM1_CENTER_WINDOW='0',MM1_NO_VIRTUAL_DESKTOP='0')
            child_env.pop('WAYLAND_DISPLAY',None)
            # Never inherit compositor discovery overrides into Wine.
            print('MM1 software display: inner='+inner+' 640x480; CPU nearest/fit',flush=True)
            try:
                presenter=subprocess.Popen([viewer,inner,str(auth)],env=outer)
                child=subprocess.Popen(command,env=child_env,start_new_session=True)
                while child.poll() is None and not interrupted:
                    if presenter.poll()==75:
                        print('MM1 force close confirmed: unsaved progress may be lost; stopping owned game.',flush=True)
                        return 75
                    if presenter.poll() is not None or server.poll() is not None:
                        raise RuntimeError('Presentation/private display stopped before game exit')
                    time.sleep(.05)
                return 128+interrupted if interrupted else child.returncode
            finally:
                terminate(child,group=True)
                # Caller supplies the already-locked, exact private Wine prefix.
                wine_server=outer.get('WINESERVER');prefix=outer.get('WINEPREFIX')
                if wine_server and prefix and Path(prefix,'system.reg').is_file():
                    for action in ('-k','-w'):
                        try: subprocess.run([wine_server,action],env=child_env,timeout=10,check=False)
                        except (OSError,subprocess.TimeoutExpired) as exc:print('MM1 Wine cleanup:',exc,flush=True)
                terminate(presenter)
                terminate(server)
    finally:
        terminate(child,group=True);terminate(presenter);terminate(server)
        for sig,handler in previous.items():signal.signal(sig,handler)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--xvfb',required=True)
    parser.add_argument('--viewer',required=True)
    parser.add_argument('command',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    cmd=args.command[1:] if args.command[:1]==['--'] else args.command
    try:return run(args.xvfb,args.viewer,cmd)
    except (OSError,RuntimeError,ValueError) as exc:
        print('MM1 software display:',exc,flush=True);return 1

if __name__=='__main__':raise SystemExit(main())
