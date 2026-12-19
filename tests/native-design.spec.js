import {test,expect} from '@playwright/test'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {readdirSync} from 'node:fs'

test('new lesson SVGs are editable and every Cyrillic line fits the artboard',async({page})=>{
  for(const [lesson,[width,height]] of Object.entries({'02':[360,180],'03':[380,180],'04':[320,240],'05':[360,260]})){
    const dir=resolve('public-content','lesson-packs','design-01',lesson)
    for(const f of readdirSync(dir).filter(x=>x.endsWith('.svg'))){
      await page.goto(pathToFileURL(resolve(dir,f)).href)
      const metrics=await page.locator('svg').evaluate(svg=>({
        w:svg.viewBox.baseVal.width,h:svg.viewBox.baseVal.height,
        blocks:[...svg.querySelectorAll('text')].map(e=>{
          const b=e.getBoundingClientRect(), r=svg.getBoundingClientRect()
          return {s:e.textContent,x:b.left-r.left,right:b.right-r.left,y:b.top-r.top,bottom:b.bottom-r.top}
        })
      }))
      expect([metrics.w,metrics.h],f).toEqual([width,height])
      expect(metrics.blocks.length,f).toBeGreaterThanOrEqual(3)
      for(const b of metrics.blocks){
        expect(b.x,b.s).toBeGreaterThanOrEqual(0)
        expect(b.y,b.s).toBeGreaterThanOrEqual(0)
        expect(b.right,b.s).toBeLessThanOrEqual(width)
        expect(b.bottom,b.s).toBeLessThanOrEqual(height)
      }
    }
  }
})

test('worked schedules and signboards implement the original layout constraints',async({page})=>{
  const dir=resolve('public-content','lesson-packs','design-01')
  const go=async file=>page.goto(pathToFileURL(resolve(dir,file)).href)
  for(const state of ['open','closed']){
    await go('02/museum-'+state+'.svg')
    await expect(page.locator('#status text')).toHaveAttribute('x','24')
    await expect(page.locator('#status text')).toHaveAttribute('font-size','32')
    await expect(page.locator('#info text')).toHaveCount(2)
    await expect(page.locator('#info text').first()).toHaveText('Зал А')
  }
  for(const [name,target] of [['route-first.svg','Новый путь'],['platform-first.svg','платформу 4']]){
    await go('03/'+name)
    await expect(page.locator('#first text[font-size="38"]')).toHaveText(target)
    expect(await page.locator('text').evaluateAll(all=>all.every(t=>/^#(?:111111|333333)$/.test(t.getAttribute('fill'))))).toBe(true)
  }
  await go('04/workshop-example.svg')
  await expect(page.locator('.activity')).toHaveText(['Рисуем','Собираем','Показываем'])
  expect(await page.locator('g').evaluateAll(all=>all.map(g=>g.getAttribute('transform')))).toEqual(['translate(24 24)','translate(24 96)','translate(24 168)'])
  expect(await page.locator('line').count()).toBe(0)
  await go('05/fair-example.svg')
  expect(await page.locator('#body text').evaluateAll(all=>all.every(t=>Number(t.getAttribute('font-size'))>=16))).toBe(true)
  expect(await page.locator('text').evaluateAll(all=>new Set(all.map(t=>t.getAttribute('font-family'))).size)).toBe(1)
})
