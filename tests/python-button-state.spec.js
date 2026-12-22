import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {fixtureCSV} from './sheet-fixture.js'
import cfg from '../src/sheet-config.json' with {type:'json'}
const p=JSON.parse(readFileSync('public-content/lesson-packs/block-04.json','utf8')).lessons['python-lesson-21'].tasks
test('Lesson 21 exposes the corrected visitor counter and badge validation',async({page})=>{
 await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV([])}))
 await page.setViewportSize({width:390,height:844})
 await page.goto('./#/course/python/lesson/python-lesson-21?section=tasks')
 const group=page.getByRole('region',{name:'Практические задания'})
 if(await page.locator('[data-lesson-disclosure="group-tasks"]').getAttribute('open')===null)await page.locator('[data-lesson-disclosure="group-tasks"] > summary').click()
 const download=async path=>{
   const a=group.locator('a[download][href="'+path+'"]')
   const [file]=await Promise.all([page.waitForEvent('download'),a.click()])
   const local=await file.path()
   expect(readFileSync(local)).toEqual(readFileSync('public-content/'+path))
   return local
 }
 const solutions=await download(p.solutionPath), previews=await download(p.assetsPath)
 await download(p.taskPath)
 for(const i of [0,5]){
   const def=p.exercises[i],card=group.locator('.practice-card').filter({has:page.getByText(def.title,{exact:true})})
   await card.locator(':scope > summary').click()
   await card.locator('.practice-answer > summary').click()
   await expect(card.locator('.practice-answer code')).toHaveText(def.solution)
   const member='P'+String(i+1).padStart(2,'0')+'.py'
   expect(execFileSync('unzip',['-p',solutions,member],{encoding:'utf8'})).toBe(def.solution)
   const preview=await page.request.get(def.previewPath)
   expect(preview.ok()).toBe(true)
   expect(await preview.body()).toEqual(readFileSync('public-content/'+def.previewPath))
   expect(execFileSync('unzip',['-p',previews,'Изображения/'+member.replace('.py','.png')])).toEqual(await preview.body())
   if(i===0)await expect(card.locator('.practice-answer code')).toContainText('Свободно:')
   else {
    await expect(card.locator('.practice-content')).toContainText('сохрани прежнюю карточку')
    await expect(card.locator('.practice-answer code')).toContainText("status.config(text='Имя: 1–20 символов')")
   }
 }
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
})
