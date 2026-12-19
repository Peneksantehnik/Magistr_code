import {esc} from './ui.js'

const folders={
  home:{title:'Кабинет',from:null,items:[['projects','Проекты'],['photos','Фотографии'],['reports','Отчёты']]},
  projects:{title:'Проекты',from:'home',items:[['studio','Медиастудия'],['poster-a','Черновик.txt']]},
  studio:{title:'Медиастудия',from:'projects',items:[['poster','Афиша.png'],['poster-off','Афиша.txt']]},
  photos:{title:'Фотографии',from:'home',items:[['photo','Афиша старая.jpg'],['similar','Афиша.jpg']]},
  reports:{title:'Отчёты',from:'home',items:[['summary','Посещаемость.csv']]}
}
const extensions={
  table:['Таблица посещаемости для фильтра по датам','attendance.csv','Открой CSV в табличном редакторе и убедись, что есть отдельные столбцы.'],
  image:['Картинка с эмблемой для слайда','logo.png','Проверь, что изображение открывается и его фон подходит для слайда.'],
  note:['Простой текстовый черновик','draft.txt','Проверь, что файл читается как текст и не нужен форматированный документ.']
}
const candidates=['attendance.csv','logo.png','draft.txt']

export function fileLabMarkup(id){
  if(id==='pc-user-0103')return `<section class="panel block editor-lab" data-file-lab="path">
    <h3>Открой афишу в нужной папке</h3>
    <p>Путь из сообщения организатора: Кабинет → Проекты → Медиастудия → Афиша.png</p>
    <p data-folder-path aria-label="Текущая папка">Кабинет</p>
    <div class="actions" data-file-buttons></div><p role="status" data-file-status>Проверь и папку, и расширение файла.</p>
  </section>`
  if(id==='pc-user-0105')return `<section class="panel block editor-lab" data-file-lab="extension">
    <h3>Передай файл по назначению</h3>
    <div class="actions">
      <button class="btn" type="button" data-file-brief="table">Таблица</button>
      <button class="btn" type="button" data-file-brief="image">Эмблема</button>
      <button class="btn" type="button" data-file-brief="note">Черновик</button>
    </div>
    <p data-file-path>${esc(extensions.table[0])}</p>
    <div class="actions">${candidates.map(x=>`<button class="btn" type="button" data-file-choice="${esc(x)}">${esc(x)}</button>`).join('')}</div>
    <p role="status" data-file-status>Выбери файл. В этой игре ничего не скачивается и не открывается на компьютере.</p>
  </section>`
  return ''
}

export function bindFileLab(container){
  const lab=container.querySelector('[data-file-lab]')
  if(!lab)return
  let folder='home', brief='table'
  const status=lab.querySelector('[data-file-status]')
  const actions=lab.querySelector('[data-file-buttons]')
  function view(){
    if(!actions)return
    const here=folders[folder],path=[]
    for(let id=folder;id;id=folders[id].from)path.unshift(folders[id].title)
    lab.querySelector('[data-folder-path]').textContent=path.join(' → ')
    const rows=here.from?[[here.from,'На уровень вверх'],...here.items]:here.items
    actions.innerHTML=rows.map(([key,label])=>`<button class="btn" type="button" data-file-route="${esc(key)}">${esc(label)}</button>`).join('')
  }
  view()
  lab.addEventListener('click',e=>{
    const b=e.target.closest('button')
    if(!b)return
    const {fileBrief,fileChoice,fileRoute}=b.dataset
    if(fileBrief&&Object.hasOwn(extensions,fileBrief)){
      brief=fileBrief
      lab.querySelector('[data-file-path]').textContent=extensions[brief][0]
      status.textContent='Выбери подходящий файл.'
    }
    if(fileChoice){
      const [,expected,verify]=extensions[brief]
      status.textContent=fileChoice===expected?'Подходит. '+verify:'Не тот тип. Сравни расширение в конце имени с назначением.'
    }
    if(fileRoute){
      if(Object.hasOwn(folders,fileRoute)){
        folder=fileRoute;view()
        status.textContent='Папка открыта. Проверь строку пути.'
        actions.querySelector('button')?.focus()
      }else if(fileRoute==='poster'&&folder==='studio'){
        status.textContent='Найдено: Кабинет → Проекты → Медиастудия → Афиша.png.'
      }else{
        status.textContent='Это другой файл. Сравни весь путь, а не только начало имени.'
      }
    }
  })
}
