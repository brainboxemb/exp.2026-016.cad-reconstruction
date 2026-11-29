import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules/ai"))
from tasks import generate, validate, write_tasks
from ask import ask, load_config


def snapshot():
    return {"source":{"sha256":"a"*64},
            "parameters":[{"name":f"d{i}","unit":"mm","value":4.2,"expression":"4.2"} for i in range(1,4)],
            "features":[{"detail":{"type_name":"HoleFeature","id":i,"name":f"Hole{i}",
                "definition":{"position":[i,0,0]},"inputs":[{"label":"Diameter","param":f"d{i}"}]}}
                for i in range(1,4)]}


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.task = next(generate(snapshot()))[1]
        self.group = {"ids":["d1","d2"],"name":"hole_diameter","reason":"Repeated same diameter",
                      "uncertainty":"May be distinct manufacturing requirements"}

    def test_candidate_group(self):
        self.assertEqual(self.task["candidate_sets"],[["d1","d2","d3"]])
        self.assertEqual(validate(self.task,{"groups":[self.group]})["groups"],[self.group])
        self.assertEqual(validate(self.task,{"groups":[]}),{"groups":[]})

    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            validate(self.task,{"groups":[{**self.group,"ids":["d1","invented"]}]})

    def test_duplicate_group(self):
        with self.assertRaises(ValueError):
            validate(self.task,{"groups":[self.group,self.group]})

    def test_tampered_task(self):
        self.task["kind"]="other"
        with self.assertRaises(ValueError):
            validate(self.task,{"groups":[]})

    def test_export_and_manual(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertEqual(write_tasks(snapshot(),root)[0]["status"],"ready")
            reply=root/"reply.json"
            reply.write_text(json.dumps({"groups":[self.group]}))
            config={"provider":"manual","model":"test-manual","limits":{"max_prompt_chars":16000}}
            with patch("ask.urlopen",side_effect=AssertionError("unexpected network")):
                result=ask(self.task,config,reply)
            self.assertEqual(result["status"],"unreviewed")
            self.assertFalse(result["geometry_verified"])

    def test_disabled_default(self):
        with self.assertRaisesRegex(ValueError,"disabled"):
            load_config(Path(__file__).resolve().parents[1]/"ai.yml")
