import {test,expect} from '@playwright/test'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
const route='./#/material/unity-development/unity-gem-hunter-match-missed'
const root='public-content/courses/unity-development/materials/unity-development-7119/'
test('tile swap distinguishes accepted and rejected moves with stable downloads',async({page})=>{
  await page.goto(route)
  await expect(page.getByRole('heading',{name:'Три фишки: принять ход или вернуть?',exact:true,level:1})).toBeVisible()
  const a=page.getByRole('link',{name:'Открыть практикум',exact:true})
  const html=await a.getAttribute('href')
  expect(html).toBe('courses/unity-development/materials/unity-development-7119/tile-swap.html')
  for(const [label,file] of [['Скачать практикум (.html)','tile-swap.html'],['Скачать для работы без интернета (.zip)','tile-swap-offline.zip']]){
    const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:label,exact:true}).click()])
    const local=await download.path()
    expect(readFileSync(local)).toEqual(readFileSync(root+file))
    if(file.endsWith('.zip')){
      const folder=mkdtempSync(join(tmpdir(),'tile-swap-'))
      try{
        execFileSync('python3',['-m','zipfile','-e',local,folder])
        for(const n of ['tile-swap.html','task.md','instructions.md'])expect(readFileSync(join(folder,n))).toEqual(readFileSync(root+n))
      }finally{rmSync(folder,{force:true,recursive:true})}
    }
  }
  await page.goto('./'+html)
  const cells=page.locator('.cell')
  const board=await cells.allTextContents()
  const first=page.getByRole('button',{name:'Пара А: 1.2 и 2.2',exact:true})
  const second=page.getByRole('button',{name:'Пара Б: 2.1 и 3.1',exact:true})
  const predict=page.getByLabel('Мой прогноз')
  const check=page.getByRole('button',{name:'Проверить ход',exact:true})
  await first.press('Enter')
  await expect(check).toBeDisabled()
  await predict.selectOption('yes')
  await check.press('Enter')
  await expect(page.getByRole('status')).toContainText('Ход принят')
  await expect(page.locator('#score')).toHaveText('30')
  await expect(page.locator('.cell.good')).toHaveCount(3)
  await second.click()
  await predict.selectOption('no')
  await check.click()
  await expect(page.getByRole('status')).toContainText('Ход отменён')
  await expect(page.locator('#score')).toHaveText('0')
  expect(await cells.allTextContents()).toEqual(board)
  await expect(page.locator('.cell.back')).toHaveCount(2)
})
