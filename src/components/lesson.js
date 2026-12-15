import {approved,db,lessonName,strong} from '../model.js'
import {sections,findsName,editUrl,folderUrl,rootFolderUrl} from '../sheet.js'
import {createLessonPack} from './lesson-pack.js'
import {address,courseUrl,crumbs,download,esc,icon} from './ui.js'

export const lessonUrl=(course,lesson,section='')=>
  courseUrl(course)+'/lesson/'+encodeURIComponent(lesson.id)+(section?'?section='+section:'')

const link=(href,label,i='ArrowUpRight')=>
  `<a class="btn" href="${esc(href)}" target="_blank" rel="noopener noreferrer">${icon(i,16)}${esc(label)}</a>`
export function sheetActions(m){
  return link(m.sheet.href,'Открыть материал')+
    (m.sheet.solution?link(m.sheet.solution,'Открыть решение'):'')
}

function sectionOf(m){
  if(m.sheet)return m.sheet.section
  if(['educational-game','trainer','simulation','interactive','external-guide'].includes(m.type))return 'resources'
  if(m.type==='mini-project'||m.type==='expandable-project')return 'projects'
  if(m.taskPath)return strong(m)?'extra':'tasks'
  return 'resources'
}

function entry(m){
  const archive=m.downloadFiles?.find(path=>path.endsWith('.zip'))
  const assets=m.sheet?sheetActions(m):
    (m.taskPath?download(m.taskPath,'Скачать задание'):'')+
    (archive?download(archive,'Скачать проект'):
      m.solutionPaths?.length===1?download(m.solutionPaths[0],'Скачать решение'):'')+
    (approved[m.id]?`<a class="btn" href="${address(m)}" data-start="1">${icon('Play',16)}Запустить демо</a>`:
      m.demo.type==='external'?link(m.demo.url,'Открыть ресурс'):'')
  return `<li><strong>${m.sheet?esc(m.title):`<a href="${address(m)}">${esc(m.title)}</a>`}</strong>
    ${assets?`<div class="actions sheet-actions">${assets}</div>`:''}</li>`
}

export function lessonPage(course,lesson,active){
  const items=db.items.filter(m=>m.lessonIds.includes(lesson.id))
  const groups=Object.entries(sections).map(([key,name])=>{
    const pack=createLessonPack(db.lessonPacks,lesson.id,key)
    const rows=items.filter(m=>sectionOf(m)===key&&!pack?.hides(m))
    return {key,name,rows,pack}
  }).filter(({rows,pack})=>rows.length||pack?.html)
  const practice=groups.filter(({key})=>key!=='resources')
  const finds=groups.find(({key})=>key==='resources')
  const projectsOnly=groups.length===1&&practice[0]?.key==='projects'
  const tabs=[...(practice.length?[['practice','Практика']]:[]),...(finds?[['resources',findsName]]:[])]
  const current=(active==='resources'&&finds)?'resources':practice.length?'practice':finds?'resources':null
  const groupContent=({name,rows,pack})=>(pack?.html||'')+
    (rows.length?`<ul class="panel sheet-list" aria-label="${esc(name)}">${rows.map(entry).join('')}</ul>`:'')
  const folder=folderUrl(course,lesson)
  return `${crumbs([[course.title,courseUrl(course)],[lessonName(lesson)]])}
    <h1>${esc(lessonName(lesson))}</h1>
    ${folder?`<div class="actions sheet-tools">${link(editUrl,'Добавить материал','FileText')}${link(folder,'Папка урока','FolderOpen')}</div>`:
      course.id==='python'?`<div class="actions sheet-tools">${link(editUrl,'Добавить материал','FileText')}${link(rootFolderUrl,'Google Диск','FolderOpen')}</div>`:''}
    ${db.sheetError?`<p class="sheet-notice" role="status">Не удалось загрузить Google Таблицу. Материалы сайта по-прежнему доступны. <button class="link" data-retry-sheet>Повторить</button></p>`:''}
    ${projectsOnly?`<h2>Проекты</h2>${groupContent(practice[0])}`:current?`<nav class="tabs sheet-tabs" aria-label="Материалы урока">${tabs.map(([key,name])=>
      `<a href="${esc(lessonUrl(course,lesson,key))}" ${key===current?'aria-current="page"':''}>${name}</a>`).join('')}</nav>
      ${current==='practice'?practice.map(group=>`<details class="practice-group panel" data-lesson-disclosure="group-${group.key}" ${group.key===active?'open':''}>
        <summary><span>${esc(group.name)}</span>${icon('ChevronDown',18)}</summary>
        <div class="practice-group-content">${groupContent(group)}</div>
      </details>`).join(''):groupContent({...finds,name:findsName})}`:
      '<p class="sheet-notice">В этом уроке пока нет материалов.</p>'}`
}
