import {test,expect} from '@playwright/test'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
const route='./#/material/design/design-boolean-game'
const code='public-content/courses/design/materials/design-7106/'
for(const width of [375,1280])test('Boolean Game has working native student files at '+width,async({page})=>{
 await page.setViewportSize({width,height:800})
 await page.goto(route)
 await expect(page.getByRole('heading',{name:'The Boolean Game',exact:true,level:1})).toBeVisible()
 await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href','https://boolean.method.ac/')
 await page.getByText('Язык и условия доступа',{exact:true}).click()
 await expect(page.getByText(/Пройдены Mute \(Union\), Moon \(Subtract\) и App Icon \(Intersect\)/)).toBeVisible()
 for(const [label,file] of [['Скачать редактируемую заготовку (.svg)','porthole-starter.svg'],['Скачать готовый пример (.svg)','porthole-example.svg'],['Скачать полный комплект (.zip)','porthole-kit.zip']]){
  const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
  const local=await download.path()
  expect(readFileSync(local)).toEqual(readFileSync(code+file))
  if(file.endsWith('.zip')){
   const dir=mkdtempSync(join(tmpdir(),'boolean-porthole-'))
   try{execFileSync('python3',['-m','zipfile','-e',local,dir])
    for(const n of ['porthole-starter.svg','porthole-example.svg'])expect(readFileSync(join(dir,n))).toEqual(readFileSync(code+n))
    expect(readFileSync(join(dir,'README.txt'),'utf8')).toContain('Контур → Разность')
    expect(readFileSync(join(dir,'porthole-example.png')).readUInt32BE(16)).toBe(384)
   }finally{rmSync(dir,{force:true,recursive:true})}
  }
 }
})
