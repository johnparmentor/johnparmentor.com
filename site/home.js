// Generated into site/home.js with the release manifest by build_landscape.py.
((manifest) => {
  const scene = document.querySelector('[data-landscape]');
  if (!scene) return;
  const page = scene.dataset.landscape + '.html';
  if (page === 'index.html') {
    // Preserve bookmarks from the single-page portfolio.
    function followBookmark() {
      if (location.hash === '#lab') location.replace('anchorholt.html');
      if (location.hash === '#skills') location.replace('resume.html#skills');
    }
    followBookmark();
    addEventListener('hashchange', followBookmark);
  }

  const button = document.createElement('button');
  button.className = 'signature';
  button.type = 'button';
  button.setAttribute('aria-haspopup', 'dialog');
  button.setAttribute('aria-label', 'Explore the sun and dunes, release fingerprint');
  const label = document.createElement('span');
  label.textContent = '☉  ' + manifest.root.slice(0, 8) + '  +';
  button.append(label);
  button.title = 'How the release shapes this landscape';
  if (page === 'sentinel.html') scene.querySelector('p').after(button);
  else scene.append(button);

  const dialog = document.createElement('dialog');
  dialog.className = 'fingerprint';
  dialog.setAttribute('aria-labelledby', 'signature-title');
  dialog.innerHTML = `
    <button type="button" aria-label="Close fingerprint" autofocus>Close ×</button>
    <h2 id="signature-title">Landscape fingerprint</h2>
    <p>The sun belongs to this release. Its position comes from the first two bytes of the Merkle root. Each bright mark around it represents a 1 in the 256-bit root, starting at the top and moving clockwise.</p>
    <h3>Sun / Merkle root</h3><code></code>
    <p>The dunes belong to this page. Its HTML hash sets the position, width and height of five ridges. Visit another project and the terrain changes under the same sun.</p>
    <h3>Dunes / <span></span></h3><code></code>
    <details><summary></summary>
      <p>The tree combines file names and SHA-256 hashes in name order. The artwork and inspector use their source files to avoid hashing their own output. This identifies the build inputs. It doesn’t verify who published them.</p>
      <dl></dl>
    </details>`;
  dialog.querySelector('span').textContent = page;
  const codes = dialog.querySelectorAll('code');
  codes[0].textContent = manifest.root;
  codes[1].textContent = manifest.files[page];
  const list = dialog.querySelector('dl');
  dialog.querySelector('summary').textContent = 'Inspect ' + Object.keys(manifest.files).length + ' build inputs';
  for (const [name, hash] of Object.entries(manifest.files)) {
    const label = document.createElement('dt');
    const value = document.createElement('dd');
    label.textContent = name;
    value.textContent = hash;
    list.append(label, value);
  }
  document.body.append(dialog);
  button.addEventListener('click', () => dialog.showModal());
  dialog.querySelector('button').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
})({
  "root": "707134d3d626eed9bff8fdf15977dd7fbcf33e22942564e350c4f03cb4e2b011",
  "files": {
    "404.html": "b98615b41ca9f4a2a74ffc30cc8d8edd41be7a6bba367ab24081a38bcd37b33d",
    "John-Armentor-Resume.pdf": "89b0c442657f1818f80553cec0160669caaee79aa24e8564ef9ac73d56b1d8ba",
    "_headers": "fe9749986485ccc5fa8cd9e093883b88335edb80a0b8380d33985f8918d677ad",
    "_redirects": "271be8c1e9cd95940bdbc656f04aeee854b4d65d3f87e56eb94f6c311703c63b",
    "anchorholt.html": "88b5c3b4a8059a08f53b74964ebea59f1cf1c21292d223f63b5e2d4dc60355de",
    "architecture.css": "a517481bfd7cae186a562bfec1a9379a26615f6ee3ee8066fecb47e9efc0c157",
    "index.html": "45cd8f7e54b84332f76c73035c917b6fc7349fcc5431ffde8c588babe26a8fb4",
    "mark.svg": "65c8c1459042fc8c87ded3af3c2e833fbda5d18ca1d266f467dcf4aa9065465c",
    "reader.html": "de75736aef0d535ee42b5389f5a81630a0ff470d1532d2eb0b12424897e10b8c",
    "reader.js": "c1db868b405884a62fd3a4d2c62196e8e69b4a26763cfc4e906d12b72f798eef",
    "resume.css": "c9d6e043d87bf7bc3b875a55df3ec83a378ea41de3a8f159394d6ac2c7697049",
    "resume.html": "8c3b4a2e11b3b4148e1c1baab9156803dccd8b4fdfd3b39f5d9ad572da546049",
    "sentinel.css": "22eff54c06cf3e5b03b19c01b4741f9f1f765b812a3f2bc3540e1b9123ee6794",
    "sentinel.html": "27d1fb451145e7e04392d0aee40626b55ffc9563e5f0a8d533b789bad687fb41",
    "sentinel.js": "d7522f71bb978f44f1698e5c7789081f8b0126229492fd89c5dc7b34a6606aa3",
    "sentinel.svg": "6432dcf23414a900d9f37623ecd6921725ca5b32c6110370e7bf3c3ca04e70d5",
    "site.js": "76df872dd73a2776bca9263ea886934de5a35e7dbd44b97461a2c2dcb336d620",
    "src/build_landscape.py": "806abe2b283e171e549fbb3790f664f0cadffa05c84345dbc19f66894331ba52",
    "src/landscape.js": "c7149ba98a562a0cd9e1988b8d5abc92ccabda3223890361508503b33875d78f",
    "src/landscape.svg.in": "61c8dd84617c2c596fa7103d81ca4076f4c2b9fbb1ee086aa342b221270f339e",
    "style.css": "f050b298d3a5e6f481c6c07cded0a8b9a45ff3e02c593963639b33281785f004"
  }
});
