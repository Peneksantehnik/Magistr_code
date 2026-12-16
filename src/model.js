import {fetchSheetText,sheetRows,folderUrl} from './sheet.js'
import {editorCsv} from './editor-public-feed.js'
import {applyEditorSnapshot,records,safeEditorUrl} from './editor-overlay.js'
export const approved = __DEMOS__
export const types = {'educational-game':'Игра',exercise:'Задание',trainer:'Тренажёр',simulation:'Симулятор',
  interactive:'Интерактив',challenge:'Челлендж',experiment:'Эксперимент','mini-project':'Мини-проект','external-guide':'Руководство'}
export const levels = ['','Закрепление','Практика','Углубление','Развитие','Исследование']
export const times = {'up-to-5':'До 5 минут','5-15':'5–15 минут','15-30':'15–30 минут','30-60':'30–60 минут','one-lesson':'Один урок','multi-lesson':'Несколько уроков'}
export const db={}
const byOrder=(a,b)=>a.sortOrder-b.sortOrder
const index = rows=>new Map(rows.map(row=>[row.id,row]))
const norm = s=>s.toLowerCase().replaceAll('ё','е').trim()
export const words = s=>norm(s).match(/[\p{L}\d+#]+/gu)||[]
export const strong = m=>m.audience.includes('strong')
export const lessonName = l=>[l.displayNumber,l.title].filter(Boolean).join(' · ')
// Coupling static JSON to the published build avoids stale lesson data after deploys.
const revision=document.querySelector('meta[name=revision]')?.content
const asset=path=>revision?path+'?rev='+encodeURIComponent(revision):path
async function loadLessonPack(block){
  try{
    const response=await fetch(asset('lesson-packs/'+block+'.json'),{signal:AbortSignal.timeout(8000)})
    if(!response.ok)return {}
    const {lessons}=await response.json()
    return lessons&&typeof lessons==='object'&&!Array.isArray(lessons)?lessons:{}
  }catch{return {}}
}
const loadLessonPacks=async()=>Object.assign(Object.create(null),...await Promise.all(
  ['block-01','block-02','block-03','block-04','block-05','block-06','block-07','block-08','block-09','block-10'].map(loadLessonPack)))
export async function load(){
  const [[courses,lessons,categories,items],packs]=await Promise.all([Promise.all(['courses','lessons','categories','materials'].map(async name=>{
    const res=await fetch(asset('data/'+name+'.json'))
    if(!res.ok) throw new Error(name)
    return res.json()
  })),loadLessonPacks()])
  base={courses,lessons,categories,items,packs}
  data=base
  db.lessonPacks=packs
  indexData([])
}
let base,data, previous='', inflight, editState=''
async function refreshEditor(){
  if(!editorCsv)return false
  try{
    const r=await fetch(editorCsv,{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(6000)})
    if(!r.ok)throw Error('catalog editor HTTP '+r.status)
    const snapshot=await r.text()
    if(snapshot===editState)return false
    const next=applyEditorSnapshot(base,records(snapshot))
    data=next
    db.lessonPacks=next.packs
    editState=snapshot
    return true
  }catch{return false}
}
function indexData(sheetItems){
  const {courses,lessons,categories}=data
  const items=[...data.items,...sheetItems].sort((a,b)=>(a.editorOrder??1e6)-(b.editorOrder??1e6))
  Object.assign(db,{courses:[...courses].sort((a,b)=>(a.sortOrder||0)-(b.sortOrder||0)),items,
    course:index(courses),lesson:index(lessons),category:index(categories)})
  db.lessonPages=lessons.sort(byOrder).filter(l=>l.editorLesson||Object.hasOwn(db.lessonPacks,l.id)||folderUrl(db.course.get(l.courseId),l)||items.some(m=>m.lessonIds.includes(l.id)))
  for(const [name,field,rows] of [['lessons','lessonIds',lessons],['categories','categoryIds',categories]]){
    db[name]=rows.sort(byOrder).filter(row=>{
      row.count=items.filter(m=>m[field].includes(row.id)).length
      return row.count
    })
  }
  for(const m of items){
    const topics=m.lessonIds.map(id=>db.lesson.get(id).title)
    const cats=m.categoryIds.map(id=>db.category.get(id).title)
    m.search=norm([m.title,m.description,db.course.get(m.courseId).title,...topics,...cats,...m.tags,
      ...m.prerequisites,m.expectedResult,types[m.type],strong(m)?'для сильных учеников':'',
      approved[m.id]?'запуск в браузере':'',(m.taskPath||m.sheet?.solution)?'задания с решениями':'',
      topics.some(t=>t.includes('Цикл '))?'циклы':''].join(' '))
  }
}
export function filter(p){
  const query=words(p.q||'')
  return db.items.filter(m=>
    (!p.course||m.courseId===p.course)&&(!p.lesson||m.lessonIds.includes(p.lesson))&&
    (!p.category||m.categoryIds.includes(p.category))&&(!p.level||m.difficulty===+p.level)&&
    (!p.time||m.duration?.bucket===p.time)&&(!p.type||m.type===p.type)&&
    (!p.strong||strong(m))&&(!p.run||approved[m.id])&&(!p.tasks||m.taskPath||m.sheet?.solution)&&
    (!p.install||m.installRequired!==undefined&&String(m.installRequired)===p.install)&&query.every(t=>m.search.includes(t)))
}

function patchDrive(items){
  const patches=new Map((data.editorRecords||[]).filter(r=>r.kind==='material'&&r.id.startsWith('drive:')).map(r=>[r.id,r]))
  return items.flatMap(m=>{
    const r=patches.get(m.id)
    if(r?.action==='hide')return []
    if(r?.action!=='upsert')return [m]
    const f=r.fields, id=f.lessonId??m.earliestLessonId
    const l=data.lessons.find(row=>row.id===id)
    if(!l||l.courseId!==m.courseId)return [m]
    const section=['tasks','extra','projects','resources'].includes(f.section)?f.section:m.sheet.section
    return [{...m,title:f.title?.trim()||m.title,description:f.description??m.description,type:f.type||m.type,
      lessonIds:[id],earliestLessonId:id,editorOrder:f.sortOrder,
      audience:section==='extra'?['strong']:[],
      sheet:{section,href:safeEditorUrl(f.href)||m.sheet.href,
        solution:Object.hasOwn(f,'solutionUrl')?safeEditorUrl(f.solutionUrl):m.sheet.solution,demo:safeEditorUrl(f.demoUrl)}}]
  })
}
export function refreshSheet(){
  if(!data)return Promise.resolve(false)
  if(inflight)return inflight
  inflight=(async()=>{
    const [changed,csv]=await Promise.all([refreshEditor(),fetchSheetText().catch(()=>null)])
    try{
      const names=base.lessons.map(l=>({...l,title:data.lessons.find(row=>row.id===l.id)?.title||l.title}))
      if(csv===null)throw Error('sheet unavailable')
      const sheetItems=sheetRows(csv,data.courses,names)
      const active=patchDrive(sheetItems.filter(m=>data.lessons.some(l=>l.id===m.earliestLessonId)))
      const fingerprint=JSON.stringify(active)
      const update=changed || db.sheetError || (previous!==fingerprint && (previous!==''||active.length>0))
      db.sheetError=false
      if(changed||previous!==fingerprint){previous=fingerprint;indexData(active)}
      return !!update
    }catch{
      const update=changed||!db.sheetError
      db.sheetError=true
      if(changed){previous='';indexData([])}
      return update
    }
  })().finally(()=>{inflight=null})
  return inflight
}
