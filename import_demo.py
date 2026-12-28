"""Regenerate only the static replay from a reviewed SENTINEL revision."""
from pathlib import Path
import subprocess
import sys

revision = "22271bbe348d3905887cb2661f2096b6deea68bb"
site = Path(__file__).parent / "site"


def read(name):
    return subprocess.check_output(
        ["git", "-C", sys.argv[1], "show", revision + ":" + name]
    ).decode("utf-8")


def write(name, content):
    (site / name).write_bytes(content.encode("utf-8"))


scripts = ["replay", "events", "occupancy", "history", "dashboard"]
html = read("index.html").replace("mark.svg", "sentinel.svg").replace("style.css", "sentinel.css")
for name in scripts:
    html = html.replace(f'  <script defer src="{name}.js"></script>\n', "")
html = html.replace("</head>", '  <script defer src="sentinel.js"></script>\n</head>')
html = html.replace('<div class="brand">', '<a class="brand" aria-label="Back to John Armentor’s projects" href="/#work">')
html = html.replace("SENTINEL</div>", "SENTINEL</a>")
html = html.replace("</body>", '<footer class="project"><a href="/#work">← John Armentor</a>'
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
