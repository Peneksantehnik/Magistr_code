import {icon} from '../components/ui.js'
import {approved} from '../model.js'
export function consoleView(m,project=false){
  return `<section class="runner" aria-label="Демонстрация Python">
    <div class="actions">
      <button class="btn primary" id="start">${icon('Play')}Запустить демо</button>
      <button class="btn" id="stop" hidden>${icon('Square')}Остановить</button>
      <span role="status" id="status"></span>
    </div>
    <p class="hint">${project?'Выполняется тот же файл, который можно скачать. Контрольные данные подставляются автоматически. ':approved[m.id].differs?'В браузере выполняется демонстрационная версия. В полном решении доступен интерактивный ввод. ':'Контрольные данные заданы в программе. '}При первом запуске загрузится среда Python (около 14 МБ).</p>
    <pre id="output" class="output" aria-label="Вывод программы" tabindex="0" hidden></pre>
  </section>`
}
export function mount(m,auto,root=document){
  const start=root.querySelector('#start'), stop=root.querySelector('#stop')
  const status=root.querySelector('#status'), output=root.querySelector('#output')
  let active,timer
  function finish(message,failed=false) {
    clearTimeout(timer)
    active?.terminate()
    active=null
    stop.hidden=true
    start.hidden=false
    start.innerHTML=icon('RotateCcw')+'Запустить снова'
    status.textContent=message
    status.className=failed?'error':''
  }
  function run(){
    if(active) return
    output.textContent=''
    output.hidden=false
    status.textContent='Загрузка Python…'
    status.className='loading'
    stop.hidden=false
    start.hidden=true
    try {
      const w=new Worker(document.querySelector('meta[name=worker]').content,{type:'module'})
      active=w
      timer=setTimeout(()=>finish('Не удалось загрузить Python за 60 секунд.',true),60000)
      w.onmessage=({data:{type,text}})=>{
        if(active!==w)return
        if(type==='running'){
          clearTimeout(timer)
          status.textContent='Выполнение…'
          timer=setTimeout(()=>finish('Превышено время выполнения (8 секунд).',true),8000)
        }
        if(type==='output')output.append(document.createTextNode(text))
        if(type==='error')finish('Ошибка запуска. '+text,true)
        if(type==='done')finish('Выполнено')
      }
      w.onerror=()=>{if(active===w)finish('Не удалось загрузить среду Python. Повторите попытку.',true)}
      w.postMessage(m.id)
    }catch{finish('Браузер не смог открыть среду Python.',true)}
  }
  start.onclick=run
  stop.onclick=()=>{finish('Остановлено');start.focus()}
  if(auto)run()
  return ()=>{clearTimeout(timer);active?.terminate();active=null}
}

