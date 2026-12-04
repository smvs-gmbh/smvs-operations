/* Explicit, optimistic order update; no request is sent until Save order. */
(() => {
  const form = document.getElementById('rule-order-form');
  if (!form) return;
  const rows = document.getElementById('rule-order-rows');
  const toggle = document.getElementById('rule-order-toggle');
  const controls = document.getElementById('rule-order-save');
  const initial = [...rows.querySelectorAll('[data-rule-id]')];
  function edit(enabled) {
    controls.hidden = !enabled;
    toggle.hidden = enabled;
    rows.querySelectorAll('[data-rule-move-controls]').forEach(node => {node.hidden = !enabled;});
    paint();
  }
  function paint() {
    const items = [...rows.querySelectorAll('[data-rule-id]')];
    items.forEach((row, index) => {
      row.querySelector('[data-rule-position]').textContent = String(index + 1);
      row.querySelector('[data-rule-move="up"]').disabled = index === 0;
      row.querySelector('[data-rule-move="down"]').disabled = index === items.length - 1;
    });
  }
  toggle.addEventListener('click', () => edit(true));
  document.getElementById('rule-order-cancel').addEventListener('click', () => {initial.forEach(row => rows.append(row)); edit(false);});
  rows.addEventListener('click', event => {
    const button = event.target.closest('[data-rule-move]');
    if (!button) return;
    const row = button.closest('[data-rule-id]');
    if (button.dataset.ruleMove === 'up' && row.previousElementSibling) rows.insertBefore(row, row.previousElementSibling);
    if (button.dataset.ruleMove === 'down' && row.nextElementSibling) rows.insertBefore(row.nextElementSibling, row);
    paint(); button.focus();
  });
  form.addEventListener('submit', () => {
    document.getElementById('rule-order-data').value = JSON.stringify([...rows.querySelectorAll('[data-rule-id]')].map(row => ({id: Number(row.dataset.ruleId), version: Number(row.dataset.ruleVersion)})));
  });
})();
