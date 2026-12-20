import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

for(const [slug,stem] of [
 ['design-design-07-pencil','component-lab'],
 ['design-design-07-penmark','pen-nib-lab']
]){
 test('Design practice opens and exports without a Penpot account: '+stem,async({page})=>{
  await page.setViewportSize({width:375,height:720})
  await page.goto('./#/material/design/'+slug)
  const lab=page.getByRole('link',{name:'Открыть практикум',exact:true})
  const [copy]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать практикум (.html)',exact:true}).click()])
  const href=await lab.getAttribute('href')
  expect(copy.suggestedFilename()).toBe(stem+'.html')
  expect(readFileSync(await copy.path())).toEqual(readFileSync('public-content/'+href))
  const [popup]=await Promise.all([page.waitForEvent('popup'),lab.click()])
  await popup.setViewportSize({width:375,height:720})
  const example=async label=>{
   const [file]=await Promise.all([popup.waitForEvent('download'),popup.getByRole('button',{name:label,exact:true}).click()])
   return readFileSync(await file.path())
  }
  if(stem==='component-lab'){
   await expect(popup.getByRole('heading',{name:'Одна кнопка, три состояния',exact:true})).toBeVisible()
   await popup.getByLabel('Надпись').fill('Кружок & друзья')
   await popup.getByLabel('Основной акцент').selectOption('violet')
   await expect(popup.locator('#contrast')).toContainText('9.27:1')
   const svg=(await example('Скачать SVG с тремя состояниями')).toString()
   expect(svg).toContain('Кружок &amp; друзья')
   expect(svg.match(/width="194" height="36"/g)).toHaveLength(3)
  }else{
   await expect(popup.getByRole('heading',{name:'Из пера в пиктограмму',exact:true})).toBeVisible()
   await expect(popup.locator('#small [id^=decor]')).toHaveCount(3)
   await popup.getByLabel('Убрать мелкий декор').check()
   await popup.getByLabel('Цвет пера').selectOption('pine')
   await expect(popup.locator('#small [id^=decor]')).toHaveCount(0)
   const svg=(await example('Скачать SVG')).toString()
   expect(svg).toContain('#16624E')
   expect(svg).toContain('id="slit"')
   expect(svg).toContain('id="hole"')
   for(const size of [24,64]){
    const png=await example('Скачать PNG '+size+' px')
    expect([png.readUInt32BE(16),png.readUInt32BE(20)]).toEqual([size,size])
   }
  }
  expect(await popup.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(375)
  await popup.close()
 })
}
