import {tableLab,bindTableLab} from './table-lab.js'
import {imageLab,bindImageLab} from './design-image-labs.js'
import {designLab,bindDesignLab} from './design-labs.js'
import {mergeLab,bindMergeLab} from './merge-lab.js'
import {db,types,levels,approved,strong} from '../model.js'
import {icon,esc,crumbs,download,topic,courseUrl,catalog} from './ui.js'
import {prototypeLabMarkup,bindPrototypeLab} from './prototype-lab.js'
import {levelLab,bindLevelLab} from './level-lab.js'
import {fileLabMarkup,bindFileLab} from './file-lab.js'
import {editorLab,bindEditorLab} from './editor-labs.js'
import {consoleView,mount} from '../runner/controller.js'

function demoPreview(m){
  const pr=m.preview
  if (pr.type==='text'){
    if ([m.description,m.expectedResult].includes(pr.text))return ''
    return `<pre class="example" tabindex="0">${esc(pr.text)}</pre>`
  }
  const path=esc(pr.path),alt=esc(pr.alt)
  if(pr.type==='image'){
    const manual=path.endsWith('.gif')&&matchMedia('(prefers-reduced-motion: reduce)').matches
    return `<figure>${manual?`<button class="btn" id="animate">${icon('Play')}Показать анимацию</button>`:''}
    <img ${manual?'hidden data-src':'src'}="${path}" alt="${alt}"></figure>`
  }
  return `<figure><${pr.type} controls preload="none" aria-label="${alt}" src="${path}"></${pr.type}>
    ${download(pr.path,pr.type==='audio'?'Скачать аудио':'Скачать видео')}</figure>`
}
function russianGuide(m){
  if(!m.guide)return ''
  return `<div class="resource-guide">
    <div><h2>Задание ученику</h2><p>${esc(m.guide.task)}</p></div>
    <div class="resource-outcome"><h3>Как проверить результат</h3><p>${esc(m.guide.result)}</p></div>
    ${m.guide.hint?`<details class="resource-hint"><summary>Подсказка или усложнение</summary><p>${esc(m.guide.hint)}</p></details>`:''}
  </div>`
}
function external(m){
  const onPage=m.demo.launchMode==='on-page-guide'&&Boolean(m.guide)
  const pyxelDemo='https://kitao.dev/pyxel/showcase/examples/02-jump-game'
  const pyxelOriginal='https://github.com/kitao/pyxel/blob/main/python/pyxel/examples/02_jump_game.py'
  // Until Drive's published feed catches up, the exact old official source link still identifies this vetted demo.
  const browserPyxel=m.id==='python-0189'&&m.source.url===pyxelOriginal&&(m.demo.url===pyxelDemo||m.demo.url===pyxelOriginal)
  const demoUrl=browserPyxel?pyxelDemo:m.demo.url
  const label=browserPyxel?'Запустить игру':m.id==='pc-user-1106'?'Попробовать в браузере':m.demo.launchMode==='open-source'?'Посмотреть исходную сцену':
    m.demo.launchMode==='open-guide'||m.type==='external-guide'?'Открыть руководство':
      m.type==='simulation'?'Открыть симулятор':'Открыть упражнение'
  const host=new URL(demoUrl).hostname
  const restrictions=m.restrictions||[]
  const info=restrictions.join(' ')
  const language=/английск|язык|русском|французск/i.test(info)?'':'<li>Язык интерфейса не подтверждён.</li>'
  const registration=/вход|аккаунт|гост[еья]|регистрац|учётн/i.test(info)?'':'<li>Необходимость регистрации не уточнена.</li>'
  const action=`<a class="btn primary" href="${esc(demoUrl)}" target="_blank" rel="noopener noreferrer">${label}${icon('ExternalLink')}</a>`
  if(m.guide)return `<section class="panel block resource-detail">
    <div class="resource-primary"><span class="library-kicker">Инструкция на русском</span>${onPage?'<span class="hint">Выполни по инструкции ниже</span>':action}</div>
    ${russianGuide(m)}
    ${m.id==='game-development-8405'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать рабочий лист (.svg)')}${download(m.downloadFiles[1],'Скачать ключ к первому полю (.svg)')}</div>`:''}
    ${m.id==='design-8002'&&m.downloadFiles?.length?`<div class="actions">${m.downloadFiles.map(path=>download(path,'Скачать учебную 3D-модель (.glb)')).join('')}</div>`:''}
    ${(m.id==='design-7105'||m.id==='design-8107'||m.id==='design-7106'||m.id==='design-7108'||m.id==='design-7202')&&m.downloadFiles?.length?`<div class="actions">${m.downloadFiles.map(path=>download(path,path.endsWith('starter.svg')?'Скачать редактируемую заготовку (.svg)':path.endsWith('example.svg')?'Скачать готовый пример (.svg)':'Скачать полный комплект (.zip)')).join('')}</div>`:''}
    ${m.id==='pc-user-0110'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать заготовку «Настольный клуб» (.xlsx)')}${download(m.downloadFiles[1],'Скачать пример «Настольный клуб» (.xlsx)')}</div>`:''}
    ${m.id==='pc-user-0215'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать заготовку ярмарки (.xlsx)')}${download(m.downloadFiles[1],'Скачать пример ярмарки (.xlsx)')}</div>`:''}
    ${m.id==='design-7209'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать заготовку Box (.blend)')}${download(m.downloadFiles[1],'Скачать пример Sphere (.blend)')}</div>`:''}
    ${m.id==='game-development-7203'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать заготовку отскока (.sb3)')}${download(m.downloadFiles[1],'Скачать пример отскока (.sb3)')}</div>`:''}
    ${m.id==='web-development-6106'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Как Tab обходит страницу» (.html)')}</div>`:''}
    ${m.id==='web-development-6807'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать заготовку «Список мастерской» (.html)')}${download(m.downloadFiles[1],'Скачать пример «Список мастерской» (.html)')}</div>`:''}
    ${m.id==='pc-user-0120'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Монтажный стол» (.html)')}</div>`:''}
    ${m.id==='pc-user-0208'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Практика по Word» (.docx)')}</div>`:''}
    ${m.id==='web-development-7004'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Карточка в рамке» (.html)')}</div>`:''}
    ${m.id==='game-development-7108'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Сигнал по цепочке» (.html)')}</div>`:''}
    ${m.id==='web-development-6205'&&m.downloadFiles?.length===2?`<div class="actions">${download(m.downloadFiles[0],'Скачать заготовку «Свет в мастерской» (.html)')}${download(m.downloadFiles[1],'Скачать пример «Свет в мастерской» (.html)')}</div>`:''}
    ${m.id==='web-development-6206'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать тренажёр «Пятая карточка» (.html)')}</div>`:''}
    ${m.id==='unity-development-7106'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Шарик и одна звезда» (.html)')}</div>`:''}
    ${m.id==='unity-development-7118'&&m.downloadFiles?.length===1?`<div class="actions"><a class="btn" href="${esc(m.downloadFiles[0])}" target="_blank" rel="noopener noreferrer">Открыть «Плита и дверь»${icon('ExternalLink')}</a>${download(m.downloadFiles[0],'Скачать «Плита и дверь» (.html)')}</div>`:''}
    ${m.id==='unity-development-7114'&&m.downloadFiles?.length===1?`<div class="actions">${download(m.downloadFiles[0],'Скачать «Две карты, одна отметка» (.html)')}</div>`:''}
    ${m.id==='web-development-6202'&&m.downloadFiles?.length===2?`<div class="actions"><a class="btn" href="${esc(m.downloadFiles[0])}" target="_blank" rel="noopener noreferrer">Открыть «Очередь музея»${icon('ExternalLink')}</a>${download(m.downloadFiles[1],'Скачать офлайн-тренажёр (.zip)')}</div>`:''}
    ${editorLab(m.id)}
    ${mergeLab(m.id)}
    ${tableLab(m.id)}
    ${designLab(m.id)}
    ${imageLab(m.id)}
    ${fileLabMarkup(m.id)}
    ${levelLab(m.id)}
    ${prototypeLabMarkup(m.id)}
    ${m.preview.type==='text'?'':demoPreview(m)}
    <details class="resource-access"><summary>Язык и условия доступа</summary>
      <ul>${restrictions.map(r=>`<li>${esc(r)}</li>`).join('')}${language}${registration}
      ${m.installRequired?'<li>Для полной практики нужна локальная установка.</li>':''}</ul>
    </details>
  </section>`
  return `<section class="panel block">
    <h2>Что попробовать</h2><p>${esc(m.description)}</p>
    ${demoPreview(m)}
    <div class="actions"><a class="btn primary" href="${esc(demoUrl)}" target="_blank" rel="noopener noreferrer">${label}${icon('ExternalLink')}</a><small>${esc(host)} · новая вкладка</small></div>
    <h3>Условия доступа</h3>
    <ul>${restrictions.map(r=>`<li>${esc(r)}</li>`).join('')}${language}${registration}
    ${m.installRequired?'<li>Для полной практики нужна локальная установка.</li>':''}</ul>
    <p class="hint">Перед занятием проверьте условия использования платформы в частном учебном центре.</p></section>`
}
const copy=(key,label)=>`<button class="btn" data-copy="${key}">${icon('Copy',17)}${label}</button>`
function standaloneLab(m){
  const bundleName={
    'pc-user-0411':'city-budget-offline.zip',
    'python-0214':'fractal-gallery.zip',
    'python-0188':'lunar-threshold.zip',
    'unity-development-7110':'shader-mask-offline.zip',
    'unity-development-7116':'trigger-lab.zip',
    'unity-development-7117':'clue-marble-offline.zip',
    'unity-development-7119':'tile-swap-offline.zip',
    'unity-development-8125':'satellite-pulse-lab-offline.zip',
    'unity-development-7810':'segment-belt-offline.zip',
    'web-development-6112':'contrast-lab-offline.zip',
    'web-development-6806':'faq-keyboard-offline.zip',
    'game-development-9017':'plaza-offline.zip',
    'game-development-7705':'obby-offline.zip',
    'game-development-7706':'boost-offline.zip',
    'game-development-7707':'segments-offline.zip'
  }[m.id]
  const offlineZip=bundleName?m.downloadFiles.find(path=>path===m.demo.path.replace(/[^/]+$/,bundleName)):null
  const files=m.downloadFiles.filter(path=>path!==m.demo.path&&path!==offlineZip)
  const segmentLabel={
    'SegmentBeltStarter.cs':'Скачать заготовку C# (.cs)',
    'SegmentBeltExample.cs':'Скачать пример решения C# (.cs)'
  }
  return `<section class="panel block" id="demo">
      <div class="actions">
        <a class="btn primary" href="${esc(m.demo.path)}" target="_blank" rel="noopener noreferrer">Открыть практикум${icon('ExternalLink')}</a>
        ${download(m.demo.path,'Скачать практикум (.html)')}
        ${offlineZip?download(offlineZip,'Скачать для работы без интернета (.zip)'):''}
      </div>
      ${russianGuide(m)}
      <p class="hint">Файл .html открывается в браузере без интернета и регистрации.${offlineZip?' Если HTML не скачивается, скачай ZIP, распакуй и открой файл .html.':''}</p>
      <details class="resource-access"><summary>Язык и условия доступа</summary>
        <ul>${(m.restrictions||[]).map(r=>`<li>${esc(r)}</li>`).join('')}</ul>
      </details>
    </section>
    <section class="panel block" id="task"><h2>Примеры файлов</h2>
      <div class="actions">${files.map(path=>download(path,(m.id==='unity-development-7810'?segmentLabel[path.split('/').pop()]:null)??'Скачать образец: '+path.split('/').pop())).join('')}</div>
      <div class="markdown" data-file="task">Загружаем задание…</div>
      ${download(m.taskPath,'Скачать задание')}
    </section>
    <section class="panel block"><h2>Как открыть и сохранить результат</h2>
      <div class="markdown" data-file="how">Загружаем инструкцию…</div>
    </section>`
}
function authored(m){
  const downloads=m.downloadFiles.filter(path=>!m.solutionPaths.includes(path))
  const approvedDirect=m.courseId==='python'&&['python-0021','python-0103','python-0105'].includes(m.id)
    ?m.solutionPaths.find(path=>path.endsWith('.py')):null
  return `<section class="panel block" id="demo">
    ${m.guide?russianGuide(m):`<h2>Ожидаемый результат</h2><p>${esc(m.expectedResult)}</p>`}
    ${approvedDirect&&!approved[m.id]?'<p class="hint">Ниже вывод проверенного прогона. Это пример работы, не интерактив в браузере.</p>':''}
    ${demoPreview(m)}
    ${approved[m.id]?consoleView(m):`<p class="hint local">${icon('Monitor')}Запуск на компьютере · инструкция ниже</p>`}
    ${approvedDirect?`<div class="actions">${download(approvedDirect,'Скачать программу (.py)')}</div><p class="hint">На Windows открой терминал в папке скачивания и введи <code>py -3 solution.py</code>. Нужен Python 3; отдельные пакеты для этой программы не нужны.</p>`:''}
    </section>
    <section class="panel block" id="task">
      <h2>Задание для ученика</h2>
      <div class="markdown" data-file="task">Загружаем задание…</div>
      <div class="actions">${download(m.taskPath,'Скачать задание')}${copy('task','Скопировать задание')}<button class="btn" id="print">${icon('Printer',17)}Печать</button></div>
    </section>
    <details class="panel block" id="solution">
      <summary>${icon('CodeXml',22)}<span class="closed">Показать решение</span><span class="opened">Скрыть решение</span>${icon('ChevronDown',20)}</summary>
      ${m.solutionPaths.map((path,i)=>`<div class="source"><h3>${esc(path.split('/').pop())}</h3>
        <pre tabindex="0"><code data-file="code${i}">Загрузка…</code></pre>
        <div class="actions">${copy('code'+i,'Скопировать код')}${path===approvedDirect?'':download(path,'Скачать решение')}</div></div>`).join('')}
    </details>
    <section class="panel block"><h2>Как запустить на компьютере</h2>
      ${downloads.length?`<div class="actions">${downloads.map(path=>download(path,path.endsWith('.zip')?'Скачать проект':path.split('/').pop())).join('')}</div>`:''}
      <div class="markdown" data-file="how">Загружаем инструкцию…</div>
    </section>`
}
export function detail(m,back){
  const c=db.course.get(m.courseId), externalLink=m.demo.type==='external'
  return `<div class="detail">${crumbs([[c.title,courseUrl(c)],['Каталог',back]])}
    <div class="type">${esc(types[m.type]||m.type)}${strong(m)?' · Для сильных учеников':''}</div>
    <h1>${esc(m.title)}</h1>
    ${externalLink||m.guide?'':`<p class="desc">${esc(m.description)}</p>`}
    <div class="info">${icon('ChartNoAxesColumn')}${levels[m.difficulty]} ${icon('Clock')}≈ ${m.duration.minutes} мин</div>
    <div class="knowledge"><p><b>Тема</b> <a href="${catalog({course:c.id,lesson:m.earliestLessonId})}">${topic(m)}</a></p>
    <p><b>Нужные знания</b> ${esc(m.prerequisites.join(', '))}</p></div>
    ${externalLink?external(m):m.demo.type==='standalone'?standaloneLab(m):authored(m)}
    <section class="rights"><h2>Источник и права</h2>
      <a target="_blank" rel="noopener noreferrer" href="${esc(m.source.url)}">${externalLink&&m.demo.launchMode!=='on-page-guide'?'Оригинальный ресурс':'Источник идеи'} · ${esc(new URL(m.source.url).hostname)} ${icon('ExternalLink',15)}</a>
      ${m.license.attribution?`<p>${esc(m.license.attribution)}</p>`:''}
      ${[m.license.path,m.license.mediaLicensePath].map((path,i)=>path?`<div class="markdown" data-file="rights${i}"></div>`:'').join('')}
    </section>
    <a class="link back" href="${esc(back)}">${icon('ArrowLeft')}Вернуться в каталог</a>
    <div role="status" class="visually-hidden" id="notice"></div></div>`
}

export function bindDetail(m,auto){
  const container=document.querySelector('.detail')
  bindEditorLab(container)
  bindMergeLab(container)
  bindTableLab(container)
  bindDesignLab(container)
  bindImageLab(container)
  bindFileLab(container)
  bindLevelLab(container)
  bindPrototypeLab(container)
  const controller=new AbortController()
  const cleanup=approved[m.id]?mount(m,auto):null
  const sources=new Map()
  async function show(key,path,code=false){
    if(!path)return
    const el=container.querySelector('[data-file="'+key+'"]')
    if(!el)return
    const btn=container.querySelector('[data-copy="'+key+'"]')
    if(btn)btn.disabled=true
    try{
      const [res,renderer]=await Promise.all([fetch(path,{signal:controller.signal}),import('./render.js')])
      if(!res.ok) throw Error()
      const text=await res.text()
      sources.set(key,text)
      if(code) el.innerHTML=renderer.highlight(text,path)
      else el.innerHTML=renderer.markdown(text)
      if(btn)btn.disabled=false
    }catch{el.textContent='Не удалось загрузить файл. Обновите страницу.'}
  }
  show('task',m.taskPath)
  show('how',m.instructionsPath)
  show('rights0',m.license.path)
  show('rights1',m.license.mediaLicensePath)
  container.querySelector('#solution')?.addEventListener('toggle',()=>{
    m.solutionPaths.forEach((path,i)=>show('code'+i,path,true))
  },{once:true})
  container.addEventListener('click',async e=>{
    const btn=e.target.closest('button')
    if(!btn)return
    if(btn.id==='animate'){
      const img=btn.nextElementSibling
      img.src=img.dataset.src
      img.hidden=false
      btn.remove()
    }
    if(btn.id==='print')window.print()
    if(btn.dataset.copy){
      const original=btn.innerHTML
      btn.disabled=true
      try{
        await navigator.clipboard.writeText(sources.get(btn.dataset.copy))
        btn.innerHTML=icon('Check')+'Скопировано'
      }catch{
        btn.textContent='Выделено · Ctrl+C'
        const range=document.createRange()
        range.selectNodeContents(container.querySelector('[data-file="'+btn.dataset.copy+'"]'))
        const selection=window.getSelection()
        selection.removeAllRanges()
        selection.addRange(range)
      }
      container.querySelector('#notice').textContent=btn.textContent
      setTimeout(()=>{btn.disabled=false;btn.innerHTML=original},2000)
    }
  })
  return ()=>{controller.abort();cleanup?.()}
}

