import {test,expect} from '@playwright/test'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
const route='./#/material/unity-development/unity-creator-puzzle-one-clue'
const root='public-content/courses/unity-development/materials/unity-development-7117/'
test('marble practice has guest-ready HTML and the exact offline archive',async({page})=>{
  await page.goto(route)
  await expect(page.getByRole('heading',{name:'Шарик и одна подсказка',exact:true,level:1})).toBeVisible()
  const a=page.getByRole('link',{name:'Открыть практикум',exact:true})
  const html=await a.getAttribute('href')
  expect(html).toBe('courses/unity-development/materials/unity-development-7117/clue-marble.html')
  for(const [label,file] of [['Скачать практикум (.html)','clue-marble.html'],['Скачать для работы без интернета (.zip)','clue-marble-offline.zip']]){
    const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
    const local=await download.path()
    expect(readFileSync(local)).toEqual(readFileSync(root+file))
    if(file.endsWith('.zip')){
      const folder=mkdtempSync(join(tmpdir(),'clue-marble-'))
      try{
        execFileSync('python3',['-m','zipfile','-e',local,folder])
        for(const n of ['clue-marble.html','task.md','instructions.md'])expect(readFileSync(join(folder,n))).toEqual(readFileSync(root+n))
      }finally{rmSync(folder,{force:true,recursive:true})}
    }
  }
  await page.goto('./'+html)
  await page.emulateMedia({reducedMotion:'reduce'})
  const geometry=await page.locator('.tracks path').evaluateAll(es=>es.map(e=>e.getAttribute('d')))
  await expect(page.locator('#hint')).toBeHidden()
  await page.getByRole('button',{name:'Дорожка 3',exact:true}).click()
  await page.getByLabel('Почему ты её выбрал?').selectOption({label:'Попробовал наугад'})
  await page.getByRole('button',{name:'Запустить шарик'}).click()
  await expect(page.getByRole('status')).toContainText('тупике')
  await page.getByRole('button',{name:'Б · со знаком',exact:true}).click()
  await expect(page.locator('#hint')).toBeVisible()
  expect(await page.locator('.tracks path').evaluateAll(es=>es.map(e=>e.getAttribute('d')))).toEqual(geometry)
  await page.getByRole('button',{name:'Дорожка 2',exact:true}).click()
  await page.getByLabel('Почему ты её выбрал?').selectOption({label:'Заметил знак'})
  await page.getByRole('button',{name:'Запустить шарик'}).click()
  await expect(page.getByRole('status')).toContainText('дошёл')
  await expect(page.locator('#first-a')).toHaveText('№ 3 · Попробовал наугад')
  await expect(page.locator('#first-b')).toHaveText('№ 2 · Заметил знак')
})
