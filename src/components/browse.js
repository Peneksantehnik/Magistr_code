import {categoriesFolderUrl, courseFolderUrl} from '../sheet.js'
import {lessonUrl,sheetActions} from './lesson.js'
import {db,filter,levels,times,types,approved} from '../model.js'
import {esc,icon,count,search,catalog,crumbs,address,courseUrl,topic} from './ui.js'

const art=c=>`<div class="art" aria-hidden="true">${c.icon?`<img src="${esc(c.icon)}" alt="">`:icon('BookOpen',62)}</div>`
const courseSymbols={python:'Braces','pc-user':'Monitor','web-development':'Terminal',design:'Palette','game-development':'Gamepad2','unity-development':'Puzzle',robotics:'Bot'}
export function home(){
  const shortcuts=[['tasks','Задания с решениями'],['run','Запуск в браузере'],['strong','Для сильных учеников']]
  return `<div class="home library-home">
    <section class="library-hero" aria-labelledby="library-heading">
      <div><p class="library-kicker">Библиотека преподавателя</p>
        <h1 id="library-heading">Материалы<br><span>к урокам.</span></h1>
        <p class="hero-description">Практика, готовые решения и проекты по курсам «Магистра Кода».</p>
        ${search('', '', false, 'Найти урок или материал')}
      </div>
      <svg class="library-book" viewBox="0 0 550 365" role="img" aria-label="Раскрытая книга с вкладками заданий, решений и проектов">
<defs><pattern id="book-gridlines" width="23" height="23" patternUnits="userSpaceOnUse"><path d="M23 0H0v23" fill="none" stroke="#d6d4cd"/></pattern><pattern id="book-tint" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".55" fill="#1751d0"/></pattern></defs>
<rect x="25" y="28" width="496" height="309" rx="9" fill="url(#book-gridlines)" opacity=".69"/>
<path d="M32 52V29h23m438 0h24v23M32 314v23h24m437 0h24v-23" stroke="#98958f" fill="none"/>
<path d="M64 285L92 93l54 17 38 186Z" fill="#1c2130"/>
<path d="M70 273l27-167 185 15 185-39 31 169-206 74Z" fill="#1c2130"/>
<path d="M82 270l25-155 172 26 184-50 26 153-199 69Z" fill="#b7c5e7"/>
<path d="M91 247l24-153c57-16 121 6 165 43l10 162c-63-35-133-62-199-52Z" fill="#fffefa" stroke="#1c2130" stroke-width="2.3"/>
<path d="M280 137c43-48 118-70 174-63l26 156c-72 3-143 31-190 69Z" fill="#e0e9ff" stroke="#1c2130" stroke-width="2.3"/>
<path d="M289 151c42-38 104-58 152-57l18 112c-54 10-116 35-165 73Z" fill="url(#book-tint)" opacity=".17"/>
<path d="M137 127c37-2 76 11 112 35m-118-12c37 1 73 12 112 34m-116-11c24-1 57 7 81 19m-84 4c33 1 66 12 116 34" stroke="#a2b5df" stroke-width="2" fill="none"/>
<g transform="rotate(-17 373 186)" font-family="monospace" font-size="77" font-weight="bold" fill="#1751d0"><text x="320" y="207">{ }</text></g>
<g font-family="monospace" font-size="12" font-weight="bold">
<rect x="342" y="65" width="104" height="27" rx="3" fill="#1c2130" transform="rotate(-9 342 65)"/><text x="352" y="79" fill="white" transform="rotate(-9 352 79)">02 РЕШЕНИЯ</text>
<rect x="102" y="74" width="112" height="29" rx="3" fill="#1751d0" transform="rotate(5 102 74)"/><text x="111" y="92" fill="white" transform="rotate(5 111 92)">01 ЗАДАНИЯ</text>
<rect x="419" y="249" width="106" height="28" rx="3" fill="#1751d0" transform="rotate(-13 419 249)"/><text x="431" y="265" fill="white" transform="rotate(-13 431 265)">03 ПРОЕКТЫ</text>
</g>
<path d="M60 174v17m-8-8h16m434-50v19m-9-10h18M341 314v14m-7-7h14" stroke="#1751d0" stroke-width="2" fill="none"/>
</svg>
    </section>
    <div class="library-shelf">
      <section aria-labelledby="library-courses"><h2 id="library-courses">Курсы</h2>
        ${db.courses.map(c=>`<article class="library-course">
          <span class="library-course-symbol">${icon(courseSymbols[c.id]||'BookOpen',29)}</span>
          <div><h3>${esc(c.title)}</h3><p>${esc(c.description)}</p></div>
          <a class="library-open stretch" href="${esc(courseUrl(c))}"><span class="visually-hidden">Открыть курс ${esc(c.title)}</span>${icon('ArrowUpRight',22)}</a>
        </article>`).join('')}
      </section>
      <section aria-labelledby="library-quick"><h2 id="library-quick">Быстрый доступ</h2>
        <div class="library-shortcuts">${shortcuts.map(([key,label],i)=>{
          const params={[key]:'1'}, n=filter(params).length
          return n?`<a href="${catalog(params)}"><span class="library-index">${String(i+1).padStart(2,'0')}</span><span>${label}</span>${icon('ArrowUpRight',17)}</a>`:''
        }).join('')}</div>
      </section>
    </div>
  </div>`
}

const symbols=['Gamepad2','Dumbbell','FolderOpen','Puzzle','Palette','Terminal','Braces','Trophy','FlaskConical','Cpu','Bot','Telescope']
export function course(c,byCategory){
  const options={course:c.id}, strong={...options,strong:'1'}
  const url=courseUrl(c)
  const lessons=db.lessonPages.filter(r=>r.courseId===c.id)
  const cats=db.categories.filter(r=>r.courseId===c.id)
  const hasMaterials=filter(options).length>0
  const folder=courseFolderUrl(c)
  const folderLink=folder?`<a class="btn" href="${esc(folder)}" target="_blank" rel="noopener noreferrer">${icon('FolderOpen',17)}Открыть папку на Диске</a>`:''
  if(!lessons.length&&!cats.length&&!hasMaterials)return `${crumbs([[c.title]])}
    <section class="course-head">${art(c)}<div>
    <h1>${esc(c.title)}</h1><p>${esc(c.description)}</p></div></section>
    ${folder?`<div class="actions routes">${folderLink}</div>`:''}
    <div class="panel empty course-empty"><h3>Материалы готовятся</h3><p>Материалы этого курса ещё не опубликованы.</p></div>`
  function link(item,i){
    const href=byCategory?catalog({...options,category:item.id}):lessonUrl(c,item)
    const pack=!byCategory&&c.id==='pc-user'?db.lessonPacks[item.id]:null
    const embedded=(pack?.tasks?.exercises?.length??0)+(pack?.extra?.exercises?.length??0)+(pack?.projects?.length??0)
    const n=c.id==='pc-user'&&!byCategory&&embedded?embedded:(item.count??0)
    return `<a class="entry panel" href="${esc(href)}">
      <span class="tile">${byCategory?icon(symbols[i]||'Tags',20):esc(item.displayNumber)||icon('BookOpen')}</span>
      <span>${esc(item.title)}</span><small>${n}</small>${icon('ChevronRight',16)}</a>`
  }
  const group=list=>`<div class="topics">${list.map(link).join('')}</div>`
  return `${crumbs([[c.title]])}
    <section class="course-head">${art(c)}<div>
    <h1>${esc(c.title)}</h1><p>${esc(c.description)}</p></div>
    <span class="amount">${icon('Layers')}${count(filter(options).length)}</span></section>
    ${search('',c.id)}
    <div class="actions routes">
      <a class="btn" href="${catalog(options)}">${icon('LayoutGrid')}Все материалы</a>
      ${folderLink}
      ${filter(strong).length?`<a class="btn" href="${catalog(strong)}">${icon('Zap')}Для сильных учеников</a>`:''}
    </div>
    <nav class="tabs" aria-label="Раздел курса">
      <a href="${url}" ${!byCategory?'aria-current="page"':''}>${icon('List')}По урокам</a>
      <a href="${url}/categories" ${byCategory?'aria-current="page"':''}>${icon('Tags')}По категориям</a>
    </nav>
    ${c.id==='pc-user'&&db.sheetError?'<p class="sheet-notice" role="status">Google Диск отвечает медленно. Показана последняя загруженная программа. <button class="link" data-retry-sheet>Повторить</button></p>':''}
    ${byCategory?group(cats):group(lessons)}`
}
function card(m){
  if(m.sheet)return `<article class="panel item sheet-card"><div class="type">${esc(m.tags[0])}</div>
    <h3>${esc(m.title)}</h3><div class="topic">${icon('BookOpen',16)}${topic(m)}</div>
    <div class="actions sheet-actions">${sheetActions(m)}</div></article>`
  if(m.guide)return `<article class="panel item resource-card">
    <div class="type">${esc(types[m.type]||m.type)}</div>
    <h3><a href="${address(m)}">${esc(m.title)}</a></h3>
    <p class="resource-summary">${esc(m.guide.result)}</p>
    <div class="topic">${icon('BookOpen',16)}${topic(m)}</div>
    <a class="view" href="${address(m)}">${icon('ArrowRight',16)}Открыть карточку</a>
  </article>`
  const pr=m.preview
  const label=approved[m.id]?'Запустить демо':m.taskPath?'Посмотреть результат':'Открыть материал'
  const img=pr.type==='image'&&(!pr.path.endsWith('.gif')||!matchMedia('(prefers-reduced-motion: reduce)').matches)
  const text=pr.type==='text'&&![m.description,m.expectedResult].includes(pr.text)
  return `<article class="panel item">
    <div class="type">${esc(types[m.type]||m.type)}${m.demo.type==='external'?icon('ArrowUpRight',16):''}</div>
    ${img?`<img class="thumb" loading="lazy" src="${esc(pr.path)}" alt="${esc(pr.alt)}">`:''}
    <h3><a class="stretch" href="${address(m)}">${esc(m.title)}</a></h3>
    <p>${esc(m.description)}</p>
    ${text?`<div class="sample">${esc(pr.text.split('\n').slice(0,2).join('\n'))}</div>`:''}
    <div class="topic">${icon('BookOpen',16)}${topic(m)}</div>
    <div class="info">${icon('ChartNoAxesColumn',16)}${levels[m.difficulty]} ${icon('Clock',16)}≈ ${m.duration.minutes} мин</div>
    <a class="view" href="${address(m)}" ${approved[m.id]?'data-start="1"':''}>
      ${icon(approved[m.id]?'Play':pr.type==='audio'?'AudioLines':pr.type==='image'?'Image':'ArrowRight',16)}${label}</a>
  </article>`
}
function select(name,title,options,current){
  return `<label><span>${title}</span><select name="${name}"><option value="">${name==='level'?'Любая':name==='time'?'Любое':'Все'}</option>
    ${options.map(([key,value])=>`<option value="${esc(key)}" ${String(key)===current?'selected':''}>${esc(value)}</option>`).join('')}</select></label>`
}
export function controls(p,expanded){
  const related=rows=>rows.filter(x=>!p.course||x.courseId===p.course).map(x=>[x.id,
    [!p.course&&db.courses.length>1?db.course.get(x.courseId).title:'',x.displayNumber,x.title,x.status==='provisional'?'(предв.)':''].filter(Boolean).join(' · ')])
  const check=(key,title)=>`<label><input type="checkbox" name="${key}" value="1" ${p[key]?'checked':''}>${title}</label>`
  return `<div class="selects">
    ${select('course','Курс',db.courses.map(c=>[c.id,c.title]),p.course)}
    ${select('lesson','Урок',related(db.lessons),p.lesson)}
    ${select('category','Категория',related(db.categories),p.category)}
    ${select('level','Сложность',levels.map((t,i)=>[i,t]).slice(1),p.level)}
    ${select('time','Время',Object.entries(times).filter(([k])=>db.items.some(m=>m.duration?.bucket===k)),p.time)}
    </div><div class="checks">
      ${check('tasks','Задания с решениями')}${check('run','Запуск в браузере')}${check('strong','Для сильных учеников')}
      <button type="button" class="link" id="more" aria-expanded="${!!expanded}" aria-controls="extra">${icon('SlidersHorizontal',16)}Ещё фильтры</button>
      <a class="link" href="#/catalog">${icon('RotateCcw',16)}Сбросить</a>
    </div>
    <div id="extra" class="selects" ${expanded?'':'hidden'}>
      ${select('type','Тип материала',[...new Set(db.items.map(m=>m.type))].map(t=>[t,types[t]||t]),p.type)}
      ${select('install','Установка для полной версии',[['false','Без установки'],['true','Нужна установка']],p.install)}
    </div>`
}
export function results(p){
  const found=filter(p)
  return `<h2 aria-live="polite">${count(found.length)}</h2>${found.length?
    `<div class="grid">${found.map(card).join('')}</div>`:
    `<div class="panel empty"><h3>Ничего не найдено</h3><p>Попробуйте другой запрос или уберите часть фильтров.</p><a href="#/catalog" class="btn">Сбросить фильтры и поиск</a></div>`}`
}
export function listing(p){
  const c=db.course.get(p.course)
  return `${crumbs([...(c?[[c.title,courseUrl(c)]]:[]),['Каталог']])}
    <h1 id="heading">${p.q?'Результаты поиска':'Каталог материалов'}</h1>
    ${!c||c.id==='python'?`<p><a class="btn" href="${categoriesFolderUrl}" target="_blank" rel="noopener noreferrer">Папки доп. материалов</a></p>`:''}
    ${search(p.q,'',true)}
    <form class="panel filters">${controls(p,p.type||p.install)}</form>
    <section id="results">${results(p)}</section>`
}

