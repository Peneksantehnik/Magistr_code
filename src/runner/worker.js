import { loadPyodide } from '../vendor/python/pyodide.mjs'

const entries = __WORKER_ENTRIES__
const base = new URL('../', self.location.href)
const send = (type, text) => self.postMessage({type, text})
const request = self.fetch.bind(self)
let runtime, busy=false

async function verified({path,sha}){
  const res = await request(new URL(path,base),{credentials:'omit',redirect:'error'})
  if (!res.ok) throw Error('Не удалось загрузить демонстрацию')
  const code = await res.arrayBuffer()
  const digest = new Uint8Array(await crypto.subtle.digest('SHA-256',code))
  if (Array.from(digest,b=>b.toString(16).padStart(2,'0')).join('')!==sha)
    throw Error('Файл демонстрации изменился. Обновите страницу.')
  return new TextDecoder('utf-8',{fatal:true}).decode(code)
}
async function initialize(){
  runtime = await loadPyodide({
    indexURL:new URL('vendor/python/',base).href,fullStdLib:false,args:['demo.py'],stdin:()=>null
  })
  for (const api of ['fetch','XMLHttpRequest','WebSocket','EventSource','WebTransport','Worker','importScripts'])
    Object.defineProperty(self,api,{value:undefined,writable:false,configurable:false})
}

// No source, paths or arbitrary command-line options are accepted from the UI.
function options(id,value){
  if(!value.trim())return []
  const numbers=value.trim().split(/\s+/)
  if(numbers.length>200 || numbers.some(x=>!/^[-+]?\d*\.?\d+$/.test(x)))throw Error('Введите числа через пробел.')
  switch(id){
    case 'python-0117': case 'python-0141':
      if(numbers.length===2)return [id==='python-0117'?'--trials':'--n',numbers[0],'--seed',numbers[1]]
      break
    case 'python-0118': if(numbers.length===1)return ['--dt',...numbers];break
    case 'python-0135': case 'python-0136':return numbers
  }
  throw Error('Проверьте количество параметров.')
}

self.onmessage = async ({data:{id,input='',custom=false}}) => {
  if(busy)return
  busy=true
  let scope
  try {
    if (!Object.hasOwn(entries,id) || typeof input!=='string' || input.length>8000)
      throw Error('Недопустимый запрос запуска')
    const entry=entries[id]
    const full=custom && entry.interactive
    const code=await verified(full||entry)
    const args=full?['--interactive']:entry.practice||entry.stdin?[]:options(id,input)
    if(!runtime)await initialize()
    let remaining=12000
    const print=line=>{
      if(remaining<=0)return
      send('output',(line+'\n').slice(0,remaining))
      remaining-=line.length+1
      if(remaining<=0)send('error','Достигнут предел вывода в 12 000 символов.')
    }
    runtime.setStdout({batched:print})
    runtime.setStderr({batched:print})
    send('running')
    // Always replace stdin and argv. User data is never part of a Python expression.
    scope=runtime.runPython('dict(__name__="__main__")')
    scope.set('_lines',input+'\n')
    scope.set('_args',JSON.stringify(['demo.py',...args]))
    runtime.runPython('import sys, io, json\nsys.stdin = io.StringIO(_lines)\nsys.argv = json.loads(_args)\ndel sys, io, json, _lines, _args',{globals:scope})
    runtime.runPython(code,{filename:'demo.py',globals:scope})
    send('done')
  }catch(error){
    const text=String(error.message||error)
    if(text.includes('EOFError')) send('more','Добавьте следующую строку ввода и запустите снова.')
    else send('error',text.slice(-800))
  }finally{
    scope?.destroy()
    busy=false
  }
}
