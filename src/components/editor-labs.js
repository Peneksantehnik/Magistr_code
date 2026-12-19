import {esc} from './ui.js'

const incorrect="<div>Выставка</div>\n<a href='#programme'>К программе</a>\n<h2 id='program'>Программа</h2>"
const corrected="<h1>Выставка</h1>\n<a href='#program'>К программе</a>\n<h2 id='program'>Программа</h2>"

export function editorLab(id){
  if(id==='web-development-7111')return `<section class="panel block editor-lab" data-editor-lab="layout">
    <h3>Переключи ширину афиши</h3>
    <div class="actions">
      <button class="btn" type="button" data-lab-action="wide" aria-pressed="false">960 px · модель</button>
      <button class="btn" type="button" data-lab-action="narrow" aria-pressed="false">360 px · модель</button>
    </div>
    <div class="editor-lab-preview" data-layout="narrow">
      <div><h4>Клуб изобретателей</h4><p>Выставка школьных прототипов</p></div>
      <div class="editor-lab-art" aria-hidden="true">01</div>
    </div>
    <p role="status" data-lab-feedback>Предскажи, где окажется иллюстрация на каждой ширине.</p>
    <details><summary>Посмотреть правило CSS</summary><pre><code>.poster { display: grid; grid-template-columns: 1fr; }
@media (min-width: 700px) {
  .poster { grid-template-columns: 1fr 1fr; }
}</code></pre></details>
  </section>`
  if(id==='web-development-7112')return `<section class="panel block editor-lab" data-editor-lab="html">
    <h3>Открой два примера и проверь их</h3>
    <pre tabindex="0"><code data-lab-fragment>${esc(incorrect)}</code></pre>
    <div class="actions">
      <button class="btn" type="button" data-lab-action="a" aria-pressed="true">Вариант А</button>
      <button class="btn" type="button" data-lab-action="b" aria-pressed="false">Вариант Б</button>
      <button class="btn primary" type="button" data-lab-action="check">Проверить HTML</button>
    </div>
    <p role="status" data-lab-feedback>Нужен один h1, а ссылка должна вести к существующей цели.</p>
  </section>`
  return ''
}

export function bindEditorLab(container){
  const lab=container.querySelector('[data-editor-lab]')
  if(!lab)return
  let chosen='a'
  lab.addEventListener('click',e=>{
    const action=e.target.closest('[data-lab-action]')?.dataset.labAction
    if(!action)return
    const status=lab.querySelector('[data-lab-feedback]')
    if(lab.dataset.editorLab==='layout'){
      lab.querySelector('[data-layout]').dataset.layout=action
      for(const b of lab.querySelectorAll('[data-lab-action]'))b.setAttribute('aria-pressed',String(b.dataset.labAction===action))
      status.textContent=action==='wide'?'960 px: два столбца, текст и иллюстрация рядом.':'360 px: один столбец, иллюстрация после текста.'
      return
    }
    const source=()=>chosen==='a'?incorrect:corrected
    if(action==='check'){
      // Parse only the two fixed examples; never insert parsed HTML into the visible page.
      const doc=new DOMParser().parseFromString(source(),'text/html')
      const headings=doc.querySelectorAll('h1').length
      const href=doc.querySelector('a').getAttribute('href')
      const targets=[...doc.querySelectorAll('[id]')].filter(el=>'#'+el.id===href).length
      status.textContent='Заголовков h1: '+headings+'. Целей для '+href+': '+targets+'. '+(headings===1&&targets===1?'Обе проверки пройдены.':'Исправь заголовок и адрес якоря.')
    }else{
      chosen=action
      lab.querySelector('[data-lab-fragment]').textContent=source()
      for(const button of lab.querySelectorAll('[aria-pressed]'))button.setAttribute('aria-pressed',String(button.dataset.labAction===chosen))
      status.textContent='Предскажи результат, затем нажми «Проверить HTML».'
    }
  })
}
