import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import files from '../src/native-project-downloads.json' with {type:'json'}

const cases=Object.entries(files).flatMap(([id,assets])=>Object.entries(assets)
  .filter(([archive])=>/^lesson-packs\/(?:pc-01\/0[1-4]|pc-02\/(?:07|10))\/project-solutions\.zip$/.test(archive))
  .flatMap(([archive,entries])=>entries.filter(x=>x.path.endsWith('.txt')).map(x=>({id,archive,...x}))))
test('Six early PC projects expose direct original TXT without losing archives',async({page})=>{
  expect(cases).toHaveLength(6)
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:375,height:844})
  for (const {id,archive,path,label} of cases) {
    await page.goto('./#/course/pc-user/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('[data-lesson-disclosure^=card-projects-]').first()
    await card.locator(':scope > summary').click()
    await expect(card.locator('a[download]').first()).toHaveAttribute('href',path)
    await expect(card.locator('a[href="'+archive+'"]')).toBeVisible()
    const preview=card.locator('.pc-text-preview')
    await preview.locator('summary').click()
    const expected=readFileSync('public-content/'+path)
    await expect(preview.locator('pre')).toHaveText(expected.toString().trim())
    const [download]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:label,exact:true}).click()])
    const hash=content=>createHash('sha256').update(content).digest('hex')
    expect(hash(readFileSync(await download.path()))).toBe(hash(expected))
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(376)
  }
})
