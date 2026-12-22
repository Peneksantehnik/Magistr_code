import {test,expect} from '@playwright/test'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
const material='./#/material/design/design-pureref-design-evidence'
const path='public-content/courses/design/materials/design-8107/'
const files=[
  ['Скачать редактируемую заготовку (.svg)','reference-board-starter.svg'],
  ['Скачать готовый пример (.svg)','reference-board-example.svg'],
  ['Скачать полный комплект (.zip)','reference-board-offline.zip'],
]
for(const width of [375,1280]){
  test('reference board downloads as editable files at '+width,async({page})=>{
    await page.setViewportSize({width,height:900})
    await page.goto(material)
    await expect(page.getByRole('heading',{name:'Доска референсов: три пары, один свой эскиз',exact:true,level:1})).toBeVisible()
    await expect(page.getByText('Выполни по инструкции ниже',{exact:true})).toBeVisible()
    await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveCount(0)
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(width)
    for(const [label,f] of files){
      const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
      const local=await d.path()
      expect(readFileSync(local)).toEqual(readFileSync(path+f))
      if(f.endsWith('.zip')){
        const folder=mkdtempSync(join(tmpdir(),'reference-board-'))
        try{
          execFileSync('python3',['-m','zipfile','-e',local,folder])
          for(const [_,f2] of files.slice(0,2))expect(readFileSync(join(folder,f2))).toEqual(readFileSync(path+f2))
          expect(readFileSync(join(folder,'НАЧНИТЕ.txt'),'utf8')).toContain('шесть')
        }finally{rmSync(folder,{force:true,recursive:true})}
      }
    }
  })
}
