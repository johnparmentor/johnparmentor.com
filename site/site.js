const byId = id => document.getElementById(id);
const budget = byId('budget');
budget.disabled = false;
function refresh() {
  const value = budget.valueAsNumber;
  const headroom = value - 384;
  byId('amount').textContent = value + ' MiB';
  budget.setAttribute('aria-valuetext', value + ' MiB');
  byId('limit').style.left = (value / 512 * 100) + '%';
  byId('result').classList.toggle('fits', headroom >= 0);
  byId('result').textContent = headroom < 0
    ? 'Hold · ' + (-headroom) + ' MiB short'
    : 'Fits · ' + headroom + ' MiB to spare';
}
budget.addEventListener('input', refresh);
refresh();
