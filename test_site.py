"""Offline smoke checks for the public upload directory."""
import base64
import gzip
import hashlib
from html.parser import HTMLParser
import itertools
import json
import runpy
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).parent / "site"
landscape = runpy.run_path(str(root.parent / "build_landscape.py"))
files = landscape["published"]
assert {p.name for p in root.iterdir()} == files
assert all(p.is_file() and not p.is_symlink() for p in root.iterdir())


def check_landscape():
    outputs = landscape["build"]()
    for name, data in outputs.items():
        assert (root / name).read_bytes() == data, "Rebuild with python -ISB build_landscape.py"
    svg = ET.fromstring(outputs["stack.svg"])
    script = outputs["home.js"].decode()
    manifest = json.loads(script.rsplit("})(", 1)[1].removesuffix(");\n"))
    hashes = manifest["files"]
    assert set(hashes) == files - set(outputs) | {"src/landscape.svg.in", "src/landscape.js", "src/build_landscape.py"}
    # Independently fold the tree by splitting at the largest smaller power of two.
    def digest(names):
        if len(names) == 1:
            name = names[0]
            return hashlib.sha256(b"\0" + name.encode() + b"\0" + bytes.fromhex(hashes[name])).digest()
        split = 1 << ((len(names) - 1).bit_length() - 1)
        return hashlib.sha256(b"\1" + digest(names[:split]) + digest(names[split:])).digest()

    assert digest(sorted(hashes)).hex() == manifest["root"]
    pages = landscape["pages"]
    assert [v.attrib["id"] for v in svg.findall("{*}view")] == list(pages)
    template = (root.parent / "landscape.svg.in").read_text(encoding="utf-8")
    original = outputs["stack.svg"].decode()
    for page in pages:
        name = page + ".html"
        html = (root / name).read_bytes()
        assert f'data-landscape="{page}"'.encode() in html and b'src="home.js"' in html
        assert hashlib.sha256(html).hexdigest() == hashes[name]
        changed = dict(hashes, **{name: hashlib.sha256(html + b" ").hexdigest()})
        new_root = landscape["merkle"](changed)
        assert new_root.hex() != manifest["root"]
        altered = landscape["render"](new_root, changed, template)
        for other in pages:
            dunes = landscape["terrain"](bytes.fromhex(hashes[other + ".html"]))
            assert dunes in original and (dunes in altered) == (page != other)


check_landscape()


def check_preflight():
    script = (root / "site.js").read_text(encoding="utf-8")
    assert script.endswith((root.parent / "preflight.js").read_text(encoding="utf-8"))
    encoded = script.split('const archive = "', 1)[1].split('"', 1)[0]
    data = json.loads(gzip.decompress(base64.b64decode(encoded, validate=True)))
    assert len(data["reports"]) == 1296
    for choices, name in zip(data["choices"], ("hosts", "candidates")):
        assert set(data[name]) == {",".join(map(str, x)) for x in itertools.product(*choices)}
    for h, c in itertools.product(data["hosts"], data["candidates"]):
        code, report = data["reports"][h + "/" + c]
        overlap, stop = report["overlap"], report["stopFirst"]
        assert overlap["snapshotSha256"] == hashlib.sha256(data["hosts"][h].encode()).hexdigest()
        assert overlap["candidateSha256"] == hashlib.sha256(data["candidates"][c].encode()).hexdigest()
        assert code == int(overlap["status"] == "refused")
        assert stop["requiresInterruption"] is True
        for plan in (overlap, stop):
            assert plan["status"] == ("refused" if plan["shortfall"] else "fits")
    code, demo = data["reports"]["1000,300,64,64/250,128,16,16"]
    assert code == 1 and demo["overlap"]["shortfall"] == {"memoryMiB": 84}
    assert demo["stopFirst"]["status"] == "fits"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = set()
        self.headings = 0

    def handle_starttag(self, tag, attrs):
        assert tag not in {"iframe", "object", "form", "base"}
        self.headings += tag == "h1"
        for key, value in attrs:
            assert not key.startswith("on")
            if key == "id":
                assert value not in self.ids
                self.ids.add(value)
            if key in {"href", "src"}:
                url = urlsplit(value)
                if value.startswith("#"):
                    self.targets.add(url.fragment)
                elif url.scheme or url.netloc:
                    assert key == "href" and url.scheme == "https"
                    assert url.netloc in {"www.linkedin.com", "github.com", "johnparmentor.com"}
                else:
                    assert value in ("/", "./", "/#work", "/#sentinel", "/sentinel", "index.html#work", "index.html#sentinel") or "/" + value.lstrip("/") in {"/" + f for f in files - {"_headers", "_redirects"}}


def check_reader():
    script = (root / "reader.js").read_text(encoding="utf-8")
    assert script.endswith((root.parent / "reader.js").read_text(encoding="utf-8"))
    cases = json.loads(script.split("const captures = ", 1)[1].split(";\n", 1)[0])
    assert set(cases) == {"current", "valid", "markup", "field", "malformed", "oversize", "missing", "mismatch"}
    for key, case in cases.items():
        good = key in {"current", "valid", "markup", "mismatch"}
        for path in ("Validate", "Ready", "Page"):
            assert case[path]["Status"] == (200 if good else 503)
            assert case[path]["Headers"]["Cache-Control"] == ["no-store"]
        assert case["Validate"] == case["Ready"]
        if good:
            digest = hashlib.sha256(case["Bundle"].encode()).hexdigest()
            assert case["Ready"]["Body"].strip() == digest
            assert (digest == case["Expected"]) == (key != "mismatch")
        else:
            assert case["Validate"]["Body"] == "unavailable\n"
    assert cases["oversize"]["Bytes"] == 524289 and cases["missing"]["Bytes"] == 0
    assert "&lt;strong&gt;" in cases["markup"]["Page"]["Body"]


for name in sorted(f for f in files if f.endswith(".html")):
    page = Page()
    page.feed((root / name).read_text(encoding="utf-8"))
    page.close()
    assert page.headings == 1
    assert page.targets <= page.ids
    if name == "index.html":
        assert {"work", "sentinel"} <= page.ids
        assert not {"lab", "skills", "planner", "reader"} & page.ids
        landing = (root / name).read_text(encoding="utf-8")
        for project in ("anchorholt", "reader", "sentinel", "resume"):
            assert f'href="{project}.html"' in landing
        assert "download" not in landing
    if name in ("anchorholt.html", "reader.html", "sentinel.html"):
        content = (root / name).read_text(encoding="utf-8")
        assert "engineering" in page.ids and 'href="#engineering"' in content
        for token in ('href="architecture.css"', '<figure>', 'class="route-map"', 'class="decisions"'):
            assert token in content
    if name == "resume.html":
        assert "skills" in page.ids
    if name == "reader.html":
        assert {"scenario", "advance", "rollback", "response", "preview", "capture"} <= page.ids
        check_reader()
    if name == "anchorholt.html":
        assert {"inputs", "overlap", "stopFirst", "result", "plot", "report"} <= page.ids
        check_preflight()
    if name == "sentinel.html":
        assert {"spectrum", "waterfall", "occupancy", "events", "find", "findings", "compare", "comparison", "toResearch", "studies", "caseTime", "casePlot", "caseExport", "toReplay"} <= page.ids
        assert not {"file", "load", "demo"} & page.ids
        script = (root / "sentinel.js").read_text(encoding="utf-8")
        assert "const ResearchData = " in script and "synthetic-research-v1" in script
        assert "<body data-study>" in (root / name).read_text(encoding="utf-8")
        for token in ("SentinelRecording.decode", "fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "file.text()", "sentinel.local"):
            assert token not in script

headers = (root / "_headers").read_text(encoding="utf-8")
for directive in ("default-src 'none'", "frame-ancestors 'none'", "script-src 'self'", "nosniff"):
    assert directive in headers

assert (root / "_redirects").read_text(encoding="utf-8") == '/case-study / 301\n/case-study.html / 301\n'
