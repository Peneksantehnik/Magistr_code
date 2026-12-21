import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import {fixtureCSV} from './sheet-fixture.js'

test('python-0188 guest starts standalone lab and downloads the full offline kit',async({page})=>{
  const root='public-content/courses/python/materials/python-0188/'
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV()}))
  await page.setViewportSize({width:375,height:835})
  await page.goto('./#/material/python/lunar-source')
  await expect(page.getByRole('heading',{level:1})).toHaveText('Лунная станция: порог посадки')
  const [popup]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
  await popup.getByRole('button',{name:'Быстро: 6',exact:true}).click()
  await expect(popup.locator('#status')).toHaveText('Слишком быстро')
  await popup.getByRole('button',{name:'Медленно: 2',exact:true}).click()
  await expect(popup.locator('#status')).toHaveText('Мягкая посадка')
  await popup.close()
  for (const [label,name] of [['Скачать для работы без интернета (.zip)','lunar-threshold.zip'],['Скачать образец: starter.py','starter.py'],['Скачать образец: solution.py','solution.py']]) {
    const [f]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
    const filepath=await f.path()
    expect(f.suggestedFilename()).toBe(name)
    expect(readFileSync(filepath)).toEqual(readFileSync(root+name))
    if(name.endsWith('.zip'))expect(execFileSync('unzip',['-p',filepath,'lunar-threshold.html'])).toEqual(readFileSync(root+'lunar-threshold.html'))
  }
})
