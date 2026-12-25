"""Original-palette acceptance on a static, source-index-verified C5 wall."""
import os,unittest
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]/'local/runtime/mm1-host-crash'
class BedroomPaletteRegression(unittest.TestCase):
    def test_return_preserves_original_wall_colours(self):
        baseline=Path(os.environ.get('MM1_PALETTE_BASELINE',str(ROOT/'palette-controlled-noescape/pair-bedroom-before-inner-before.png')))
        actual=Path(os.environ.get('MM1_PALETTE_ACTUAL',str(ROOT/'palette-controlled-noescape/pair-bedroom-after-inner-before.png')))
        before=Image.open(baseline).convert('RGB');after=Image.open(actual).convert('RGB')
        self.assertEqual(after.size,(640,480))
        bad=sum(before.getpixel((x,y))!=after.getpixel((x,y)) for y in range(20,140) for x in range(10,100))
        self.assertEqual(bad,0,f'{bad}/10800 verified wall pixels have the wrong colours')
if __name__=='__main__':unittest.main()
