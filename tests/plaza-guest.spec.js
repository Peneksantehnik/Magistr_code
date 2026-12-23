import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const dir='courses/game-development/materials/game-development-9017/'
async function play(page,withFirstFailure){
 const status=page.locator('#status'),go=name=>page.getByRole('button',{name,exact:true}).click()
 const key=async(k,n)=>{for(let i=0;i<n;i++)await page.locator('#grid').press(k)}
 await expect(page.getByRole('heading',{name:'Площадь с двумя входами'})).toBeVisible()
 await expect(page.locator('#path')).toContainText('B — закрыт')
 if(withFirstFailure){
  await go('Начать у B');await key('ArrowLeft',2)
  await expect(status).toContainText('шаг не засчитан. Всего 1')
 }
 await page.locator('#open-b').check()
 await page.locator('#sign-b').selectOption({label:'Часы'})
 await expect(page.locator('#path')).toHaveText('Короткий путь: A — 6 шагов; B — 6 шагов.')
 await go('Начать у A');await key('ArrowRight',4);await key('ArrowDown',2)
 await expect(page.locator('#result-a')).toContainText('6 шагов — пройден')
 await go('Начать у B');await key('ArrowLeft',4);await key('ArrowUp',2)
 await expect(page.locator('#result-b')).toContainText('6 шагов — пройден')
 await expect(page.locator('#final')).toContainText('Готово')
 const button=page.getByRole('button',{name:'Скачать план SVG'})
 const [file]=await Promise.all([page.waitForEvent('download'),button.click()])
 const svg=readFileSync(await file.path(),'utf8')
 expect(file.suggestedFilename()).toBe('plaza-plan.svg');expect(svg).toContain('A: Афиша · 6 шагов');expect(svg).toContain('B: Часы · 6 шагов');expect(svg).toContain('Оба маршрута проверены игроком');expect(svg.match(/<rect /g)).toHaveLength(64)
 await page.locator('#gate-a').selectOption('3')
 await expect(button).toBeDisabled();await expect(page.locator('#result-a')).toHaveText('A: не пройден');await expect(page.locator('#result-b')).toHaveText('B: не пройден')
 await go('Начать у A');await key('ArrowDown',2);await key('ArrowRight',4);await expect(page.locator('#result-a')).toContainText('6 шагов — пройден')
 await go('Начать у B');await key('ArrowLeft',4);await key('ArrowUp',2)
 await expect(button).toBeEnabled()
 await page.locator('#sign-b').selectOption({label:'Афиша'});await expect(button).toBeDisabled()
 await go('Вернуть исходный план');await expect(page.locator('#path')).toContainText('B — закрыт')
 expect(await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
}
test('Game plaza replaces an account-gated template with downloadable standalone planning material',async({page})=>{
 await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
 await page.goto('./#/material/game-development/game-more-new-rb-modern-city')
 await expect(page.getByRole('heading',{name:'Доступная площадь с двумя входами',level:1,exact:true})).toBeVisible()
 const download=async(label,path)=>{let l=page.getByRole('link',{name:label,exact:true});await expect(l).toHaveAttribute('href',dir+path);const [d]=await Promise.all([page.waitForEvent('download'),l.click()]);let f=await d.path();expect(readFileSync(f)).toEqual(readFileSync('public-content/'+dir+path));return f}
 await download('Скачать практикум (.html)','plaza.html')
 const zip=await download('Скачать для работы без интернета (.zip)','plaza-offline.zip')
 expect(execFileSync('unzip',['-p',zip,'plaza.html'])).toEqual(readFileSync('public-content/'+dir+'plaza.html'))
 const [pop]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
 await pop.setViewportSize({width:390,height:844});await play(pop,true);await pop.close()
 for(const id of ['game-development-drive-1iUaeItJpyXcnkHqOcx6YhuJRDXFIMTMY','game-development-drive-1vI288_B3h7mRRJjKRxYGrRibaZSeU0Vt','game-development-drive-19mDndCrrEuoqCK9NI20Co61ypl1_Phbh','game-development-drive-17FWL5eIESfGnjf2QhZCWsZgMNSO7lXK_']){
  await page.goto('./#/course/game-development/lesson/'+id)
  await page.getByRole('navigation',{name:'Материалы урока'}).getByRole('link',{name:/Доп.*материалы/i}).click()
  await expect(page.locator('a[href*="game-more-new-rb-modern-city"]').first()).toBeVisible()
 }
})
test('Extracted plaza works with network disabled and exports editable SVG',async({browser},testInfo)=>{
 const folder=testInfo.outputPath('extracted')
 execFileSync('unzip',['-q','public-content/'+dir+'plaza-offline.zip','-d',folder])
 const context=await browser.newContext({offline:true,viewport:{width:360,height:800}})
 const page=await context.newPage(),error=[],network=[]
 page.on('pageerror',e=>error.push(String(e)));page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
 await page.goto('file://'+folder+'/plaza.html');await play(page,false)
 expect(error).toEqual([]);expect(network).toEqual([]);await context.close()
})
