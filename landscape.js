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
})(/* manifest */);
