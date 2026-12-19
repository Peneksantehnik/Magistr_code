import config from './sheet-config.json' with {type:'json'}
import {resourceTypes} from './resource-slots.js'
import resourceGuides from './resource-guides.json' with {type:'json'}

export const sections = {
  tasks:'Задания', extra:'Доп. задания', projects:'Проекты', resources:'Ресурсы'
}
export const editUrl = config.edit
const normalize = s => String(s ?? '').normalize('NFKC').toLowerCase().replaceAll('ё','е')
  .replace(/[‐‑‒–—−]/g,'-').replace(/\s+/gu,' ').trim()
const number = s => normalize(s).replace(/^№\s*/,'').replace(/\s*([-.,])\s*/g,'$1')
  .replace(/(\d),(\d)/g,'$1.$2').replace(/\b0+(?=\d)/g,'').replace(/\.$/,'')
export const folderUrl = (course,lesson) => {
  if(lesson.driveFolder)return lesson.driveFolder
  const id = config.folders[course.id]?.[lesson.displayNumber ? number(lesson.displayNumber) : 'beyond']
  return id ? 'https://drive.google.com/drive/folders/'+id : ''
}
export const rootFolderUrl = 'https://drive.google.com/drive/folders/'+config.root
export const courseFolderUrl = course => {
  const id = config.courseFolders?.[course?.id]
  return id ? 'https://drive.google.com/drive/folders/'+id : ''
}
export const categoriesFolderUrl = 'https://drive.google.com/drive/folders/15nxI_RZxEGbPwds9Cy-xjHfzm-_aR-61'
export const findsName='Доп. материалы'
export const managedResourceIds=new Set(config.managedResourceIds??[])
const resourceHeader=normalize('Данные ресурса')
const headers = ['Курс','Урок','Раздел','Название','Ссылка на материал','Ссылка на решение'].map(normalize)

// CSV supports Google Sheets' quoted commas, escaped quotes, CRLF and line breaks in cells.
export function parseCSV(text) {
  const rows=[]
  let row=[], cell='', quoted=false, closed=false, invalid=false
  const finishCell=()=>{row.push(cell);cell='';closed=false}
  const finishRow=()=>{finishCell();if(!invalid)rows.push(row);row=[];invalid=false}
  text=text.replace(/^\uFEFF/,'')
  for(let i=0;i<text.length;i++){
    const ch=text[i]
    if(quoted){
      if(ch==='"' && text[i+1]==='"'){cell+='"';i++}
      else if(ch==='"'){quoted=false;closed=true}
      else cell+=ch
    }else if(ch===',')finishCell()
    else if(ch==='\n'||ch==='\r'){
      if(ch==='\r'&&text[i+1]==='\n')i++
      finishRow()
    }else if(ch==='"'&&!cell&&!closed)quoted=true
    else if(closed || ch==='"')invalid=true
    else cell+=ch
  }
  if(!quoted&&(row.length||cell||closed))finishRow()
  return rows
}

function safeUrl(s){
  if(typeof s!=='string'||!/^https?:\/\//i.test(s)||/[\x00-\x20\x7f]/.test(s)) return ''
  try{
    const url=new URL(s)
    return url.username||url.password?'':url.href
  }catch{return ''}
}

function lessonFor(value,lessons){
  const n=number(value)
  const exact=lessons.filter(l=>n===normalize(l.id)||n===normalize(l.title)||
    (l.displayNumber&&number(l.displayNumber)===n))
  if(exact.length===1)return exact[0]
  if(exact.length>1)return
  const aliases=lessons.filter(l=>l.driveAliases?.includes(n))
  if(aliases.length===1)return aliases[0]
  if(aliases.length>1)return
  const headed=n.match(/^(\d+(?:\.\d+|[-]\d+)?)\s*\.?\s+(?=\p{L})/u)
  if(headed)return lessonFor(headed[1],lessons)
  if(!/^\d+$/.test(n))return
  const ranges=lessons.filter(l=>{
    const range=number(l.displayNumber).match(/^(\d+)-(\d+)$/)
    return range&&+range[1]<=+n&&+n<=+range[2]
  })
  if(ranges.length===1)return ranges[0]
}

const safeText=(v,limit)=>typeof v==='string'&&v.length<=limit&&!/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/.test(v)
const validStrings=(v,count,length)=>Array.isArray(v)&&v.length<=count&&v.every(s=>safeText(s,length))
const durationBuckets=new Set(['up-to-5','5-15','15-30','30-60','one-lesson','multi-lesson'])
const audiences=new Set(['strong','beginner','standard'])
function resourceCard(value,c,base,categorySet){
  if(!base||!resourceTypes.has(value.type)||value.type!==base.type||value.slug!==base.slug||
     value.courseId!==c.id||base.courseId!==c.id||!safeText(value.title,250)||!value.title.trim()||
     !safeText(value.description,4000))return
  const source=safeUrl(value.source?.url)
  if(!source)return
  const {order,...runtime}=base
  const dur=value.duration
  if(!dur||!durationBuckets.has(dur.bucket)||!Number.isInteger(dur.minutes)||dur.minutes<1||dur.minutes>600||
     !Number.isInteger(value.difficulty)||value.difficulty<1||value.difficulty>5||
     !validStrings(value.audience,3,12)||!value.audience.every(a=>audiences.has(a)))return
  const m={...runtime,title:value.title.trim(),description:value.description,source:{...base.source,url:source},lessonIds:[],
    earliestLessonId:typeof value.earliestLessonId==='string'?value.earliestLessonId:'',
    duration:{bucket:dur.bucket,minutes:dur.minutes,estimated:Boolean(dur.estimated)},
    difficulty:value.difficulty,audience:value.audience,installRequired:Boolean(value.installRequired),
    tags:[],prerequisites:[],categoryIds:[]}
  if(safeText(value.license?.attribution,600))m.license={...base.license,attribution:value.license.attribution}
  for(const key of ['restrictions','prerequisites','tags']){
    if(value[key]!==undefined){
      if(!validStrings(value[key],30,450))return
      m[key]=value[key]
    }
  }
  if(value.categoryIds!==undefined){
    if(!validStrings(value.categoryIds,30,80)||value.categoryIds.some(id=>!categorySet.has(id)))return
    m.categoryIds=[...new Set(value.categoryIds)]
  }
  if(value.expectedResult!==undefined){
    if(!safeText(value.expectedResult,4000))return
    m.expectedResult=value.expectedResult
  }
  if(base.preview?.path){
    m.preview={...base.preview,alt:safeText(value.preview?.alt,250)?value.preview.alt:m.title}
  }else{
    m.preview={type:'text',text:value.preview?.type==='text'&&safeText(value.preview.text,4000)?value.preview.text:m.description}
  }
  // Never take a path, archive, markdown, code, license, or runnable demo from the public sheet.
  if(base.demo.type==='external'){
    const url=safeUrl(value.demo?.url)
    if(value.demo?.type!=='external'||!url)return
    m.demo={...base.demo,url}
  }
  // Editorial guidance only enriches a published Drive row. It cannot create a card.
  // An intentional change of title, instructions, or source in Drive supersedes the bundled guide.
  const guide=resourceGuides[m.id]
  if(guide?.originalSource===source&&guide.originalTitle===m.title&&guide.originalDescription===m.description){
    m.guide=guide
    m.title=guide.title
    m.expectedResult=guide.result
    if(guide.correctedSource&&m.demo.type==='external'){
      m.source.url=guide.correctedSource
      if(m.demo.url===source)m.demo.url=guide.correctedSource
    }
  }
  return m
}

// Folder records carry no material or executable content. Ignore malformed or ambiguous numbers.
export function withDriveLessons(text,courses,base){
  const [header,...lines]=parseCSV(text).filter(r=>r.some(v=>v.trim()))
  const cols=headers.map(h=>header?.findIndex(v=>normalize(v)===h)??-1)
  if(cols.some(i=>i<0))return base
  const byName=new Map(courses.map(c=>[normalize(c.title),c]))
  const candidates=new Map(), duplicates=new Set(), folders=new Set()
  for(const row of lines){
    const [course,raw,section,title,href,solution]=cols.map(i=>(row[i]??'').trim())
    if(section!=='Папка урока'||solution)continue
    const c=byName.get(normalize(course)), n=number(raw)
    const folder=href.match(/^https:\/\/drive\.google\.com\/drive\/folders\/([A-Za-z0-9_-]{15,100})(?:\?resourcekey=[A-Za-z0-9_-]{1,200})?$/)
    if(!c||!/^\d{1,4}(?:[.-]\d{1,4})?$/.test(n)||!folder||!title||!safeText(title,250)||/[\r\n\t]/.test(title))continue
    const key=c.id+':'+n
    const item={c,n,title,href,folderId:folder[1]}
    if(candidates.has(key)||folders.has(folder[1])){
      duplicates.add(key)
      for(const [k,v] of candidates)if(v.folderId===folder[1])duplicates.add(k)
    }
    folders.add(folder[1])
    candidates.set(key,item)
  }
  const combined=[...base]
  for(const [key,{c,n,title,href,folderId}] of candidates){
    if(duplicates.has(key))continue
    const i=combined.findIndex(l=>l.courseId===c.id&&number(l.displayNumber)===n)
    const sameFolder=combined.findIndex(l=>l.courseId===c.id&&(
      l.id===c.id+'-drive-'+folderId||
      folderUrl(c,l).split('?')[0]==='https://drive.google.com/drive/folders/'+folderId))
    // The published number (e.g. «МК 1») wins over the number used to name
    // a Drive folder (e.g. «49»). Keep that alternate number for sheet links.
    if(sameFolder>=0){
      const canonical=combined[sameFolder]
      if(i<0&&number(canonical.displayNumber)!==n&&!canonical.driveAliases?.includes(n)){
        combined[sameFolder]={...canonical,driveAliases:[...(canonical.driveAliases??[]),n]}
      }
      continue
    }
    if(i>=0){
      const current=combined[i]
      if(!folderUrl(c,current))combined[i]={...current,driveFolder:href}
    }else{
      const [major,sub]=n.split(/[.-]/)
      combined.push({id:c.id+'-drive-'+folderId,courseId:c.id,displayNumber:n,title,
        status:'confirmed',sortOrder:+major*10+(sub?Math.min(9,+sub/1000):0),driveFolder:href})
    }
  }
  return combined
}

export function sheetRows(text,courses,lessons,{managed=managedResourceIds,registry=new Map(),categorySet=new Set()}={}){
  const [header,...rows]=parseCSV(text).filter(r=>r.some(v=>v.trim()))
  if(!header && !managed.size)return []
  const columns=headers.map(h=>header?.findIndex(v=>normalize(v)===h)??-1)
  if(columns.some(i=>i<0))throw new Error('Unexpected published catalog headers')
  const metadata=header.findIndex(v=>normalize(v)===resourceHeader)
  if(managed.size&&metadata<0)throw new Error('Resource metadata column missing')
  const seen=new Set(), marked=new Map(), result=[]
  for(const row of rows){
    if(row.length!==header.length && !(row.length===header.length-1 && metadata===header.length-1))continue
    const [course,lesson,section,title,material,solution]=columns.map(i=>(row[i]??'').trim())
    const matches=courses.filter(c=>[c.id,c.slug,c.title].some(v=>normalize(v)===normalize(course)))
    if(matches.length!==1||!title)continue
    const c=matches[0]
    const l=lessonFor(lesson,lessons.filter(l=>l.courseId===c.id))
    const label=normalize(section)
    const key=label===normalize(findsName)?'resources':Object.keys(sections).find(k=>normalize(sections[k])===label)
    if(!key)continue
    // Lesson 15 has projects only. Ignore retired rows during Sheets' publication lag.
    if(l?.id==='python-lesson-15' && (key!=='projects'||[
      'тренажер решений цифрового волонтера','пиксельный вирус: аркада в терминале','глитч-босс: битва за экран'
    ].includes(normalize(title))))continue
    const meta=metadata>=0?(row[metadata]??'').trim():''
    if(meta){
      if(key!=='resources'||meta.length>45000)continue
      let record
      try{record=JSON.parse(meta)}catch{continue}
      if(record?.schema===2){
        const href=safeUrl(record.href)
        const kinds={'games':'educational-game','trainers':'trainer','robotics':'simulation'}
        if(c.id!=='python'||!href||!safeText(title,250)||!categorySet.has(record.categoryId)||(lesson&&!l))continue
        const uid=JSON.stringify([c.id,l?.id,key,normalize(title),href,record.categoryId])
        if(seen.has(uid))continue
        seen.add(uid)
        result.push({courseId:c.id,lessonIds:l?[l.id]:[],earliestLessonId:l?.id??'',title,
          type:Object.hasOwn(kinds,record.categoryId)?kinds[record.categoryId]:'external-guide',
          audience:[],categoryIds:[record.categoryId],tags:[findsName],prerequisites:[],
          sheet:{section:'resources',href,solution:''}})
        continue
      }
      if(!l)continue
      const value=record?.material
      if(record?.schema!==1||!value||!managed.has(value.id)||!Array.isArray(value.lessonIds)||!value.lessonIds.includes(l.id))continue
      const card=resourceCard(value,c,registry.get(value.id),categorySet)
      if(!card)continue
      const existing=marked.get(value.id)
      if(existing){
        // A duplicated marker must describe the same card; ignore conflicting placements.
        const {lessonIds,...fields}=existing
        const {lessonIds:unused,...current}=card
        if(JSON.stringify(fields)!==JSON.stringify(current))continue
        if(!lessonIds.includes(l.id))lessonIds.push(l.id)
      }else{
        card.lessonIds.push(l.id)
        marked.set(card.id,card)
      }
      continue
    }
    if(!l)continue
    const href=safeUrl(material)
    if(!href)continue
    const sourceKey=JSON.stringify([c.id,l.id,key,normalize(title),href])
    if(seen.has(sourceKey))continue
    seen.add(sourceKey)
    result.push({courseId:c.id,lessonIds:[l.id],earliestLessonId:l.id,title,
      type:key==='projects'?'mini-project':key==='resources'?'external-guide':'exercise',
      audience:key==='extra'?['strong']:[],categoryIds:[],tags:key==='resources'?[findsName,sections[key]]:[sections[key]],prerequisites:[],
      sheet:{section:key,href,solution:safeUrl(solution)}})
  }
  for(const card of marked.values()){
    const sorted=new Map(lessons.map(l=>[l.id,l.sortOrder]))
    card.lessonIds.sort((a,b)=>(sorted.get(a)??0)-(sorted.get(b)??0))
    if(!card.lessonIds.includes(card.earliestLessonId))card.earliestLessonId=card.lessonIds[0]
    result.push(card)
  }
  return result
}

export async function fetchSheet(courses,lessons,options){
  const res=await fetch(config.csv,{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(30000)})
  if(!res.ok)throw new Error('CSV HTTP '+res.status)
  const text=await res.text()
  const merged=withDriveLessons(text,courses,lessons)
  return {lessons:merged,items:sheetRows(text,courses,merged,options)}
}
