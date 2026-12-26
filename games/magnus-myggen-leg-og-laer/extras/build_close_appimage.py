#!/usr/bin/env python3
"""Incremental close-fix image: private read-only bind overlay, no AppDir copy.
Requires an existing mounted exact Cursor-fix image and extracted appimagetool.
Only the tiny recipe/extras directory and rebuilt viewer are staged. All large
runtime/game data stay read-only; bwrap overlays are private to the builder.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
BASE_SHA='8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430'
RECIPE=Path('recipe/games/magnus-myggen-leg-og-laer/extras')

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','base-image','work','output','tool'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    # Check lexists BEFORE resolve: a dangling link must never become a new target.
    if os.path.lexists(a.output):raise SystemExit('Refusing existing output')
    if os.path.lexists(a.work):raise SystemExit('Refusing existing work directory')
    base,image,work,output,tool=(v.resolve() for v in (a.base,a.base_image,a.work,a.output,a.tool))
    if not output.parent.is_dir() or not work.parent.is_dir():raise SystemExit('Existing output/work parent directories required')
    if any(x==y or x.is_relative_to(y) or y.is_relative_to(x) for x,y in ((base,work),(base,output),(work,output))):raise SystemExit('Overlapping paths')
    if sha(image)!=BASE_SHA:raise SystemExit('Wrong baseline image hash')
    if not (base/'CURSOR-FIX-BUILD.json').is_file():raise SystemExit('Mounted Cursor-fix baseline required')
    if int((base/'usr/share/wine/wine.inf').stat().st_mtime)!=int((base/'game/seed/.update-timestamp').read_text()):raise SystemExit('wine.inf timestamp drift: use mounted baseline')
    if not tool.is_file() or not os.access(tool,os.X_OK):raise SystemExit('Existing extracted appimagetool required')
    if not shutil.which('bwrap'):raise SystemExit('bwrap required for private read-only overlay')
    if work.parent.stat().st_dev!=output.parent.stat().st_dev:raise SystemExit('Work/output must share filesystem for no-copy atomic publication')
    if shutil.disk_usage(work.parent).free<max(image.stat().st_size*2,1024**3):raise SystemExit('Insufficient free space; no automatic cleanup')
    before={str(rel):sha(base/rel) for rel in (Path('display/bin/software-view.elf'),RECIPE/'software_display.py',Path('game/seed/drive_c/MM1/MAGNUS.EXE'))}
    work.mkdir();stage=work/'extras';shutil.copytree(base/RECIPE,stage)
    files=['software_view.c','software_view_geometry.h','software_display.py','test_software_close.py','test_close_package.py','build_close_appimage.py']
    for name in files:shutil.copy2(HERE/name,stage/name)
    viewer=work/'software-view.elf'
    subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(HERE/'software_view.c'),'-lX11','-ldl','-o',str(viewer)],check=True)
    # The patch adds no new shared-library dependency. Refuse a host ABI upgrade.
    from bundle_software_display import dependencies
    for dep in dependencies(viewer):
        bundled=base/'display/lib'/dep.name
        if not bundled.is_file() or sha(dep)!=sha(bundled):raise SystemExit('Display dependency mismatch: '+dep.name)
    manifest={'baseline_image_sha256':BASE_SHA,'policy':'first X graceful; repeated X native warning with explicit force/cancel; force exit75',
              'source_sha256':{name:sha(stage/name) for name in files},'viewer_sha256':sha(viewer),'baseline_unchanged_files':before,'experimental':True}
    (stage/'CLOSE-FIX-BUILD.json').write_text(json.dumps(manifest,indent=2)+'\n')
    staged_output=work/'close-fix.AppImage'
    env=dict(os.environ,ARCH='x86_64',TMPDIR=str(work),PYTHONDONTWRITEBYTECODE='1')
    cmd=['bwrap','--die-with-parent','--ro-bind','/','/','--bind',str(work),str(work),
         '--ro-bind',str(stage),str(base/RECIPE),'--ro-bind',str(viewer),str(base/'display/bin/software-view.elf'),
         '--',str(tool),str(base),str(staged_output)]
    subprocess.run(cmd,env=env,check=True)
    for rel,digest in before.items():
        if sha(base/rel)!=digest:raise SystemExit('Baseline changed: '+rel)
    staged_output.chmod(0o755)
    # Atomic publication refuses a target created during the build; never overwrites.
    os.link(staged_output,output);staged_output.unlink()
    print(json.dumps({'output':str(output),'sha256':sha(output),'size':output.stat().st_size,'work':str(work)},indent=2))

if __name__=='__main__':main()
