import {test,expect} from '@playwright/test'
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
const dir='public-content/courses/web-development/materials/web-development-6205/'
const names=['workshop-light-starter.html','workshop-light-example.html']
test('MDN events route exposes exact editable HTML files',async({page})=>{
 await page.goto('./#/material/web-development/mdn-event-toggle')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Test_your_skills/Events')
 for(const [i,label] of ['Скачать заготовку «Свет в мастерской» (.html)','Скачать пример «Свет в мастерской» (.html)'].entries()){
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
  expect(readFileSync(await d.path())).toEqual(readFileSync(dir+names[i]))
 }
})
for(const width of [320,1024])test('Workshop light is editable and works offline '+width,async({page,context})=>{
 await context.setOffline(true)
 await page.setViewportSize({width,height:810})
 const seen=[]
 page.on('request',r=>{if(/^https?:/.test(r.url()))seen.push(r.url())})
 const lamp=page.getByRole('button',{name:'Лампа',exact:true}),status=page.getByRole('status')
 const check=async()=>{
  await expect(lamp).toHaveAttribute('aria-pressed','false')
  await expect(status).toHaveText('Свет выключен')
  await lamp.click()
  await expect(lamp).toHaveAttribute('aria-pressed','true')
  await expect(status).toHaveText('Свет включён')
  await lamp.press('Enter')
  await expect(lamp).toHaveAttribute('aria-pressed','false')
  await expect(status).toHaveText('Свет выключен')
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
 }
 await page.goto(pathToFileURL(resolve(dir+names[1])).href)
 await check()
 await page.goto(pathToFileURL(resolve(dir+names[0])).href)
 await lamp.click()
 await expect(lamp).toHaveAttribute('aria-pressed','false')
 const t=mkdtempSync(join(tmpdir(),'light-edit-'))
 try{
  const f=join(t,'my-workshop.html')
  const starter=readFileSync(dir+names[0],'utf8').replace('// TODO: подключи обработчик click и меняй lit на противоположное.','lamp.addEventListener("click", () => setLamp(!lit));')
  writeFileSync(f,starter)
  await page.goto(pathToFileURL(f).href)
  await check()
 }finally{rmSync(t,{recursive:true,force:true})}
 expect(seen).toEqual([])
})
