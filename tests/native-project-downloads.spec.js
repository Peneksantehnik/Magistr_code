import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

for(const [id,entry] of Object.entries(native)){
  if(Object.keys(entry).some(path=>path.startsWith('lesson-packs/block-05/')))continue
  test('native project leads with its directly usable file: '+id,async({page})=>{
    const slug=id.split(/-drive-|-lesson-/)[0]
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/'+slug+'/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    const card=group.locator('.practice-card').first()
    await card.locator(':scope > summary').click()
    const [[archive,files]]=Object.entries(entry)
    const previewOnly=files.find(asset=>asset.previewOnly===true)
    for(const [i,asset] of files.filter(asset=>asset.previewOnly!==true).entries()){
      const link=card.locator('a[download]').nth(i+(/^lesson-packs\/(?:pc-02\/08|pc-03\/15|pc-04\/16|pc-05\/24|pc-06\/(?:26|29|30))\//.test(archive)?1:0))
      await expect(link).toHaveText(asset.label)
      const [d]=await Promise.all([page.waitForEvent('download'),link.click()])
      expect(d.suggestedFilename()).toBe(asset.path.split('/').at(-1))
      expect(readFileSync(await d.path())).toEqual(readFileSync('public-content/'+asset.path))
    }
    if(archive.startsWith('lesson-packs/pc-02/08/')){
      const previews=card.locator('.pc-text-preview')
      await expect(previews).toHaveCount(2)
      for(const [i,entry] of files.entries()){
        await previews.nth(i).locator('summary').press('Enter')
        const text=readFileSync('public-content/'+entry.path,'utf8').trim()
        expect((await previews.nth(i).locator('pre').textContent()).trim()).toBe(text)
        await previews.nth(i).locator('summary').press('Space')
        await expect(previews.nth(i).locator('pre')).not.toBeVisible()
      }
    }
    const bundle=card.getByRole('link',{name:['web-development-lesson-13','web-development-lesson-37'].includes(id)?'Скачать описание проекта':previewOnly?'Скачать комплект с HTML для работы без интернета (.zip)':'Скачать полный комплект (.zip)',exact:true})
    await expect(bundle).toBeVisible()
    const fullPack=/lesson-packs\/(?:pc-10\/49|pc-02\/(?:06|08)|pc-08\/36|pc-09\/(?:41|43|44)|pc-12\/57|game-08\/(?:36|37|38)|game-07\/(?:32|33|34|35)|game-02\/(?:07|10)|game-03\/(?:11|12)|game-05\/25|game-06\/(?:26|27|28)|game-0[89]\/(?:39|40|41|42|43)|game-10\/(?:46|47|48|49|50)|game-11\/(?:51|52|53|54|55)|game-12\/(?:56|57|58|59|60)|game-13\/(?:61|62|63|64|65)|game-14\/(?:66|67))\/project-solutions\.zip$/.test(archive)
    if(fullPack){
      const path=archive.replace('project-solutions.zip','project.md')
      const [condition]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:'Скачать условие',exact:true}).click()])
      expect(readFileSync(await condition.path())).toEqual(readFileSync('public-content/'+path))
      const [download]=await Promise.all([page.waitForEvent('download'),bundle.click()])
      const local=await download.path()
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+archive))
      for(const asset of files){
        const name=asset.path.split('/').at(-1)
        const cardSource=archive.includes('/game-11/53/')&&/^card-[abc]\.png$/.test(name)
        const member=cardSource?'solution/assets/'+name[5].toUpperCase()+'.png':'solution/'+name
        expect(execFileSync('unzip',['-p',local,member])).toEqual(readFileSync('public-content/'+asset.path))
      }
    }
    if(previewOnly){
      const filename=previewOnly.path.split('/').at(-1)
      await expect(card.locator('a[download]').filter({hasText:previewOnly.label})).toHaveCount(0)
      await expect(bundle).toHaveAttribute('href',archive)
      const [download]=await Promise.all([page.waitForEvent('download'),bundle.click()])
      const local=await download.path()
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+archive))
      expect(execFileSync('unzip',['-p',local,'solution/'+filename])).toEqual(readFileSync('public-content/'+previewOnly.path))
      const [popup]=await Promise.all([page.waitForEvent('popup'),card.getByRole('link',{name:'Посмотреть результат',exact:true}).click()])
      const competition={
        'station.html': {heading:'Световая станция',cases:[
          [[],/выключена/],[['toggle'],/включена/],[['toggle'],/выключена/],[['toggle','reset'],/выключена/],
        ]},
        'museum-gate.html': {heading:'Ворота в музее',cases:[
          [['inspect'],/0\/2.*закрыты/],[['red','red','inspect'],/1\/2.*закрыты/],[['blue','inspect'],/2\/2.*открыты/],
          [['reset','blue','red','inspect'],/2\/2.*открыты/],
        ]},
        'delivery.html': {heading:'Возврат посылки',cases:[
          [['submit'],/Посылки.*0/],[['take'],/в руках\. Доставок: 0/],[['submit','submit','take'],/Посылки.*1/],[['reset'],/Посылки.*0/],
        ]},
      }[filename]
      const manualGrid={
        'game-18-grid-lab.html':['Маяки направления',['punkt','vostok','zapad'],/Запад: -2/],
        'game-19-grid-lab.html':['Пульт сортировки образцов',['nachalo','pesok','kamen','kamen','itog'],/Песок: 1 · Камень: 2 · Всего: 3/],
        'game-20-grid-lab.html':['Арена учебной доставки',['start','→','→','dostavka'],/Доставки: 1/],
      }[filename]
      if(filename==='museum-poster.html'){
        for(const [name,details] of [['Об экскурсии','15 мая · 16:00 · Зал 2.'],['О мастерской','17 мая · 14:30 · Кабинет 3.']]){
          await popup.getByRole('link',{name,exact:true}).press('Enter')
          await expect(popup.getByText(details,{exact:true})).toBeVisible()
          await popup.getByRole('link',{name:'К списку',exact:true}).press('Enter')
          await expect(popup.getByRole('link',{name,exact:true})).toBeVisible()
        }
      }else if(filename==='museum-guide.html'){
        for(const [time,result] of [['09:55','10:00 · Пиксель · А · Большой зал'],['10:20','10:20 · Модель · Б · Мастерская'],['11:01','Показы сегодня закончились.']]){
          await popup.getByLabel('Время гостя').fill(time)
          await popup.getByRole('button',{name:'Найти показ'}).press('Enter')
          await expect(popup.getByRole('status')).toHaveText(result)
        }
      }else if(manualGrid){
        const [heading, buttons, result]=manualGrid
        await expect(popup.getByRole('heading',{level:1})).toHaveText(heading)
        for(const name of buttons)await popup.getByRole('button',{name,exact:true}).press('Enter')
        await expect(popup.getByRole('status')).toHaveText(result)
        const [condition]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:'Скачать условие',exact:true}).click()])
        expect(readFileSync(await condition.path())).toEqual(readFileSync('public-content/'+archive.replace('project-solutions.zip','project.md')))
      }else if(competition){
        await expect(popup.getByRole('heading',{level:1})).toHaveText(competition.heading)
        for(const [steps,state] of competition.cases){
          for(const step of steps)await popup.locator('#'+step).press('Enter')
          await expect(popup.locator('#state')).toHaveText(state)
        }
        const starter=card.locator('a[download]').filter({hasText:/Скачать (стартовый комплект|текстовые файлы для старта)/})
        const [starterDownload]=await Promise.all([page.waitForEvent('download'),starter.click()])
        const starterLocal=await starterDownload.path()
        const starterArchive=archive.replace('project-solutions.zip','project-starter.zip')
        expect(readFileSync(starterLocal)).toEqual(readFileSync('public-content/'+starterArchive))
        const sheet=files.find(asset=>asset.path.endsWith('.csv'))
        expect(execFileSync('unzip',['-p',starterLocal,'starter/'+sheet.path.split('/').at(-1)])).toEqual(readFileSync('public-content/'+sheet.path))
      }else{
        const route=filename==='radio-preview.html'
          ?{heading:'Радиостанция на перемене',link:'К программе эфира ↓',target:'program'}
          :filename==='defense-preview.html'
            ?{heading:'Переплёт',link:'Носители',target:'use'}
            :{heading:'Тихая карта города',link:'Выбрать маршрут ↓',target:'routes'}
        await expect(popup.getByRole('heading',{level:1})).toHaveText(route.heading)
        await popup.getByRole('link',{name:route.link,exact:true}).press('Enter')
        await expect(popup).toHaveURL(new RegExp('#'+route.target+'$'))
        await expect(popup.locator('#'+route.target)).toBeFocused()
      }
      await popup.close()
    }
    if(id==='web-development-lesson-20'){
      await expect(group.getByRole('link',{name:'Посмотреть результат',exact:true})).toHaveCount(0)
      const [download]=await Promise.all([page.waitForEvent('download'),bundle.click()])
      const local=await download.path()
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+archive))
      const script=files.find(asset=>asset.path.endsWith('/git-lab.sh'))
      expect(script).toBeTruthy()
      expect(execFileSync('unzip',['-p',local,'git-lab.sh'])).toEqual(readFileSync('public-content/'+script.path))
    }else if(slug==='web-development'){
      const [popup]=await Promise.all([page.waitForEvent('popup'),group.getByRole('link',{name:'Посмотреть результат',exact:true}).click()])
      await expect(popup.getByRole('heading',{level:1})).toHaveText(({'2':'Карманное небо Pocket Sky','4':'Перед вечерним эфиром','12':'Игротека','13':'Рабочий лист редактора афиши','37':'Репетиция защиты: до, действие, после','17':'Чек-лист выездной записи','22':'Бумажный театр','31':'Штаб волонтёров','32':'План стендов','33':'Пульт световых сцен','34':'Инвентарь мастерских','36':'Настолки на обмен','38':'Резервный маяк','40':'Эфиры радиокружка'})[id.split('-').at(-1)])
      if(id.endsWith('-13')||id.endsWith('-37')){
        const isPoster=id.endsWith('-13')
        const outputs=isPoster?['afisha-work.txt']:['scenario.txt','backup.txt','acceptance.tsv']
        await popup.getByRole('button').first().press('Enter')
        await expect(popup.getByRole('status')).toContainText('аполни')
        const fields=popup.locator('textarea')
        for(let i=0;i<await fields.count();i++) await fields.nth(i).fill('Строка '+(i+1))
        for(let i=0;i<outputs.length;i++){
          const [out]=await Promise.all([popup.waitForEvent('download'),popup.getByRole('button').nth(i).press('Enter')])
          expect(out.suggestedFilename()).toBe(outputs[i])
          const value=readFileSync(await out.path(),'utf8')
          expect(value).toContain('Строка '+(isPoster?1:i===0?1:i===1?5:6))
          if(i===2) expect(value.trimEnd().split('\n')).toHaveLength(4)
        }
      }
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
        await expect(popup.getByText('С какого возраста можно прийти?',{exact:true})).toBeVisible()
        await expect(popup.getByText('С какого возраста можно прийти? От 10 лет.',{exact:true})).toBeVisible()
        await expect(popup.getByText(/зал 6/)).toBeVisible()
      }
      if(id.endsWith('-31')){
        await expect(popup.locator('#here li')).toHaveCount(2)
        await popup.getByRole('button',{name:'Отметить: Юра на месте'}).click()
        await expect(popup.locator('#here li')).toHaveCount(3)
        await expect(popup.locator('#road li')).toHaveCount(1)
        await expect(popup.getByText('Юра · навигатор гостей',{exact:true})).toHaveCount(1)
        await popup.getByRole('button',{name:'Отметить: Юра едет'}).click()
        await expect(popup.locator('#road li')).toHaveCount(2)
      }
      if(id.endsWith('-32')){
        await expect(popup.getByText(/стендов 3, остаток 50/)).toBeVisible()
        await expect(popup.getByText(/стендов 1, остаток 70/)).toBeVisible()
        const width=popup.getByRole('spinbutton',{name:'Твоя площадка, см'})
        await width.fill('-1')
        await width.press('Enter')
        await expect(popup.getByRole('status')).toHaveText(/проверьте размер/)
        await width.fill('99')
        await popup.getByRole('button',{name:'Посчитать'}).click()
        await expect(popup.getByRole('status')).toHaveText(/стендов 0, остаток 99/)
      }
      if(id.endsWith('-33')){
        await popup.getByRole('button',{name:'Вечер'}).press('Space')
        await expect(popup.locator('#readout')).toHaveText('30%')
        await popup.getByRole('slider',{name:'Яркость'}).press('ArrowRight')
        await expect(popup.locator('#readout')).toHaveText('35%')
        await expect(popup.locator('#scene')).toHaveText('Вечер')
        await popup.getByRole('button',{name:'День'}).press('Enter')
        await expect(popup.locator('#readout')).toHaveText('80%')
      }
      if(id.endsWith('-34')){
        const box=popup.getByRole('textbox',{name:'Вторая мастерская'})
        await expect(popup.getByText('Кисть: 5',{exact:true})).toBeVisible()
        await box.fill('[{"id":"A1","name":"Кисть","count":7}]')
        await popup.getByRole('button',{name:'Объединить'}).click()
        const output=popup.locator('#result')
        expect(JSON.parse(await output.textContent())).toEqual([{id:'A1',name:'Кисть',count:9},{id:'B1',name:'Ножницы',count:1}])
        await box.fill('{')
        await popup.getByRole('button',{name:'Объединить'}).click()
        await expect(popup.getByRole('status')).toHaveText(/ошибка в записи JSON/)
        await expect(output).toBeEmpty()
      }
      if(id.endsWith('-36')){
        await popup.getByRole('button',{name:'16:00',exact:true}).press('Space')
        await expect(popup.getByRole('status')).toHaveText('Вы выбрали 16:00. Это не бронь.')
        await popup.getByRole('button',{name:'15:30',exact:true}).press('Enter')
        await expect(popup.getByRole('status')).toContainText('15:30')
        await popup.getByRole('button',{name:'Сбросить выбор',exact:true}).press('Space')
        await expect(popup.getByRole('status')).toHaveText('Время ещё не выбрано.')
      }
      if(id.endsWith('-38')){
        await popup.getByRole('button',{name:'Юг',exact:true}).press('Enter')
        await expect(popup.getByRole('status')).toHaveText('Юг: 3 из 4')
        await expect(popup.locator('.meter .lit')).toHaveCount(3)
        await popup.getByRole('button',{name:'Север',exact:true}).press('Space')
        await expect(popup.getByRole('status')).toHaveText('Север: 1 из 4')
        await expect(popup.locator('.meter .lit')).toHaveCount(1)
      }
      if(id.endsWith('-40')){
        await expect(popup.getByRole('listitem')).toHaveText(['Вечерний эфир','Запись интервью'])
        await expect(popup.getByText('Черновик',{exact:true})).toHaveCount(0)
        await expect(popup.getByText('Эфиров пока нет.',{exact:true})).not.toBeVisible()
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


for(const n of [27,28,29,32,33,35]){
  test('Python terminal packages download the correct direct file: lesson '+n,async({page})=>{
    const id='python-lesson-'+n
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
    await page.goto('./#/course/python/lesson/'+id+'?section=projects')
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    for(const [archive,[asset]] of Object.entries(native[id])){
      const index=Number(archive.match(/project-(\d+)\.zip$/)[1])-1
      const card=group.locator('.practice-card').nth(index)
      await card.locator(':scope > summary').click()
      await expect(card.getByText('Программа работает в терминале',{exact:false})).toBeVisible()
      await expect(card.getByText('Tkinter',{exact:false})).toHaveCount(0)
      const first=card.locator('a[download]').first()
      await expect(first).toHaveText(asset.label)
      const [download]=await Promise.all([page.waitForEvent('download'),first.click()])
      expect(download.suggestedFilename()).toBe(asset.path.split('/').at(-1))
      expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+asset.path))
      await expect(card.getByRole('link',{name:'Скачать полный комплект (.zip)',exact:true})).toHaveAttribute('href',archive)
    }
  })
}

test('Python lesson 34 downloads the finished animation without requiring Pillow',async({page})=>{
  const id='python-lesson-34'
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:fallback.csv}))
  await page.goto('./#/course/python/lesson/'+id+'?section=projects')
  const card=page.locator('[data-lesson-disclosure=group-projects] .practice-card')
  await card.locator(':scope > summary').click()
  const asset=Object.values(native[id])[0][0]
  const animation=card.getByRole('link',{name:asset.label,exact:true})
  const [download]=await Promise.all([page.waitForEvent('download'),animation.click()])
  expect(download.suggestedFilename()).toBe('Результат.gif')
  expect(readFileSync(await download.path())).toEqual(readFileSync('public-content/'+asset.path))
  await expect(card.getByRole('link',{name:'Скачать полный комплект (.zip)',exact:true})).toHaveAttribute('href','lesson-packs/block-06/34/project-1.zip')
})
