"""Compile/run the actual presenter geometry, independent fixed expectations."""
import pathlib
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent

class GeometryTests(unittest.TestCase):
    def test_fit_and_reverse_mapping(self):
        source = r'''
#include "software_view_geometry.h"
#include <assert.h>
int main(void) {
    Rect r = fit(640,480); int x,y;
    assert(r.x==0 && r.y==0 && r.w==640 && r.h==480);
    r=fit(1280,800);
    assert(r.x==107 && r.y==0 && r.w==1066 && r.h==800);
    assert(point(r,107,0,&x,&y) && x==0 && y==0);
    assert(point(r,1172,799,&x,&y) && x==639 && y==479);
    assert(!point(r,0,400,&x,&y) && x==0 && y==240);
    assert(!point(r,1279,900,&x,&y) && x==639 && y==479);
    r=fit(800,800);
    assert(r.x==0 && r.y==100 && r.w==800 && r.h==600);
    assert(point(r,400,400,&x,&y) && x==320 && y==240);
    r=fit(1,1); assert(r.w==1 && r.h==1);
    r=fit(640,480); assert(point(r,20,30,&x,&y) && x==20 && y==30);
}
'''
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)
            (p/'test.c').write_text(source)
            build=subprocess.run(['cc','-Wall','-Wextra','-Werror','-I',str(HERE),str(p/'test.c'),'-o',str(p/'test')],capture_output=True,text=True)
            self.assertEqual(build.returncode,0,build.stderr)
            subprocess.run([str(p/'test')],check=True)

if __name__ == '__main__': unittest.main()
