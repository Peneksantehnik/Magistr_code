import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import {readFileSync} from 'node:fs'

test('project download labels distinguish an actual project from a ZIP with only a brief',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  const manifest=JSON.parse(readFileSync('public-content/data/lessons.json','utf8'))
  for(const [course,number,label] of [['pc-user','9','Скачать текстовые материалы проекта'],['web-development','37','Скачать описание проекта'],['python','3','Скачать полный комплект (.zip)']]){
    const lesson=manifest.find(row=>row.courseId===course&&row.displayNumber===number)
    await page.goto('./#/course/'+course+'/lesson/'+lesson.id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const first=group.locator('.practice-card').first()
    await first.locator(':scope > summary').click()
    const url=await first.getByRole('link',{name:label,exact:true}).getAttribute('href')
    const zip=await page.request.get(url)
    expect(zip.ok()).toBe(true)
    expect((await zip.body()).subarray(0,2).toString()).toBe('PK')
  }
})


for(const [number,filename] of [['1','robot-launch-log.txt'],['2','dispatch-panel.sb3'],['6','weather-tag-sorter.sb3'],['8','lunar-jump.sb3'],['9','polar-station.sb3']]){
  test('game lesson '+number+' offers the native project before the ZIP',async({page})=>{
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    const manifest=JSON.parse(readFileSync('public-content/data/lessons.json','utf8'))
    const lesson=manifest.find(row=>row.courseId==='game-development'&&row.displayNumber===number)
    await page.goto('./#/course/game-development/lesson/'+lesson.id+'?section=projects')
    const card=page.locator('[data-lesson-disclosure=group-projects] .practice-card').first()
    await card.locator(':scope > summary').click()
    const first=card.locator('a[download]').first()
    const directory='lesson-packs/'+(['6','8','9'].includes(number)?'game-02':'game-01')+'/0'+number+'/'
    const path=directory+filename
    await expect(first).toHaveAttribute('href',path)
    const [download]=await Promise.all([page.waitForEvent('download'),first.click()])
    expect(download.suggestedFilename()).toBe(filename)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+path))
    const archive=card.getByRole('link',{name:'Скачать полный комплект (.zip)',exact:true})
    const [zip]=await Promise.all([page.waitForEvent('download'),archive.click()])
    expect(readFileSync(await zip.path())).toEqual(readFileSync('public-content/'+directory+'project-solutions.zip'))
    await expect(card.getByRole('link',{name:'Скачать описание проекта',exact:true})).toHaveCount(0)
  })
}

test('Paint lesson 5 offers a direct blank PNG before separately labeled answer frames',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/pc-user/lesson/pc-user-drive-1GEWK4QOnEbYEIwE11oVAyvmGGPa63LBD?section=projects')
  const card=page.locator('[data-lesson-disclosure=group-projects] .practice-card').first()
  await card.locator(':scope > summary').click()
  const directory='lesson-packs/pc-01/05/'
  const labels=['Скачать заготовку для Paint (.png)','Скачать пример 1: выключен (.png)','Скачать пример 2: жёлтый (.png)','Скачать пример 3: вспышка (.png)','Скачать полный комплект (.zip)','Скачать стартовый комплект']
  const names=['00-lighthouse-starter.png','01-off.png','02-on.png','03-flash.png','project-solutions.zip','project-starter.zip']
  await expect(card.locator('a[download]').first()).toHaveText(labels[0])
  for(const [i,label] of labels.entries()){
    const link=card.getByRole('link',{name:label,exact:true})
    await expect(link).toHaveAttribute('href',directory+names[i])
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(names[i])
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+directory+names[i]))
  }
})
