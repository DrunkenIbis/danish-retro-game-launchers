#!/usr/bin/env python3
"""Rebuild/package the R3 monochrome DIRDIB baseline on R2.

Applies after the pinned Subtitle patch. Uses only retained source/build inputs,
read-only image overlays and no-overwrite publication; never touches host Wine.
"""
import argparse
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import subtitle_build as subtitle
from subtitle_build import sha, verify_hashes, require_new, require_disjoint, save

HERE=Path(__file__).resolve().parent
import publication_build as r2
BASE_SHA='aeb6bf269d47d3835cee84d7301f78752304ef8f6ea43459810feca2b81feed8'
RECIPE=r2.RECIPE
SOURCES=r2.SOURCES
CONFIG=r2.CONFIG
PATCHED=dict(r2.PATCHED, **{'include/ntgdi.h': 'cf9a721583dd0f1ac51423d29f8db673aff43a5c8b573b6c3b62e8efdcfd123f', 'dlls/win32u/dib.c': '52923ab0a821814abfe35af3b32bb73591bf8cb4e83a536779ed39765d218272', 'dlls/gdi.exe16/gdi.c': '39c9854d9edf73a00b7f458d778db00e291dc19872c6f154cd060b7d7404dab6'})
MODULES={'gdi.exe16': '6eb14d535a68ed168a4b185a493c5199a6a56cbc2665be35607bf8460b097a33', 'win32u.so': '69338832c1b1da3df2643e0d1c041642fad0837707d75272ae29117c6fed370a'}
PATCHES=r2.PATCHES+('wine-11.21-mm1-dirdib-mono.patch',)
FILES=('wine-11.21-mm1-dirdib-mono.patch', 'test_dirdib_pixels.c', 'dirdib_build.py')

def verify_pair(root):
    return verify_hashes(root,MODULES)

def rebuild(a):
    require_new(a.work)
    source,build,work=(p.resolve() for p in (a.source,a.build,a.work))
    require_disjoint([source,build,work]);verify_hashes(source,SOURCES);verify_hashes(build,CONFIG)
    if shutil.disk_usage(work.parent).free<512*1024**2:raise ValueError('Insufficient free space')
    work.mkdir();stage=work/'source'
    for rel in SOURCES:
        dest=stage/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/rel,dest)
    for name in PATCHES:
        subprocess.run(['patch','--batch','--forward','--fuzz=0','-p1','-i',str(HERE/name)],cwd=stage,check=True)
    verify_hashes(stage,PATCHED)
    subprocess.run(['cp','-a','--reflink=always',str(build),str(work/'build')],check=True)
    cmd=['bwrap','--die-with-parent','--unshare-net','--ro-bind','/','/','--bind',str(work/'build'),str(build)]
    for rel in SOURCES:cmd+=['--ro-bind',str(stage/rel),str(source/rel)]
    cmd+=['--tmpfs','/tmp','--dev','/dev','--proc','/proc','--clearenv','--setenv','PATH','/usr/bin:/bin',
          '--setenv','HOME',str(work),'--setenv','TMPDIR','/tmp','--setenv','LANG','C.UTF-8',
          '--setenv','SOURCE_DATE_EPOCH','1798403817','--chdir',str(build),'make','-j2',*subtitle.TARGETS.values()]
    with (work/'build.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=log,timeout=600,check=True)
    for name,rel in subtitle.TARGETS.items():shutil.copyfile(work/'build'/rel,work/name)
    verify_pair(work);verify_hashes(source,SOURCES)
    save(work/'build-receipt.json',{'sources':SOURCES,'patched_sources':PATCHED,'modules':MODULES,
        'patches':{n:sha(HERE/n) for n in PATCHES},'config':CONFIG,'source':str(source),'build':str(build),
        'policy':'R2 plus bottom-up monochrome DIRDIB'})
    print(work)

def package(a):
    require_new(a.work);require_new(a.output)
    image,modules,work,output,tool=(p.resolve() for p in (a.image,a.modules,a.work,a.output,a.tool))
    require_disjoint([image,modules,work,output,tool])
    if sha(image)!=BASE_SHA:raise ValueError('Wrong R2 baseline')
    verify_pair(modules)
    receipt=json.loads((modules/'build-receipt.json').read_text())
    for field,value in {'sources':SOURCES,'patched_sources':PATCHED,'modules':MODULES,'config':CONFIG,
                        'patches':{n:sha(HERE/n) for n in PATCHES}}.items():
        if receipt.get(field)!=value:raise ValueError('Component provenance mismatch: '+field)
    if not tool.is_file() or not os.access(tool,os.X_OK):raise ValueError('Extracted appimagetool required')
    if work.parent.stat().st_dev!=output.parent.stat().st_dev:raise ValueError('Work/output filesystem differs')
    if shutil.disk_usage(work.parent).free<max(image.stat().st_size*2,1024**3):raise ValueError('Insufficient free space')
    work.mkdir();mount=None
    try:
        with (work/'mount.log').open('w') as log:mount=subprocess.Popen([str(image),'--appimage-mount'],stdout=subprocess.PIPE,stderr=log,text=True)
        if not select.select([mount.stdout],[],[],20)[0]:raise RuntimeError('Mount timeout')
        base=Path(mount.stdout.readline().strip())
        if not base.is_absolute() or not (base/'AppRun').is_file():raise ValueError('Invalid owned mount')
        old=json.loads((base/RECIPE/'UPLOAD-PUBLICATION-BUILD.json').read_text())
        if old['modules']!=r2.MODULES:raise ValueError('Wrong Subtitle module provenance')
        verify_hashes(base,{rel:r2.MODULES[n] for n,rel in subtitle.DESTS.items()})
        if int((base/'usr/share/wine/wine.inf').stat().st_mtime)!=int((base/'game/seed/.update-timestamp').read_text()):raise ValueError('Seed timestamp drift')
        stage=work/'extras';shutil.copytree(base/RECIPE,stage)
        for name in FILES:shutil.copyfile(HERE/name,stage/name)
        launcher=work/'AppRun';shutil.copyfile(base/'AppRun',launcher);launcher.chmod(0o755)
        for name in MODULES:shutil.copyfile(modules/name,work/name)
        verify_pair(work)
        manifest={'baseline_image_sha256':BASE_SHA,'modules':MODULES,'component_receipt':receipt,
                  'source_sha256':{n:sha(stage/n) for n in FILES},'launcher_sha256':sha(launcher),
                  'unchanged_game_exe_sha256':sha(base/'game/seed/drive_c/MM1/MAGNUS.EXE'),
                  'policy':'automatic MM1 launcher scope; no diagnostic logging or arm gate'}
        save(stage/'DIRDIB-R3-BUILD.json',manifest)
        staged=work/'publication.AppImage'
        cmd=['bwrap','--die-with-parent','--unshare-net','--ro-bind','/','/','--bind',str(work),str(work),
             '--ro-bind',str(stage),str(base/RECIPE),'--ro-bind',str(launcher),str(base/'AppRun')]
        for name,rel in subtitle.DESTS.items():
            if (base/rel).is_symlink() or not (base/rel).is_file():raise ValueError('Expected regular bundled module: '+rel)
            cmd+=['--ro-bind',str(work/name),str(base/rel)]
        cmd+=['--',str(tool),str(base),str(staged)]
        env=dict(os.environ,ARCH='x86_64',TMPDIR=str(work),PYTHONDONTWRITEBYTECODE='1')
        with (work/'package.log').open('w') as log:subprocess.run(cmd,env=env,stdout=log,stderr=log,timeout=600,check=True)
        if sha(image)!=BASE_SHA:raise ValueError('Baseline changed')
        staged.chmod(0o755);os.link(staged,output)
        result={'output':str(output),'sha256':sha(output),'size':output.stat().st_size}
        save(work/'package-receipt.json',result);print(json.dumps(result,indent=2))
    finally:
        if mount is not None:
            mount.terminate()
            try:mount.wait(timeout=10)
            except subprocess.TimeoutExpired:mount.kill();mount.wait(timeout=10)

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='operation',required=True)
    b=sub.add_parser('rebuild')
    for n in ('source','build','work'):b.add_argument('--'+n,type=Path,required=True)
    p=sub.add_parser('package')
    for n in ('image','modules','work','output','tool'):p.add_argument('--'+n,type=Path,required=True)
    a=parser.parse_args();(rebuild if a.operation=='rebuild' else package)(a)
if __name__=='__main__':main()
