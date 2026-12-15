import {esc,icon} from '../components/ui.js'
import {approved} from '../model.js'
import extraInputs from './inputs.json'
const settings={
  ...extraInputs,
  'python-0021':['Сумма в копейках и число участников через пробел. Каждая пара с новой строки.', '1000 3'],
  'python-0022':['Время в минутах от полуночи. По одному значению на строку.', '497'],
  'python-0117':['Число серий (1–10 000) и начальное значение генератора', '3000 23'],
  'python-0118':['Шаг времени от 0.001 до 0.02', '0.002'],
  'python-0135':['Показания датчика от 0 до 255 через пробел','40 29 31 28 47 40'],
  'python-0136':['Координаты x и y через пробел','2 1'],
  'python-0141':['Число игр (1–100 000) и начальное значение генератора','3000 19']
}
export function consoleView(m){
  const task=!!m.group
  const demo=approved[m.id]
  if(!demo)return ''
  const config=settings[m.id]
  const hasInput=task?m.input!==undefined:config&&(!demo.differs||demo.interactive)
  const value=task?m.input:demo.interactive?'':config?.[1]
  const id=name=>task?'':`id="${name}"`
  return `<section class="runner" data-program="${m.id}" aria-label="Демонстрация Python">
    ${hasInput?`<label class="stdin">${task?'Ввод для запуска · соблюдайте формат примера':config[0]}
      <textarea maxlength="8000" spellcheck="false" rows="${Math.min(7,Math.max(2,value.split('\n').length))}" placeholder="${esc(config?.[1]||'')}">${esc(value)}</textarea></label>`:''}
    <div class="actions">
      <button class="btn primary start" ${id('start')}>${icon('Play')}Запустить демо</button>
      <button class="btn stop" ${id('stop')} hidden>${icon('Square')}Остановить</button>
      <span role="status" ${id('status')}></span>
    </div>
    <p class="hint">${demo.interactive?'С пустым полем запускается демоверсия. При вводе данных работает полное решение. ':demo.differs?'В браузере выполняется демонстрационная версия. ':''}При первом запуске загрузится среда Python (около 14 МБ).</p>
    <pre ${id('output')} class="output" aria-label="Вывод программы" tabindex="0" hidden></pre>
  </section>`
}

// A direct transition between pages with runners may hand off an idle runtime.
// Executing programs are always terminated when leaving the current page.
let idle
export function mount(m,auto,container=document.querySelector('.detail')){
  let worker=idle, timer, current
  idle=null
  function terminate(){
    clearTimeout(timer)
    worker?.terminate()
    worker=null
  }
  function finish(message,failed=false,kill=false){
    clearTimeout(timer)
    if(kill||failed)terminate()
    if(!current)return
    const {stop,start,status}=current
    stop.hidden=true
    start.hidden=false
    start.innerHTML=icon('RotateCcw')+'Запустить снова'
    status.textContent=message
    status.className=failed?'error':''
    current=null
  }
  function run(root){
    if(current)finish('Остановлено',false,true)
    const start=root.querySelector('.start'), stop=root.querySelector('.stop')
    const status=root.querySelector('[role=status]'),output=root.querySelector('.output')
    const input=root.querySelector('textarea')?.value||''
    current={start,stop,status,root}
    output.textContent=''
    output.hidden=false
    status.textContent=worker?'Загрузка программы…':'Загрузка Python…'
    status.className='loading'
    stop.hidden=false
    start.hidden=true
    try {
      const w=worker??=new Worker(document.querySelector('meta[name=worker]').content,{type:'module'})
      timer=setTimeout(()=>finish('Не удалось загрузить Python за 60 секунд.',true),60000)
      w.onmessage=({data:{type,text}})=>{
        if(worker!==w||!current)return
        if(type==='running'){
          clearTimeout(timer)
          status.textContent='Выполнение…'
          timer=setTimeout(()=>finish('Превышено время выполнения (8 секунд).',true),8000)
        }
        if(type==='output')output.append(document.createTextNode(text))
        if(type==='error')finish('Ошибка запуска. '+text,true)
        if(type==='more')finish(text)
        if(type==='done')finish('Выполнено')
      }
      w.onerror=()=>{if(worker===w)finish('Не удалось загрузить среду Python. Повторите попытку.',true)}
      w.postMessage({id:root.dataset.program,input,custom:!!input.trim()})
    }catch{finish('Браузер не смог открыть среду Python.',true)}
  }
  container.addEventListener('click',e=>{
    if(e.target.closest('.start'))run(e.target.closest('.runner'))
    if(e.target.closest('.stop')&&current){
      const {start}=current
      finish('Остановлено',false,true)
      start.focus()
    }
  })
  container.addEventListener('toggle',e=>{
    if(!e.target.open&&current&&e.target.contains(current.root))finish('Остановлено',false,true)
  },true)
  if(auto)run(container.querySelector('.runner'))
  return nextLesson=>{
    if(nextLesson&&worker&&!current){
      worker.onmessage=worker.onerror=null
      idle=worker
      worker=null
    }else terminate()
  }
}
