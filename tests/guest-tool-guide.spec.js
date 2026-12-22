import {test,expect} from '@playwright/test'
const cases=[
 ['#/material/pc-user/tool-ascii-paper-flow','ASCIIFlow: схема, которой хватает обычного .txt','нажми Enter','https://asciiflow.com/'],
 ['#/material/design/design-font-gauntlet-width','Font Gauntlet: уместить заголовок без сжатия','Открой встроенный Arizona','https://fontgauntlet.com/'],
 ['#/material/design/design-glyphr-three-glyphs','Glyphr Studio: три знака как собственный шрифт','Live preview → Glyphr Studio','https://www.glyphrstudio.com/app/']
]
for(const [route,title,instruction,href] of cases){
 test(title,async({page})=>{
  await page.setViewportSize({width:390,height:844})
  await page.goto('./'+route)
  await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible()
  await expect(page.getByText(instruction,{exact:false})).toBeVisible()
  expect(await page.locator('a[href="'+href+'"]').count()).toBeGreaterThan(0)
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
 })
}
