import tempfile
import unittest
from pathlib import Path

import dafeiyu_people_profiles as mod


class PeopleProfilesTest(unittest.TestCase):
    def test_upsert_notes_search_and_persistence(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "people.json"
            st = mod.ProfileStore(path)
            st.upsert("10001", name="阿明", relation="主人", call="爸爸")
            st.add_note("10001", "最近在准备面试", tag="近况")
            self.assertEqual(st.get("10001")["call"], "爸爸")
            self.assertEqual(len(st.search("面试")), 1)
            st2 = mod.ProfileStore(path)
            self.assertEqual(len(st2.get("10001")["notes"]), 1)
            self.assertIn("近况", st2.get("10001")["tags"])

    def test_unknown_profile(self):
        with tempfile.TemporaryDirectory() as td:
            st = mod.ProfileStore(Path(td) / "p.json")
            self.assertIsNone(st.get("99999"))


if __name__ == "__main__":
    unittest.main()
