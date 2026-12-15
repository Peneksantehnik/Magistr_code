import {approved,db,lessonName,strong} from '../model.js'
import {sections,editUrl,folderUrl,rootFolderUrl} from '../sheet.js'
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
  const current=groups.find(({key})=>key===active)||groups[0]
  const folder=folderUrl(course,lesson)
  return `${crumbs([[course.title,courseUrl(course)],[lessonName(lesson)]])}
    <h1>${esc(lessonName(lesson))}</h1>
    ${folder?`<div class="actions sheet-tools">${link(editUrl,'Добавить материал','FileText')}${link(folder,'Папка урока','FolderOpen')}</div>`:
      course.id==='python'?`<div class="actions sheet-tools">${link(editUrl,'Добавить материал','FileText')}${link(rootFolderUrl,'Google Диск','FolderOpen')}</div>`:''}
    ${db.sheetError?`<p class="sheet-notice" role="status">Не удалось загрузить Google Таблицу. Материалы сайта по-прежнему доступны. <button class="link" data-retry-sheet>Повторить</button></p>`:''}
    ${current?`<nav class="tabs sheet-tabs" aria-label="Материалы урока">${groups.map(({key,name})=>
      `<a href="${esc(lessonUrl(course,lesson,key))}" ${key===current.key?'aria-current="page"':''}>${name}</a>`).join('')}</nav>
      ${current.pack?.html||''}
      ${current.rows.length?`<ul class="panel sheet-list" aria-label="${esc(current.name)}">${current.rows.map(entry).join('')}</ul>`:''}`:
      '<p class="sheet-notice">В этом уроке пока нет материалов.</p>'}`
}
