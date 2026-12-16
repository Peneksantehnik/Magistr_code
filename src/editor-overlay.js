import {parseCSV} from './sheet.js'

const idPattern=/^[a-z0-9][a-z0-9._:–-]{0,119}$/
const slugPattern=/^[a-z0-9][a-z0-9-]{0,99}$/
const groups=['tasks','extra','projects','resources']
const own=(o,k)=>Object.hasOwn(o,k)
export const safeEditorUrl=value=>{
  if(typeof value!=='string'||value.length>2048||/[\u0000-\u0020\u007f]/.test(value))return ''
  try{const u=new URL(value);return u.protocol==='https:'&&!u.username&&!u.password?u.href:''}catch{return ''}
}
const text=(x,max=48000)=>typeof x==='string'?x.slice(0,max):''
const order=(x,fallback=0)=>Number.isFinite(x)?x:fallback
export const packedId=(lesson,section,i)=>'pack:'+lesson+':'+section+':'+(i+1)
export function records(csv){
  if(csv.length>8_000_000)throw Error('catalog snapshot too large')
  const rows=parseCSV(csv).filter(row=>row.some(Boolean))
  const header=rows.shift()
  if(header?.length!==1||header[0]!=='record')throw Error('invalid catalog header')
  if(rows.length>5000)throw Error('catalog snapshot has too many records')
  const out=[],seen=new Set()
  for(const row of rows){
    if(row.length!==1)throw Error('invalid record')
    const r=JSON.parse(row[0]), key=r?.kind+':'+r?.id
    if(r?.v!==1||!['course','lesson','material'].includes(r.kind)||!idPattern.test(r.id||'')||
       !['upsert','hide','restore'].includes(r.action)||seen.has(key)||
       (r.action==='upsert'&&(!r.fields||typeof r.fields!=='object'||Array.isArray(r.fields))))throw Error('invalid record')
    seen.add(key);out.push(r)
  }
  return out
}
function editMeta(base,patch,kind){
  const map=new Map(base.map(row=>[row.id,{...row}]))
  for(const r of patch.filter(row=>row.kind===kind)){
    if(r.action==='hide'){map.delete(r.id);continue}
    if(r.action!=='upsert')continue
    const f=r.fields, old=map.get(r.id)
    const title=own(f,'title')?text(f.title,240).trim():old?.title
    if(!title)throw Error('missing title')
    const next={...old,id:r.id,title,description:own(f,'description')?text(f.description,5000):old?.description||'',sortOrder:order(f.sortOrder,old?.sortOrder)}
    if(kind==='course'){
      // Existing URL slugs are permanent.
      next.slug=old?.slug||(slugPattern.test(f.slug||'')?f.slug:'')
      if(!next.slug||[...map.values()].some(x=>x.id!==r.id&&x.slug===next.slug))throw Error('invalid course slug')
    }else{
      next.courseId=old?.courseId||f.courseId
      next.editorLesson=true
      next.displayNumber=own(f,'displayNumber')?text(f.displayNumber,30):old?.displayNumber||''
      if(own(f,'folderUrl'))next.folderUrl=safeEditorUrl(f.folderUrl)
    }
    map.set(r.id,next)
  }
  return [...map.values()]
}
export function applyEditorSnapshot(base,patch){
  const courses=editMeta(base.courses,patch,'course'),courseIds=new Set(courses.map(c=>c.id))
  const lessons=editMeta(base.lessons,patch,'lesson').filter(row=>courseIds.has(row.courseId))
  const lessonMap=new Map(lessons.map(l=>[l.id,l])),m=new Map(patch.filter(row=>row.kind==='material').map(r=>[r.id,r]))
  const items=base.items.flatMap(row=>{
    if(!courseIds.has(row.courseId))return []
    const r=m.get(row.id);m.delete(row.id)
    if(r?.action==='hide')return []
    const f=r?.action==='upsert'?r.fields:null
    const moved=f?.lessonId==null?null:lessonMap.get(f.lessonId)
    if(f?.lessonId!=null&&moved?.courseId!==row.courseId)throw Error('invalid material destination')
    const lessonIds=moved?[moved.id]:row.lessonIds.filter(id=>lessonMap.has(id))
    if(!lessonIds.length)return []
    return [{...row,lessonIds,earliestLessonId:lessonIds.includes(row.earliestLessonId)?row.earliestLessonId:lessonIds[0],...(f?{
      ...(own(f,'title')?{title:text(f.title,240).trim()||row.title}:{}),
      ...(own(f,'description')?{description:text(f.description,5000)}:{}),
      ...(own(f,'body')?{editorBody:text(f.body)}:{}),
      ...(own(f,'solution')?{editorCode:text(f.solution)}:{}),
      ...(own(f,'href')?{editorHref:safeEditorUrl(f.href)}:{}),
      ...(own(f,'solutionUrl')?{editorSolution:safeEditorUrl(f.solutionUrl)}:{}),
      ...(safeEditorUrl(f.demoUrl)?{demo:{type:'external',url:safeEditorUrl(f.demoUrl)},editorDemo:true}:{}),
      ...(groups.includes(f.section)?{editorSection:f.section}:{}),
      ...(typeof f.type==='string'&&f.type?{type:text(f.type,50)}:{}),
      ...(Number.isFinite(f.sortOrder)?{editorOrder:f.sortOrder}:{}),
    }:{})}]
  })
  const packs=Object.create(null)
  const ids=new Map()
  for(const [lessonId,original] of Object.entries(base.packs)){
    const copy={...original,projects:[]}
    for(const section of ['tasks','extra']){
      const group=original[section]
      if(group)copy[section]={...group,exercises:[]}
    }
    if(lessonMap.has(lessonId))packs[lessonId]=copy
    for(const section of ['tasks','extra','projects','resources']){
      const rows=section==='projects'?original.projects:section==='resources'?(original.check?[original.check]:[]):original[section]?.exercises
      for(const [i,row] of (rows||[]).entries())ids.set(packedId(lessonId,section,i),{lessonId,section,row})
    }
  }
  function insert(lessonId,section,row){
    if(!lessonMap.has(lessonId))return
    const pack=packs[lessonId]??=(Object.create(null))
    if(section==='projects')(pack.projects??=[]).push(row)
    else if(section==='resources')(pack.editorResources??=[]).push(row)
    else ((pack[section]??={}).exercises??=[]).push(row)
  }
  for(const [id,{lessonId,section,row}] of ids){
    const r=m.get(id);m.delete(id)
    if(!r||r.action==='restore'){
      if(section!=='resources')insert(lessonId,section,row)
      continue
    }
    const pack=packs[lessonId]
    if(pack){
      (pack.editorOriginalTitles??=[]).push(row.title)
      if(section==='resources')delete pack.check
      if(pack[section]){
        // Old combined MD/ZIP can contain edited or hidden exercises.
        delete pack[section].taskPath;delete pack[section].solutionPath
        delete pack[section].assetsPath
        ;(pack.editorOriginalTitles??=[]).push(section==='tasks'?'Практические задания':'Дополнительные задания')
      }
    }
    if(r.action==='hide')continue
    const f=r.fields
    const dest=f.lessonId??lessonId, group=f.section??section
    if(!groups.includes(group)||lessonMap.get(dest)?.courseId!==lessonMap.get(lessonId)?.courseId)throw Error('invalid pack destination')
    const changed={...row,
      ...(own(f,'title')?{title:text(f.title,240).trim()||row.title}:{}),
      ...(own(f,'description')?{description:text(f.description,5000)}:{}),
      ...(own(f,'body')?{body:text(f.body)}:{}),
      ...(own(f,'solution')?{solution:text(f.solution)}:{}),
      ...(own(f,'href')?{editorHref:safeEditorUrl(f.href)}:{}),
      ...(own(f,'solutionUrl')?{editorSolution:safeEditorUrl(f.solutionUrl)}:{}),
      ...(own(f,'demoUrl')?{editorDemo:safeEditorUrl(f.demoUrl)}:{})}
    if(own(f,'body')||own(f,'solution')){
      delete changed.taskPath;delete changed.starterPath;delete changed.projectPath;delete changed.path
    }
    insert(dest,group,changed)
  }
  for(const r of m.values()){
    const f=r.fields
    if(r.action!=='upsert'||r.id.startsWith('pack:')||r.id.startsWith('drive:'))continue
    if(!lessonMap.has(f.lessonId))continue
    const href=safeEditorUrl(f.href),solution=safeEditorUrl(f.solutionUrl), demo=safeEditorUrl(f.demoUrl)
    const title=text(f.title,240).trim()
    if(!title||!groups.includes(f.section)||(!f.body&&!href&&!demo))throw Error('invalid new material')
    if(f.body){insert(f.lessonId,f.section,{title,body:text(f.body),solution:text(f.solution),description:text(f.description,5000),editorHref:href,editorSolution:solution,editorDemo:demo});continue}
    const l=lessonMap.get(f.lessonId), section=f.section
    items.push({id:r.id,title,description:text(f.description,5000),courseId:l.courseId,lessonIds:[l.id],earliestLessonId:l.id,
      type:f.type||'external-guide',audience:section==='extra'?['strong']:[],categoryIds:[],tags:[section],prerequisites:[],
      sheet:{section,href:href||demo,solution,demo:demo&&demo!==href?demo:''}})
  }
  const categories=base.categories.filter(c=>courseIds.has(c.courseId))
  return {courses,lessons,categories,items,packs,editorRecords:patch}
}
