"""Build the portfolio's shared solar signature and four page landscapes."""
from hashlib import sha256
import json
from pathlib import Path

base = Path(__file__).resolve().parent
site = base / "site"
published = {"_redirects", "architecture.css", "home.js", "anchorholt.html", "reader.html", "reader.js", "resume.html", "resume.css", "John-Armentor-Resume.pdf", "404.html", "index.html", "style.css", "mark.svg", "stack.svg", "site.js", "sentinel.html", "sentinel.svg", "sentinel.js", "sentinel.css", "_headers"}
pages = ("index", "anchorholt", "reader", "sentinel")


def merkle(files):
    # Bind the path to the content and distinguish leaves from interior nodes.
    level = [sha256(b"\x00" + name.encode() + b"\x00" + bytes.fromhex(digest)).digest()
             for name, digest in sorted(files.items())]
    while len(level) > 1:
        parents = [sha256(b"\x01" + a + b).digest()
                   for a, b in zip(level[::2], level[1::2])]
        level = parents + (level[-1:] if len(level) % 2 else [])
    return level[0]


def terrain(digest):
    # Keep the five ridges overlapping and the silhouette below the solar center.
    ridges = [(1140, 301, 1.25, .54), (846, 343, -1.24, .81),
              (1350, 324, 1.49, 1.35), (724, 436, -1.39, 1.05),
              (1450, 456, 1.48, 1.24)]
    lines = []
    for i, (x, y, sx, sy) in enumerate(ridges):
        dx, dy, width, height = [n / 127.5 - 1 for n in digest[4*i:4*i+4]]
        x += round(dx * (125 if i != 1 else 86))
        y += round(dy * (20 if i == 0 else 34))
        sx *= 1 + width * .09
        sy *= 1 + height * .27
        lines.append(f'    <use xlink:href="#dune" transform="translate({x} {y}) scale({sx:.3f} {sy:.3f})"/>')
    return "\n".join(lines)


def render(root, files, template):
    x = 1040 + round((root[0] - 128) * .40)
    y = 252 + round((root[1] - 128) * .20)
    # One slot per bit, clockwise from noon. Merge consecutive strokes into dashes.
    bits = f"{int.from_bytes(root, 'big'):0256b}"
    dashes = []
    for bit in bits:
        if bit == "1":
            dashes.extend([.55, .45])
        elif dashes:
            dashes[-1] += 1
        else:
            dashes.extend([0, 1])
    pattern = " ".join(f"{n:g}" for n in dashes)
    orbit = (f'<circle r="198" transform="rotate(-90)" pathLength="256" '
             f'stroke-dasharray="{pattern}" stroke-width="5" opacity=".75"/>')
    scenes = []
    for i, page in enumerate(pages):
        digest = bytes.fromhex(files[page + ".html"])
        scenes.append(f'''  <view id="{page}" viewBox="0 {580*i} 1440 580"/>
  <g transform="translate(0 {580*i})" clip-path="url(#frame)">
    <use xlink:href="#skyline"/>
{terrain(digest)}
    <use xlink:href="#finish"/>
  </g>''')
    return (template.replace("@position@", f"{x} {y}")
            .replace("@glow@", f'cx="{x}" cy="{y+56}"')
            .replace("@orbit@", orbit).replace("@scenes@", "\n".join(scenes)))


def build():
    # Hash the sources of the two generated files to avoid hashing our own output.
    inputs = {name: site / name for name in published - {"stack.svg", "home.js"}}
    inputs.update({"src/" + name: base / name for name in
                   ("landscape.svg.in", "landscape.js", "build_landscape.py")})
    files = {name: sha256(path.read_bytes()).hexdigest() for name, path in sorted(inputs.items())}
    root = merkle(files)
    svg = render(root, files, (base / "landscape.svg.in").read_text(encoding="utf-8"))
    manifest = json.dumps({"root": root.hex(), "files": files}, indent=2)
    script = (base / "landscape.js").read_text(encoding="utf-8").replace("/* manifest */", manifest)
    return {"stack.svg": svg.encode(), "home.js": script.encode()}


if __name__ == "__main__":
    for name, data in build().items():
        (site / name).write_bytes(data)
