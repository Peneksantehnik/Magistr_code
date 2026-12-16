import config from './sheet-config.json' with {type:'json'}

export const sections = {
  tasks:'Задания', extra:'Доп. задания', projects:'Проекты', resources:'Ресурсы'
}
export const editUrl = config.edit
const normalize = s => String(s ?? '').normalize('NFKC').toLowerCase().replaceAll('ё','е')
  .replace(/[‐‑‒–—−]/g,'-').replace(/\s+/gu,' ').trim()
const number = s => normalize(s).replace(/^№\s*/,'').replace(/\s*([-.,])\s*/g,'$1')
  .replace(/(\d),(\d)/g,'$1.$2').replace(/\b0+(?=\d)/g,'').replace(/\.$/,'')
export const folderUrl = (course,lesson) => {
  if(Object.hasOwn(lesson,'folderUrl'))return lesson.folderUrl
  const id = config.folders[course.id]?.[lesson.displayNumber ? number(lesson.displayNumber) : 'beyond']
  return id ? 'https://drive.google.com/drive/folders/'+id : ''
}
export const rootFolderUrl = 'https://drive.google.com/drive/folders/'+config.root
export const findsName='Доп. материалы'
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
  if(!/^https?:\/\//i.test(s)||/[\x00-\x20\x7f]/.test(s)) return ''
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
  const headed=n.match(/^(\d+(?:\.\d+|[-]\d+)?)\s*\.?\s+(?=\p{L})/u)
  if(headed)return lessonFor(headed[1],lessons)
  if(!/^\d+$/.test(n))return
  const ranges=lessons.filter(l=>{
    const range=number(l.displayNumber).match(/^(\d+)-(\d+)$/)
    return range&&+range[1]<=+n&&+n<=+range[2]
  })
  if(ranges.length===1)return ranges[0]
}

function driveId(id){
  // Stable for the existing Drive row even when its visible title changes.
  let a=2166136261,b=3335557771
  for(const char of id){
    a=Math.imul(a^char.codePointAt(0),16777619)
    b=Math.imul(b^char.codePointAt(0),2246822519)
  }
  return 'drive:'+(a>>>0).toString(16).padStart(8,'0')+(b>>>0).toString(16).padStart(8,'0')
}
export function sheetRows(text,courses,lessons){
  const [header,...rows]=parseCSV(text).filter(r=>r.some(v=>v.trim()))
  if(!header)return []
  const columns=headers.map(h=>header.findIndex(v=>normalize(v)===h))
  if(columns.some(i=>i<0))throw new Error('Unexpected published catalog headers')
  const seen=new Set()
  const items=[]
  for(const row of rows){
    if(row.length!==header.length)continue
    const [course,lesson,section,title,material,solution]=columns.map(i=>row[i].trim())
    const matches=courses.filter(c=>[c.id,c.slug,c.title].some(v=>normalize(v)===normalize(course)))
    if(matches.length!==1||!title||!lesson)continue
    const c=matches[0]
    const l=lessonFor(lesson,lessons.filter(l=>l.courseId===c.id))
    const label=normalize(section)
    const key=label===normalize(findsName)?'resources':Object.keys(sections).find(k=>normalize(sections[k])===label)
    const href=safeUrl(material)
    if(!l||!key||!href)continue
    // Lesson 15 has projects only. Ignore retired rows during Sheets' publication lag.
    if(l.id==='python-lesson-15' && (key!=='projects'||[
      'тренажер решений цифрового волонтера','пиксельный вирус: аркада в терминале','глитч-босс: битва за экран'
    ].includes(normalize(title))))continue
    const sourceKey=JSON.stringify([c.id,l.id,key,normalize(title),href])
    if(seen.has(sourceKey))continue
    seen.add(sourceKey)
    items.push({id:driveId(JSON.stringify([c.id,l.id,key,href])),courseId:c.id,lessonIds:[l.id],earliestLessonId:l.id,title,
      type:key==='projects'?'mini-project':key==='resources'?'external-guide':'exercise',
      audience:key==='extra'?['strong']:[],categoryIds:[],tags:key==='resources'?[findsName,sections[key]]:[sections[key]],prerequisites:[],
      sheet:{section:key,href,solution:safeUrl(solution)}})
  }
  return items
}

export async function fetchSheetText(){
  const res=await fetch(config.csv,{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(6000)})
  if(!res.ok)throw new Error('CSV HTTP '+res.status)
  return res.text()
}
