import {test,expect} from '@playwright/test'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const id='pc-user-drive-1cBYvzArVBI74GYgotgtYe2mCUOnRC9Lo'
const packed=pathname=>pathname.includes('/lesson-packs/')&&pathname.endsWith('.json')
test('home never loads all practice packs; direct lesson fetches and reuses only one',async({page})=>{
  const manifests=[]
  page.on('request',req=>{const p=new URL(req.url()).pathname;if(packed(p))manifests.push(p.split('/').at(-1))})
  await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/')
  await expect(page.getByRole('heading',{level:1})).not.toHaveText('')
  expect(manifests).toEqual([])
  await page.evaluate(id=>location.hash='#/course/pc-user/lesson/'+id+'?section=tasks',id)
  const file=page.getByRole('link',{name:'Скачать задания в Excel (.xlsx)',exact:true})
  await expect(file).toBeVisible()
  expect(manifests).toEqual(['pc-06.json'])
  await page.evaluate(id=>location.hash='#/course/pc-user/lesson/'+id+'?section=extra',id)
  await expect(page.getByRole('link',{name:'Скачать доп. задания в Excel (.xlsx)',exact:true})).toBeVisible()
  expect(manifests).toEqual(['pc-06.json'])
})

test('temporary manifest error is visible and retry recovers native files',async({page})=>{
  await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  let count=0
  await page.route('**/lesson-packs/pc-06.json*',r=>++count===1?r.fulfill({status:503,body:'Later'}):r.continue())
  await page.goto('./#/course/pc-user/lesson/'+id+'?section=tasks')
  await expect(page.getByText('Файлы урока не загрузились.',{exact:false})).toBeVisible()
  await page.getByRole('button',{name:'Повторить загрузку урока',exact:true}).click()
  await expect(page.getByRole('link',{name:'Скачать задания в Excel (.xlsx)',exact:true})).toBeVisible()
  expect(count).toBe(2)
})
