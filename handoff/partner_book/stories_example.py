#!/usr/bin/env python3
"""Writes examples/stories_examples.json (book Part 9.4) from stories_source.json, the way the new app's content build
should: every formula's LaTeX drawn once to a self-contained SVG with MathJax (tex2svg.js), then each item's checksum
(SHA-256 of its canonical JSON without its own `sha256`) and the file's (`content_sha256`, of the content without it).

    npm install --prefix /tmp/mj mathjax-full@3.2.2 && python3 stories_example.py"""
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical(value) -> bytes:
    """Keys sorted, no spaces, UTF-8: the feed's canonical form (Part 5.2)."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def main():
    src = json.loads((HERE / "stories_source.json").read_text())
    content = src["content"]
    formulas = [i for i in content["items"] if i.get("latex")]
    run = subprocess.run(["node", str(HERE / "tex2svg.js")], input=json.dumps([i["latex"] for i in formulas]), capture_output=True, text=True, check=True)
    for item, svg in zip(formulas, json.loads(run.stdout)):
        assert svg.startswith("<svg") and "<path" in svg, item["id"]
        item["svg"] = svg
    for item in content["items"]:
        item.pop("sha256", None)
        item["sha256"] = hashlib.sha256(canonical(item)).hexdigest()
    content.pop("content_sha256", None)
    content["content_sha256"] = hashlib.sha256(canonical(content)).hexdigest()
    (HERE / "examples" / "stories_examples.json").write_text(json.dumps(src, ensure_ascii=False, indent=1))
    print(f"wrote examples/stories_examples.json: {len(content['items'])} items, {len(formulas)} drawn, {len(content['stories'])} stories")


if __name__ == "__main__":
    main()
