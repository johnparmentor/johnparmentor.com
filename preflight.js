const byId = id => document.getElementById(id);
const fields = [
  ['cpuMillis', 'CPU', 'mCPU'],
  ['memoryMiB', 'Memory', 'MiB'],
  ['pids', 'Tasks', 'tasks'],
  ['scratchMiB', 'Scratch', 'MiB']
];

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function download(id, text) {
  const link = byId(id);
  if (link.href) URL.revokeObjectURL(link.href);
  link.href = URL.createObjectURL(new Blob([text], {type: 'application/json'}));
}

function chart(overlap, neighbor, stopping) {
  const plot = byId('plot');
  plot.replaceChildren();
  const stages = ['Before', stopping ? 'Stopped' : 'Overlap', 'After'];
  for (const title of ['Resource', ...stages]) plot.append(element('span', title));
  for (const [key, name, unit] of fields) {
    const budget = overlap.capacity[key];
    const max = Math.max(budget, overlap.peak[key]);
    const label = element('div', name);
    if (key !== 'pids') label.append(element('small', unit));
    plot.append(label);
    // While demo-site is stopped, the only reservation is the API neighbor.
    const values = [overlap.current[key], (stopping ? neighbor : overlap.peak)[key], overlap.steady[key]];
    values.forEach((value, i) => {
      const cell = element('div', value, value > budget ? 'excess' : '');
      cell.setAttribute('role', 'img');
      cell.setAttribute('aria-label', name + ' · ' + stages[i] + ' · ' + value + ' of ' + budget + ' ' + unit);
      const bar = element('div', '', 'bar-track');
      bar.style.setProperty('--used', (100 * value / max) + '%');
      bar.style.setProperty('--budget', (100 * budget / max) + '%');
      cell.append(bar);
      plot.append(cell);
    });
  }
}

async function start() {
  byId('loading').hidden = false;
  const bytes = Uint8Array.from(atob(archive), char => char.charCodeAt(0));
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const data = await new Response(stream).json();
  byId('revision').href += '/tree/' + data.revision;
  const controls = [[], []];
  const presets = document.querySelectorAll('[data-preset]');
  const strategies = ['overlap', 'stopFirst'];
  let strategy = 'overlap';

  function render() {
    const [h, c] = controls.map(group => group.map(input => input.value).join(','));
    const key = h + '/' + c;
    const [code, report] = data.reports[key];
    const {overlap, stopFirst} = report;
    const current = report[strategy];
    const stopping = strategy === 'stopFirst';
    for (const button of presets) button.setAttribute('aria-pressed', button.dataset.preset === key);
    for (const id of strategies) {
      const button = byId(id);
      button.setAttribute('aria-pressed', id === strategy);
      button.querySelector('strong').textContent = report[id].status;
      button.classList.toggle('refused', report[id].status === 'refused');
    }
    const deficits = fields.filter(([k]) => current.shortfall[k])
      .map(([k, name, unit]) => name + ' short by ' + current.shortfall[k] + ' ' + unit);
    const verdict = deficits.length ? deficits.join(' · ') : 'All four resources fit';
    let note;
    if (stopping) {
      note = deficits.length ? 'Even after stopping the old site, the replacement exceeds capacity.'
        : 'The API stays online, but the site goes offline until its replacement starts.';
    } else if (!deficits.length) {
      note = 'Both site versions and the API can run within the declared limits.';
    } else {
      note = stopFirst.status === 'fits' ? 'Stopping the old site first fits, but interrupts the site.'
        : 'Stopping the old site first still exceeds the budget.';
    }
    byId('result').replaceChildren(element('strong', verdict, deficits.length ? 'excess' : 'fits'), element('p', note));
    const host = JSON.parse(data.hosts[h]);
    const neighbor = host.current.find(item => item.manifest.name !== overlap.target);
    chart(overlap, neighbor.manifest.resources, stopping);
    byId('exit').textContent = 'Overlap exit ' + code;
    const json = JSON.stringify(report, null, 2);
    byId('report').textContent = json;
    download('hostFile', data.hosts[h]);
    download('candidateFile', data.candidates[c]);
    download('reportFile', json + '\n');
  }

  fields.forEach(([, name, unit], i) => {
    const row = document.createElement('tr');
    const label = element('th', name);
    if (name !== 'Tasks') label.append(element('small', unit));
    row.append(label);
    controls.forEach((group, j) => {
      const input = document.createElement('select');
      input.setAttribute('aria-label', (j ? 'Candidate ' : 'Host ') + name + ' (' + unit + ')');
      for (const n of data.choices[j][i]) input.add(new Option(n, n));
      input.onchange = render;
      group.push(input);
      const cell = document.createElement('td');
      cell.append(input);
      row.append(cell);
    });
    byId('inputs').append(row);
  });
  for (const button of presets) button.onclick = () => {
    button.dataset.preset.split('/').forEach((values, j) => {
      values.split(',').forEach((value, i) => { controls[j][i].value = value; });
    });
    strategy = 'overlap';
    render();
  };
  for (const id of strategies) byId(id).onclick = () => { strategy = id; render(); };
  presets[0].click();
  byId('loading').hidden = true;
  byId('planner').hidden = false;
}

start().catch(error => {
  byId('loading').textContent = 'Could not open the reports. Try a current browser or use the Anchorholt source link above.';
  console.error(error);
});
