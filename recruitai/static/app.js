document.querySelectorAll('textarea[name="requirements_json"]').forEach(source => {
  let items;
  try {
    items = JSON.parse(source.value);
    if (!Array.isArray(items) || items.length > 50 || items.some(i => !i || typeof i.id !== 'string' || typeof i.text !== 'string' || !['mandatory','preferred'].includes(i.kind) || typeof i.weight !== 'number' || !Number.isFinite(i.weight) || typeof i.applicable !== 'boolean')) return;
  } catch (_) { return; } // Invalid server input stays editable; never discard it.
  const host = document.createElement('section');
  host.className = 'requirement-editor';
  const rows = document.createElement('div');
  const status = document.createElement('p'); status.setAttribute('aria-live','polite'); status.className='muted';
  const add = document.createElement('button'); add.type='button'; add.className='quiet'; add.textContent='Thêm yêu cầu';
  host.append(rows, add, status); source.parentElement.before(host);
  const sync = () => {
    const values = [...rows.children].map(row => ({id:row.dataset.id, text:row.querySelector('textarea').value, kind:row.querySelector('select').value, weight:Number(row.querySelector('[type=number]').value), applicable:row.querySelector('[type=checkbox]').checked}));
    source.value = JSON.stringify(values);
    const valid = !values.length || values.some(i => i.applicable && i.weight > 0);
    const first = rows.querySelector('[type=number]');
    if (first) first.setCustomValidity(valid ? '' : 'Cần ít nhất một yêu cầu áp dụng có trọng số dương.');
    status.textContent=values.length ? `${values.length}/50 yêu cầu. Trọng số các yêu cầu áp dụng được chuẩn hóa; thiếu dữ liệu không đồng nghĩa không đạt.` : 'Chưa có yêu cầu riêng: sử dụng ba nhóm trọng số bên dưới.';
    add.disabled=values.length>=50;
  };
  const append = item => {
    const row=document.createElement('fieldset'); row.dataset.requirementRow=''; row.dataset.id=item.id;
    const legend=document.createElement('legend'); legend.textContent='Yêu cầu'; row.append(legend);
    const field=(title,control)=>{const label=document.createElement('label');label.append(document.createTextNode(title),control);row.append(label);return control;};
    const text=field('Nội dung yêu cầu',document.createElement('textarea'));text.value=item.text;text.required=true;text.maxLength=2000;text.rows=2;
    const kind=field('Loại yêu cầu',document.createElement('select'));
    [['mandatory','Bắt buộc'],['preferred','Ưu tiên']].forEach(([v,t])=>kind.add(new Option(t,v)));kind.value=item.kind;
    const weight=document.createElement('input');weight.type='number';weight.min='0';weight.max='100';weight.step='any';weight.required=true;weight.value=item.weight;field('Trọng số',weight);
    const applicable=document.createElement('input');applicable.type='checkbox';applicable.checked=item.applicable;field('Áp dụng',applicable);
    const remove=document.createElement('button');remove.type='button';remove.className='quiet';remove.textContent='Xóa yêu cầu';remove.addEventListener('click',()=>{row.remove();sync();add.focus();});row.append(remove);
    row.addEventListener('input',sync);row.addEventListener('change',sync);rows.append(row);return text;
  };
  items.forEach(append);
  add.addEventListener('click',()=>{
    if(rows.children.length>=50)return;
    let n=1;while([...rows.children].some(r=>r.dataset.id===`r${n}`))n++;
    const text=append({id:`r${n}`,text:'',kind:'mandatory',weight:1,applicable:true});sync();text.focus();
  });
  source.form.addEventListener('submit',sync);
  source.parentElement.hidden=true;
  const sample=source.parentElement.nextElementSibling;if(sample?.tagName==='DETAILS')sample.hidden=true;
  sync();
});
document.querySelectorAll('form[data-busy]').forEach(form=>form.addEventListener('submit',()=>{const button=form.querySelector('button[type="submit"],button:not([type])');if(button){button.disabled=true;button.textContent='Đang xử lý… Vui lòng chờ';}}));document.querySelectorAll('form[data-confirm]').forEach(form=>form.addEventListener('submit',event=>{if(!confirm(form.dataset.confirm))event.preventDefault();}));
document.querySelectorAll('.dropzone input[type=file]').forEach(i=>i.addEventListener('change',()=>{const l=i.closest('.dropzone').querySelector('[data-file-label]');if(l&&i.files[0]){l.textContent=i.files[0].name;i.closest('.dropzone').classList.add('has-file');}}));
