import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[['7705','obby','game-roblox-obby-detour','Развилка Obby: проверь контрольную точку','obby-check.svg'],['7706','boost','game-roblox-platformer-alternate','Два пути: усиление не обязательно','boost-paths.svg'],['7707','segments','game-roblox-line-runner','Три сегмента трассы без разрыва','segment-check.svg']]
async function play(page,kind,title,filename){
 const go=id=>page.locator('#'+id).click(),status=page.locator('#status'),exporter=page.locator('#export')
 await expect(page.getByRole('heading',{level:1})).toHaveText(title)
 if(kind==='obby'){
  await go('checkpoint');await go('b');await go('walk');await go('jump')
  await expect(status).toContainText('Возврат к контрольной точке, не к старту')
  await page.locator('#gap').selectOption('2')
  await go('a');for(const id of ['walk','jump','walk'])await go(id)
  await go('b');for(const id of ['walk','jump','walk','walk'])await go(id)
  await expect(page.locator('#results')).toHaveText('Короткий: пройден · Длинный: пройден · Возвратов: 1')
 }else if(kind==='boost'){
  await page.locator('#high').selectOption('4');await go('bonus');await go('token');await go('jump');await go('boost')
  await expect(status).toContainText('Игрок остался на месте')
  await page.locator('#high').selectOption('3')
  await go('normal');for(let i=0;i<4;i++)await go('jump')
  await go('bonus');await go('token');await go('jump');await go('jump');await expect(status).toContainText('не достижима')
  await go('boost');await expect(page.locator('#result')).toContainText('Жетон: 0');await go('boost');await expect(status).toContainText('Нет жетона')
  await go('jump');await expect(page.locator('#result')).toContainText('Обычная: пройдена · Короткая: пройдена')
 }else{
  await go('join');await expect(page.locator('#join-out')).toContainText('скачок через две полосы')
  await page.locator('#c1').selectOption('1');await page.locator('#c3').selectOption('0');await page.locator('#warn').check()
  await go('join');await expect(page.locator('#join-out')).toContainText('Стыки проходимы')
  await go('start');await go('right');await expect(status).toContainText('Столкновение')
  await go('start');await expect(page.locator('#warning')).toContainText('Следующий проход: средняя полоса')
  for(const id of ['stay','stay','left','stay','stay','right','right','left'])await go(id)
  await expect(status).toHaveText('Финиш: 9 строк пройдены. Счёт 9.')
 }
 await expect(exporter).toBeEnabled()
 const [d]=await Promise.all([page.waitForEvent('download'),exporter.click()])
 expect(d.suggestedFilename()).toBe(filename)
 const svg=readFileSync(await d.path(),'utf8')
 expect(svg).toMatch(/^<svg xmlns=/)
 expect(svg).toContain(kind==='obby'?'Оба пути пройдены':kind==='boost'?'Обычный путь работает без жетона':'Пройдено 9 строк')
 if(kind==='obby')await page.locator('#gap').selectOption('1')
 else if(kind==='boost')await page.locator('#high').selectOption('2')
 else await page.locator('#warn').uncheck()
 await expect(exporter).toBeDisabled()
 expect(await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
}
for(const [id,kind,slug,title,filename] of rows){
 const dir='courses/game-development/materials/game-development-'+id+'/'
 test('Account-free template '+kind+' full local guest flow and downloads',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/material/game-development/'+slug)
  await expect(page.getByRole('heading',{level:1,name:title})).toBeVisible()
  const download=async(label,name)=>{const a=page.getByRole('link',{name:label,exact:true});await expect(a).toHaveAttribute('href',dir+name);const [d]=await Promise.all([page.waitForEvent('download'),a.click()]);const p=await d.path();expect(readFileSync(p)).toEqual(readFileSync('public-content/'+dir+name));return p}
  await download('Скачать практикум (.html)',kind+'.html')
  const bundle=await download('Скачать для работы без интернета (.zip)',kind+'-offline.zip')
  expect(execFileSync('unzip',['-p',bundle,kind+'.html'])).toEqual(readFileSync('public-content/'+dir+kind+'.html'))
  const [pop]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
  await pop.setViewportSize({width:390,height:844});await play(pop,kind,title,filename);await pop.close()
 })
 test('Extracted '+kind+' works offline including SVG export',async({browser},testInfo)=>{
    const dest=testInfo.outputPath('extracted')
    execFileSync('unzip',['-q','public-content/'+dir+kind+'-offline.zip','-d',dest])
    const ctx=await browser.newContext({offline:true,viewport:{width:360,height:800}})
    const p=await ctx.newPage(),error=[],network=[]
    p.on('pageerror',e=>error.push(String(e)));p.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await p.goto('file://'+dest+'/'+kind+'.html');await play(p,kind,title,filename)
    expect(error).toEqual([]);expect(network).toEqual([]);await ctx.close()
 })
}
