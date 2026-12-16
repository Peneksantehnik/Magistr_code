import {test,expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {fixtureCSV} from './sheet-fixture.js'
const sheet=JSON.parse(readFileSync('src/sheet-config.json'))
const path='./#/course/python/lesson/python-lesson-2?section=tasks'
test.beforeEach(async({page})=>{
  await page.route(sheet.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',
    body:fixtureCSV()}))
})
test('Blue homepage and keyboard-accessible entry points without emoji',async({page})=>{
  await page.goto('./')
  await expect(page.getByRole('img',{name:/Рус|Раскрытая книга/})).toBeVisible()
  await expect(page.locator('.library-hero h1 span')).toHaveCSS('color','rgb(23, 81, 208)')
  const chrome=await page.locator('.library-home').innerText()
  expect(chrome).not.toMatch(/[\p{Extended_Pictographic}\uFE0F]/u)
  await page.locator('header').getByRole('link',{name:'Поиск',exact:true}).click()
  await expect(page.getByRole('searchbox')).toBeFocused()
  await expect(page.getByRole('heading',{name:'Каталог материалов'})).toBeVisible()
})
for(const width of [1671,1366,820,390,320]){
  test('Editorial lesson layout, unchanged downloads and solution at '+width,async({page})=>{
    await page.setViewportSize({width,height:810})
    await page.goto(path)
    await expect(page.getByRole('heading',{name:'Переменные',level:1})).toBeVisible()
    const folder=page.locator('.lesson-heading').getByRole('link',{name:'Открыть папку'})
    await expect(folder).toBeVisible()
    await expect(page.getByRole('link',{name:'Добавить материал'})).toHaveCount(0)
    await expect.poll(()=>page.locator('.lesson-heading').evaluate(el=>{
      const title=el.querySelector('h1')?.getBoundingClientRect()
      const button=el.querySelector('.sheet-tools a')?.getBoundingClientRect()
      return Boolean(title&&button&&button.top>title.bottom&&Math.abs(button.left-title.left)<1)
    })).toBe(true)
    const sidebar=page.getByRole('complementary',{name:'Программа курса'})
    if(width>680)await expect(sidebar.getByRole('link',{name:/Переменные/})).toHaveAttribute('aria-current','page')
    else await expect(page.locator('.lesson-index')).toBeHidden()
    if(width>680){
      const rows=sidebar.getByRole('navigation',{name:'Соседние уроки'}).getByRole('link')
      await expect.poll(()=>rows.evaluateAll(links=>links.length>0&&links.every(row=>row.getBoundingClientRect().height>=44))).toBe(true)
    }
    const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать все задания'}).click()])
    expect(d.suggestedFilename()).toMatch(/\.md$/)
    await page.locator('summary').filter({hasText:'Рабочее имя'}).click()
    await page.locator('.practice-answer > summary:visible').filter({hasText:'Показать решение'}).click()
    await expect(page.locator('.practice-answer pre:visible')).toContainText('print(filename)')
    expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
  })
}
