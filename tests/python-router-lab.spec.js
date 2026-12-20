import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'

test('Python guest game checks all five deliveries and downloads working Python files',async({page})=>{
  await page.goto('./#/material/python/robot-stand-dispatch')
  for(const name of ['starter.py','solution.py']){
    const link=page.getByRole('link',{name:'Скачать образец: '+name,exact:true})
    const [download]=await Promise.all([page.waitForEvent('download'),link.click()])
    expect(download.suggestedFilename()).toBe(name)
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/courses/python/materials/python-0215/'+name))
  }
  const [file]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать практикум (.html)',exact:true}).click()])
  expect(readFileSync(await file.path())).toEqual(readFileSync('public-content/courses/python/materials/python-0215/router.html'))
  const [play]=await Promise.all([page.waitForEvent('popup'),page.getByRole('link',{name:'Открыть практикум',exact:true}).click()])
  await play.setViewportSize({width:360,height:720})
  const move=s=>play.getByRole('button',{name:s==='Л'?'Выбрать левую':'Выбрать правую',exact:true}).click()
  const next=()=>play.getByRole('button',{name:'Следующая доставка',exact:true}).click()
  await move('П')
  await expect(play.getByRole('status')).toContainText('Проверь сравнение')
  await expect(play.getByRole('button',{name:'Выбрать левую'})).toBeDisabled()
  await play.getByRole('button',{name:'Начать снова',exact:true}).click()
  for(const [i,answer] of ['Л','П','Л','Л','П'].entries()){
    await move(answer)
    await expect(play.getByRole('status')).toContainText('Верно')
    if(i===2)await expect(play.getByRole('status')).toContainText('Расстояния равны')
    if(i<4)await next()
  }
  await expect(play.getByRole('status')).toContainText('5 из 5')
  expect(await play.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(360)
})
