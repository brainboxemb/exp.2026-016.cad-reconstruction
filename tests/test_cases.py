import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"modules/experiment"))
from cases import verify_source, materialize
from coverage import summarize


class CaseTests(unittest.TestCase):
    def test_verify_blob(self):
        data=b"native"
        blob=hashlib.sha1(b"blob 6\0"+data).hexdigest()
        self.assertEqual(verify_source(data,{"git_blob":blob})["git_blob"],blob)
        with self.assertRaises(ValueError):
            verify_source(b"changed",{"git_blob":blob})

    def test_materialize(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            data=b"native"
            path=root/"test.json"
            path.write_text(json.dumps({"id":"test","repository":"owner/repo",
                "commit":"a"*40,"path":"model.sc","git_blob":hashlib.sha1(b"blob 6\0"+data).hexdigest()}))
            result=materialize(path,root/"case",lambda url:data)
            self.assertEqual(result["sha256"],hashlib.sha256(data).hexdigest())
            self.assertEqual((root/"case/baseline/model.sc").read_bytes(),data)

    def test_coverage(self):
        s={"features":[{"summary":{"type":"RectangularPatternFeature"},"detail":{
            "id":1,"name":"Reference ticks","type_name":"RectangularPatternFeature","definition":{}}}],
            "sketches":[],"bodies":[]}
        result=summarize(s)
        self.assertEqual(len(result["native_patterns"]),1)
        self.assertEqual(len(result["named_mark_candidates"]),1)
