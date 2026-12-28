const el = id => document.getElementById(id);
const original = captures.current;
const faults = {
  missing: 'No candidate.json was staged.',
  malformed: 'The JSON document ends before its closing brace.',
  field: 'The Guide field is empty. Reader requires a nonempty guide.',
  oversize: 'The file is 524,289 bytes, one byte above the 512 KiB limit.'
};
const actions = ['Validate', 'Verify digest', 'Promote', 'Check readiness'];
let staged, active, phase, route, inspectStaged, events;

function node(tag, value, style) {
  const item = document.createElement(tag);
  item.textContent = value;
  if (style) item.className = style;
  return item;
}

function fileContent(record) {
  // The oversized fixture stores its trailing spaces as a byte count.
  return record.Bundle + ' '.repeat(record.Bytes - new TextEncoder().encode(record.Bundle).length);
}

function download(id, data) {
  const link = el(id);
  if (link.href) URL.revokeObjectURL(link.href);
  link.href = URL.createObjectURL(new Blob([data], {type: 'application/json'}));
}

function edition(id, record, result) {
  const box = el(id);
  let tag = 'Unreadable';
  try { tag = JSON.parse(record.Bundle).Tag; } catch { /* Malformed fixture. */ }
  const name = node('div', record.Bytes ? tag : 'No file', 'version');
  name.append(node('span', result.status, result.style));
  box.replaceChildren(name);
  if (id === 'candidate' && phase === 0) {
    box.append(node('p', record.Bytes.toLocaleString('en-US') + ' bytes   ·   /validate pending'));
    box.append(node('div', 'Awaiting render check', 'pending'));
    return;
  }
  const reply = id === 'current' ? record.Ready : record.Validate;
  const endpoint = id === 'current' ? '/ready' : '/validate';
  box.append(node('p', record.Bytes.toLocaleString('en-US') + ' bytes   ·   ' + endpoint + '   ' + reply.Status));
  const detail = node('details');
  detail.append(node('summary', reply.Status === 200 ? 'SHA-256   ' + reply.Body.slice(0, 14) + '…' : 'No digest returned'));
  detail.append(node('code', 'Observed   ' + (reply.Status === 200 ? reply.Body.trim() : 'unavailable') +
    '\nExpected   ' + record.Expected));
  box.append(detail);
}

function request(next) {
  route = next;
  const reply = route === 'Validate' ? staged.Validate : active[route];
  const buttons = document.querySelectorAll('[data-route]');
  for (const b of buttons) b.setAttribute('aria-pressed', b.dataset.route === route);
  const headers = Object.entries(reply.Headers).map(([key, values]) => key + ': ' + values.join(', '));
  const path = {Ready: '/ready', Page: '/', Validate: '/validate'}[route];
  el('response').textContent = ['GET ' + path, 'HTTP ' + reply.Status, ...headers, '', reply.Body].join('\n');
  el('response').scrollTop = 0;
}

function inspect(candidate) {
  inspectStaged = candidate;
  const record = candidate ? staged : active;
  el('showStaged').setAttribute('aria-pressed', candidate);
  el('showActive').setAttribute('aria-pressed', !candidate);
  el('json').textContent = record.Bytes ? record.Bundle +
    (record.Bytes > 524288 ? '\n[Trailing padding omitted from preview]' : '') : 'File absent';
  el('html').textContent = record.Page.Body;
  const preview = el('preview');
  preview.replaceChildren();
  if (record.Page.Status === 200) {
    // Only copy text from the captured document. Never execute its markup.
    const doc = new DOMParser().parseFromString(record.Page.Body, 'text/html');
    for (const item of doc.querySelectorAll('main small, main h1, main h2, main pre, main code')) {
      preview.append(node(item.matches('h1,h2') ? 'strong' : 'div', item.textContent));
    }
  } else preview.textContent = '503 · Reader could not render this edition.';
  for (const id of ['json', 'html', 'preview']) el(id).scrollTop = 0;
  if (record === captures.markup) {
    const source = el('html');
    const sample = source.textContent.indexOf('&lt;strong&gt;');
    if (sample >= 0) {
      const range = document.createRange();
      range.setStart(source.firstChild, sample);
      range.collapse(true);
      source.scrollTop = range.getBoundingClientRect().top - source.getBoundingClientRect().top - 50;
    }
  }
}

function display(title, note, nextRoute) {
  const blocked = phase === -1;
  const promoted = active === staged;
  const status = blocked ? 'Blocked' : promoted ? 'Promoted' : ['Staged', 'Validated', 'Verified'][phase];
  edition('current', active, {status: 'Serving', style: 'fits'});
  edition('candidate', staged, {status, style: blocked ? 'excess' : 'gold'});
  el('state').textContent = title;
  el('state').className = blocked ? 'excess' : '';
  el('reason').textContent = note;
  el('advance').hidden = phase === 4;
  el('advance').textContent = blocked ? 'Stage valid bundle' : actions[phase] || '';
  el('rollback').hidden = !promoted;
  const steps = [...el('steps').children];
  const cursor = blocked ? (staged.Validate.Status === 200 ? 2 : 1) : phase;
  steps.forEach((step, i) => {
    step.className = i === cursor && blocked ? 'blocked' : i <= cursor ? 'done' : '';
    if (i === cursor) step.setAttribute('aria-current', 'step');
    else step.removeAttribute('aria-current');
  });
  events.push(title);
  el('history').replaceChildren(...events.map(event => node('li', event)));
  el('history').scrollTop = el('history').scrollHeight;
  request(nextRoute);
  inspect(inspectStaged);
  download('capture', JSON.stringify({revision, scenario: el('scenario').value, simulatedEvents: events,
    active: promoted ? 'candidate' : 'original', original, candidate: {...staged, Bundle: fileContent(staged)}}, null, 2));
}

function reset() {
  staged = captures[el('scenario').value];
  active = original;
  events = [];
  phase = 0;
  inspectStaged = true;
  el('bundle').hidden = !staged.Bytes;
  download('bundle', fileContent(staged));
  display(staged.Bytes ? 'Candidate staged' : 'Staging file absent',
    'Run the staged render check. The current edition stays online throughout validation.', 'Ready');
}

el('advance').onclick = () => {
  if (phase === -1) {
    el('scenario').value = 'valid';
    reset();
  } else if (phase === 0) {
    if (staged.Validate.Status !== 200) {
      phase = -1;
      display('Validation failed · 503', faults[el('scenario').value] + ' The current edition is unchanged.', 'Validate');
    } else {
      phase = 1;
      display('Render check passed · 200', 'Compare the returned SHA-256 with the expected bundle digest.', 'Validate');
    }
  } else if (phase === 1) {
    if (staged.Validate.Body.trim() !== staged.Expected) {
      phase = -1;
      display('Digest mismatch', 'Reader rendered the file, but its guide says 256 MiB instead of 384 MiB. Promotion blocked.', 'Validate');
    } else {
      phase = 2;
      display('Digest matched', 'The staged bytes match the reference. Promote this edition in the simulation.', 'Validate');
    }
  } else if (phase === 2) {
    active = staged;
    phase = 3;
    display('Edition promoted', 'Check that /ready returns the digest you just verified.', 'Page');
  } else if (phase === 3) {
    const ok = active.Ready.Status === 200 && active.Ready.Body === staged.Validate.Body;
    phase = ok ? 4 : -1;
    display(ok ? 'Readiness confirmed' : 'Readiness failed', ok ?
      'The active digest matches the validated candidate. Roll back to restore the previous edition.' :
      'Restore the previous edition.', 'Ready');
  }
};
el('rollback').onclick = () => {
  active = original;
  phase = 0;
  inspectStaged = false;
  display('Previous edition restored', 'The original bundle is serving again. The candidate is available for another check.', 'Ready');
};
el('reset').onclick = reset;
el('scenario').onchange = reset;
el('showActive').onclick = () => inspect(false);
el('showStaged').onclick = () => inspect(true);
for (const button of document.querySelectorAll('[data-route]')) button.onclick = () => request(button.dataset.route);
el('goSource').href += '/tree/' + revision;
reset();
el('reader').hidden = false;
