import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import direct from '../src/lesson-downloads.json' with {type:'json'}
import {fixtureCSV} from './sheet-fixture.js'

test('Excel practice and projects download actual XLSX, not internal metadata or a brief',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  for(const [id,p] of Object.entries(direct).filter(([,p])=>p.practice?.endsWith('.xlsx'))){
    await page.goto('./#/course/pc-user/lesson/'+id)
    const tasks=page.locator('[data-lesson-disclosure=group-tasks]')
    await tasks.locator(':scope > summary').click()
    const primary=tasks.locator('a[download]').first()
    await expect(primary).toHaveText('Скачать задания в Excel (.xlsx)')
    await expect(primary).toHaveAttribute('href',p.practice)
    const [download]=await Promise.all([page.waitForEvent('download'),primary.click()])
    expect(download.suggestedFilename()).toMatch(/\.xlsx$/)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+p.practice))
    const project=page.locator('[data-lesson-disclosure=group-projects]')
    await project.locator(':scope > summary').click()
    await project.locator('.practice-card > summary').click()
    await expect(project.locator('a[download]').first()).toHaveAttribute('href',p.project)
    await expect(project.getByRole('link',{name:'Скачать готовый пример (.xlsx)',exact:true})).toHaveAttribute('href',p.example)
  }
})
test('a verified single-file Python program is directly downloadable beside a browser demo',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV()}))
  await page.goto('./#/material/python/fair-split')
  await expect(page.getByRole('button',{name:'Запустить демо'})).toBeVisible()
  const a=page.getByRole('link',{name:'Скачать программу (.py)',exact:true})
  const [file]=await Promise.all([page.waitForEvent('download'),a.click()])
  expect(file.suggestedFilename()).toBe('solution.py')
  expect(readFileSync(await file.path())).toEqual(readFileSync('public-content/courses/python/materials/python-0021/solution.py'))
})

for(const [id,p] of Object.entries(direct).filter(([,p])=>p.practice?.endsWith('.docx')))test('Word practice and project offer real editable DOCX files: '+id,async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/course/pc-user/lesson/'+id)
  const check=async(link,path,label)=>{
    await expect(link).toHaveText(label)
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toMatch(/\.docx$/)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+path))
  }
  for(const [key,path,label] of [['tasks',p.practice,'Скачать задания в Word (.docx)'],['extra',p.extra,'Скачать доп. задания в Word (.docx)']]){
    const group=page.locator('[data-lesson-disclosure=group-'+key+']')
    await group.locator(':scope > summary').click()
    await check(group.locator('a[download]').first(),path,label)
  }
  const project=page.locator('[data-lesson-disclosure=group-projects]')
  await project.locator(':scope > summary').click()
  await project.locator('.practice-card > summary').click()
  await check(project.locator('a[download]').first(),p.project,'Скачать заготовку проекта (.docx)')
  await check(project.getByRole('link',{name:'Скачать готовый пример (.docx)',exact:true}),p.example,'Скачать готовый пример (.docx)')
})

test('PowerPoint 19 tasks offer separate editable lesson decks',async({page})=>{
  const id='pc-user-drive-1eGJvLzHgHKshDMFZoFnyEoOmgznIggB2'
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  for(const [section,key,label] of [
    ['tasks','practice','Скачать задания в PowerPoint (.pptx)'],
    ['extra','extra','Скачать доп. задания в PowerPoint (.pptx)'],
  ]){
    await page.goto('./#/course/pc-user/lesson/'+id+'?section='+section)
    const group=page.locator('[data-lesson-disclosure=group-'+section+']')
    const link=group.getByRole('link',{name:label,exact:true})
    await expect(link).toBeVisible()
    await expect(link).toHaveAttribute('href',direct[id][key])
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+direct[id][key]))
  }
})
