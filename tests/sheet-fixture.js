import {readFileSync} from 'node:fs'
import config from '../src/sheet-config.json' with {type:'json'}
const items=JSON.parse(readFileSync('public-content/data/materials.json'))
export const fixtureHeader='Курс,Урок,Раздел,Название,Ссылка на материал,Ссылка на решение,Данные ресурса'
export const managedItems=items.filter(m=>config.managedResourceIds.includes(m.id))
const escape=s=>'"'+String(s).replaceAll('"','""')+'"'
export function mirroredRows(items=managedItems){
  return items.flatMap(m=>m.lessonIds.map(lesson=>[m.courseId,lesson,'Доп. материалы',m.title,'','',JSON.stringify({schema:1,material:m})].map(escape).join(',')))
}
export const fixtureCSV=(rows=[],items=managedItems)=>[fixtureHeader,...mirroredRows(items),...rows].join('\r\n')
