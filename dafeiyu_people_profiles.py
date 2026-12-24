"""Standalone local people / group profile store (JSON)."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path


class ProfileStore:
    def __init__(self, path: str | Path = "people.json"):
        self.path = Path(path)
        self.data: dict[str, dict] = {}
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def upsert(self, qq: str, name: str = "", relation: str = "", call: str = "") -> dict:
        p = self.data.setdefault(str(qq), {"qq": str(qq), "name": "", "relation": "", "call": "",
                                            "notes": [], "tags": [], "updated": 0})
        for key, val in (("name", name), ("relation", relation), ("call", call)):
            if val:
                p[key] = val
        p["updated"] = int(time.time())
        self.save()
        return p

    def add_note(self, qq: str, note: str, tag: str = "") -> dict:
        p = self.upsert(qq)
        p["notes"].append({"text": note, "at": int(time.time())})
        if tag and tag not in p["tags"]:
            p["tags"].append(tag)
        p["updated"] = int(time.time())
        self.save()
        return p

    def get(self, qq: str) -> dict | None:
        return self.data.get(str(qq))

    def search(self, keyword: str) -> list[dict]:
        kw = keyword.lower()
        out = []
        for p in self.data.values():
            blob = " ".join([p.get("name", ""), p.get("relation", ""), p.get("call", ""), " ".join(p.get("tags", [])), " ".join(n["text"] for n in p.get("notes", []))]).lower()
            if kw in blob:
                out.append(p)
        return out

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")


def demo() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        st = ProfileStore(Path(td) / "people.json")
        st.upsert("10001", name="阿明", relation="主人", call="爸爸")
        st.add_note("10001", "最近在准备面试", tag="近况")
        print(json.dumps(st.get("10001"), ensure_ascii=False, indent=2))
        print("search 面试:", [p["qq"] for p in st.search("面试")])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu people profiles")
    ap.add_argument("command", nargs="?", default="demo", choices=["demo", "search"])
    ap.add_argument("keyword", nargs="?")
    ap.add_argument("--file", default="people.json")
    args = ap.parse_args(argv)
    if args.command == "search":
        st = ProfileStore(args.file)
        print(json.dumps(st.search(args.keyword or ""), ensure_ascii=False, indent=2))
    else:
        demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
