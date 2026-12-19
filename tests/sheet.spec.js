import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {sheetRows as readSheetRows,parseCSV} from '../src/sheet.js'
import {fixtureCSV,managedItems} from './sheet-fixture.js'
const sheetRows=(text,courses,lessons)=>readSheetRows(text,courses,lessons,{managed:new Set()})
import guides from '../src/resource-guides.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}

const data=name=>JSON.parse(readFileSync('public-content/data/'+name+'.json'))
const headers='Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение'
const rows=[
  'Python,9–10,Задания,"Игра, первая ""версия""",https://example.test/task,https://example.test/answer',
  'python,09 - 10,Доп. задания,Дополнительный материал,https://example.test/extra,',
  'Python,10,Проекты,Ночной проект,https://example.test/project,',
  'Python,9,Ресурсы,"Строка\nвторая",https://example.test/resource,',
  'Python,01.2,Задания,Составной номер,https://example.test/decimal,',
  'Python,12,Ресурсы,Недопустимый URL,javascript:alert(1),',
  'Python,12,Ресурсы,Недопустимое решение,https://example.test/safe,javascript:alert(1)',
  'Python,999,Задания,Неизвестный урок,https://example.test/skip,',
  'Python,9,Ошибочный,Неизвестный раздел,https://example.test/skip,',
  'Other,9–10,Задания,Чужой курс,https://example.test/skip,',
  'Python,9–10,Задания,<b>Текст без разметки</b>,https://example.test/html,',
]
const csv=[headers,...rows,'',rows[0]].join('\r\n')
const allow={'access-control-allow-origin':'*'}
const fill=(page,body)=>page.route(config.csv,r=>r.fulfill({contentType:'text/csv; charset=utf-8',headers:allow,body}))
const lesson=id=>'./#/course/python/lesson/'+encodeURIComponent('python-lesson-'+id)

test('Parse a real-style CSV: UTF-8 BOM, escaped quotes, CRLF, newlines and invalid rows',()=>{
  expect(parseCSV('a,b\r\n"a""b","a\nb"')).toEqual([['a','b'],['a"b','a\nb']])
  const entries=sheetRows('\uFEFF'+csv,data('courses'),data('lessons'))
  expect(entries).toHaveLength(6)
  expect(entries.map(x=>x.earliestLessonId)).toEqual([
    ...Array(4).fill('python-lesson-9–10'),'python-lesson-12','python-lesson-9–10'
  ])
  expect(entries[4].sheet.solution).toBe('')
  const alias=sheetRows([headers,'Python,10,Доп. материалы,Новый раздел,https://example.test/alias,'].join('\n'),data('courses'),data('lessons'))
  expect(alias[0].sheet.section).toBe('resources')
  const simulated=[...data('lessons'),{id:'decimal-fixture',courseId:'python',displayNumber:'1.2',title:'Тест составного номера'}]
  expect(sheetRows([headers,rows[4]].join('\n'),data('courses'),simulated)[0].earliestLessonId).toBe('decimal-fixture')
  expect(sheetRows(headers,data('courses'),data('lessons'))).toEqual([])
  expect(()=>sheetRows('<html>not CSV</html>',data('courses'),data('lessons'))).toThrow()
})

test('All sections, live refresh, existing catalog and mobile layout',async({page})=>{
  await page.setViewportSize({width:360,height:800})
  let body=fixtureCSV([...rows,'',rows[0]])
  await page.route(config.csv,r=>r.fulfill({contentType:'text/csv; charset=utf-8',headers:allow,body}))
  await page.goto(lesson('9–10'))
  await expect(page.getByRole('heading',{level:1})).toContainText('Текстовая игра')
  await expect(page.locator('.lesson-heading .library-kicker')).toContainText('9–10')
  const tabs=page.getByRole('navigation',{name:'Материалы урока'})
  await expect(tabs.getByRole('link')).toHaveCount(2)
  await expect(tabs.getByRole('link',{name:'Практика',exact:true})).toHaveAttribute('aria-current','page')
  const tasks=page.locator('[data-lesson-disclosure=group-tasks]')
  await tasks.locator(':scope>summary').click()
  const first=tasks.getByRole('listitem').filter({hasText:'Игра, первая "версия"'})
  await expect(first.getByRole('link',{name:'Открыть материал'})).toHaveAttribute('href','https://example.test/task')
  await expect(first.getByRole('link',{name:'Открыть решение'})).toHaveAttribute('href','https://example.test/answer')
  await expect(tasks.getByText('<b>Текст без разметки</b>',{exact:true})).toBeVisible()
  await expect(tasks.locator('b')).toHaveCount(0)
  await expect(page.getByRole('link',{name:'Добавить материал'})).toHaveCount(0)
  await expect(page.getByRole('link',{name:'Открыть папку'})).toHaveAttribute('href','https://drive.google.com/drive/folders/'+config.folders.python['9-10'])
  for(const [key,title] of [['extra','Дополнительный материал'],['projects','Ночной проект']]){
    const group=page.locator(`[data-lesson-disclosure=group-${key}]`)
    await group.locator(':scope>summary').click()
    await expect(group.getByText(title)).toBeVisible()
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(360)
  }
  await tabs.getByRole('link',{name:'Доп. материалы',exact:true}).click()
  await expect(page.getByRole('link',{name:'Добавить материал'})).toHaveCount(0)
  await expect(page.getByRole('link',{name:'Открыть папку'})).toHaveAttribute('href',/\/folders\/15nxI_RZxEGbPwds9Cy-xjHfzm-_aR-61$/)
  await expect(page.locator('.sheet-list').getByText('Строка вторая')).toBeVisible()
  await page.goto('./#/catalog?q='+encodeURIComponent('ночной проект'))
  await expect(page.locator('.sheet-card')).toHaveCount(1)
  body=fixtureCSV()
  await page.evaluate(()=>window.dispatchEvent(new Event('focus')))
  await expect(page.locator('.sheet-card')).toHaveCount(0)
  await page.goto('./#/catalog')
  await expect(page.locator('.item')).toHaveCount(data('materials').length)
})

test('A damaged practice pack and an unavailable Drive feed have independent recovery paths',async({page})=>{
  let fail=true, missingLesson=true
  await page.route(config.csv,r=>fail?r.abort():r.fulfill({body:fixtureCSV(),headers:allow}))
  const lessonId='python-lesson-51'
  expect(config.folders.python['51']).toBeTruthy()
  const catalogWithoutLesson=data('materials').filter(m=>!m.lessonIds.includes(lessonId)&&!config.managedResourceIds.includes(m.id))
  await page.route(url=>url.pathname.endsWith('/data/materials.json'),r=>r.fulfill({json:catalogWithoutLesson}))
  const good=JSON.parse(readFileSync('public-content/lesson-packs/block-09.json','utf8'))
  expect(good.lessons[lessonId]).toBeDefined()
  const broken=structuredClone(good)
  delete broken.lessons[lessonId]
  await page.route(url=>url.pathname.endsWith('/lesson-packs/block-09.json'),r=>r.fulfill({json:missingLesson?broken:good}))
  await page.goto(lesson('51'))
  await expect(page.getByText('Файлы урока не загрузились.',{exact:false})).toBeVisible()
  await expect(page.getByRole('navigation',{name:'Материалы урока'})).toHaveCount(0)
  await expect(page.getByRole('link',{name:'Открыть папку'})).toBeVisible()
  await expect(page.getByText('Не удалось загрузить Google Таблицу.',{exact:false})).toBeVisible()
  fail=false
  await page.getByRole('button',{name:'Повторить',exact:true}).click()
  await expect(page.getByText('Не удалось загрузить Google Таблицу.',{exact:false})).toHaveCount(0)
  await expect(page.getByText('Файлы урока не загрузились.',{exact:false})).toBeVisible()
  missingLesson=false
  await page.getByRole('button',{name:'Повторить загрузку урока',exact:true}).click()
  await expect(page.getByRole('navigation',{name:'Материалы урока'}).getByRole('link',{name:'Практика',exact:true})).toBeVisible()
  await expect(page.getByText('Файлы урока не загрузились.',{exact:false})).toHaveCount(0)
  await page.goto(lesson('2')+'?section=resources')
  await expect(page.locator('.sheet-list li').first()).toContainText(guides['python-0167'].title)
})

test('Malformed header leaves the unmanaged catalog intact',async({page})=>{
  await fill(page,'wrong,header')
  await page.goto('./#/catalog')
  await expect(page.locator('.item')).toHaveCount(data('materials').length-managedItems.length)
})


test('Managed resource deep links, catalog removal, and raw Drive file respond to snapshots',async({page})=>{
  test.skip(!managedItems.some(m=>m.demo.type==='external'),'Migration switch is off')
  const m=managedItems.find(m=>m.demo.type==='external')
  let body=fixtureCSV()
  await page.route(config.csv,r=>r.fulfill({contentType:'text/csv; charset=utf-8',headers:allow,body}))
  await page.goto('./#/material/python/'+m.slug)
  await expect(page.getByRole('heading',{level:1})).toHaveText(guides[m.id]?.title||m.title)
  await expect(page.locator('.block a[target=_blank]').first()).toHaveAttribute('href',m.demo.url)
  body=fixtureCSV(['Python,13,Доп. материалы,Контрольный файл с Диска,https://example.test/drive-resource,'],
    managedItems.filter(x=>x.id!==m.id))
  await page.evaluate(()=>window.dispatchEvent(new Event('focus')))
  await expect(page.getByRole('heading',{level:1})).toHaveText('Страница не найдена')
  await page.goto('./#/catalog?q='+encodeURIComponent(m.title))
  await expect(page.locator('.item')).toHaveCount(0)
  await page.goto(lesson('13')+'?section=resources')
  await expect(page.getByRole('listitem').filter({hasText:'Контрольный файл с Диска'}).getByRole('link')).toHaveAttribute('href','https://example.test/drive-resource')
})

test('Category folder material needs no lesson; a numbered file keeps its lesson',async({page})=>{
  const row=(lesson,title,href)=>'Python,'+lesson+',Ресурсы,'+title+',,,"'+
    JSON.stringify({schema:2,categoryId:'trainers',href}).replaceAll('"','""')+'"'
  await fill(page,fixtureCSV([
    row('','Новый тренажёр из папки','https://example.test/central-trainer'),
    row('14','Тренажёр для урока','https://example.test/lesson-trainer'),
    row('15','Скрыт в пятнадцатом','https://example.test/excluded')
  ]))
  await page.goto('./#/catalog?category=trainers')
  await expect(page.getByRole('link',{name:'Папки доп. материалов'})).toHaveAttribute('href',/drive\.google\.com\/drive\/folders\//)
  await expect(page.getByRole('heading',{name:'Новый тренажёр из папки'})).toBeVisible()
  await expect(page.getByRole('heading',{name:'Скрыт в пятнадцатом'})).toHaveCount(0)
  await page.goto(lesson('14')+'?section=resources')
  await expect(page.getByText('Тренажёр для урока',{exact:true})).toBeVisible()
  await expect(page.getByText('Новый тренажёр из папки',{exact:true})).toHaveCount(0)
})
