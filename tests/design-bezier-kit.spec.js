import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
const dir='public-content/courses/design/materials/design-7105/'
for(const width of [375,1280])test('Bézier game plus editable six-to-three node exercise '+width,async({page})=>{
 await page.setViewportSize({width,height:800})
 await page.goto('./#/material/design/design-bezier-game')
 await expect(page.getByRole('heading',{name:'The Bézier Game',level:1})).toBeVisible()
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://bezier.method.ac/')
 await expect(page.getByText(/пройди углы по кругу с Shift/)).toBeVisible()
 for(const [label,file] of [['Скачать редактируемую заготовку (.svg)','greenhouse-drop-starter.svg'],['Скачать готовый пример (.svg)','greenhouse-drop-example.svg']]){
  const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
  const source=readFileSync(await download.path())
  expect(source).toEqual(readFileSync(dir+file))
  const parsed=await page.evaluate((xml)=>{
   const doc=new DOMParser().parseFromString(xml,'image/svg+xml')
   const paths=[...doc.querySelectorAll('path')].map(p=>({id:p.id,curves:(p.getAttribute('d').match(/C/g)||[]).length,closed:p.getAttribute('d').endsWith(' Z')}))
   return {paths,err:!!doc.querySelector('parsererror'),external:!!doc.querySelector('script, image, use, foreignObject')}
  },source.toString('utf8'))
  expect(parsed).toEqual({paths:[{id:'drop-reference',curves:6,closed:true},...(file.endsWith('example.svg')?[{id:'drop-simple',curves:3,closed:true}]:[])],err:false,external:false})
 }
})
