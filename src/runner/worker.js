// Only the reviewed catalog ID crosses the worker boundary.
import { loadPyodide } from '../vendor/python/pyodide.mjs'

const entries = __DEMOS__
const base = new URL('../', self.location.href)
const send = (type, text) => self.postMessage({type, text})
self.onmessage = async ({data:id}) => {
  self.onmessage = null
  try {
    if (!Object.hasOwn(entries,id)) throw Error('Нет разрешения для демонстрации')
    const {path,sha,inputs=[]}=entries[id]
    let inputIndex=0
    const res = await fetch(new URL(path,base),{credentials:'omit',redirect:'error'})
    if (!res.ok) throw Error('Не удалось загрузить демонстрацию')
    const code = await res.arrayBuffer()
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256',code))
    if (Array.from(digest,b=>b.toString(16).padStart(2,'0')).join('')!==sha) {
      throw Error('Файл демонстрации изменился. Обновите страницу.')
    }
    const runtime = await loadPyodide({
      indexURL:new URL('vendor/python/',base).href,fullStdLib:false, args:['demo.py'],
      stdin:()=>inputs[inputIndex++]??null
    })
    // No additional packages, host directories or arbitrary user input.
    for (const api of ['fetch','XMLHttpRequest','WebSocket','EventSource','WebTransport','Worker','importScripts']) {
      Object.defineProperty(self,api,{value:undefined,writable:false,configurable:false})
    }
    const max=12000
    let remaining=max
    const print=line=>{
      if (remaining<=0) return
      send('output',(line+'\n').slice(0,remaining))
      remaining-=line.length+1
      if(remaining<=0)send('error','Достигнут предел вывода в 12 000 символов.')
    }
    runtime.setStdout({batched:print})
    runtime.setStderr({batched:print})
    send('running')
    runtime.runPython(new TextDecoder('utf-8',{fatal:true}).decode(code),{filename:'demo.py'})
    send('done')
  } catch(error) {
    send('error',String(error.message||error).slice(-1200))
  }
}

