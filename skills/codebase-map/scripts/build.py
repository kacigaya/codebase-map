#!/usr/bin/env python3
"""Build a codebase map page from assets/template.html and a data JSON file.

Usage: python3 -I scripts/build.py DATA.json -o OUT.html [--sections DEMOS.html] [--no-fonts]
"""
import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
WEIGHTS = {"regular": 400, "medium": 500, "bold": 700}
TONES = ["success", "warning", "info", "destructive", "neutral"]
BLOCK = r"<style[^>]*>(.*?)</style>|(<script\b[^>]*>.*?</script>)"


def validate(data):
    if not isinstance(data, dict):
        return ["top level must be an object"]
    errors = [
        f"'{key}' must be a non-empty {kind.__name__}"
        for key, kind in (("title", str), ("lead", str), ("steps", list), ("verdicts", list), ("parts", list))
        if not data.get(key) or not isinstance(data[key], kind)
    ]
    if errors:
        return errors
    steps, verdicts, parts = data["steps"], data["verdicts"], data["parts"]
    if not all(isinstance(x, dict) for x in verdicts + parts):
        return ["verdicts and parts must be lists of objects"]
    if not all(isinstance(s, str) and s for s in steps):
        errors.append("steps must be non-empty strings")

    def unique(kind, item, seen):
        key = item.get("id")
        if not isinstance(key, str) or not key or key in seen:
            errors.append(f"{kind} {key!r}: id must be a unique non-empty string")
        else:
            seen.add(key)
        return key

    verdict_ids, part_ids = set(), set()
    for v in verdicts:
        vid = unique("verdict", v, verdict_ids)
        if v.get("tone") not in TONES:
            errors.append(f"verdict {vid!r}: tone must be one of {', '.join(TONES)}")
        if not isinstance(v.get("label"), str) or not v["label"]:
            errors.append(f"verdict {vid!r}: missing label")
    for p in parts:
        pid = unique("part", p, part_ids)
        if type(p.get("step")) is not int or not 0 <= p["step"] < len(steps):
            errors.append(f"part {pid!r}: step must be an index from 0 to {len(steps) - 1}")
        if not isinstance(p.get("verdict"), str) or p["verdict"] not in verdict_ids:
            errors.append(f"part {pid!r}: unknown verdict {p.get('verdict')!r}")
        for key in ("name", "what"):
            if not isinstance(p.get(key), str) or not p[key]:
                errors.append(f"part {pid!r}: missing {key}")
        for key in ("forTarget", "inTarget"):
            if not isinstance(p.get(key, ""), str):
                errors.append(f"part {pid!r}: {key} must be a string")
        files = p.get("files", [])
        if not isinstance(files, list) or not all(isinstance(f, str) for f in files):
            errors.append(f"part {pid!r}: files must be a list of strings")
        code = p.get("code")
        if code is not None and not (
            isinstance(code, dict)
            and isinstance(code.get("text"), str)
            and code["text"].strip()
            and all(isinstance(code.get(key, ""), str) for key in ("file", "lang"))
        ):
            errors.append(f"part {pid!r}: code must be {{file, lang, text}} with non-empty text")
    for i, name in enumerate(steps):
        if not any(p.get("step") == i for p in parts):
            errors.append(f"step {i} ({name!r}) has no parts")
    if data.get("initial") is not None and (not isinstance(data["initial"], str) or data["initial"] not in part_ids):
        errors.append(f"initial {data['initial']!r} is not a part id")
    for key in ("mapTitle", "mapHint"):
        if not isinstance(data.get(key, ""), str):
            errors.append(f"{key} must be a string")
    if not isinstance(data.get("labels", {}), dict):
        errors.append("labels must be an object")
    plan = data.get("plan")
    if plan is not None:
        items = plan.get("items") if isinstance(plan, dict) else None
        if not isinstance(items, list) or not all(isinstance(it, dict) and isinstance(it.get("text"), str) for it in items):
            errors.append("plan must be {title, items: [{title, text}]} and each item needs text")
    return errors


def font_faces():
    faces = []
    for f in sorted((ASSETS / "fonts").glob("*.otf")):
        weight = WEIGHTS.get(f.stem.rsplit("_", 1)[-1])
        if weight:
            b64 = base64.b64encode(f.read_bytes()).decode()
            faces.append(f"@font-face {{ font-family: MapFont; font-weight: {weight}; font-display: swap; src: url(data:font/otf;base64,{b64}) format('opentype'); }}")
    return "\n".join(faces)


def split_sections(text):
    blocks = re.findall(BLOCK, text, re.S)
    return re.sub(BLOCK, "", text, flags=re.S).strip(), "\n".join(b[0] for b in blocks), "\n".join(b[1] for b in blocks if b[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("data")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--sections", help="HTML with extra <section>s; its <style> and <script> blocks move to the right places")
    ap.add_argument("--no-fonts", action="store_true")
    args = ap.parse_args()

    try:
        data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {args.data}: {e}")
    errors = validate(data)
    if errors:
        sys.exit("invalid data:\n- " + "\n- ".join(errors))
    for i, name in enumerate(data["steps"]):
        count = sum(p["step"] == i for p in data["parts"])
        if count > 6:
            print(f"warning: step {i} ({name!r}) has {count} parts; merge down to 6 or fewer", file=sys.stderr)
    if len(data["parts"]) > 20:
        print(f"warning: {len(data['parts'])} parts; merge down to 20 or fewer", file=sys.stderr)

    faces = "" if args.no_fonts else font_faces()
    body, styles, scripts = split_sections(Path(args.sections).read_text(encoding="utf-8")) if args.sections else ("", "", "")
    page = (ASSETS / "template.html").read_text(encoding="utf-8")
    subs = {
        "/*TITLE*/": html.escape(data["title"]),
        "/*FONTS*/": faces,
        "/*FONT_STACK*/": "MapFont, var(--t-font-sans)" if faces else "var(--t-font-sans)",
        "/*EXTRA_CSS*/": styles,
        "<!--SECTIONS-->": body,
        "<!--SECTION_SCRIPTS-->": scripts,
        "/*DATA*/": json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"),
    }
    for token in subs:
        if page.count(token) != 1:
            sys.exit(f"template must contain {token} exactly once")
    page = re.sub("|".join(map(re.escape, subs)), lambda m: subs[m[0]], page)
    Path(args.out).write_text(page, encoding="utf-8")
    print(f"wrote {args.out} ({len(page) // 1024} KB, {len(data['parts'])} parts, {len(data['steps'])} steps)")


if __name__ == "__main__":
    main()
