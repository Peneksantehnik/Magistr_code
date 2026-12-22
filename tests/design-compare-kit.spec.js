import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
const dir='public-content/courses/design/materials/design-7108/'
for(const width of [375,1280])test('Can’t Unsee links and original offline SVG kit at '+width,async({page})=>{
 await page.setViewportSize({width,height:800})
 await page.goto('./#/material/design/design-cant-unsee')
 await expect(page.getByRole('heading',{name:'Can’t Unsee',exact:true,level:1})).toBeVisible()
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://cantunsee.space/')
 await expect(page.getByText('удерживай Compare или Shift',{exact:false})).toBeVisible()
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText('Enter перевёл с Easy 1/18 на Easy 2/18',{exact:false})).toBeVisible()
 let files={}
 for(const [name,file] of [['Скачать редактируемую заготовку (.svg)','club-cards-starter.svg'],['Скачать полный комплект (.zip)','club-cards-practice.zip']]){
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name,exact:true}).click()])
  const path=await d.path();files[file]=path
  expect(d.suggestedFilename()).toBe(file)
  expect(readFileSync(path)).toEqual(readFileSync(dir+file))
 }
 const arc=files['club-cards-practice.zip']
 expect(execFileSync('unzip',['-t',arc],{encoding:'utf8'})).toContain('No errors detected')
 expect(execFileSync('unzip',['-p',arc,'club-cards-starter.svg'])).toEqual(readFileSync(files['club-cards-starter.svg']))
 expect(execFileSync('unzip',['-p',arc,'answer.txt'],{encoding:'utf8'})).toContain('варианте А время')
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
})
