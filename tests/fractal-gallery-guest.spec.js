import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import {fixtureCSV, managedItems} from './sheet-fixture.js'

const feed=(page,list=managedItems)=>page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV([],list)}))

test('python-0214 compare and native files guest path',async({page})=>{
  const root='public-content/courses/python/materials/python-0214/'
  await feed(page)
  await page.setViewportSize({width:375,height:835})
  await page.goto('./#/material/python/turtle-fractal')
  await expect(page.getByRole('heading',{level:1})).toHaveText('Живое дерево: рекурсия как рисунок')
  await expect(page.getByRole('link',{name:/Источник идеи/})).toHaveAttribute('href','https://inventwithpython.com/recursion/chapter9.html#calibre_link-348')
  const [popup]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
  await popup.locator('#depth').fill('5')
  await popup.getByRole('button',{name:'Сравнить',exact:true}).press('Enter')
  await expect(popup.locator('#left-total')).toHaveText('15')
  await expect(popup.locator('#right-total')).toHaveText('31')
  await popup.close()
  for (const [label,name] of [['Скачать для работы без интернета (.zip)','fractal-gallery.zip'],['Скачать образец: starter.py','starter.py'],['Скачать образец: solution.py','solution.py'],['Скачать образец: sample-depth4.svg','sample-depth4.svg'],['Скачать образец: sample-depth6.svg','sample-depth6.svg']]) {
    const [f]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
    const filepath=await f.path()
    expect(f.suggestedFilename()).toBe(name)
    expect(readFileSync(filepath)).toEqual(readFileSync(root+name))
    if(name.endsWith('.zip'))expect(execFileSync('unzip',['-p',filepath,'fractal-gallery.html'])).toEqual(readFileSync(root+'fractal-gallery.html'))
  }
})

test('python-0214 site-first rollout keeps exact old Drive marker playable',async({page})=>{
  const old=JSON.parse(readFileSync(new URL('./fixtures/python-0214-old-drive-marker.json',import.meta.url),'utf8')).material
  await feed(page,managedItems.map(x=>x.id===old.id?old:x))
  await page.goto('./#/material/python/turtle-fractal')
  await expect(page.getByRole('heading',{level:1})).toHaveText(old.title)
  const [popup]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
  await expect(popup.locator('#right-total')).toHaveText('15')
  await popup.close()
})
