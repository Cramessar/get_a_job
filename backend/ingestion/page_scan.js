// Runs inside the application page. Finds every form control a person could fill, works out
// its label, and tags it with data-gaj-field so the filler can find it again.
// Never reads password fields or hidden inputs.
({ privateFields = [] } = {}) => {
  const SKIP_TYPES = new Set(['hidden', 'password', 'submit', 'button', 'reset', 'image', 'search']);
  const TEXT_REMOVE = 'input,select,textarea,button,script,style,option,[aria-hidden="true"],[data-gaj-option]';
  const clean = (s) => (s || '').replace(/[*✱]/g, ' ').replace(/\s+/g, ' ').trim(); // drops required-field stars
  window.__gajFrame = window.__gajFrame || Math.random().toString(36).slice(2, 6);
  window.__gajNext = window.__gajNext || 1;

  const collect = (root, out) => {
    root.querySelectorAll('input,select,textarea,[role="combobox"],[contenteditable="true"]').forEach((el) => out.push(el));
    root.querySelectorAll('*').forEach((el) => { if (el.shadowRoot) collect(el.shadowRoot, out); });
    return out;
  };
  const tag = (el) => {
    if (!el.dataset.gajField) el.dataset.gajField = `${window.__gajFrame}-${window.__gajNext++}`;
    return el.dataset.gajField;
  };
  const textOf = (el) => {
    const copy = el.cloneNode(true);
    copy.querySelectorAll(TEXT_REMOVE).forEach((x) => x.remove());
    return clean(copy.textContent);
  };
  const textOfIds = (el, ids) => {
    const root = el.getRootNode();
    return clean(ids.split(/\s+/).map((id) => {
      const node = root.getElementById ? root.getElementById(id) : null;
      return node ? textOf(node) : '';
    }).join(' '));
  };
  const labelFor = (el) => (el.id ? el.getRootNode().querySelector(`label[for="${CSS.escape(el.id)}"]`) : null);
  const ownLabel = (el) => {
    const by = el.getAttribute('aria-labelledby');
    if (by && textOfIds(el, by)) return textOfIds(el, by);
    const forLabel = labelFor(el);
    if (forLabel && textOf(forLabel)) return textOf(forLabel);
    const wrap = el.closest('label');
    const named = wrap ? wrap.querySelector('[class*="label"]') : null; // a label part inside a big wrapper
    if (named && textOf(named)) return textOf(named);
    if (wrap && textOf(wrap)) return textOf(wrap);
    return clean(el.getAttribute('aria-label'));
  };
  const groupLabel = (el) => {
    const group = el.closest('fieldset,[role="group"],[role="radiogroup"]');
    if (!group) return '';
    const legend = group.tagName === 'FIELDSET' ? group.querySelector('legend') : null;
    if (legend && textOf(legend)) return textOf(legend);
    const by = group.getAttribute('aria-labelledby');
    return (by && textOfIds(group, by)) || clean(group.getAttribute('aria-label'));
  };
  // Last resort: the text beside the control, as long as no other control shares that container.
  const nearbyText = (els) => {
    let node = els[0].parentElement;
    for (let depth = 0; node && depth < 6; depth += 1, node = node.parentElement) {
      if (!els.every((el) => node.contains(el))) continue;
      const others = [...node.querySelectorAll('input:not([type="hidden"]),select,textarea')].filter((el) => !els.includes(el));
      if (others.length) return '';
      const text = textOf(node);
      if (text.length > 400) return '';
      if (text) return text;
    }
    return '';
  };
  const usable = (el) => {
    const type = (el.getAttribute('type') || '').toLowerCase();
    if ((SKIP_TYPES.has(type) && el.getAttribute('role') !== 'combobox') || el.disabled || el.readOnly) return false;
    // Whole words only: "businessName" is not an "ssn" field. camelCase names are split into words first.
    const metadata = ` ${[ownLabel(el), el.id, el.name, el.autocomplete, type].join(' ')
      .replace(/([a-z0-9])([A-Z])/g, '$1 $2').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()} `;
    if (privateFields.some((word) => metadata.includes(` ${word} `))) return false;
    if (el.closest('[aria-hidden="true"]')) return false;
    if (type === 'file') return true; // upload inputs are often hidden behind a button
    const seen = ['radio', 'checkbox'].includes(type) ? el.parentElement : el;
    return !seen || !seen.checkVisibility || seen.checkVisibility();
  };
  const optionLabel = (el) => {
    const label = el.closest('label') || labelFor(el);
    if (label) label.setAttribute('data-gaj-option', '');
    const text = label ? clean(label.cloneNode(true).textContent) : '';
    return text || clean(el.getAttribute('aria-label')) || el.value;
  };
  const base = (el, kind, label) => ({
    field_id: tag(el), kind, label,
    input_type: (el.getAttribute('type') || '').toLowerCase(),
    html_id: el.id || '', html_name: el.getAttribute('name') || '',
    autocomplete: el.getAttribute('autocomplete') || '',
    required: el.required || el.getAttribute('aria-required') === 'true',
    current_value: '', options: [],
  });
  const chosenInWidget = (el) => {
    const control = el.closest('[class*="control"]');
    const shown = control ? control.querySelector('[class*="single-value"],[class*="singleValue"],[class*="multi-value"]') : null;
    return shown ? clean(shown.textContent) : '';
  };

  const controls = collect(document, []).filter(usable);
  const fields = [];
  const groups = new Map();
  for (const el of controls) {
    const type = (el.getAttribute('type') || '').toLowerCase();
    if (type === 'radio' || type === 'checkbox') {
      const key = el.name ? `${type}:${el.name}` : `${type}:#${tag(el)}`;
      if (!groups.has(key)) { groups.set(key, []); fields.push({ group: key, type }); }
      groups.get(key).push(el);
    } else {
      fields.push({ el, type });
    }
  }
  const result = fields.map((entry) => {
    if (entry.group) {
      const els = groups.get(entry.group);
      const options = els.map((el) => ({ option_id: tag(el), label: optionLabel(el), value: el.value, selected: el.checked }));
      if (entry.type === 'checkbox' && els.length === 1) {
        const field = base(els[0], 'checkbox', options[0].label || groupLabel(els[0]));
        field.current_value = els[0].checked ? 'Ticked' : '';
        return field;
      }
      const field = base(els[0], entry.type === 'radio' ? 'radio' : 'checkbox_group', groupLabel(els[0]) || nearbyText(els));
      field.required = els.some((el) => el.required) || field.required;
      field.options = options;
      field.current_value = options.filter((o) => o.selected).map((o) => o.label).join('; ');
      return field;
    }
    const { el, type } = entry;
    const tagName = el.tagName.toLowerCase();
    if (type === 'file') {
      const field = base(el, 'file', groupLabel(el) || ownLabel(el) || nearbyText([el]));
      field.current_value = Array.from(el.files || [], file => file.name).join('; ');
      return field;
    }
    const label = ownLabel(el) || groupLabel(el) || nearbyText([el]) || clean(el.getAttribute('placeholder'));
    if (tagName === 'select') {
      const field = base(el, 'select', label);
      field.options = [...el.options].map((o, i) => ({ option_id: String(i), label: clean(o.textContent), value: o.value, selected: o.selected }))
        .filter((o, i) => !el.options[i].disabled);
      const picked = el.selectedOptions[0];
      field.current_value = picked && picked.value !== '' && !picked.disabled ? clean(picked.textContent) : '';
      return field;
    }
    const isCombo = el.getAttribute('role') === 'combobox' || el.getAttribute('aria-autocomplete') === 'list';
    const field = base(el, tagName === 'textarea' ? 'textarea' : (isCombo ? 'combobox' : 'text'), label);
    const nativeText = el.matches('input,textarea');
    const shown = isCombo ? chosenInWidget(el) : '';
    const value = nativeText ? el.value : clean(el.textContent);
    const placeholder = /^(select|select one|select\.\.\.|choose|choose one|please select)$/i.test(value || '');
    field.current_value = isCombo ? (shown || (placeholder ? '' : value)) : value;
    field.choice_confirmed = !isCombo || Boolean(shown) || (!nativeText && !placeholder)
      || (el.getAttribute('aria-expanded') === 'false' && Boolean(value));
    return field;
  });
  const seen = new Map();
  for (const field of result) {
    const key = clean(field.label).toLowerCase();
    if (!seen.has(key)) seen.set(key, []);
    seen.get(key).push(field);
  }
  for (const same of seen.values()) {
    if (same.length > 1) same.forEach((field, index) => { field.context_key = String(index + 1); });
  }
  return result;
}
