#!/usr/bin/env python3
"""Bundle CPU display tools and their ELF64 closure beside (not into) Wine."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

HERE=Path(__file__).resolve().parent


def relocate_xkbcomp(blob):
    # This Xvfb has no XKB_BINDIR environment override. Change ONLY its unique
    # NUL-terminated compiler directory, keeping the ELF layout/size unchanged.
    # The wrapper chdirs to the private bin directory before running Xvfb.
    old=b'/usr/bin\0'
    if blob.count(old)!=1:
        raise ValueError('Xvfb compiler path is not uniquely recognized; refusing relocation')
    return blob.replace(old,b'.'+b'\0'*(len(old)-1))


def dependencies(binary):
    result=subprocess.run(['ldd',str(binary)],capture_output=True,text=True,check=True)
    if 'not found' in result.stdout:
        raise ValueError('Unresolved dependency: '+result.stdout)
    paths=[]
    for line in result.stdout.splitlines():
        match=re.search(r'=>\s+(/.*?)\s+\(0x',line) or re.match(r'\s*(/.*?)\s+\(0x',line)
        if match:paths.append(Path(match.group(1)))
    return paths


def audit(app):
    app=Path(app).resolve();d=app/'display';loader=d/'lib/ld-linux-x86-64.so.2'
    report={}
    for binary in sorted((d/'bin').glob('*.elf'))+[d/'lib/libXtst.so.6',d/'lib/libXfixes.so.3']:
        result=subprocess.run([str(loader),'--inhibit-cache','--library-path',str(d/'lib'),'--list',str(binary)],capture_output=True,text=True,check=True)
        resolved=[]
        for line in result.stdout.splitlines():
            match=re.search(r'=>\s+(/.*?)\s+\(0x',line) or re.match(r'\s*(/.*?)\s+\(0x',line)
            if match:
                path=Path(match.group(1)).resolve()
                # Loader may print an ELF's PT_INTERP rather than invoked loader;
                # it must resolve via => to our supplied loader in that case.
                if not path.is_relative_to(d):
                    raise ValueError('External display dependency: '+line)
                resolved.append(str(path.relative_to(app)))
        report[str(binary.relative_to(app))]=resolved
    for p in d.rglob('*'):
        if p.is_symlink() and (not p.exists() or not p.resolve().is_relative_to(d)):
            raise ValueError('Escaping/broken display symlink: '+str(p))
    (d/'dependency-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def bundle(app,xvfb,xkbcomp,xkbroot,xtst,xfixes):
    app=Path(app).resolve();d=app/'display'
    if d.exists():raise ValueError('Display output already exists; choose a fresh AppDir')
    (d/'bin').mkdir(parents=True);(d/'lib').mkdir()
    subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(d/'bin/software-view.elf')],check=True)
    original=Path(xvfb).read_bytes()
    if original[:5]!=b'\x7fELF\x02':raise ValueError('Xvfb must be ELF64')
    (d/'bin/Xvfb.elf').write_bytes(relocate_xkbcomp(original));(d/'bin/Xvfb.elf').chmod(0o755)
    shutil.copy2(xkbcomp,d/'bin/xkbcomp.elf')
    pending=[Path(xvfb),Path(xkbcomp),d/'bin/software-view.elf',Path(xtst),Path(xfixes)]
    copied={}
    while pending:
        binary=pending.pop()
        for src in ([binary] if binary in (Path(xtst),Path(xfixes)) else [])+dependencies(binary):
            content=src.read_bytes()
            if content[:5]!=b'\x7fELF\x02':raise ValueError('Non-ELF64 display dependency: '+str(src))
            digest=hashlib.sha256(content).hexdigest();name=src.name
            if name in copied:
                if copied[name]!=digest:raise ValueError('Conflicting dependency basename: '+name)
                continue
            shutil.copyfile(src,d/'lib'/name);(d/'lib'/name).chmod(0o755)
            copied[name]=digest
            pending.append(src)
    shutil.copytree(Path(xkbroot).resolve(),d/'share/X11/xkb',symlinks=False)
    (d/'required-libraries.txt').write_text(''.join(n+'\n' for n in sorted(copied)))
    (app/'usr/bin').mkdir(parents=True,exist_ok=True)
    for dest in (app/'usr/bin/mm1-Xvfb',app/'usr/bin/mm1-software-view',d/'bin/xkbcomp'):
        shutil.copyfile(HERE/'software-display-tool',dest);dest.chmod(0o755)
    (d/'provenance.json').write_text(json.dumps({'xvfb_original_sha256':hashlib.sha256(original).hexdigest(),'xvfb_packaging_change':'Unique /usr/bin compiler directory changed to dot; wrapper owns cwd; no game binary changes','libraries':copied},indent=2)+'\n')
    audit(app)


def main():
    p=argparse.ArgumentParser();p.add_argument('appdir',type=Path);p.add_argument('--audit-only',action='store_true');p.add_argument('--xvfb');p.add_argument('--xkbcomp');p.add_argument('--xkb-root');p.add_argument('--xtst');p.add_argument('--xfixes')
    a=p.parse_args()
    if a.audit_only:audit(a.appdir)
    else:
        if not all((a.xvfb,a.xkbcomp,a.xkb_root,a.xtst,a.xfixes)):p.error('All display input paths are required')
        bundle(a.appdir,a.xvfb,a.xkbcomp,a.xkb_root,a.xtst,a.xfixes)

if __name__=='__main__':main()
