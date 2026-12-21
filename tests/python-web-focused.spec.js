import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import {fixtureCSV,managedItems} from './sheet-fixture.js'

const installFeed=(page,list=managedItems)=>page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fixtureCSV([],list)}))

test('python-0188 site-first rollout remains playable through the old same-ID marker',async({page})=>{
  const old=JSON.parse(readFileSync(new URL('./fixtures/python-0188-old-drive-marker.json',import.meta.url),'utf8')).material
  await installFeed(page,managedItems.map(x=>x.id===old.id?old:x))
  await page.goto('./#/material/python/lunar-source')
  await expect(page.getByRole('heading',{level:1})).toHaveText('Мягкая посадка в Turtle')
  const link=page.getByRole('link',{name:'Открыть практикум',exact:true})
  const [popup]=await Promise.all([page.waitForEvent('popup'),link.click()])
  await popup.getByRole('button',{name:'Ровно порог',exact:true}).click()
  await expect(popup.locator('#status')).toHaveText('Мягкая посадка')
  await popup.close()
  await expect(page.getByRole('link',{name:'Скачать для работы без интернета (.zip)',exact:true})).toBeVisible()
})

test('python-0189 browser launch and original editable code stay distinct',async({page})=>{
  await installFeed(page)
  await page.goto('./#/material/python/pyxel-jump')
  await expect(page.getByRole('heading',{level:1})).toHaveText('Pyxel Jump: сначала сыграй, затем измени прыжок')
  await expect(page.getByRole('link',{name:'Запустить игру',exact:true})).toHaveAttribute('href','https://kitao.dev/pyxel/showcase/examples/02-jump-game')
  await expect(page.getByRole('link',{name:/Оригинальный ресурс/})).toHaveAttribute('href','https://github.com/kitao/pyxel/blob/main/python/pyxel/examples/02_jump_game.py')
  await expect(page.locator('.resource-guide')).toContainText('assets/jump_game.pyxres')
})

test('web-7002 tutorial includes the extra global-frame step',async({page})=>{
  await installFeed(page)
  await page.goto('./#/material/web-development/lab-js-frames')
  await expect(page.locator('.resource-guide')).toContainText('const a = twice(3); console.log(a);')
  await expect(page.locator('main')).toContainText('глобальный кадр показывает a = 6')
  await expect(page.locator('main')).not.toContainText('e permanent link')
})


test('python-0189 old published Drive marker still launches the real game',async({page})=>{
  const original='https://github.com/kitao/pyxel/blob/main/python/pyxel/examples/02_jump_game.py'
  await installFeed(page,managedItems.map(x=>x.id==='python-0189'?{...x,demo:{...x.demo,url:original}}:x))
  await page.goto('./#/material/python/pyxel-jump')
  await expect(page.getByRole('link',{name:'Запустить игру',exact:true})).toHaveAttribute('href','https://kitao.dev/pyxel/showcase/examples/02-jump-game')
  await expect(page.getByRole('link',{name:/Оригинальный ресурс/})).toHaveAttribute('href',original)
})
