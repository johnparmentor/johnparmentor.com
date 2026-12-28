"""Offline smoke checks for the public upload directory."""
import base64
import gzip
import hashlib
from html.parser import HTMLParser
import itertools
import json
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).parent / "site"
files = {"resume.html", "resume.css", "John-Armentor-Resume.pdf", "404.html", "index.html", "style.css", "mark.svg", "stack.svg", "site.js", "sentinel.html", "sentinel.svg", "sentinel.js", "sentinel.css", "_headers"}
assert {p.name for p in root.iterdir()} == files
assert all(p.is_file() and not p.is_symlink() for p in root.iterdir())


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
                    assert value in ("/", "./", "/#work", "/#sentinel", "/sentinel") or "/" + value.lstrip("/") in {"/" + f for f in files - {"_headers"}}


for name in ("index.html", "404.html", "resume.html", "sentinel.html"):
    page = Page()
    page.feed((root / name).read_text(encoding="utf-8"))
    page.close()
    assert page.headings == 1
    assert page.targets <= page.ids
    if name == "index.html":
        assert {"inputs", "overlap", "stopFirst", "result", "plot", "report", "sentinel"} <= page.ids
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
