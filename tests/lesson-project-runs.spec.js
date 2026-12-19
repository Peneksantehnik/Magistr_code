import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import runs from '../src/lesson-project-runs.json' with {type:'json'}
import cfg from '../src/sheet-config.json' with {type:'json'}
import {fixtureCSV} from './sheet-fixture.js'

for(const [id,run] of Object.entries(runs)){
  test('runs the same beginner Python project that it downloads: '+id,async({page})=>{
    await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV()}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/python/lesson/'+id+'?section=projects')
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    const card=group.locator('.practice-card').filter({has:page.locator('[data-project-run]')})
    await card.locator(':scope > summary').click()
    const preview=card.locator('[data-project-run]')
    await preview.getByRole('button',{name:'Запустить демо',exact:true}).click()
    await expect(preview.getByRole('status')).toHaveText('Выполнено',{timeout:65000})
    expect((await preview.locator('#output').textContent()).trimEnd()).toBe(run.expected)
    const link=card.locator('a[download]').first()
    await expect(link).toHaveText('Скачать готовую программу (.py)')
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(run.path.split('/').at(-1))
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+run.path))
    expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
  })
}
