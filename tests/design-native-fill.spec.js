import {test, expect} from '@playwright/test'
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import native from '../src/native-project-downloads.json' with {type:'json'}
import config from '../src/sheet-config.json' with {type:'json'}
import fallback from '../src/pc-folder-fallback.json' with {type:'json'}
const rows=[
  ['17','design-drive-1XNBOxWbbsbAfPRYOkjh5hcPQPuCE-tSN','Экспонат для цифровой описи','.psd'],
  ['19','design-drive-12aaCeUblywO5BErn8Cr5DQWFligu9B51','Три знака для карты музея','.svg'],
  ['21','design-drive-1ynuAui9FjMwzn1wYeKRXtfmImTN_CG1u','Набор «Ящик мастерской»','.svg'],
  ['23','design-drive-1mqm7rOhxIs3e4xhgf7a4EBrqzp7TrX6u','Табло диспетчера','.vox'],
]
for(const [lesson,id,title,extension] of rows){
  test('Design native repair '+lesson+': direct editable assets, bundle and condition',async({page})=>{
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
    const [[archive,files]]=Object.entries(native[id])
    await expect(card.locator('a[download]').first()).toHaveText(files[0].label)
    expect(files[0].path.endsWith(extension)).toBe(true)
    const get=async(label,path)=>{
      const [d]=await Promise.all([page.waitForEvent('download'),card.getByRole('link',{name:label,exact:true}).click()])
      const local=await d.path()
      expect(d.suggestedFilename()).toBe(path.split('/').at(-1))
      expect(readFileSync(local)).toEqual(readFileSync('public-content/'+path))
      return local
    }
    const pack=await get('Скачать полный комплект (.zip)',archive)
    await get('Скачать условие',archive.replace('project-solutions.zip','project.md'))
    for(const {path,label} of files){
      const local=await get(label,path)
      expect(readFileSync(local)).toEqual(execFileSync('unzip',['-p',pack,'solution/'+path.split('/').at(-1)]))
    }
  })
}
