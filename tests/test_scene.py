import sys, unittest, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from scene import build
class SceneTests(unittest.TestCase):
    def test_example(self):
        s=json.loads((ROOT/"examples/scene.json").read_text(encoding="utf-8"))
        h=build(s)
        self.assertIn("نورِ بصیرت",h)
        self.assertIn('dir="rtl"',h)
        self.assertIn("rotate(-6.0deg)",h)
    def test_escape(self):
        h=build({"width":400,"height":400,"layers":[{"type":"text","x":0,"y":0,"w":200,"h":100,"text":"<script>"}]})
        self.assertIn("&lt;script&gt;",h)
    def test_duplicate(self):
        l={"id":"a","type":"shape","x":0,"y":0,"w":20,"h":20}
        with self.assertRaises(ValueError): build({"width":400,"height":400,"layers":[l,l]})
if __name__=="__main__": unittest.main()
