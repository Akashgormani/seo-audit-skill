"""Offline SEO evidence collector for saved HTML and static exports."""
import argparse
import json
import re
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = defaultdict(list)
        self.active = None

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        fields = self.fields
        if tag in ("title", "h1", "h2", "h3", "h4", "h5", "h6", "script"):
            self.active = None
            if tag != "script" or a.get("type", "").lower().strip() == "application/ld+json":
                self.active = tag
                fields[tag].append("")
                if tag.startswith("h"):
                    fields["outline"].append(int(tag[1]))
        if tag == "meta":
            name = a.get("name", "").lower()
            if name in ("description", "robots", "googlebot", "viewport"):
                fields[name].append(a.get("content", "").strip())
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            fields["canonical"].append(a.get("href", "").strip())
        if tag == "img":
            if "alt" not in a:
                fields["missing_alt_lines"].append(self.getpos()[0])
            if not (a.get("width") and a.get("height")):
                fields["check_layout_lines"].append(self.getpos()[0])

    def handle_data(self, data):
        if self.active:
            self.fields[self.active][-1] += data

    def handle_endtag(self, tag):
        if self.active == tag:
            self.active = None


def inspect(html):
    parser = Page()
    parser.feed(html)
    parser.close()
    f = parser.fields
    flags = []
    for key in ("title", "description", "h1", "canonical", "viewport"):
        f[key] = [" ".join(v.split()) for v in f[key]]
        if not any(f[key]):
            flags.append("missing_" + key)
        if len(f[key]) > 1:
            flags.append("multiple_" + key)
    levels = f.get("outline", [])
    if any(b > a + 1 for a, b in zip(levels, levels[1:])):
        flags.append("heading_skip")
    for key in ("robots", "googlebot"):
        if any(re.search(r"\b(noindex|none)\b", v, re.I) for v in f.get(key, [])):
            flags.append(key + "_noindex")
    for key in ("missing_alt_lines", "check_layout_lines"):
        if key in f:
            flags.append(key)
    scripts = f.pop("script", [])
    for i, raw in enumerate(scripts, 1):
        try:
            json.loads(raw)
        except (ValueError, RecursionError):
            flags.append(f"invalid_jsonld_block_{i}")
    return dict(f, jsonld_blocks=len(scripts), review=flags)


def audit(target):
    paths = [target] if target.is_file() else sorted(
        p for p in target.rglob("*") if p.suffix.lower() in (".html", ".htm")
        and p.is_file() and not p.is_symlink())
    if not paths:
        raise ValueError("No HTML found. Supply a saved page or static export.")
    root = target.parent if target.is_file() else target
    pages = {}
    groups = defaultdict(list)
    for path in paths:
        name = path.relative_to(root).as_posix()
        page = pages[name] = inspect(path.read_text(encoding="utf-8-sig"))
        for key in ("title", "description"):
            for value in set(v.casefold() for v in page[key] if v):
                groups[key, value].append(name)
    duplicates = [dict(field=k, value=v, pages=names)
                  for (k, v), names in sorted(groups.items()) if len(names) > 1]
    result = dict(pages=pages, duplicates=duplicates)
    if target.is_dir():
        robots = root / "robots.txt"
        if robots.is_file() and not robots.is_symlink():
            result["robots.txt"] = robots.read_text(encoding="utf-8-sig").splitlines()
        sitemap = root / "sitemap.xml"
        if sitemap.is_file() and not sitemap.is_symlink():
            try:
                tree = ElementTree.parse(sitemap)
                result["sitemap.xml"] = dict(
                    root=tree.getroot().tag.split("}")[-1],
                    locations=[(e.text or "").strip() for e in tree.findall("./*/{*}loc")])
            except ElementTree.ParseError as exc:
                result["sitemap_error"] = str(exc)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("target", type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(audit(args.target), indent=2, ensure_ascii=False))
    except (OSError, ValueError) as error:
        cli.error(str(error))
