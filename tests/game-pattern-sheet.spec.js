import {test,expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
import {readFileSync} from 'node:fs'

for (const width of [375,1280]) {
 test('Pattern: guest guide and two actual SVG downloads at '+width,async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width,height:850})
  await page.goto('./#/material/game-development/game-more-pattern-clue-first')
  await expect(page.getByRole('heading',{level:1})).toContainText('Simon Tatham Pattern')
  await expect(page.getByText(/^В игре открой Type → Custom…/)).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/pattern.html')
  const downloads = [
    ['Скачать рабочий лист (.svg)','signal-flag-nonogram.svg'],
    ['Скачать ключ к первому полю (.svg)','signal-flag-solution.svg']
  ]
  for(const [label,file] of downloads) {
   const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
   expect(d.suggestedFilename()).toBe(file)
   expect(readFileSync(await d.path()).equals(readFileSync('public-content/courses/game-development/materials/game-development-8405/'+file))).toBe(true)
  }
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
 })
}
