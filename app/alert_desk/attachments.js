const attachmentPanel = document.querySelector('#case-attachments');
if (attachmentPanel) {
  const url = attachmentPanel.dataset.url;
  const list = document.querySelector('#attachment-list');
  const status = document.querySelector('#attachment-status');
  const form = document.querySelector('#attachment-form');
  const input = document.querySelector('#attachment-file');
  const photo = document.querySelector('#attachment-photo');
  const zone = document.querySelector('#attachment-dropzone');
  const queueList = document.querySelector('#attachment-queue');
  const uploadButton = document.querySelector('#attachment-upload');
  const maxBytes = 5 * 1024 * 1024;
  let saved = [], queue = [], busy = false, loaded = false, dragDepth = 0;
  function report(message, error = false) {
    status.textContent = message;
    status.classList.toggle('attachment-error', error);
  }
  function controls() {
    if (!form) return;
    const pending = queue.filter(item => item.state !== 'uploaded');
    uploadButton.disabled = busy || !loaded || !pending.length;
    uploadButton.textContent = busy ? 'Uploading…' : pending.some(item => item.state === 'failed') ? 'Retry upload' : 'Upload files';
    form.querySelectorAll('button[type="button"], input').forEach(control => { control.disabled = busy || !loaded; });
    form.setAttribute('aria-busy', String(busy));
    document.querySelector('#attachment-count').textContent = `${saved.length} uploaded · ${pending.length} selected · 5 files maximum`;
  }
  async function loadAttachments() {
    const response = await fetch(url, {cache: 'no-store'});
    if (!response.ok) throw new Error('Attachments could not be loaded. Reload the case.');
    const result = await response.json();
    saved = result.files; loaded = true;
    list.replaceChildren(...saved.map(file => {
      const row = document.createElement('li');
      const link = document.createElement('a');
      link.href = url + '/' + Number(file.id);
      link.textContent = `${file.filename} →`;
      const detail = document.createElement('span');
      detail.className = 'investigation-hint';
      detail.textContent = ` · ${Math.ceil(file.bytes / 1024)} KiB · ${file.at.slice(0, 19).replace('T', ' ')} UTC · Uploaded`;
      row.append(link, detail); return row;
    }));
    if (!saved.length) { const row = document.createElement('li'); row.textContent = 'No attachments yet.'; list.append(row); }
    controls();
  }
  function release(item) { if (item.preview) URL.revokeObjectURL(item.preview); }
  function renderQueue() {
    if (!queueList) return;
    queueList.replaceChildren(...queue.map(item => {
      const row = document.createElement('li'); row.className = 'attachment-selected';
      if (item.preview) {
        const image = document.createElement('img'); image.src = item.preview;
        image.alt = `Preview of ${item.file.name}`; image.className = 'attachment-thumbnail';
        row.append(image);
      } else {
        const icon = document.createElement('span'); icon.className = 'attachment-file-type';
        icon.textContent = item.file.name.split('.').pop().toUpperCase().slice(0, 5); row.append(icon);
      }
      const info = document.createElement('div'); info.className = 'attachment-file-info';
      const name = document.createElement('strong'); name.textContent = item.file.name;
      const detail = document.createElement('span'); detail.className = 'investigation-hint';
      detail.textContent = `${Math.ceil(item.file.size / 1024)} KiB · ${item.message || 'Ready to upload'}`;
      if (item.state === 'failed') detail.classList.add('attachment-error');
      info.append(name, detail);
      if (item.state === 'uploading') {
        const progress = document.createElement('progress'); progress.max = 100; progress.value = item.percent;
        progress.setAttribute('aria-label', `Uploading ${item.file.name}`); info.append(progress);
      }
      row.append(info);
      const remove = document.createElement('button'); remove.type = 'button'; remove.className = 'button attachment-remove';
      remove.textContent = 'Remove'; remove.setAttribute('aria-label', `Remove ${item.file.name}`); remove.disabled = busy;
      remove.addEventListener('click', () => { queue = queue.filter(other => other !== item); release(item); renderQueue(); report(''); });
      row.append(remove); return row;
    }));
    controls();
  }
  async function preview(item) {
    const suffix = item.file.name.split('.').pop().toLowerCase();
    if (!['png', 'jpg', 'jpeg'].includes(suffix)) return;
    try {
      const head = new Uint8Array(await item.file.slice(0, 8).arrayBuffer());
      const png = [137,80,78,71,13,10,26,10].every((byte, index) => head[index] === byte);
      const jpeg = head[0] === 255 && head[1] === 216 && head[2] === 255;
      if (!queue.includes(item) || !(png || jpeg)) return;
      item.preview = URL.createObjectURL(new Blob([item.file], {type: png ? 'image/png' : 'image/jpeg'}));
      renderQueue();
    } catch { /* Filename remains available when the browser cannot preview the image. */ }
  }
  function addFiles(files) {
    if (busy || !loaded || !form) return;
    const errors = [];
    for (const file of files) {
      if (!/\.(pdf|png|jpe?g|txt|log|csv)$/i.test(file.name) || file.name.length > 255) { errors.push(`${file.name}: use PDF, PNG, JPEG, TXT, LOG or CSV.`); continue; }
      if (!file.size || file.size > maxBytes) { errors.push(`${file.name}: select a non-empty file of at most 5 MiB.`); continue; }
      if (queue.some(item => item.file.name === file.name && item.file.size === file.size && item.file.lastModified === file.lastModified)) continue;
      if (saved.length + queue.filter(item => item.state !== 'uploaded').length >= 5) { errors.push('At most five files may be attached to this alert.'); break; }
      const item = {file, key: crypto.randomUUID(), content: null, state: 'selected', percent: 0, preview: null};
      queue.push(item); preview(item);
    }
    renderQueue(); report(errors.join(' ') || 'Review the selected files, then upload.', !!errors.length);
  }
  function content(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader(); reader.onload = () => resolve(reader.result.split(',')[1]);
      reader.onerror = () => reject(new Error('The selected file could not be read.')); reader.readAsDataURL(file);
    });
  }
  function send(item) {
    return new Promise((resolve, reject) => {
      const request = new XMLHttpRequest(); request.open('POST', url);
      request.setRequestHeader('Content-Type', 'application/json'); request.responseType = 'json'; request.timeout = 60000;
      request.upload.addEventListener('progress', event => {
        if (event.lengthComputable) {
          item.percent = Math.min(95, Math.round(event.loaded / event.total * 100));
          item.message = `Uploading… ${item.percent}%`; renderQueue();
        }
      });
      request.onload = () => {
        if (request.status >= 200 && request.status < 300) resolve(request.response);
        else { const error = new Error(request.response?.detail || 'Upload failed. You can retry this file.'); error.status = request.status; reject(error); }
      };
      request.onerror = request.ontimeout = () => reject(new Error('Upload could not be confirmed. Retry this file; a retry will not create a duplicate.'));
      request.send(JSON.stringify({submission_key: item.key, basis: attachmentPanel.dataset.basis, filename: item.file.name, content: item.content}));
    });
  }
  if (form) {
    document.querySelector('#attachment-choose').addEventListener('click', () => input.click());
    document.querySelector('#attachment-camera').addEventListener('click', () => photo.click());
    for (const picker of [input, photo]) picker.addEventListener('change', () => { addFiles([...picker.files]); picker.value = ''; });
    zone.addEventListener('dragenter', event => { event.preventDefault(); dragDepth++; zone.classList.add('attachment-dragging'); });
    zone.addEventListener('dragover', event => { event.preventDefault(); if (event.dataTransfer) event.dataTransfer.dropEffect = 'copy'; });
    zone.addEventListener('dragleave', () => { if (--dragDepth <= 0) zone.classList.remove('attachment-dragging'); });
    zone.addEventListener('drop', event => { event.preventDefault(); dragDepth = 0; zone.classList.remove('attachment-dragging'); addFiles([...event.dataTransfer.files]); });
    attachmentPanel.addEventListener('paste', event => {
      const files = [...(event.clipboardData?.files || [])];
      if (files.length) { event.preventDefault(); addFiles(files); }
    });
    document.querySelector('#attachment-paste').addEventListener('click', async () => {
      try {
        if (!navigator.clipboard?.read) throw new Error();
        const items = await navigator.clipboard.read(); const files = [];
        for (const item of items) for (const type of item.types) {
          if (!['image/png', 'image/jpeg'].includes(type)) continue;
          files.push(new File([await item.getType(type)], `Screenshot-${Date.now()}.${type === 'image/png' ? 'png' : 'jpg'}`, {type})); break;
        }
        if (!files.length) throw new Error();
        addFiles(files);
      } catch { zone.focus(); report('Copy a screenshot, then paste it here with Ctrl+V or ⌘V.'); }
    });
    form.addEventListener('submit', async event => {
      event.preventDefault(); if (busy || !loaded || !queue.length) return;
      busy = true; renderQueue(); report('Uploading selected files…');
      let uploaded = 0, failed = 0;
      try {
        for (const item of queue) {
          if (item.state === 'uploaded') continue;
          item.state = 'uploading'; item.message = 'Reading file…'; renderQueue();
          try {
            item.content = item.content || await content(item.file);
            await send(item); item.state = 'uploaded'; item.message = 'Uploaded'; item.percent = 100; uploaded++;
          } catch (error) {
            item.state = 'failed'; item.message = error.message; failed++;
            if ([401,403,404,409].includes(error.status)) break;
          }
          renderQueue();
        }
        try {
          await loadAttachments();
          queue = queue.filter(item => { if (item.state !== 'uploaded') return true; release(item); return false; });
        } catch { report('Upload processing finished, but the attachment list could not be refreshed. Reload the case before adding more files.', true); loaded = false; return; }
        report(failed ? `${uploaded} file(s) uploaded. Review the remaining files and retry.` : `${uploaded} file(s) uploaded for SMVS review.`, !!failed);
      } finally { busy = false; renderQueue(); }
    });
  }
  controls(); loadAttachments().catch(error => report(error.message, true));
}
