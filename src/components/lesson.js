import {db,lessonName,approved} from '../model.js'
import {icon,esc,courseUrl,lessonUrl,taskCount,crumbs,download} from './ui.js'
import {card} from './browse.js'
import {consoleView,mount} from '../runner/controller.js'

const sections=[
  ['ordinary','Обычная практика'],
  ['strong','Практика для сильных учеников'],
  ['projects','Мини-проекты'],
  ['games','Игры и тренажёры'],
  ['extra','Дополнительные эксперименты']
]
function section(m){
  const configured=m.categoryIds.map(id=>db.category.get(id).lessonSection).find(Boolean)
  if(configured)return configured
  if(m.type==='mini-project')return 'projects'
  return ['educational-game','trainer','interactive','challenge'].includes(m.type)?'games':'extra'
}

function exercise(l,t){
  const base=t.folder+t.id
  return `<details id="${t.id}" class="exercise">
    <summary><span class="num">${String(t.number).padStart(2,'0')}</span>
      <span>${esc(t.title)}</span>
      <small>${approved[t.id]?icon('Play',14):icon('Monitor',15)} ${t.minutes} мин</small>${icon('ChevronDown')}</summary>
    <div class="problem">
      <div class="statement">
        <p>${esc(t.statement)}</p>
        <div class="examples">
          ${t.input!==undefined?`<div><b>Пример ввода</b><pre>${esc(t.input)}</pre></div>`:''}
          <div><b>Ожидаемый ${t.mode==='console'?'вывод':'результат'}</b>${t.mode==='console'?`<pre>${esc(t.expected)}</pre>`:`<p>${esc(t.expected)}</p>`}</div>
        </div>
      </div>
      <p class="hint">Нужные знания · ${esc(t.knowledge.join(', '))}</p>
      <div class="actions">
        <button class="link" data-copy="task">${icon('Copy',16)}Скопировать условие</button>
        ${download(base+'.md','Скачать задание')}
        <a class="link" href="${lessonUrl(l,t.id)}">${icon('ExternalLink',16)}Прямая ссылка</a>
      </div>
      ${consoleView(t)||`<p class="local hint">${icon('Monitor')}Запуск на компьютере · ${t.mode==='turtle'?'Python с Turtle':'Python'}</p>`}
      <details class="answer">
        <summary>${icon('CodeXml')}Решение${icon('ChevronDown')}</summary>
        <pre tabindex="0"><code>Загрузка…</code></pre>
        <div class="actions">
          <button class="btn" data-copy="code" disabled>${icon('Copy',16)}Скопировать код</button>
          ${download(base+'.py','Скачать решение')}
        </div>
      </details>
    </div>
  </details>`
}
function practice(l,rows,key){
  const prefix=rows[0].folder+key
  return `<div class="actions bundles">
    ${download(prefix+'.md','Скачать задания · MD')}
    ${download(prefix+'.zip','Скачать решения · ZIP')}
  </div>${[...new Set(rows.map(t=>t.level))].map(level=>{
    const tasks=rows.filter(t=>t.level===level)
    return `<div class="set panel">
      ${level===4?'':`<h3>${esc(tasks[0].levelName)}</h3>`}
      ${tasks.map(t=>exercise(l,t)).join('')}
    </div>`
  }).join('')}`
}
function resources(rows){
  return [false,true].map(external=>{
    const items=rows.filter(m=>(m.demo.type==='external')===external)
    if(!items.length)return ''
    return `${external?'<h3 class="outside">Внешние ресурсы</h3>':''}<div class="grid">${items.map(card).join('')}</div>`
  }).join('')
}
export function lesson(l){
  const c=db.course.get(l.courseId)
  const items=db.items.filter(m=>m.lessonIds.includes(l.id))
  const groups=sections.map(([key,title])=>{
    const isPractice=key==='ordinary'||key==='strong'
    const rows=isPractice?l.tasks.filter(t=>t.group===key):items.filter(m=>section(m)===key)
    return {key,title,isPractice,rows}
  }).filter(g=>g.rows.length)
  return `<div class="lesson">${crumbs([[c.title,courseUrl(c)],[l.displayNumber?'Урок '+l.displayNumber:l.title]])}
    <h1>${esc(lessonName(l))}</h1>
    ${l.status==='provisional'?'<p class="preliminary">Предварительная тема · содержание и место в программе уточняются.</p>':''}
    ${groups.length>1?`<nav class="jump" aria-label="Разделы урока">${groups.map(g=>`<button class="link" data-jump="${g.key}">${g.key==='strong'?icon('Zap',16):''}${g.title} <small>${g.rows.length}</small></button>`).join('')}</nav>`:''}
    ${groups.map(({key,title,isPractice,rows})=>`<section class="lesson-part" id="part-${key}" aria-label="${title}">
      <h2 tabindex="-1">${title} ${isPractice?`<small>${taskCount(rows.length)}</small>`:''}</h2>
      ${isPractice?practice(l,rows,key):resources(rows)}
    </section>`).join('')}
  </div>`
}

export function bindLesson(l,taskId){
  const root=document.querySelector('.lesson')
  const abort=new AbortController()
  const stop=mount(null,false,root)
  if(taskId)document.getElementById(taskId).open=true
  root.addEventListener('toggle',async e=>{
    const answer=e.target
    if(!answer.matches('.answer[open]')||answer.dataset.loaded)return
    const t=db.task.get(answer.closest('.exercise').id)
    const code=answer.querySelector('code')
    const path=t.folder+t.id+'.py'
    try{
      answer.dataset.loaded='1'
      const [response,renderer]=await Promise.all([fetch(path,{signal:abort.signal}),import('./render.js')])
      if(!response.ok)throw Error()
      code.innerHTML=renderer.highlight(await response.text(),path)
      answer.querySelector('button').disabled=false
    }catch{
      delete answer.dataset.loaded
      code.textContent='Не удалось загрузить решение. Откройте блок ещё раз.'
    }
  },true)
  root.addEventListener('click',async e=>{
    const btn=e.target.closest('button')
    if(!btn)return
    if(btn.dataset.jump){
      const h=root.querySelector('#part-'+btn.dataset.jump+' h2')
      h.focus({preventScroll:true})
      h.scrollIntoView()
    }
    if(!btn.dataset.copy)return
    const row=btn.closest('.exercise')
    const code=btn.dataset.copy==='code'
    const content=row.querySelector(code?'code':'.statement')
    const t=db.task.get(row.id)
    const text=code?content.textContent:[t.title,t.statement,
      t.input!==undefined?'Пример ввода\n'+t.input:null,'Ожидаемый результат\n'+t.expected].filter(Boolean).join('\n\n')
    const old=btn.innerHTML
    try{
      await navigator.clipboard.writeText(text)
      btn.innerHTML=icon('Check')+'Скопировано'
    }catch{
      const range=document.createRange()
      range.selectNodeContents(content)
      window.getSelection().removeAllRanges()
      window.getSelection().addRange(range)
      btn.textContent='Выделено · Ctrl+C'
    }
    btn.disabled=true
    setTimeout(()=>{btn.disabled=false;btn.innerHTML=old},1800)
  })
  return nextLesson=>{stop(nextLesson);abort.abort()}
}
