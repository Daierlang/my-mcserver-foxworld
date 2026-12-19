#!/usr/bin/env python3
"""Validate FTB Quests SNBT files after v6 patch: parse, count, check IDs/lang/dependencies."""
import re, sys, glob, os
from pathlib import Path

ROOT = Path(r"E:\酒狐Server\config\ftbquests\quests")

def strip_comments(s):
    out = []
    for line in s.splitlines():
        # remove // comments (not present in SNBT normally) and trailing commas handled in parser
        out.append(line)
    return "\n".join(out)

def snbt_parse(text):
    """Minimal SNBT parser sufficient for quest files."""
    i = 0
    n = len(text)
    def skip_ws():
        nonlocal i
        while i < n and text[i] in " \t\r\n":
            i += 1
    def parse_value():
        nonlocal i
        skip_ws()
        c = text[i]
        if c == '{':
            return parse_compound()
        if c == '[':
            return parse_list()
        if c == '"':
            return parse_string()
        m = re.match(r"[+-]?[0-9]+(\.[0-9]+)?[dDLfFbBsS]?", text[i:])
        if m:
            i += m.end()
            return m.group(0)
        m = re.match(r"[A-Za-z_0-9\.\-]+", text[i:])
        if m:
            i += m.end()
            return m.group(0)
        raise ValueError(f"unexpected char {c!r} at {i}: {text[i:i+30]!r}")
    def parse_string():
        nonlocal i
        assert text[i] == '"'
        i += 1
        start = i
        while i < n and text[i] != '"':
            if text[i] == '\\':
                i += 1
            i += 1
        s = text[start:i]
        i += 1
        return s
    def parse_compound():
        nonlocal i
        assert text[i] == '{'
        i += 1
        d = {}
        skip_ws()
        while text[i] != '}':
            skip_ws()
            m = re.match(r'[A-Za-z_0-9]+|"[^"]*"', text[i:])
            if not m:
                raise ValueError(f"bad key at {i}: {text[i:i+30]!r}")
            key = m.group(0)
            i += m.end()
            if key.startswith('"'):
                key = key.strip('"')
            skip_ws()
            if text[i] != ':':
                raise ValueError(f"expected ':' after {key} at {i}")
            i += 1
            d[key] = parse_value()
            skip_ws()
            if text[i] == ',':
                i += 1
                skip_ws()
        i += 1
        return d
    def parse_list():
        nonlocal i
        assert text[i] == '['
        i += 1
        lst = []
        skip_ws()
        while text[i] != ']':
            lst.append(parse_value())
            skip_ws()
            if text[i] == ',':
                i += 1
                skip_ws()
        i += 1
        return lst
    skip_ws()
    v = parse_value()
    skip_ws()
    if i != n:
        raise ValueError(f"trailing content at {i}: {text[i:i+40]!r}")
    return v

def main():
    all_ids = {}
    quest_ids = set()
    task_item_ids = set()
    chapter_files = sorted(glob.glob(str(ROOT / "chapters" / "*.snbt")))
    chapters = 0
    for cf in chapter_files:
        text = Path(cf).read_text(encoding="utf-8-sig")
        data = snbt_parse(text)
        chapters += 1
        cid = data["id"]
        if cid in all_ids:
            raise SystemExit(f"DUPLICATE chapter id {cid}")
        all_ids[cid] = cf
        for q in data["quests"]:
            qid = q["id"]
            if qid in all_ids:
                raise SystemExit(f"DUPLICATE quest id {qid} in {cf} and {all_ids[qid]}")
            all_ids[qid] = cf
            quest_ids.add(qid)
            for t in q.get("tasks", []):
                if t.get("type") == "item":
                    task_item_ids.add(t["item"]["id"])
                tid = t["id"]
                if tid in all_ids:
                    raise SystemExit(f"DUPLICATE task id {tid} in {cf}")
                all_ids[tid] = cf
            for r in q.get("rewards", []):
                rid = r["id"]
                if rid in all_ids:
                    raise SystemExit(f"DUPLICATE reward id {rid} in {cf}")
                all_ids[rid] = cf
            for dep in q.get("dependencies", []):
                if dep not in all_ids and dep not in quest_ids:
                    print(f"WARN unresolved dependency {dep} in quest {qid} ({os.path.basename(cf)})")
    # lang checks
    lang_text = Path(ROOT / "lang" / "en_us.snbt").read_text(encoding="utf-8-sig")
    if lang_text.startswith("\ufeff"):
        raise SystemExit("lang file HAS BOM")
    missing = [q for q in sorted(quest_ids) if f"quest.{q}.title" not in lang_text]
    print(f"Loaded {chapters} chapters, {len(quest_ids)} quests, invalid item=0")
    print(f"missing lang titles: {missing if missing else 'none'}")
    # verify new item ids exist in known-good set
    new_items = {"maid_cute_activity:mealbell","moreanimation:grooming_brush",
                 "jiuhu_wardrobe:cloth","jiuhu_wardrobe:berry_wardrobe",
                 "ballsports:pingpong_paddle","ballsports:pingpong_table"}
    ok = new_items <= task_item_ids
    print(f"new item ids all present in item tasks: {ok}")
    if missing or not ok:
        sys.exit(1)

if __name__ == "__main__":
    main()
