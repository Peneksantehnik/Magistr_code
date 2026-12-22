import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const id='pc-user-drive-1607dJW29fH85h7xd0YJMwZdSdrBOoreX'
const dir='public-content/lesson-packs/pc-10/50/'
for(const width of [375,1280])test('PC 50 printable museum worksheet and example at '+width,async({page})=>{
  await page.setViewportSize({width,height:800})
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/pc-user/lesson/'+id)
  const group=page.locator('[data-lesson-disclosure=group-projects]')
  await group.locator(':scope > summary').click()
  const card=group.locator('.practice-card').filter({hasText:'Самостоятельная выставка «Робот и Маяк»'})
  await card.locator(':scope > summary').click()
  const download=async(label,name)=>{
    const [d]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:label,exact:true}).click()])
    const f=await d.path()
    expect(d.suggestedFilename()).toBe(name)
    expect(readFileSync(f)).toEqual(readFileSync(dir+name))
    return f
  }
  await expect(card.locator('a[download]').first()).toHaveText('Скачать лист для печати (.pdf)')
  const pdfA=await download('Скачать лист для печати (.pdf)','museum-floor-starter.pdf')
  const pdfB=await download('Скачать заполненный пример (.pdf)','museum-floor-example.pdf')
  const bundle=await download('Скачать полный комплект (.zip)','project-solutions.zip')
  await download('Скачать условие','project.md')
  expect(execFileSync('unzip',['-t',bundle],{encoding:'utf8'})).toContain('No errors detected')
  expect(readFileSync(pdfA)).toEqual(execFileSync('unzip',['-p',bundle,'solution/museum-floor-starter.pdf']))
  expect(readFileSync(pdfB)).toEqual(execFileSync('unzip',['-p',bundle,'solution/museum-floor-example.pdf']))
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
})
