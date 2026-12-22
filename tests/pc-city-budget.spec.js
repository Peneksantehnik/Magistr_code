import {test,expect} from '@playwright/test'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
const route='./#/material/pc-user/city-budget-turn-game'
const code='public-content/courses/pc-user/materials/pc-user-0411/'
async function play(page){
 const next=page.getByRole('button',{name:'Следующий ход',exact:true})
 const reset=page.getByRole('button',{name:'Начать снова',exact:true})
 const status=page.getByRole('status')
 const pick=(name)=>page.getByRole('button',{name:new RegExp('^'+name+' ·')})
 const plot=i=>page.getByRole('button',{name:new RegExp('^Участок '+i+' ·')})
 const money=page.locator('#cash')
 await expect(money).toHaveText('6')
 await plot(1).click()
 await expect(status).toContainText('Сначала выбери здание')
 await pick('Дом').press('Enter')
 await plot(1).press('Enter')
 await expect(money).toHaveText('3')
 await pick('Сад').click()
 await plot(1).click()
 await expect(status).toContainText('Баланс не изменился')
 await expect(money).toHaveText('3')
 await plot(2).click()
 await expect(money).toHaveText('1')
 await expect(page.locator('#income')).toHaveText('3')
 await pick('Мастерская').click()
 await plot(3).click()
 await expect(status).toContainText('Не хватает монет')
 await expect(money).toHaveText('1')
 await next.click()
 await expect(money).toHaveText('4')
 await next.click()
 await expect(money).toHaveText('7')
 await plot(3).click()
 await expect(money).toHaveText('2')
 await expect(page.locator('#income')).toHaveText('7')
 await next.click()
 await expect(money).toHaveText('9')
 await next.click()
 await expect(money).toHaveText('16')
 await expect(status).toContainText('Цель выполнена')
 await expect(next).toBeDisabled()
 await expect(page.locator('#ledger li')).toHaveText(['Ход 1: 1 + 3 = 4.','Ход 2: 4 + 3 = 7.','Ход 3: 2 + 7 = 9.','Ход 4: 9 + 7 = 16.'])
 await reset.click()
 await expect(money).toHaveText('6')
 await expect(page.locator('#ledger li')).toHaveCount(0)
 await pick('Мастерская').click()
 await plot(3).click()
 for(let i=0;i<4;i++)await next.click()
 await expect(money).toHaveText('17')
 await expect(status).toContainText('Цель выполнена')
 await reset.click()
 for(let i=0;i<4;i++)await next.click()
 await expect(money).toHaveText('6')
 await expect(status).toContainText('Мастерская не построена')
 await expect(next).toBeDisabled()
}
test('PC city opens from the catalogue with exact usable downloads',async({page})=>{
 await page.goto(route)
 await expect(page.getByRole('heading',{name:'Город за шесть монет',exact:true,level:1})).toBeVisible()
 const open=page.getByRole('link',{name:'Открыть практикум',exact:true})
 const html=await open.getAttribute('href')
 expect(html).toBe('courses/pc-user/materials/pc-user-0411/city-budget.html')
 for(const [label,file] of [['Скачать практикум (.html)','city-budget.html'],['Скачать для работы без интернета (.zip)','city-budget-offline.zip']]){
  const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
  const local=await download.path()
  expect(readFileSync(local)).toEqual(readFileSync(code+file))
  if(file.endsWith('.zip')){
   const dir=mkdtempSync(join(tmpdir(),'city-budget-'))
   try{execFileSync('python3',['-m','zipfile','-e',local,dir])
    for(const n of ['city-budget.html','task.md','instructions.md'])expect(readFileSync(join(dir,n))).toEqual(readFileSync(code+n))
   }finally{rmSync(dir,{force:true,recursive:true})}
  }
 }
 await page.goto('./'+html)
 await play(page)
})
test('PC city runs directly from extracted ZIP without network on a narrow phone',async({page,context})=>{
 const dir=mkdtempSync(join(tmpdir(),'city-budget-offline-'))
 try{
  execFileSync('python3',['-m','zipfile','-e',code+'city-budget-offline.zip',dir])
  const errors=[],network=[]
  page.on('pageerror',e=>errors.push(String(e)))
  page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
  await page.setViewportSize({width:320,height:760})
  await context.setOffline(true)
  await page.goto(new URL('file://'+join(dir,'city-budget.html')).href)
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(320)
  await play(page)
  expect(network).toEqual([])
  expect(errors).toEqual([])
 }finally{rmSync(dir,{force:true,recursive:true})}
})
