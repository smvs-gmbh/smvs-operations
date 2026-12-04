/* Bounded typed rule editor. Predicate JSON contains data only; never executable code. */
(() => {
  const source = document.getElementById('rule-catalogue');
  const form = document.getElementById('exception-rule-form');
  if (!source || !form) return;
  const status = document.getElementById('rule-editor-status');
  function failed() {
    if (status) {
      status.hidden = false;
      status.setAttribute('role', 'alert');
      status.textContent = 'The condition editor could not be loaded. Reload this page before editing the rule.';
    }
  }
  let catalogue;
  try {catalogue = JSON.parse(source.textContent);} catch {failed(); return;}
  if (!catalogue || typeof catalogue !== 'object' || !catalogue.conditions || !catalogue.fields || !catalogue.operators) {failed(); return;}
  let tree = catalogue.conditions;
  const host = document.getElementById('rule-condition-editor');
  const labels = {equals:'is equal to',not_equals:'is not equal to',in:'is one of',contains:'contains',field_equals:'equals another field',field_not_equals:'differs from another field',missing:'is missing',present:'is present and valid',less_than:'is less than / before',at_most:'is at most / on or before',greater_than:'is greater than / after',at_least:'is at least / on or after'};
  const fieldLabel = field => field === 'verifiedRepeatEvidence' ? 'Verified repeat-operation evidence' : field === 'pluIntervalMinutes' ? 'PLU → alert interval (minutes)' : field;
  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
  }
  function select(options, current, label, change) {
    const node = element('select'); node.setAttribute('aria-label', label);
    for (const [value, text] of options) { const option = element('option', text); option.value = value; node.append(option); }
    node.value = current; node.addEventListener('change', () => change(node.value));
    return node;
  }
  function button(text, action) {
    const node = element('button', text, 'portal-button portal-button-secondary'); node.type = 'button'; node.addEventListener('click', () => {invalidate(); action();}); return node;
  }
  function leaf(node, remove) {
    const row = element('div', '', 'rule-condition-row');
    function paint() {
      row.replaceChildren();
      row.append(select(Object.keys(catalogue.fields).sort().map(f => [f, fieldLabel(f)]), node.field, 'API field', field => {
        node.field = field; node.operator = 'equals'; delete node.other_field;
        node.value = catalogue.fields[field] === 'boolean' ? false : '';
        paint(); row.querySelector('select').focus();
      }));
      const kind = catalogue.fields[node.field];
      row.append(select(catalogue.operators[kind].map(op => [op,labels[op]]), node.operator, 'Condition operator', op => {
        node.operator = op; delete node.other_field; delete node.value;
        if (op.startsWith('field_')) node.other_field = Object.keys(catalogue.fields).find(f => f !== node.field && catalogue.fields[f] === kind);
        else if (!['missing','present'].includes(op)) node.value = op === 'in' ? [] : kind === 'boolean' ? false : '';
        paint(); row.querySelectorAll('select')[1].focus();
      }));
      if (node.operator.startsWith('field_')) {
        row.append(select(Object.keys(catalogue.fields).filter(f => f !== node.field && catalogue.fields[f] === kind).sort().map(f => [f,fieldLabel(f)]), node.other_field, 'Comparison field', field => {node.other_field = field;}));
      } else if (!['missing','present'].includes(node.operator)) {
        if (kind === 'boolean') row.append(select([['true','Yes / true'],['false','No / false']], String(node.value), 'Comparison value', value => {node.value = value === 'true';}));
        else {
          const input = element('input'); input.type = ['number','interval'].includes(kind) ? 'number' : 'text';
          if (input.type === 'number') input.step = 'any';
          input.value = Array.isArray(node.value) ? node.value.join(', ') : node.value ?? '';
          input.maxLength = 1000;
          input.setAttribute('aria-label', node.operator === 'in' ? 'Comparison values separated by commas' : 'Comparison value');
          input.placeholder = node.operator === 'in' ? 'Comma-separated values' : kind === 'timestamp' ? '2026-12-01T12:00:00Z' : kind === 'expiry' ? '2028-04-30 or 280430' : 'Value';
          input.addEventListener('input', () => {node.value = node.operator === 'in' ? input.value.split(',').map(v => v.trim()).filter(Boolean) : input.value;});
          row.append(input);
        }
      }
      row.append(button('Remove condition', remove));
    }
    paint(); return row;
  }
  function group(node, depth, remove) {
    const key = 'all' in node ? 'all' : 'any';
    const box = element('fieldset', '', 'rule-condition-group');
    box.append(element('legend', depth ? 'Condition group' : 'Match conditions'));
    box.append(select([['all','All conditions (AND)'],['any','Any condition (OR)']], key, 'Group combination', value => {
      const children = node[key]; delete node[key]; node[value] = children; render();
    }));
    node[key].forEach((child, index) => {
      const drop = () => { node[key].splice(index, 1); render(); };
      box.append('all' in child || 'any' in child ? group(child, depth + 1, drop) : leaf(child, drop));
    });
    const actions = element('div', '', 'rule-editor-actions');
    actions.append(button('Add condition', () => {node[key].push({field:'errorCode',operator:'equals',value:''});render();}));
    if (depth < 2) actions.append(button('Add group', () => {node[key].push({all:[{field:'errorCode',operator:'equals',value:''}]});render();}));
    if (remove) actions.append(button('Remove group', remove));
    box.append(actions); return box;
  }
  function render() {
    if (!('all' in tree || 'any' in tree)) tree = {all:[tree]};
    host.replaceChildren(group(tree, 0));
  }
  form.addEventListener('submit', () => {document.getElementById('rule-conditions').value = JSON.stringify(tree);});
  const actions = [...form.querySelectorAll('[name=action]')];
  const audit = form.querySelector('[name="require_audit"]');
  const closingNote = form.querySelector('[name="closing_note"]');
  function syncAudit() {
    const complete = form.querySelector('[name=action]:checked')?.value === 'complete_local';
    if (audit) {
      if (!complete) audit.checked = false;
      audit.disabled = !complete;
    }
    const noteField = document.getElementById('rule-closing-note-field');
    if (noteField) noteField.hidden = !complete;
    const description = document.getElementById('rule-action-description');
    if (description) description.textContent = complete ? 'Closes the local case. The AMS Hub status is unchanged.' : 'Keeps the case open for manual review.';
    if (closingNote) {
      closingNote.disabled = !complete;
      closingNote.required = complete;
    }
  }
  function invalidate() {
    const preview = document.getElementById('rule-match-preview');
    if (preview) preview.hidden = true;
    const confirmation = form.querySelector('.rule-activation-confirm');
    if (confirmation) {
      confirmation.hidden = true;
      confirmation.querySelectorAll('button, input').forEach(node => {node.disabled = true;});
    }
  }
  actions.forEach(action => action.addEventListener('change', syncAudit));
  form.addEventListener('input', invalidate);
  form.addEventListener('change', invalidate);
  try {
    render();
    syncAudit();
    form.querySelectorAll('[data-rule-editor-submit]').forEach(node => {node.disabled = false;});
    if (status) status.hidden = true;
  } catch {failed();}
})();
