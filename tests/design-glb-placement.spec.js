import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

test('The GLB sample downloads and belongs to Blender, not a flat branding lesson',async({page})=>{
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.setViewportSize({width:390,height:844})
  await page.goto('./#/material/design/design-glb-orbit')
  await expect(page.getByRole('heading',{name:'Материал после экспорта в GLB'})).toBeVisible()
  const file=page.getByRole('link',{name:'Скачать учебную 3D-модель (.glb)',exact:true})
  const [d]=await Promise.all([page.waitForEvent('download'),file.click()])
  const actual=readFileSync(await d.path())
  expect(actual).toEqual(readFileSync('public-content/courses/design/materials/design-8002/signal-shader-preview.glb'))
  expect(actual.subarray(0,4).toString()).toBe('glTF')
  const payload=JSON.parse(actual.subarray(20,20+actual.readUInt32LE(12)).toString())
  expect(payload.meshes).toHaveLength(3)
  expect(payload.materials[0].pbrMetallicRoughness.roughnessFactor).toBeCloseTo(.7)
  expect(payload.materials[1].pbrMetallicRoughness.roughnessFactor).toBeCloseTo(.25)
  await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href','https://sandbox.babylonjs.com/')
  for(const [id,present] of [
    ['design-drive-1ZczegGqVjgQzB-kuKKjBNvZZPvhXRKzP',true],
    ['design-drive-1ksFv24wtkl2KM0s_fsnFLn6lhehuEmhM',true],
    ['design-drive-1mZBBmLKYeJhvth2Ux7XPldEQT2npiDEL',true],
    ['design-drive-1PAeRFwx80gdHli5qZ_cmwoTLk7ovPFsr',false]
  ]){
    await page.goto('./#/course/design/lesson/'+id)
    const tab=page.getByRole('navigation',{name:'Материалы урока'}).getByRole('link',{name:/Доп.*материалы/i})
    await tab.click()
    const match=page.locator('a[href*="design-glb-orbit"]')
    if(present)await expect(match.first()).toBeVisible();else await expect(match).toHaveCount(0)
  }
})
