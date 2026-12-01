(() => {
  for (const form of document.querySelectorAll('[data-activity-period]')) {
    const mode = form.querySelector('[data-period-mode]');
    const update = () => {
      for (const group of form.querySelectorAll('[data-period-for]')) {
        const visible = group.dataset.periodFor.split(' ').includes(mode.value);
        group.hidden = !visible;
        for (const input of group.querySelectorAll('input,select')) input.disabled = !visible;
      }
    };
    mode.addEventListener('change', update); update();
  }
})();
