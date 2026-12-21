import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const cases=[
  [15,'design-drive-1lQzM5HoXsP1HbJ_ss9403JrLMrYDmwTO','Бирка для выставки'],
  [16,'design-drive-1i4DlPex-eeN73pxzTcrVC9Z7e8ijNK4z','Иллюстрация «День и ночь»'],
  [18,'design-drive-17fG2-NCNHmV7ugnhwIpDYAoeYncHHiQJ','Маяк для мини-игры'],
]
for(const [lesson,id,title] of cases){
  test('Photoshop '+lesson+' downloads native copies and suppresses only the duplicate Drive project', async({page})=>{
    const row=(t)=>['Дизайн',lesson,'Проекты',t,'https://drive.google.com/file/d/verified_fallback/view','',''].map(v=>'"'+v+'"').join(',')
    const other='Соседняя карточка с Диска'
    const csv=fallback.csv.trimEnd()+'\n'+row(title)+'\n'+row(other)
    await page.route(config.csv,r=>r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'text/csv; charset=utf-8',body:csv}))
    await page.setViewportSize({width:390,height:844})
    await page.goto('./#/course/design/lesson/'+id)
    const group=page.locator('[data-lesson-disclosure=group-projects]')
    await group.locator(':scope > summary').click()
    await expect(group.getByText(other,{exact:true})).toBeVisible()
    await expect(group.getByText(title,{exact:true})).toHaveCount(1)
    const card=group.locator('.practice-card')
    await card.locator(':scope > summary').click()
    const [[archive, files]]=Object.entries(native[id])
    const matchDownload=async (label,path)=>{
      const [d]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:label,exact:true}).click()])
      expect(d.suggestedFilename()).toBe(path.split('/').at(-1))
      const disk=await d.path()
      expect(readFileSync(disk)).toEqual(readFileSync('public-content/'+path))
      return disk
    }
    const solution=await matchDownload('Скачать полный комплект (.zip)',archive)
    await matchDownload('Скачать условие',archive.replace('project-solutions.zip','project.md'))
    for (const {path,label} of files){
      const disk=await matchDownload(label,path)
      expect(readFileSync(disk)).toEqual(execFileSync('unzip',['-p',solution,'solution/'+path.split('/').at(-1)]))
    }
  })
}
