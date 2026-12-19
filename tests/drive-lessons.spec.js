import {test, expect} from '@playwright/test'
import config from '../src/sheet-config.json' with {type:'json'}
const header='Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение,Данные ресурса'
const course='Уверенный пользователь ПК'
const sample='DemoFolderExampleForAutomatedTest0001'
const manual='DemoFolderExampleForAutomatedTest0002'
const path='./#/course/pc-user'
const link=key=>'https://drive.google.com/drive/folders/'+key
const lesson=(course,number,title,folder)=>[course,number,'Папка урока',title,folder,'',''].join(',')
test('an empty Drive folder becomes a lesson, and later materials attach to the same URL',async({page})=>{
  const row=lesson(course,'58','Новый пустой урок',link(sample))
  let rows=[]
  let requests=0
  await page.route(config.csv,r=>{requests++;return r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:[header,...rows].join('\n')})})
  await page.goto(path)
  await expect(page.locator('.topics a.entry')).toHaveCount(57)
  await expect.poll(()=>requests).toBeGreaterThan(0)
  async function update(data){
    const was=requests
    rows=data
    await page.evaluate(()=>window.dispatchEvent(new Event('focus')))
    await expect.poll(()=>requests).toBeGreaterThan(was)
  }
  await update([row])
  await page.getByRole('link',{name:/58 Новый пустой урок/}).click()
  const deep=page.url()
  await expect(page.getByRole('heading',{name:'Новый пустой урок',exact:true})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть папку',exact:true})).toHaveAttribute('href',link(sample))
  await expect(page.getByText('В этом уроке пока нет материалов.')).toBeVisible()
  const material=[course,58,'Задания','Тестовое задание','https://example.com/fixture','',''].join(',')
  await update([lesson(course,'58','Переименованный урок',link(sample)),material])
  await expect(page.getByRole('heading',{name:'Переименованный урок',exact:true})).toBeVisible()
  await expect(page.getByText('В этом уроке пока нет материалов.')).toHaveCount(0)
  await page.getByText('Задания',{exact:true}).click()
  await expect(page.getByText('Тестовое задание',{exact:true})).toBeVisible()
  expect(page.url()).toBe(deep)
  await update([])
  await expect(page.getByRole('heading',{name:'Страница не найдена'})).toBeVisible()
  await page.goto(path)
  await expect(page.locator('.topics a.entry')).toHaveCount(57)
})
test('folder markers reject duplicates and untrusted links and leave existing courses intact',async({page})=>{
  const csv=[header,lesson(course,'58','Повтор А',link(sample)),lesson(course,'58','Повтор Б',link(manual)),lesson(course,'59','Недопустимый адрес','https://example.com/folder'),
    lesson('Веб-разработка','1','Не переименовывает опубликованный урок',link('AnotherFolderExampleForAutomatedTest123'))].join('\n')
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:csv}))
  await page.goto(path)
  await expect(page.locator('.topics a.entry')).toHaveCount(57)
  await expect(page.getByText(/Повтор [АБ]|Недопустимый адрес/)).toHaveCount(0)
  await page.goto('./#/course/web-development')
  await expect(page.getByRole('link',{name:/HTML: Введение в веб-разработку/})).toHaveCount(1)
  await expect(page.getByText('Не переименовывает опубликованный урок')).toHaveCount(0)
})

test('PC shows the verified initial folder snapshot while Google is still loading',async({page})=>{
  let send
  const allowed=new Promise(resolve=>{send=resolve})
  await page.route(config.csv,async r=>{
    await allowed
    return r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:header})
  })
  try {
    await page.goto(path)
    await expect(page.locator('.topics a.entry')).toHaveCount(57)
    await expect(page.getByRole('link',{name:/57 Финальный проект/})).toBeVisible()
  } finally {send()}
  await expect(page.locator('.topics a.entry')).toHaveCount(57)
})

test('PC resources open from their category and from a lesson even without the live CSV',async({page})=>{
  await page.route(config.csv,r=>r.abort())
  await page.goto(path+'/categories')
  await page.getByRole('link',{name:/Игры и интерактивы/}).click()
  await expect(page.locator('article.resource-card')).toHaveCount(25)
  const title='Файловый квест: найди афишу по точному пути'
  await page.getByRole('link',{name:title,exact:true}).click()
  await expect(page.getByRole('heading',{name:'Задание ученику',exact:true})).toBeVisible()
  await expect(page.getByRole('heading',{name:'Открой афишу в нужной папке',exact:true})).toBeVisible()
  await expect(page.locator('.resource-primary a')).toHaveCount(0)
  await page.goto(path)
  await page.getByRole('link',{name:/^9 Работа с Файлами /}).click()
  await page.getByRole('link',{name:'Доп. материалы',exact:true}).click()
  await expect(page.getByRole('link',{name:title,exact:true})).toBeVisible()
})


test('Unity Drive numbering aliases nine workshops without duplicating them after sync', async({page})=>{
  const workshopIds=[
    '1msAtSQacQ3DKHC1ws98cDxrjLYNcG180','15NmhPC64qwynmPCc1mVFV9V2rYL8L4B2',
    '1P04zb35gxA12O8DtSb-4hZp3YIpeeHMO','1XfkbDhGuTf-Np2MuXTaemmRVPanR-g0m',
    '1EFE_Nhoe0QqvmB9l2GvRnuqgZ2nPt4m9','1JRb1SpFhDyGmmYmjTM5KN8Q9rMNzbQzi',
    '15vnSb7LDYEWjqJK7HCgqKS47IT0ez_vW','1hdBLxxao7VDmJA_OTqxQenerlK2uD_G-',
    '1Rppp0dZB_sqG7uQvjTlAnasEFAJmZEJD']
  const unity='Разработка игр на Unity'
  const rows=workshopIds.map((id,i)=>lesson(unity,49+i,'Drive folder '+(49+i),link(id)))
  rows.push([unity,'49','Задания','Тест алиаса мастерской','https://example.com/fixture','',''].join(','))
  await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:[header,...rows].join('\n')}))
  await page.goto('./#/course/unity-development')
  await expect(page.locator('.topics a.entry')).toHaveCount(57)
  const a=page.locator('.topics a.entry').filter({hasText:'МК 1'})
  await expect(a).toHaveCount(1)
  await a.click()
  await page.locator('[data-lesson-disclosure=group-tasks] > summary').click()
  await expect(page.getByText('Тест алиаса мастерской',{exact:true})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть папку',exact:true})).toHaveAttribute('href',link(workshopIds[0]))
  await page.goto('./#/course/unity-development')
  await expect(page.locator('.topics .entry')).toHaveCount(57)
})
