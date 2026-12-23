import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
const dir='public-content/courses/design/materials/design-7209/'
for(const width of [375,1280])test('Blender collision lab keeps source and both editable models '+width,async({page})=>{
 await page.setViewportSize({width,height:850})
 await page.goto('./#/material/design/design-blender-collision')
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://docs.blender.org/manual/ru/4.5/physics/rigid_body/properties/collisions.html')
 for(const [kind,label] of [['starter','заготовку Box'],['example','пример Sphere']]){
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать '+label+' (.blend)',exact:true}).click()])
  expect(readFileSync(await d.path())).toEqual(readFileSync(dir+'collision-shape-'+kind+'.blend'))
 }
})
