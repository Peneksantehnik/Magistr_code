import {test,expect} from '@playwright/test'
import materials from '../public-content/data/materials.json' with {type:'json'}
const verified={'web-development-6114':'5/5','web-development-6115':'5/5','web-development-6116':'6/6','web-development-6117':'19 записанных','game-development-7211':'4 повтора дают замкнутый квадрат','game-development-7107':'до второго соперника','game-development-7106':'в движке Scratch на скачанном файле','game-development-7110':'знак − вызывает первое уменьшение'}
for(const [id,evidence] of Object.entries(verified)){
 const m=materials.find(x=>x.id===id)
 test('published proof matches independently checked guest route '+id,async({page})=>{
  await page.goto('./#/material/'+m.courseId+'/'+m.slug)
  await expect(page.getByRole('heading',{name:m.title,exact:true,level:1})).toBeVisible()
  await expect(page.getByRole('link',{name:'Открыть упражнение',exact:true})).toHaveAttribute('href',m.demo.url)
  await page.getByText('Язык и условия доступа',{exact:true}).click()
  await expect(page.getByText(evidence,{exact:false})).toBeVisible()
  await page.getByText('Подсказка или усложнение',{exact:true}).click()
  await expect(page.getByText(m.guide.hint,{exact:true})).toBeVisible()
 })
}
