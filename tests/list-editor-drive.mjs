import {readFileSync} from 'node:fs'
import {sheetRows} from '../src/sheet.js'
const read=n=>JSON.parse(readFileSync('public-content/data/'+n+'.json','utf8'))
const input=readFileSync(process.argv[2],'utf8')
const result=sheetRows(input,read('courses'),read('lessons')).map(m=>['material',m.id,m.title])
console.log(JSON.stringify([...new Map(result.map(r=>[r[1],r])).values()]))
