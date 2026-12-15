import {db,lessonName,approved} from '../model.js'
import {icon,esc,address,courseUrl,lessonUrl,crumbs,download} from './ui.js'
import {consoleView,mount} from '../runner/controller.js'

function exercise(t){
  const base=t.folder+t.id
  return `<details id="${t.id}" class="exercise">
    <summary>Условие ${icon('ChevronDown')}</summary>
    <div class="problem">
      <div class="statement">
        <p>${esc(t.statement)}</p>
        <div class="examples">
          ${t.input!==undefined?`<div><b>Пример ввода</b><pre>${esc(t.input)}</pre></div>`:''}
          <div><b>Ожидаемый ${t.mode==='console'?'вывод':'результат'}</b>${t.mode==='console'?`<pre>${esc(t.expected)}</pre>`:`<p>${esc(t.expected)}</p>`}</div>
        </div>
      </div>
      <div class="actions">
        <button class="link" data-copy="task">${icon('Copy',16)}Скопировать условие</button>
        ${download(base+'.md','Скачать задание')}
        ${download(base+'.py','Скачать решение')}
      </div>
      ${approved[t.id]?`<details class="answer demo-fold"><summary>${icon('Play')}Демонстрация ${icon('ChevronDown')}</summary>${consoleView(t)}</details>`:''}
      <details class="answer">
        <summary>${icon('CodeXml')}Решение${icon('ChevronDown')}</summary>
        <pre tabindex="0"><code>Загрузка…</code></pre>
        <div class="actions">
          <button class="btn" data-copy="code" disabled>${icon('Copy',16)}Скопировать код</button>
        </div>
      </details>
    </div>
  </details>`
}
function practice(rows,key){
  const prefix=rows[0].folder+key
  const label=key==='ordinary'?'Практические задания':'Задания для сильных учеников'
  return `<ul class="lesson-files">
    <li>${download(prefix+'.md',label+' · MD')}
      <button type="button" class="link file-preview" data-preview="${esc(prefix+'.md')}" data-title="${label}">Просмотреть файл</button></li>
    <li>${download(prefix+'.zip','Готовые решения · ZIP')}</li>
  </ul>`
}

const isProject=m=>m.type==='mini-project'||m.categoryIds.some(id=>db.category.get(id)?.lessonSection==='projects')
function materialRows(rows,projects){
  return `<ul class="lesson-materials">${rows.map(m=>{
    const zip=(m.downloadFiles||[]).find(path=>path.endsWith('.zip'))
    const paths=zip?[download(zip,'Скачать проект')]:[
      m.taskPath?download(m.taskPath,'Скачать задание'):'',
      ...(m.solutionPaths||[]).map((path,i)=>download(path,m.solutionPaths.length>1?'Скачать '+path.split('/').pop():'Скачать решение')),
      ...(m.downloadFiles||[]).filter(path=>path!==m.taskPath&&!m.solutionPaths?.includes(path)).map(path=>download(path,'Скачать '+path.split('/').pop()))
    ]
    const external=m.demo.type==='external'
    const demo=approved[m.id]?`<a class="link" data-start="1" href="${address(m)}">${icon('Play',16)}Запустить демо</a>`:
      external?`<a class="link" href="${esc(m.demo.url)}" target="_blank" rel="noopener noreferrer">${icon('ExternalLink',16)}Перейти к ресурсу</a>`:
      m.preview?.path?`<a class="link" href="${esc(m.preview?.path)}" target="_blank" rel="noopener noreferrer">${icon('ExternalLink',16)}Смотреть результат</a>`:''
    return `<li><div><a class="material-name" href="${address(m)}">${esc(m.title)}</a>
      ${projects&&m.description?`<p>${esc(m.description)}</p>`:''}</div>
      <div class="row-actions">${paths.join('')}${demo}</div></li>`
  }).join('')}</ul>`
}
export function lesson(l,taskId){
  const c=db.course.get(l.courseId)
  const title=lessonName(l)
  if(taskId){
    const t=db.task.get(taskId)
    return `<div class="lesson lesson-task">${crumbs([[c.title,courseUrl(c)],[title,lessonUrl(l)]])}
      <h1>${esc(t.title)}</h1>${exercise(t)}
    </div>`
  }
  const items=db.items.filter(m=>m.lessonIds.includes(l.id))
  const tabs=[
    ['ordinary','Задания',l.tasks.filter(t=>t.group==='ordinary'),practice],
    ['strong','Доп. задания',l.tasks.filter(t=>t.group==='strong'),practice],
    ['projects','Проекты',items.filter(isProject),rows=>materialRows(rows,true)],
    ['resources','Ресурсы',items.filter(m=>!isProject(m)),rows=>materialRows(rows,false)]
  ].filter(([, ,rows])=>rows.length)
  return `<div class="lesson">${crumbs([[c.title,courseUrl(c)]])}
    <h1>${esc(title)}</h1>
    ${tabs.length?`<div class="lesson-tabs" role="tablist" aria-label="Материалы урока">
      ${tabs.map(([key,label],i)=>`<button type="button" role="tab" id="tab-${key}" aria-controls="part-${key}" aria-selected="${i===0}" tabindex="${i===0?0:-1}">${label}</button>`).join('')}
    </div>`:''}
    ${tabs.map(([key,,rows,render],i)=>`<section class="lesson-part" id="part-${key}" role="tabpanel" aria-labelledby="tab-${key}" ${i?'hidden':''}>${render(rows,key)}</section>`).join('')}
    ${tabs.some(([key])=>key==='ordinary'||key==='strong')?`<dialog class="lesson-preview" aria-labelledby="file-title">
      <div><h2 id="file-title"></h2><form method="dialog"><button class="btn">Закрыть</button></form></div>
      <div class="markdown file-content" tabindex="0"></div>
    </dialog>`:''}
  </div>`
}

export function bindLesson(l,taskId){
  const root=document.querySelector('.lesson')
  const abort=new AbortController()
  if(!taskId){
    const tabs=[...root.querySelectorAll('[role=tab]')]
    function select(tab){
      tabs.forEach(item=>{
        const active=item===tab
        item.setAttribute('aria-selected',String(active))
        item.tabIndex=active?0:-1
        document.getElementById(item.getAttribute('aria-controls')).hidden=!active
      })
    }
    tabs.forEach((tab,i)=>{
      tab.addEventListener('click',()=>select(tab))
      tab.addEventListener('keydown',e=>{
        const next={ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1}[e.key]
        if(next===undefined)return
        e.preventDefault()
        select(tabs[next])
        tabs[next].focus()
      })
    })
    const dialog=root.querySelector('dialog')
    if(!dialog)return
    let previewRequest
    dialog.addEventListener('close',()=>previewRequest?.abort())
    root.addEventListener('click',async e=>{
      const button=e.target.closest('[data-preview]')
      if(!button)return
      const content=dialog.querySelector('.file-content')
      const title=dialog.querySelector('h2')
      previewRequest?.abort()
      const request=previewRequest=new AbortController()
      title.textContent=button.dataset.title
      content.textContent='Загрузка…'
      dialog.showModal()
      try{
        const [response,renderer]=await Promise.all([fetch(button.dataset.preview,{signal:request.signal}),import('./render.js')])
        if(!response.ok)throw Error()
        const text=await response.text()
        if(!request.signal.aborted)content.innerHTML=renderer.markdown(text)
      }catch{
        if(!request.signal.aborted)content.textContent='Не удалось открыть файл.'
      }
    })
    return ()=>{previewRequest?.abort();abort.abort()}
  }
  const stop=mount(null,false,root)
  document.getElementById(taskId).open=true
  root.addEventListener('toggle',async e=>{
    const answer=e.target
    if(!answer.matches('.answer:not(.demo-fold)[open]')||answer.dataset.loaded)return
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
