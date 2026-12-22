const records=[['Лимонад','120 ₽'],['Какао','150 ₽']]
const names={row:'Строка',cell:'Ячейка',head:'Заголовок столбца'}
const examples={row:['td','tr','th'],cell:['th','td','tr'],head:['tr','th','td']}
const field=(key)=>`<div class="table-lab-field"><label for="table-lab-${key}">${names[key]}</label>
  <select id="table-lab-${key}" name="${key}">
    <option value="">Выбери тег</option>${examples[key].map(tag=>`<option value="${tag}">&lt;${tag}&gt;</option>`).join('')}
  </select></div>`
const caption='Меню школьного кафе'
const headings=['Напиток','Цена']
function code(row='?',cell='?',head='?'){
  const wrap=(tag,value,attrs='')=>'<'+tag+attrs+'>'+value+'</'+tag+'>'
  return ['<table>', '  <caption>'+caption+'</caption>', '  <thead>', '    <'+row+'>',
    '      '+headings.map(title=>wrap(head,title,head==='th'?' scope="col"':'')).join(''), '    </'+row+'>','  </thead>','  <tbody>',
    ...records.flatMap(([label,price])=>['    <'+row+'>','      '+wrap(cell,label)+wrap(cell,price),'    </'+row+'>']),
    '  </tbody>','</table>'].join('\n')
}
export function tableLab(id){
  if(id!=='web-development-6212')return ''
  return `<section class="panel block editor-lab" data-table-lab>
    <h3>Собери меню из трёх тегов</h3>
    <form>
      <div class="actions">${Object.keys(names).map(field).join('')}</div>
      <div class="actions"><button class="btn primary" type="submit">Проверить таблицу</button>
      <button class="btn" type="reset">Начать заново</button></div>
    </form>
    <pre tabindex="0" aria-label="HTML таблицы"><code data-table-code></code></pre>
    <p role="status" data-table-status>Выбери тег для каждого из трёх мест.</p>
    <div hidden data-table-result>
      ${code('tr','td','th').replace('<table>','<table class="table-lab-preview">')}
      <p>Открой HTML в браузере или редакторе. Добавь свой напиток: одну строку и две ячейки.</p>
      <a class="btn" href="courses/web-development/materials/web-development-6212/cafe-table.html" download>Скачать готовую таблицу (.html)</a>
    </div>
  </section>`
}
export function bindTableLab(container){
  const lab=container.querySelector('[data-table-lab]')
  if(!lab)return
  const form=lab.querySelector('form'), result=lab.querySelector('[data-table-result]')
  const view=lab.querySelector('[data-table-code]'), status=lab.querySelector('[data-table-status]')
  const fields=['row','cell','head']
  const values=()=>fields.map(key=>{
    const value=form.elements.namedItem(key).value
    return examples[key].includes(value)?value:'?'
  })
  const initial='Выбери тег для каждого из трёх мест.'
  const update=()=>{view.textContent=code(...values());result.hidden=true;status.textContent=initial}
  form.addEventListener('change',update)
  form.addEventListener('reset',()=>queueMicrotask(update))
  form.addEventListener('submit',e=>{
    e.preventDefault()
    const picks=values()
    if(picks.includes('?')){status.textContent='Выбери все три тега, затем проверь таблицу.';return}
    const expected=['tr','td','th']
    const warnings=['Строка должна объединять несколько ячеек.','Обычные данные не являются заголовками.','Верхняя ячейка подписывает весь столбец.']
    const todo=picks.flatMap((tag,i)=>tag===expected[i]?[]:[warnings[i]])
    result.hidden=todo.length>0
    status.textContent=todo.length?todo.join(' '):'Готово: два заголовка столбцов, две строки данных и по две ячейки в каждой.'
  })
  update()
}
