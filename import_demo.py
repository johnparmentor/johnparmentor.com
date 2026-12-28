"""Regenerate only the synthetic research dashboard from a reviewed SENTINEL revision."""
from pathlib import Path
import subprocess
import sys

revision = "843b8476bd03b764b0519fad6026b6ebb1622353"
site = Path(__file__).parent / "site"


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
    return source


def write(name, content):
    (site / name).write_bytes(content.encode("utf-8"))


scripts = ["replay", "events", "anomalies", "occupancy", "compare", "comparison", "history", "dashboard", "research-data", "research"]
html = read("index.html").replace("mark.svg", "sentinel.svg").replace("style.css", "sentinel.css")
html = html.replace("<body>", "<body data-study>")
start = html.index('    <input id="file"')
end = html.index("  </div>", start)
html = (html[:start] + '    <button id="find" aria-haspopup="dialog">Anomalies</button>\n'
        '    <button id="compare" aria-haspopup="dialog">Compare</button>\n'
        '    <span>Separate two-minute simulation</span>\n' + html[end:])
for name in ["recording", *scripts]:
    html = html.replace(f'  <script defer src="{name}.js"></script>\n', "")
html = html.replace("</head>", '  <script defer src="sentinel.js"></script>\n</head>')
html = html.replace('<div class="brand">', '<a class="brand" aria-label="Back to John Armentor’s SENTINEL project" href="/#sentinel">')
html = html.replace("SENTINEL</div>", "SENTINEL</a>")
html = html.replace("</body>", '<footer class="project"><a href="/#sentinel">← John Armentor</a>'
                    ' · <a href="https://github.com/johnparmentor/sentinel">SENTINEL source ↗</a></footer>\n</body>')
write("sentinel.html", html)
write("sentinel.svg", read("mark.svg"))
write("sentinel.css", read("style.css") + """
.brand { color: inherit; text-decoration: none }
.project { text-align: center; padding: 14px 0 26px }
.project a { color: var(--mint) }
""")
write("sentinel.js", "/*! Copyright 2026 John Armentor\n" + read("LICENSE") + "*/\n" +
      "\n".join(read(name + ".js") for name in scripts))
