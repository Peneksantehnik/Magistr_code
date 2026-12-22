import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import cfg from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

test.beforeEach(async({page})=>{
 await page.route(cfg.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv',body:fallback.csv}))
})
test('Hero guest card identifies agent action and right bridge without changing its source',async({page})=>{
 await page.goto('./#/material/game-development/game-more-hero-paired-agent')
 await expect(page.getByRole('heading',{level:1})).toContainText('Hero’s Journey')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://studio.code.org/courses/hero/units/1/lessons/1/levels/4')
 await expect(page.getByText(/^На уровне 4 вложи move forward/)).toBeVisible()
 await expect(page.getByText(/^Игра показывает «Puzzle 4 completed»/)).toBeVisible()
})
test('WAV card preserves the reference and delivers current Python bytes',async({page})=>{
 const root='courses/python/materials/python-0154/'
 await page.goto('./#/material/python/wav-tone-meter')
 await expect(page.getByRole('link',{name:'Скачать аудио'})).toHaveAttribute('href',root+'tone.wav')
 await expect(page.getByText('py -3 solution.py 440',{exact:true})).toBeVisible()
 await expect(page.getByText('py -3 solution.py 660',{exact:true})).toBeVisible()
 await page.getByText('Показать решение',{exact:true}).click()
 const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать решение',exact:true}).click()])
 expect(d.suggestedFilename()).toBe('solution.py')
 expect(readFileSync(await d.path()).equals(readFileSync('public-content/'+root+'solution.py'))).toBe(true)
})
