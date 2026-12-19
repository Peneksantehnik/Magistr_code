import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import {readFileSync} from 'node:fs'

test('project download labels distinguish an actual project from a ZIP with only a brief',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  const manifest=JSON.parse(readFileSync('public-content/data/lessons.json','utf8'))
  for(const [course,number,label] of [['game-development','1','Скачать описание проекта'],['pc-user','9','Скачать текстовые материалы проекта'],['web-development','12','Скачать описание проекта'],['python','3','Скачать полный комплект (.zip)']]){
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
