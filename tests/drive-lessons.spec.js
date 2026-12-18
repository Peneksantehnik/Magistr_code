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
  await page.getByRole('link',{name:/Компьютер, Windows и работа с файлами/}).click()
  await expect(page.locator('article.resource-card')).toHaveCount(7)
  const title='Компьютер как студия: ввод, вывод и хранение'
  await page.getByRole('link',{name:title,exact:true}).click()
  await expect(page.getByRole('heading',{name:'Задание ученику',exact:true})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть руководство'})).toHaveAttribute('href','https://kids.spirzen.ru/kids/1-computer/1/')
  await page.goto(path)
  await page.getByRole('link',{name:/^1 Компьютер /}).click()
  await page.getByRole('link',{name:'Доп. материалы',exact:true}).click()
  await expect(page.getByRole('link',{name:title,exact:true})).toBeVisible()
})
