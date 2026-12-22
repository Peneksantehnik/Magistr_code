import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

test('Unity 7110 opens the public lab and offers the exact offline archive',async({page})=>{
  const route='./#/material/unity-development/unity-gdq-shader-pipeline-observe'
  const root='courses/unity-development/materials/unity-development-7110/'
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto(route)
  await expect(page.getByRole('heading',{name:'Маска маяка: цвет и прозрачность по отдельности',exact:true,level:1})).toBeVisible()
  const file=page.getByRole('link',{name:'Скачать для работы без интернета (.zip)',exact:true})
  const [d]=await Promise.all([page.waitForEvent('download'),file.click()])
  const filename=await d.path()
  expect(d.suggestedFilename()).toBe('shader-mask-offline.zip')
  expect(readFileSync(filename)).toEqual(readFileSync('public-content/'+root+'shader-mask-offline.zip'))
  expect(execFileSync('unzip',['-p',filename,'shader-mask-lab.html'])).toEqual(readFileSync('public-content/'+root+'shader-mask-lab.html'))
  const [lab]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
  const snapshot=()=>lab.locator('#trial path').evaluateAll(nodes=>nodes.map(node=>node.getAttribute('d')))
  const before=await snapshot()
  await lab.getByLabel('Оттенок маски').selectOption('cyan')
  await expect(lab.getByRole('status')).toContainText('голубой · 100%')
  await lab.getByLabel('Непрозрачность маски').press('ArrowLeft')
  await expect(lab.getByRole('status')).toContainText('75% · изменено параметров: 2')
  await lab.getByRole('button',{name:'Вернуть эталон'}).press('Enter')
  await expect(lab.getByRole('status')).toContainText('100% · изменено параметров: 0')
  expect(await snapshot()).toEqual(before)
})
