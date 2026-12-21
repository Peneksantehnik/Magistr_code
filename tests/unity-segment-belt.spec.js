import {test, expect} from '@playwright/test'
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pathToFileURL} from 'node:url'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import rows from '../public-content/data/materials.json' with {type:'json'}

const material=rows.find(m=>m.id==='unity-development-7810')
const route='#/material/unity-development/unity-arrays-empty-safe'
const title='Очередь сегментов переживает пустой массив'
const root='courses/unity-development/materials/unity-development-7810/'
async function guest(page){
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
}
async function play(page){
  const btn=id=>page.locator('#'+id)
  const press=async(...ids)=>{for(const id of ids)await btn(id).press('Enter')}
  const status=async re=>await expect(btn('status')).toHaveText(re)
  const count=async re=>await expect(btn('count')).toHaveText(re)
  await press('empty','next')
  await status(/Нет декораций.*Чтения по индексу нет/)
  await count(/Длина массива: 0 .* индекс: —/)
  await expect(btn('goal0')).toHaveAttribute('data-ok','true')
  await press('one','next','next')
  await status(/«Фонарь» .* индекс 0.*снова индекс 0/)
  await count(/Длина массива: 1 .* индекс: 0/)
  await expect(btn('goal1')).toHaveAttribute('data-ok','true')
  await press('three','next')
  await status(/«Арка» .* индекс 0/)
  await press('next');await status(/«Мост» .* индекс 1/)
  await press('next');await status(/«Фонарь» .* индекс 2.*снова индекс 0/)
  await press('next');await status(/«Арка» .* индекс 0/)
  await expect(btn('goal3')).toHaveAttribute('data-ok','true')
  await btn('roster').fill('Мост, , Фонарь, Арка')
  await btn('roster').press('Enter')
  await press('next');await status(/«Мост» .* индекс 0/)
  await expect(page.locator('#belt [aria-current=true]')).toHaveText(/Индекс 0.*Мост/)
  await btn('roster').fill('Звезда');await press('apply','next','next')
  await status(/«Звезда» .* индекс 0/)
  await btn('roster').fill(' , ');await press('apply','next');await status(/Нет декораций/)
}
test('Unity 7810: learner launches lab, four files are downloaded and exact ZIP plays offline',async({page,browser})=>{
  await guest(page)
  await page.goto('./'+route)
  await expect(page.getByRole('heading',{level:1,name:title})).toBeVisible()
  await expect(page.getByRole('link',{name:/Источник идеи.*learn.microsoft.com/})).toBeVisible()
  const view=page.getByRole('link',{name:'Открыть практикум',exact:true})
  const [popup]=await Promise.all([page.waitForEvent('popup'),view.click()])
  await expect(popup.getByRole('heading',{name:'Лента декораций',exact:true})).toBeVisible()
  await play(popup)
  await popup.close()
  const downloads={}
  for(const [label,file] of [
    ['Скачать практикум (.html)','segment-belt.html'],
    ['Скачать для работы без интернета (.zip)','segment-belt-offline.zip'],
    ['Скачать заготовку C# (.cs)','SegmentBeltStarter.cs'],
    ['Скачать пример решения C# (.cs)','SegmentBeltExample.cs'],
  ]){
    const link=page.getByRole('link',{name:label,exact:true})
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(file)
    const p=await download.path()
    expect(readFileSync(p)).toEqual(readFileSync('public-content/'+root+file))
    downloads[file]=p
  }
  const archive=downloads['segment-belt-offline.zip']
  execFileSync('unzip',['-t',archive])
  for(const file of ['segment-belt.html','SegmentBeltStarter.cs','SegmentBeltExample.cs']){
    expect(execFileSync('unzip',['-p',archive,file])).toEqual(readFileSync(downloads[file]))
  }
  const temp=mkdtempSync(join(tmpdir(),'unity-7810-lab-')), lab=join(temp,'segment-belt.html')
  writeFileSync(lab,execFileSync('unzip',['-p',archive,'segment-belt.html']))
  try{
    for(const width of [360,960]){
      const context=await browser.newContext({offline:true,viewport:{width,height:760}})
      try{
        const isolated=await context.newPage()
        const errors=[]
        isolated.on('pageerror',e=>errors.push(String(e)))
        isolated.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
        await isolated.goto(pathToFileURL(lab).href)
        await play(isolated)
        expect(errors).toEqual([])
        expect(await isolated.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
      }finally{await context.close()}
    }
  }finally{rmSync(temp,{recursive:true,force:true})}
})
test('Unity 7810 keeps four actual lesson placements and 7211 stays a different on-page exercise',async({page})=>{
  await guest(page)
  expect(material.lessonIds).toHaveLength(4)
  for(const lesson of material.lessonIds){
    await page.goto('./#/course/unity-development/lesson/'+lesson+'?section=resources')
    const card=page.locator('a[href="'+route+'"]').filter({hasText:title})
    await expect(card).toBeVisible()
    await card.click()
    await expect(page.getByRole('heading',{level:1,name:title})).toBeVisible()
  }
  await page.goto('./#/material/unity-development/unity-exercism-bird-queue')
  await expect(page.getByRole('heading',{name:'Семь волн: массив без пропусков'})).toBeVisible()
  await expect(page.getByText('Выполни по инструкции ниже',{exact:true})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть практикум',exact:true})).toHaveCount(0)
})
