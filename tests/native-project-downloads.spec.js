import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

for(const [id,entry] of Object.entries(native)){
  test('native project leads with its directly usable file: '+id,async({page})=>{
    const slug=id.split(/-drive-|-lesson-/)[0]
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/'+slug+'/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').first()
    await card.locator(':scope > summary').click()
    const files=Object.values(entry)[0]
    for(const [i,asset] of files.entries()){
      const link=card.locator('a[download]').nth(i)
      await expect(link).toHaveText(asset.label)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      expect(d.suggestedFilename()).toBe(asset.path.split('/').at(-1))
      expect(readFileSync(await d.path())).toEqual(readFileSync('public-content/'+asset.path))
    }
    await expect(card.getByRole('link',{name:'Скачать полный комплект (.zip)',exact:true})).toBeVisible()
    if(slug==='web-development'){
      const [popup]=await Promise.all([page.waitForEvent('popup'),group.getByRole('link',{name:'Посмотреть результат',exact:true}).click()])
      await expect(popup.getByRole('heading',{level:1})).toHaveText(({'2':'Карманное небо Pocket Sky','4':'Перед вечерним эфиром','12':'Игротека','17':'Чек-лист выездной записи','22':'Бумажный театр'})[id.split('-').at(-1)])
      if(id.endsWith('-12')){
        await popup.getByRole('link',{name:'Как взять «Орбиту»',exact:true}).click()
        await expect(popup.getByText('На двоих, 20 минут. Игра доступна на стойке Б.')).toBeVisible()
        await popup.getByRole('link',{name:'К списку игр',exact:true}).click()
        await popup.getByRole('link',{name:'Когда вернётся «Дельта»',exact:true}).click()
        await expect(popup.getByText('Игра выдана до 16:30. Вернись после 16:30.')).toBeVisible()
        await popup.getByRole('link',{name:'К списку игр',exact:true}).click()
        await expect(popup.getByRole('heading',{name:'Игротека',exact:true})).toBeVisible()
      }
      if(id.endsWith('-17')){
        await popup.getByRole('radio',{name:'Вечер'}).check()
        await popup.getByRole('checkbox',{name:'Аккумулятор заряжен'}).check()
        await popup.getByText('Что проверить при шуме?',{exact:true}).click()
        await expect(popup.getByText(/Запиши пять секунд тишины/)).toBeVisible()
        await popup.getByRole('button',{name:'Сбросить отметки'}).click()
        await expect(popup.getByRole('radio',{name:'Утро'})).toBeChecked()
        await expect(popup.getByRole('checkbox',{name:'Аккумулятор заряжен'})).not.toBeChecked()
        await expect(popup.getByRole('checkbox',{name:'План записи распечатан'})).toBeChecked()
      }
      if(id.endsWith('-22')){
        await expect(popup.getByText('10 июня · 16:00',{exact:true})).toBeVisible()
        await expect(popup.getByText(/от 10 лет/)).toBeVisible()
        await expect(popup.getByText(/зал 6/)).toBeVisible()
      }
      expect(await popup.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
      await popup.close()
    }
    expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(1)
  })
}

test('all three Python lesson 22 applications have separate direct downloads',async({page})=>{
  const id='python-lesson-22'
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/python/lesson/'+id+'?section=projects')
  const group=page.locator('[data-lesson-disclosure=group-projects]')
  const projects=Object.values(native[id]).flat()
  for(const [i,asset] of projects.entries()){
    const card=group.locator('.practice-card').nth(i)
    await card.locator(':scope > summary').click()
    const first=card.locator('a[download]').first()
    await expect(first).toHaveText(asset.label)
    await expect(card.getByText('Нужен Python 3 с Tkinter.',{exact:false})).toBeVisible()
    const [download]=await Promise.all([page.waitForEvent('download'),first.click()])
    expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+asset.path))
  }
})
