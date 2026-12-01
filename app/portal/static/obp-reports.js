const form = document.querySelector('#obp-upload');
if(form) {
 const input = form.querySelector('#obp-files'), zone = form.querySelector('#obp-dropzone');
 const list = form.querySelector('#obp-files-list'), status = form.querySelector('#obp-upload-status');
 const button = form.querySelector('#obp-preview-button');
 let files = [], busy = false, dragging = 0;
 function report(message) { status.textContent = message; }
 function render() {
  list.replaceChildren(...files.map(file => {
   const li = document.createElement('li'); const name = document.createElement('span');
   name.textContent = `${file.name} · ${Math.ceil(file.size/1024)} KiB`;
   const remove = document.createElement('button'); remove.type = 'button';remove.className = 'portal-button';
   remove.textContent = 'Remove';remove.disabled = busy;remove.setAttribute('aria-label',`Remove ${file.name}`);
   remove.addEventListener('click',()=>{files=files.filter(f=>f!==file);render();});li.append(name,remove);return li;
  }));
  button.disabled = busy || !files.length;input.disabled = busy;form.querySelector('#obp-choose').disabled=busy;
  form.querySelector('[name="report_month"]').disabled = busy;
  form.setAttribute('aria-busy',String(busy));button.textContent = busy ? 'Preparing preview…' : 'Review import →';
 }
 function add(incoming) {
  if(busy)return;report('');
  for(const file of incoming) {
   if(!/\.csv$/i.test(file.name) || !file.size || file.size>2*1024*1024){report('Choose non-empty CSV files of at most 2 MiB each.');continue;}
   if(files.some(f=>f.name===file.name && f.size===file.size && f.lastModified===file.lastModified))continue;
   if(files.length===2){report('Choose at most two CSV files.');break;}files.push(file);
  }input.value='';render();
 }
 form.querySelector('#obp-choose').addEventListener('click',()=>input.click());
 input.addEventListener('change',()=>add(input.files));
 zone.addEventListener('dragenter',event=>{event.preventDefault();if(!busy){dragging++;zone.classList.add('dragging');}});
 zone.addEventListener('dragover',event=>event.preventDefault());
 zone.addEventListener('dragleave',()=>{if(--dragging<=0){dragging=0;zone.classList.remove('dragging');}});
 zone.addEventListener('drop',event=>{event.preventDefault();dragging=0;zone.classList.remove('dragging');add(event.dataTransfer.files);});
 const encode = bytes => {let raw='';for(let i=0;i<bytes.length;i+=16384)raw+=String.fromCharCode(...bytes.subarray(i,i+16384));return btoa(raw);};
 form.addEventListener('submit',async event=>{
  event.preventDefault();if(busy || !files.length || !form.reportValidity())return;
  const month=form.querySelector('[name="report_month"]').value;busy=true;render();report('Uploading and validating the reports. The current directory is unchanged.');
  try {
   const payload=[];for(const file of files)payload.push({filename:file.name,content:encode(new Uint8Array(await file.arrayBuffer()))});
   const response=await fetch(form.dataset.url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({report_month:month,files:payload}),credentials:'same-origin'});
   let result;try{result=await response.json();}catch{throw new Error('The preview could not be prepared. Check your sign-in and try again.');}
   if(!response.ok)throw new Error(typeof result.detail==='string'?result.detail:'The import could not be validated.');
   if(typeof result.preview_url!=='string' || !/^\/imports\/obp-reports\/preview\/[A-Za-z0-9_-]{43}$/.test(result.preview_url))throw new Error('Unexpected import response. Reload the page.');
   window.location.assign(result.preview_url);
  }catch(error){report(error.message || 'The upload failed. Try again.');busy=false;render();}
 });render();
}
