import {db,load,approved} from './model.js'
import {home,course,listing,results,controls} from './components/browse.js'
import {detail,bindDetail} from './components/detail.js'
import {icon,catalog} from './components/ui.js'
import {lesson,bindLesson} from './components/lesson.js'
const main=document.querySelector('main')
const nav=document.querySelector('#nav')
let cleanup,params={},pending,autorun
const scrolls=new Map()
history.scrollRestoration='manual'

function route(){
  clearTimeout(pending)
  const hash=location.hash||'#/'
  const [path,query]=hash.slice(2).split('?')
  const [page,slug,id,taskId]=path.split('/')
  const c=db.courses.find(x=>x.slug===slug)
  params=Object.fromEntries(new URLSearchParams(query))
  nav.innerHTML=`<a href="#/" ${!page?'aria-current="page"':''}>${icon('House')}Главная</a>
    <a href="#/catalog" ${page==='catalog'?'aria-current="page"':''}>${icon('LayoutGrid')}Каталог</a>`
  const l=page==='lesson'&&c&&db.lessons.find(x=>x.courseId===c.id&&encodeURIComponent(x.id)===id)
  const m=page==='material'&&c&&db.items.find(row=>row.courseId===c.id&&row.slug===id)
  cleanup?.((!!l&&(!taskId||l.tasks.some(t=>t.id===taskId)))||!!(m&&approved[m.id]))
  cleanup=null
  main.style.setProperty('--accent',c?.accent||'#376BA5')
  const back=(/^#\/(catalog|lesson\/)/.test(history.state?.from)&&history.state.from)||catalog({course:c?.id})
  if(!page)main.innerHTML=home()
  else if(page==='course'&&c)main.innerHTML=course(c,id==='categories')
  else if(page==='catalog')main.innerHTML=listing(params)
  else if(l&&(!taskId||l.tasks.some(t=>t.id===taskId))){
    main.innerHTML=lesson(l)
    cleanup=bindLesson(l,taskId)
  }else if(m){
    main.innerHTML=detail(m,back)
    cleanup=bindDetail(m,autorun===hash)
  }else main.innerHTML='<h1>Страница не найдена</h1><a href="#/catalog">Открыть каталог</a>'
  autorun=null
  document.title=main.querySelector('h1').textContent+' · Магистр Кода'
  main.focus({preventScroll:true})
  window.scrollTo(0,scrolls.get(hash)||0)
  if(l&&taskId){
    const row=document.getElementById(taskId)
    row?.scrollIntoView()
    row?.querySelector('summary').focus({preventScroll:true})
  }
}
document.addEventListener('click',e=>{
  if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return
  const a=e.target.closest('a[href^="#"]')
  if(!a)return
  e.preventDefault()
  if(a.hash==='#main'){main.focus();return}
  if(a.dataset.start)autorun=a.hash
  const from=location.hash
  if(/^#\/(catalog|lesson\/)/.test(from)&&/^#\/(material|lesson)\//.test(a.hash))scrolls.set(from,window.scrollY)
  else if(!from.startsWith('#/material/'))scrolls.delete(a.hash)
  history.pushState({from},'',a.hash)
  route()
})
function update(){
  clearTimeout(pending)
  const q=main.querySelector('[name=q]').value.trim()
  params={...Object.fromEntries(new FormData(main.querySelector('.filters'))),q}
  history.replaceState({},'',catalog(params))
  main.querySelector('#heading').textContent=q?'Результаты поиска':'Каталог материалов'
  main.querySelector('#results').innerHTML=results(params)
}
main.addEventListener('submit',e=>{
  e.preventDefault()
  const form=e.target
  if(form.dataset.live==='true')return update()
  if(form.matches('.search'))location.hash=catalog({course:form.dataset.course,q:form.elements.q.value.trim()})
})
main.addEventListener('input',e=>{
  if(!e.target.matches('[data-live=true] input'))return
  clearTimeout(pending)
  pending=setTimeout(update,100)
})
main.addEventListener('change',e=>{
  const form=e.target.closest('.filters')
  if(!form)return
  if(e.target.name==='course'){
    const open=!form.querySelector('#extra').hidden
    form.innerHTML=controls({...Object.fromEntries(new FormData(form)),lesson:'',category:''},open)
    form.elements.course.focus()
  }
  update()
})
main.addEventListener('click',e=>{
  const b=e.target.closest('#more')
  if(!b)return
  const region=main.querySelector('#extra')
  region.hidden=!region.hidden
  b.setAttribute('aria-expanded',String(!region.hidden))
})
window.addEventListener('popstate',route)
window.addEventListener('pagehide',()=>cleanup?.())
window.addEventListener('pageshow',e=>{if(e.persisted)route()})
load().then(route).catch(error=>{
  console.error(error)
  main.innerHTML='<h1>Не удалось открыть библиотеку</h1><p>Проверьте подключение и обновите страницу.</p>'
})

