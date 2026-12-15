import {db,filter,practice,lessonName,levels,times,types,statuses,approved} from '../model.js'
import {esc,icon,badge,count,search,catalog,crumbs,address,courseUrl,topic,taskCount,lessonUrl} from './ui.js'

const total=(m,t)=>[m?count(m):'',t?taskCount(t):''].filter(Boolean).join(' · ')
const amount=p=>total(filter(p).length,practice(p).length)
const art=c=>`<div class="art" aria-hidden="true">${c.icon?`<img src="${esc(c.icon)}" alt="">`:icon('BookOpen',62)}</div>`
export function home(){
  const shortcuts=[['tasks','Задания с решениями','FileText'],['run','Запуск в браузере','Play'],['strong','Для сильных учеников','Zap']]
  return `<div class="home">
    <h1>Библиотека материалов</h1>
    <p class="lead">Дополнительные задания и ресурсы для преподавателей</p>
    ${search()}
    <section><h2>Доступные курсы</h2>
      ${db.courses.map(c=>`<article class="course-card panel" style="--accent:${c.accent||'#376BA5'}">
      ${art(c)}
      <div><h3>${esc(c.title)} ${badge(c)}</h3>
      <p>${esc(c.description)}</p>
      <div class="amount">${icon('Layers',17)}${amount({course:c.id})}</div></div>
      <a class="btn primary stretch" href="${courseUrl(c)}">Открыть курс ${icon('ArrowRight')}</a></article>`).join('')}
    </section>
    <section><h2>Быстрый доступ</h2>
    <div class="quick">${shortcuts.map(([key,label,i])=>{
      const params={[key]:'1'}, n=amount(params)
      return n?`<a class="panel ${key}" href="${catalog(params)}"><span class="tile">${icon(i,22)}</span><span>${label}<small>${n}</small></span>${icon('ChevronRight')}</a>`:''
    }).join('')}</div></section></div>`
}

const symbols=['Gamepad2','Dumbbell','FolderOpen','Puzzle','Palette','Terminal','Braces','Trophy','FlaskConical','Cpu','Bot','Telescope']
export function course(c,byCategory){
  const options={course:c.id}, strong={...options,strong:'1'}
  const url=courseUrl(c)
  function link(item,i){
    const param=byCategory?'category':'lesson'
    return `<a class="entry panel" href="${byCategory?catalog({...options,[param]:item.id}):lessonUrl(item)}">
      <span class="tile">${byCategory?icon(symbols[i]||'Tags',20):esc(item.displayNumber)||icon('BookOpen')}</span>
      <span>${esc(item.title)}</span><small>${item.tasks?.length?taskCount(item.tasks.length):item.count}</small>${icon('ChevronRight',16)}</a>`
  }
  const group=list=>`<div class="topics">${list.map(link).join('')}</div>`
  return `${crumbs([[c.title]])}
    <section class="course-head">${art(c)}<div>
    <h1>${esc(c.title)} ${badge(c)}</h1><p>${esc(c.description)}</p></div>
    <span class="amount">${icon('Layers')}${amount(options)}</span></section>
    ${search('',c.id)}
    <div class="actions routes">
      <a class="btn" href="${catalog(options)}">${icon('LayoutGrid')}Все материалы</a>
      ${amount(strong)?`<a class="btn" href="${catalog(strong)}">${icon('Zap')}Для сильных учеников</a>`:''}
    </div>
    <nav class="tabs" aria-label="Раздел курса">
      <a href="${url}" ${!byCategory?'aria-current="page"':''}>${icon('List')}По урокам</a>
      <a href="${url}/categories" ${byCategory?'aria-current="page"':''}>${icon('Tags')}По категориям</a>
    </nav>
    ${byCategory?group(db.categories.filter(r=>r.courseId===c.id)):
    Object.entries(statuses).map(([status,title])=>{
      const rows=db.lessons.filter(r=>r.courseId===c.id&&r.status===status)
      return rows.length?`<section class="topic-group">${status!=='enrichment'?`<h2>${title}</h2>`:''}${group(rows)}</section>`:''
    }).join('')}`
}
export function card(m){
  const pr=m.preview
  const label=approved[m.id]?'Запустить демо':m.taskPath?'Посмотреть результат':'Открыть материал'
  const img=pr.type==='image'&&(!pr.path.endsWith('.gif')||!matchMedia('(prefers-reduced-motion: reduce)').matches)
  const text=pr.type==='text'&&m.taskPath&&![m.description,m.expectedResult].includes(pr.text)
  return `<article class="panel item">
    <div class="type">${m.demo.type==='external'?'Внешний ресурс · ':''}${esc(types[m.type]||m.type)}${m.demo.type==='external'?icon('ArrowUpRight',16):''}</div>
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
    ${select('scope','Раздел',[['practice','Вся практика'],['ordinary','Обычная практика'],['strong','Практика для сильных'],['materials','Доп. материалы'],['projects','Мини-проекты'],['external','Внешние ресурсы']],p.scope)}
    ${select('course','Курс',db.courses.map(c=>[c.id,c.title]),p.course)}
    ${select('lesson','Урок',related(db.lessons),p.lesson)}
    ${select('category','Категория',related(db.categories),p.category)}
    ${select('level','Сложность',levels.map((t,i)=>[i,t]).slice(1),p.level)}
    ${select('time','Время',Object.entries(times).filter(([k])=>k==='up-to-5'||db.items.some(m=>m.duration.bucket===k)),p.time)}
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
function matches(tasks,query){
  if(!tasks.length)return ''
  const groups=db.lessons.map(l=>[l,tasks.filter(t=>t.lessonId===l.id)]).filter(([,rows])=>rows.length)
  return `<details class="panel matches" ${query||tasks.length<=10?'open':''}>
    <summary>${icon('List')}Практика по урокам · ${taskCount(tasks.length)}${icon('ChevronDown')}</summary>
    ${groups.map(([l,rows])=>`<details ${tasks.length<=10||groups.length===1?'open':''}>
      <summary>${esc(lessonName(l))}${l.status==='provisional'?' (предварительно)':''} <small>${rows.length}</small>${icon('ChevronDown')}</summary>
      ${rows.map(t=>`<a href="${lessonUrl(l,t.id)}"><span>${esc(t.title)}</span><small>${esc(t.levelName)} · ${t.minutes} мин</small></a>`).join('')}
    </details>`).join('')}
  </details>`
}
export function results(p){
  const found=filter(p),tasks=practice(p)
  return `<h2 aria-live="polite">${total(found.length,tasks.length)||'0 материалов'}</h2>${matches(tasks,p.q||p.scope)}
  ${found.length?`<div class="grid">${found.map(card).join('')}</div>`:tasks.length?'':
    `<div class="panel empty"><h3>Ничего не найдено</h3><p>Попробуйте другой запрос или уберите часть фильтров.</p><a href="#/catalog" class="btn">Сбросить фильтры и поиск</a></div>`}`
}
export function listing(p){
  const c=db.course.get(p.course)
  return `${crumbs([...(c?[[c.title,courseUrl(c)]]:[]),['Каталог']])}
    <h1 id="heading">${p.q?'Результаты поиска':'Каталог материалов'}</h1>
    ${search(p.q,'',true)}
    <form class="panel filters">${controls(p,p.type||p.install)}</form>
    <section id="results">${results(p)}</section>`
}

