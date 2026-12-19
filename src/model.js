import {fetchSheet,folderUrl,managedResourceIds,withDriveLessons} from './sheet.js'
import pcFolderFallback from './pc-folder-fallback.json' with {type:'json'}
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
const lessonBlocks=__LESSON_BLOCKS__
export const hasLessonPack=id=>Object.hasOwn(lessonBlocks,id)
const blockRequests=new Map(), blockFailures=new Set()
export function packStatus(id){
  if(!hasLessonPack(id))return ''
  if(Object.hasOwn(db.lessonPacks,id))return 'ready'
  return blockFailures.has(lessonBlocks[id])?'error':'loading'
}
export function ensureLessonPack(id,{retry=false}={}){
  if(!hasLessonPack(id)||Object.hasOwn(db.lessonPacks,id))return Promise.resolve(false)
  const block=lessonBlocks[id]
  if(blockRequests.has(block))return blockRequests.get(block)
  if(blockFailures.has(block)&&!retry)return Promise.resolve(false)
  blockFailures.delete(block)
  const request=(async()=>{
    try{
      const response=await fetch(asset('lesson-packs/'+block+'.json'),{signal:AbortSignal.timeout(18000)})
      if(!response.ok)throw Error('pack not reachable')
      const {lessons}=await response.json()
      const packageIds=Object.keys(lessonBlocks).filter(key=>lessonBlocks[key]===block)
      if(!lessons||typeof lessons!=='object'||Array.isArray(lessons)||
        Object.keys(lessons).length!==packageIds.length||!packageIds.every(key=>Object.hasOwn(lessons,key)))
        throw Error('pack does not match the published index')
      for(const key of packageIds)db.lessonPacks[key]=lessons[key]
    }catch{blockFailures.add(block)}
    finally{blockRequests.delete(block)}
    return true
  })()
  blockRequests.set(block,request)
  return request
}
export async function load(){
  const [courses,lessons,categories,items]=await Promise.all(['courses','lessons','categories','materials'].map(async name=>{
    const res=await fetch(asset('data/'+name+'.json'))
    if(!res.ok) throw new Error(name)
    return res.json()
  }))
  db.lessonPacks=Object.create(null)
  const slots=__RESOURCE_SLOTS__
  const registry=index(slots)
  const reserved=new Set(slots.map(m=>m.order))
  const order=new Map(slots.map(m=>[m.id,m.order]))
  let rank=0
  for(const item of items){while(reserved.has(rank))rank++;order.set(item.id,rank++)}
  data={courses,lessons,categories,items,order,sheetOptions:{managed:managedResourceIds,registry,categorySet:new Set(categories.map(c=>c.id))}}
  const initialLessons=withDriveLessons(pcFolderFallback.csv,courses,lessons)
  previous=sheetFingerprint([],initialLessons)
  indexData([],initialLessons)
}
let data, previous='', inflight
const sheetFingerprint=(items,lessons)=>JSON.stringify([items,lessons.map(l=>[l.id,l.displayNumber,l.title,l.driveFolder,l.driveAliases])])
function indexData(sheetItems,loadedLessons=data.lessons){
  const {courses,categories}=data
  const lessons=[...loadedLessons]
  const items=[...data.items,...sheetItems].sort((a,b)=>(data.order.get(a.id)??Infinity)-(data.order.get(b.id)??Infinity))
  Object.assign(db,{courses,items,
    course:index(courses),lesson:index(lessons),category:index(categories)})
  db.lessonPages=lessons.sort(byOrder).filter(l=>hasLessonPack(l.id)||folderUrl(db.course.get(l.courseId),l)||items.some(m=>m.lessonIds.includes(l.id)))
  for(const [name,field,rows] of [['lessons','lessonIds',lessons],['categories','categoryIds',categories]]){
    db[name]=rows.sort(byOrder).filter(row=>{
      row.count=items.filter(m=>m[field].includes(row.id)).length
      return row.count
    })
  }
  for(const m of items){
    const topics=m.lessonIds.map(id=>db.lesson.get(id).title)
    const cats=m.categoryIds.map(id=>db.category.get(id).title)
    m.search=norm([m.title,m.description,m.guide?.task,m.guide?.originalTitle,db.course.get(m.courseId).title,...topics,...cats,...m.tags,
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

export function refreshSheet(){
  if(!data)return Promise.resolve(false)
  if(inflight)return inflight
  inflight=fetchSheet(data.courses,data.lessons,data.sheetOptions).then(({items,lessons})=>{
    const fingerprint=sheetFingerprint(items,lessons)
    const changed=db.sheetError || previous!==fingerprint
    db.sheetError=false
    if(previous!==fingerprint){previous=fingerprint;indexData(items,lessons)}
    return !!changed
  }).catch(()=>{
    const changed=!db.sheetError
    db.sheetError=true
    return changed
  }).finally(()=>{inflight=null})
  return inflight
}
