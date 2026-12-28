"""Regenerate only the synthetic research dashboard from a reviewed SENTINEL revision."""
from pathlib import Path
import re
import subprocess
import sys

revision = "843b8476bd03b764b0519fad6026b6ebb1622353"
site = Path(__file__).parent / "site"


# Keep the website palette local to this pinned build. The dashboard draws
# directly on canvas, so CSS and script colors have to change together.
colors = {
    "100f0d": "090e16 0a111c 0b121e 0b1320 0e1520 081b1b 0a2024 0b1520",
    "191610": "101824 111f30",
    "231e17": "182331 192433",
    "382919": "102d30 122c31 19333d 203046 203e47 24334a",
    "463a2b": "233045 253141 27394e 283748 293b50 344154",
    "63533d": "304052 314056 3b4a60 40536b",
    "996932": "258871 29655d 347063",
    "c5b9a7": "9baec4 a3b6cc acbfd3 adc1d9 b3c6db b5c7de b7c6d8 b7c7db bed0e4",
    "f5e9d3": "cfdaeb d4e1ee dceafa e0eafa e1fff8 e3eeff ecf7ff edf5ff f0f5fb f1f6ff efffff ffffff",
    "f4ac58": "56cfbb 61eed2 69efd2 66eed3 5bffda 48e5c6 74ebd5",
    "ffd79b": "97ffec 9cfce9 aeffed",
    "d88e42": "54c9b7",
    "96866e": "496985 506c91",
    "ff816c": "ffc46b ffbd6a c28c43 cb8846",
    "d3adec": "ffbe72",
    "512822": "473429 744828",
    "a6c6dd": "99b5fc 78bcff",
    "c0ce90": "ab9aff b69aff",
    "584e41": "182844 52638a",
    "090704": "03070c",
}
# The spectrum scale and the waterfall bitmap use the same seven stops.
waterfall = dict(zip(
    "101530 253685 5063d2 239de2 39edcf ffea85 fff4cb".split(),
    "100f0d 39221b 71351f ad5025 e88332 ffc567 fff5d8".split(), strict=True))
lookup = {old: new for new, group in colors.items() for old in group.split()}
lookup.update(waterfall)


def theme(source):
    return re.sub(r"#([0-9a-f]{6})(?=[0-9a-f]{2}\b|\b)",
                  lambda m: "#" + lookup[m[1]], source)


def rgb(value):
    return str(list(bytes.fromhex(value)))


def read(name):
    source = subprocess.check_output(
        ["git", "-C", sys.argv[1], "show", revision + ":" + name]
    ).decode("utf-8")
    if name == "dashboard.js":
        # This pinned revision puts all file selection and receiver setup here.
        start = source.index("  if (measured) {")
        end = source.index("  const colors =", start)
        source = source[:start] + source[end:]
        assert "file.text()" not in source and "SentinelRecording.decode" not in source
        for old, new in waterfall.items():
            assert source.count(rgb(old)) == 1
            source = source.replace(rgb(old), rgb(new))
    if name in {"style.css", "mark.svg", "dashboard.js", "research.js", "history.js", "comparison.js"}:
        source = theme(source)
    return source


def write(name, content):
    (site / name).write_bytes(content.encode("utf-8"))


scripts = ["replay", "events", "anomalies", "occupancy", "compare", "comparison", "history", "dashboard", "research-data", "research"]
html = read("index.html").replace("mark.svg", "sentinel.svg").replace("style.css", "sentinel.css")
html = html.replace('<main class="wrap lab">', '<main class="wrap lab" data-landscape="sentinel">')
html = html.replace("<body>", "<body data-study>")
start = html.index('    <input id="file"')
end = html.index("  </div>", start)
html = (html[:start] + '    <button id="find" aria-haspopup="dialog">Anomalies</button>\n'
        '    <button id="compare" aria-haspopup="dialog">Compare</button>\n'
        '    <span>Separate two-minute simulation</span>\n' + html[end:])
for name in ["recording", *scripts]:
    html = html.replace(f'  <script defer src="{name}.js"></script>\n', "")
html = html.replace('href="sentinel.css">', 'href="sentinel.css">\n  <link rel="stylesheet" href="architecture.css">')
intro = "Explore an hour of simulated radio activity. Select a frequency to see why it stood out or blended into the baseline."
assert html.count(intro) == 1
html = html.replace(intro,
                    'A steady signal can be the loudest thing on the dial all day. In this simulated hour, select a frequency to see how it compares with its own recent history. '
                    '<a class="design-link" href="#engineering">Architecture &amp; decisions ↓</a>')
design = (site.parent / "sentinel-design.html").read_text(encoding="utf-8")
html = html.replace("</body>", design + "</body>")
html = html.replace("</head>", '  <meta name="description" content="SENTINEL finds unusual bursts in radio activity recorded on a Raspberry Pi. Explore a simulated hour and see how gaps in reception affect the results.">\n  <script defer src="home.js"></script>\n  <script defer src="sentinel.js"></script>\n</head>')
html = html.replace('<div class="brand">', '<a class="brand" aria-label="Back to John Armentor’s SENTINEL project" href="index.html#sentinel">')
html = html.replace("SENTINEL</div>", "SENTINEL</a>")
html = html.replace("</body>", '<footer class="project"><a href="index.html#sentinel">← John Armentor</a>'
                    ' · <a href="https://github.com/johnparmentor/sentinel">SENTINEL source ↗</a></footer>\n</body>')
html = html.replace("Mint marks peaks", "Gold marks peaks").replace("Amber ", "Coral ")
html = html.replace("Signal research →", "← Study")
write("sentinel.html", html)
write("sentinel.svg", read("mark.svg"))
styles = read("style.css").replace("--mint", "--signal").replace("--amber", "--gap")
write("sentinel.css", styles + (site.parent / "dashboard.css").read_text(encoding="utf-8"))
write("sentinel.js", "/*! Copyright 2026 John Armentor\n" + read("LICENSE") + "*/\n" +
      "\n".join(read(name + ".js") for name in scripts))
