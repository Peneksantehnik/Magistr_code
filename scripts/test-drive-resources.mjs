import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import guides from '../src/resource-guides.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import {resourceSlots} from '../src/resource-slots.js'

const data=name=>JSON.parse(readFileSync(new URL('../public-content/data/'+name+'.json',import.meta.url)))
const [courses,lessons,categories,materials]=['courses','lessons','categories','materials'].map(data)
const ext=materials.find(m=>m.id==='python-0011')
const local=materials.find(m=>m.id==='python-0133')
const demo=materials.find(m=>m.id==='python-0135')
const unchanged=materials.find(m=>m.type==='exercise')
const quote=value=>'"'+String(value).replaceAll('"','""')+'"'
const headers='Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение'
const extended=headers+',Данные ресурса'
const marker=(m,lesson=m.lessonIds[0],section='Доп. материалы')=>
 [m.courseId,lesson,section,m.title,'','',JSON.stringify({schema:1,material:m})].map(quote).join(',')
const plain='Python,13,Доп. материалы,Ресурс с Диска,https://example.com/new-resource,'
const slots=resourceSlots(materials,new Set([ext.id,local.id,demo.id]))
const registry=new Map(slots.map(m=>[m.id,m]))
const opts={managed:new Set(registry.keys()),registry,categorySet:new Set(categories.map(x=>x.id))}
config.managedResourceIds.splice(0,config.managedResourceIds.length,...registry.keys())
const {sheetRows}=await import('../src/sheet.js')
const rows=(...body)=>sheetRows([extended,...body].join('\n'),courses,lessons,opts)
test('Drive resource feeds stable cards with exact observed lesson placements only',()=>{
  const edited={...ext,title:'Новое название <script>',description:'Новое безопасное описание'}
  const result=rows(marker(edited,ext.lessonIds[1]),marker(edited,ext.lessonIds[0]),marker(edited,ext.lessonIds[0]),plain)
  assert.equal(result.length,2)
  assert.equal(result[0].sheet.href,'https://example.com/new-resource')
  assert.equal(result[1].slug,ext.slug)
  assert.equal(result[1].title,edited.title)
  assert.deepEqual(result[1].lessonIds,ext.lessonIds)
  assert.deepEqual(rows(marker(ext,ext.lessonIds[1]))[0].lessonIds,[ext.lessonIds[1]])
  assert.equal(rows(marker(ext,ext.lessonIds[1]))[0].earliestLessonId,ext.lessonIds[1])
})
test('CSV markers cannot inject links, runtime paths, IDs, placements, or task rewrites',()=>{
  assert.equal(rows(marker({...ext,demo:{type:'external',url:'javascript:alert(1)'}})).length,0)
  assert.equal(rows(marker({...ext,slug:'changed-slug'})).length,0)
  assert.equal(rows(marker({...ext,categoryIds:['unknown']})).length,0)
  assert.equal(rows(marker({...ext,id:unchanged.id})).length,0)
  assert.equal(rows(marker(ext,'python-lesson-12')).length,0)
  assert.equal(rows(marker(ext,ext.lessonIds[0],'Задания')).length,0)
  const out=rows(...[local,demo].map(m=>marker({...m,demo:{type:'pyodide',path:'x.py'},downloadFiles:['secret.zip'],
    source:{url:'https://example.com/safe'},preview:{type:'image',path:'https://evil.test/image.svg'}})))
  assert.deepEqual(out[0].demo,local.demo)
  assert.deepEqual(out[0].downloadFiles,local.downloadFiles)
  assert.equal(out[0].preview.path,local.preview.path)
  assert.equal(out[0].preview.type,local.preview.type)
  assert.deepEqual(out[1].demo,demo.demo)
})
test('Missing metadata header is an error only for a managed feed',()=>{
  assert.throws(()=>sheetRows(headers,courses,lessons,opts),/metadata/)
  assert.deepEqual(rows(),[])
  assert.deepEqual(sheetRows([extended,marker(ext)].join('\n'),courses,lessons,{managed:new Set()}),[])
})
test('authoritative model indexes Drive only; HTTP errors hold last good, removal erases search and deep link',async()=>{
  globalThis.__DEMOS__={}
  globalThis.__LESSON_BLOCKS__={}
  globalThis.__RESOURCE_SLOTS__=slots
  globalThis.document={querySelector:()=>null}
  let mode='ok', csv=extended+'\n'+marker(ext)+'\n'+marker(demo)
  globalThis.fetch=async input=>{
    if(input==='data/materials.json')return {ok:true,json:async()=>materials.filter(m=>!registry.has(m.id))}
    if(input.startsWith('data/'))return {ok:true,json:async()=>data(input.slice(5,-5))}
    if(input.startsWith('lesson-packs/'))return {ok:true,json:async()=>({lessons:{}})}
    if(mode==='error')throw Error('offline')
    return {ok:true,text:async()=>csv}
  }
  const {db,filter,load,refreshSheet}=await import('../src/model.js')
  const bySlug=slug=>db.items.find(m=>m.slug===slug)
  await load()
  assert(!bySlug(ext.slug))
  assert(bySlug(unchanged.slug))
  await refreshSheet()
  assert(bySlug(ext.slug))
  assert.equal(filter({q:'виртуальный шагомер'}).length,1)
  mode='error'
  await refreshSheet()
  assert(bySlug(ext.slug))
  mode='ok';csv=headers
  await refreshSheet()
  assert(bySlug(ext.slug))
  csv=extended
  await refreshSheet()
  assert(!bySlug(ext.slug))
  assert(!bySlug(demo.slug))
  assert.equal(filter({q:'виртуальный шагомер'}).length,0)
  assert(bySlug(unchanged.slug))
})

test('trusted build slots contain no public copies of removed resources',()=>{
  const serialized=JSON.stringify(slots)
  for(const value of [ext.title,ext.description,ext.source.url,local.preview.alt,demo.preview.text])
    assert(!serialized.includes(value))
  for(const m of slots){
    assert(!Object.hasOwn(m,'lessonIds'))
    assert(!Object.hasOwn(m,'title'))
  }
})

test('every managed item has distinct teaching guidance, but edits and deletions still come from Drive',()=>{
  const configIDs=materials.filter(m=>Object.hasOwn(guides,m.id)).map(m=>m.id).sort()
  assert.equal(configIDs.length,73)
  assert.deepEqual(configIDs,Object.keys(guides).sort())
  const allSlots=resourceSlots(materials,new Set(configIDs))
  const allOptions={...opts,managed:new Set(configIDs),registry:new Map(allSlots.map(m=>[m.id,m]))}
  const linked=sheetRows([extended,...materials.filter(m=>allOptions.managed.has(m.id)).map(m=>marker(m))].join('\n'),courses,lessons,allOptions)
  assert.equal(linked.length,73)
  for(const item of materials.filter(m=>Object.hasOwn(guides,m.id))){
    assert.equal(linked.find(m=>m.id===item.id)?.guide,guides[item.id],item.id)
    const guide=guides[item.id]
    for(const key of ['title','task','result','hint'])assert(guide[key].trim().length>10,[item.id,key])
    assert.notEqual(guide.task,guide.result,item.id)
    assert.equal(guide.originalTitle,item.title,item.id)
    assert.equal(guide.originalDescription,item.description,item.id)
  }
  assert.equal(rows(marker(ext))[0].title,guides[ext.id].title)
  assert.equal(rows(marker({...ext,description:'Моя новая инструкция'}))[0].guide,undefined)
  assert.equal(rows().length,0)
})
