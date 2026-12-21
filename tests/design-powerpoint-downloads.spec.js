import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}

const cases=[
  ['11','design-drive-1zfbOPCdd4tXLE2ihQKIz92uKmoYnpycS','Карманный навигатор'],
  ['12','design-drive-1XSNGRf2uAwpw0w4bulWv3XRsS0DznmTj','Микродемонстрация сортировки'],
  ['13-14','design-drive-1Yd_RQgEuChCSxT3UB_ElltiE1NCrLOLL','Доклад о пробной выставке'],
]
for(const [lesson,id,title] of cases){
  test('PowerPoint '+lesson+' offers editable PPTX before the archive and keeps one same-title project', async({page})=>{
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
    await expect(card.locator('a[download]').first()).toHaveText(files[0].label)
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
