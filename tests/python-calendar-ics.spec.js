import {test,expect} from '@playwright/test'
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
test('Python calendar runs from the downloaded archive without installing packages',async({page})=>{
  await page.goto('./#/material/python/class-schedule-ics')
  await expect(page.getByRole('heading',{name:'Календарь из CSV для импорта',exact:true,level:1})).toBeVisible()
  await expect(page.locator('[data-file=how]')).toContainText('06:00 UTC')
  const [file]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:'Скачать проект',exact:true}).click()])
  const path=await file.path()
  const asset='public-content/courses/python/materials/python-0137/'
  expect(readFileSync(path)).toEqual(readFileSync(asset+'project.zip'))
  const dest=mkdtempSync(join(tmpdir(),'magistr-ics-'))
  try{
    execFileSync('python3',['-m','zipfile','-e',path,dest])
    expect(readFileSync(join(dest,'classes.csv'))).toEqual(readFileSync(asset+'classes.csv'))
    expect(readFileSync(join(dest,'solution.py'))).toEqual(readFileSync(asset+'solution.py'))
    expect(execFileSync('python3',['-I',join(dest,'solution.py')],{encoding:'utf8'}).trim()).toBe('2 события')
    const result=readFileSync(join(dest,'lesson.ics'),'utf8')
    expect(result).toContain('DTSTART:20260115T120000Z\r\n')
    expect(result.match(/BEGIN:VEVENT/g)).toHaveLength(2)
    writeFileSync(join(dest,'classes.csv'),'title,start,end\nПроверка,2026-01-15T12:00+06:00,2026-01-15T13:00+06:00\n')
    expect(execFileSync('python3',['-I',join(dest,'solution.py')],{encoding:'utf8'}).trim()).toMatch(/^1 /)
    const offsetResult=readFileSync(join(dest,'lesson.ics'),'utf8')
    expect(offsetResult).toContain('DTSTART:20260115T060000Z\r\n')
    expect(offsetResult).toContain('DTEND:20260115T070000Z\r\n')
    expect(offsetResult).not.toContain('DTSTART:20260115T120000Z')
  }finally{rmSync(dest,{recursive:true,force:true})}
})
