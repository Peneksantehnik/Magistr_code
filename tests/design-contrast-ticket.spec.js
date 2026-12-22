import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

for(const width of [375,1280])test('Guest contrast exercise offers editable original files at '+width,async({page})=>{
  await page.setViewportSize({width,height:820})
  await page.goto('./#/material/design/design-webaim-color')
  await expect(page.getByRole('heading',{level:1})).toHaveText('WebAIM: три пары контраста')
  await expect(page.getByRole('link',{name:'Открыть упражнение'})).toHaveAttribute('href','https://webaim.org/resources/contrastchecker/')
  await expect(page.getByText('Три исходных пары и одна исправленная.',{exact:false})).toBeVisible()
  for (const [label,name] of [['Скачать редактируемую заготовку (.svg)','planetarium-contrast-starter.svg'],['Скачать готовый пример (.svg)','planetarium-contrast-example.svg'],['Скачать полный комплект (.zip)','planetarium-contrast.zip']]){
    const link=page.getByRole('link',{name:label,exact:true})
    const [file]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(readFileSync(await file.path())).toEqual(readFileSync('public-content/courses/design/materials/design-7202/'+name))
  }
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
})
