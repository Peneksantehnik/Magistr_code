import test from 'node:test'
import assert from 'node:assert/strict'
import {applyEditorSnapshot,records,packedId} from '../src/editor-overlay.js'
const patch=(kind,id,fields)=>({v:1,kind,id,action:'upsert',fields})
const mode=(kind,id,action)=>({v:1,kind,id,action})
const id='python-lesson-1'
const fixture=()=>({courses:[{id:'python',title:'Python',slug:'python'}],lessons:[{id,courseId:'python',title:'Start'}],categories:[],items:[],
  packs:{[id]:{tasks:{taskPath:'original.md',solutionPath:'solutions.zip',exercises:[{title:'01. Original',body:'Body',solution:'print(1)'}]},projects:[{title:'Show',body:'Original'}]}}})
test('new course/lesson/resources are visible and keep safe links only',()=>{
  const base=fixture()
  const updated=applyEditorSnapshot(base,[
    patch('course','pc',{title:'ПК',slug:'pc'}),patch('lesson','pc-1',{courseId:'pc',title:'Введение'}),
    patch('material','pc-link',{lessonId:'pc-1',section:'resources',title:'Демо',demoUrl:'https://example.com/demo',solutionUrl:'javascript:alert(1)'})
  ])
  assert.equal(updated.courses.length,2)
  assert.equal(updated.lessons.length,2)
  assert.equal(updated.items[0].sheet.href,'https://example.com/demo')
  assert.equal(updated.items[0].sheet.solution,'')
  assert.equal(base.courses.length,1)
  assert.equal(applyEditorSnapshot(base,[mode('course','python','hide')]).lessons.length,0)
})
test('edit and hide original tasks without offering stale aggregate files, and restore',()=>{
  const item=packedId(id,'tasks',0)
  const updated=applyEditorSnapshot(fixture(),[patch('material',item,{title:'Новый заголовок',body:'Новое условие',solution:'print(3)'})])
  assert.equal(updated.packs[id].tasks.exercises[0].solution,'print(3)')
  assert.equal(updated.packs[id].tasks.taskPath,undefined)
  assert.equal(updated.packs[id].tasks.solutionPath,undefined)
  assert.equal(applyEditorSnapshot(fixture(),[mode('material',item,'hide')]).packs[id].tasks.exercises.length,0)
  assert.equal(applyEditorSnapshot(fixture(),[mode('material',item,'restore')]).packs[id].tasks.taskPath,'original.md')
})
test('a malformed or duplicated publication never partially applies',()=>{
  const record=JSON.stringify(patch('course','pc',{title:'ПК',slug:'pc'}))
  const row='"'+record.replaceAll('"','""')+'"'
  assert.equal(records('record\r\n'+row+'\r\n').length,1)
  assert.throws(()=>records('record\n'+row+'\n'+row),/invalid record/)
  assert.throws(()=>applyEditorSnapshot(fixture(),[patch('course','pc',{title:'ПК',slug:'python'})]),/invalid course slug/)
})
