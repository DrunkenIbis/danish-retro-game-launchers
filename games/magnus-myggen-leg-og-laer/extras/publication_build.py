#!/usr/bin/env python3
"""Rebuild/package MM1's logging-free destination-surface publication fix.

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
BASE_SHA='01eeb39d22556ac1ee0b4a8ee8ca29e1577184377c2e7ced6061bb31196a0d79'
RECIPE=subtitle.RECIPE
SOURCES=dict(subtitle.SOURCES, **{
    'dlls/win32u/dibdrv/dc.c':'048535f8d0cef0eb75301b018511d29e6cc47117d47aa21eb59da6c28ac868f4',
    'dlls/win32u/dce.c':'51f70b6eb25f83019db04eca60bab0081eff65541400d9e6bf73a5a7da8c0666',
})
PATCHED=dict(SOURCES, **subtitle.PATCHED)
PATCHED.update({
    'dlls/win32u/dib.c':'a06ec9390e53ae428d73e3a8439a8bd0f805db61eb466f405787575ba63a03b8',
    'dlls/win32u/dibdrv/dc.c':'5b00e1e9530e72146dabebafbeed9661816add8ba28eb818287d4319cd28bfcf',
})
MODULES={'gdi.exe16':subtitle.MODULES['gdi.exe16'],
         'win32u.so':'dbf7d1974feb40b608f7c2784a260ec64c8539d84e36225b7202a1c64fbc2872'}
CONFIG={'Makefile':'486639e8a49df90a71119d9f1aac173c301f259ba64d09b1831805420f62f53b',
        'config.status':'1b4088deddd244ed8c60c2418c2611158d4261de8e3ac083d21d8a2f58c52ea2'}
PATCHES=('wine-11.21-bottom-up-p8.patch','wine-11.21-mm1-upload-publication.patch')
FILES=('AppRun','publication_build.py','wine-11.21-mm1-upload-publication.patch',
       'test_publication_package.py','test_publication_surface.c','run_publication_fixtures.py')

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
        'policy':'destination surface only; no logging, arm file, timer or event pumping'})
    print(work)

def package(a):
    require_new(a.work);require_new(a.output)
    image,modules,work,output,tool=(p.resolve() for p in (a.image,a.modules,a.work,a.output,a.tool))
    require_disjoint([image,modules,work,output,tool])
    if sha(image)!=BASE_SHA:raise ValueError('Wrong Subtitle baseline')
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
        old=json.loads((base/RECIPE/'SUBTITLE-FIX-BUILD.json').read_text())
        if old['modules']!=subtitle.MODULES:raise ValueError('Wrong Subtitle module provenance')
        verify_hashes(base,{rel:subtitle.MODULES[n] for n,rel in subtitle.DESTS.items()})
        if int((base/'usr/share/wine/wine.inf').stat().st_mtime)!=int((base/'game/seed/.update-timestamp').read_text()):raise ValueError('Seed timestamp drift')
        stage=work/'extras';shutil.copytree(base/RECIPE,stage)
        for name in FILES:shutil.copyfile(HERE/name,stage/name)
        launcher=work/'AppRun';shutil.copyfile(HERE/'AppRun',launcher);launcher.chmod(0o755)
        for name in MODULES:shutil.copyfile(modules/name,work/name)
        verify_pair(work)
        manifest={'baseline_image_sha256':BASE_SHA,'modules':MODULES,'component_receipt':receipt,
                  'source_sha256':{n:sha(stage/n) for n in FILES},'launcher_sha256':sha(launcher),
                  'unchanged_game_exe_sha256':sha(base/'game/seed/drive_c/MM1/MAGNUS.EXE'),
                  'policy':'automatic MM1 launcher scope; no diagnostic logging or arm gate'}
        save(stage/'UPLOAD-PUBLICATION-BUILD.json',manifest)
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
