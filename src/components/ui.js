import {House, LayoutGrid, Search, ArrowRight, ArrowLeft, ChevronRight, ChevronDown, FileText,
  Play, Zap, BookOpen, Clock, ChartNoAxesColumn, Layers, ExternalLink, RotateCcw, List, Tags,
  Copy, Download, Printer, CodeXml, Square, Check, SlidersHorizontal, BookMarked, X, FolderOpen,
  Gamepad2, Dumbbell, Palette, Bot, FlaskConical, Telescope, Trophy, Puzzle, Braces, Cpu, Terminal,
  AudioLines, Image, Monitor, ArrowUpRight} from 'lucide'
import {db, lessonName} from '../model.js'

const icons={House,LayoutGrid,Search,ArrowRight,ArrowLeft,ChevronRight,ChevronDown,FileText,Play,Zap,BookOpen,
  Clock,ChartNoAxesColumn,Layers,ExternalLink,RotateCcw,List,Tags,Copy,Download,Printer,CodeXml,Square,Check,
  SlidersHorizontal,BookMarked,X,FolderOpen,Gamepad2,Dumbbell,Palette,Bot,FlaskConical,Telescope,Trophy,
  Puzzle,Braces,Cpu,Terminal,AudioLines,Image,Monitor,ArrowUpRight}
export function icon(key,size=18){
  const shapes=icons[key].map(([tag,attrs])=>'<'+tag+' '+Object.entries(attrs).map(([k,v])=>k+'="'+v+'"').join(' ')+'/>').join('')
  return `<svg class="ico" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${shapes}</svg>`
}
export const esc = (s='')=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
export const badge = c=>c.minAge?`<span class="age">${c.minAge}+</span>`:''
export const catalog = (params={})=>{
  const q=new URLSearchParams(Object.entries(params).filter(([,v])=>v))
  return '#/catalog'+(q.size?'?'+q:'')
}
export const address = m=>'#/material/'+db.course.get(m.courseId).slug+'/'+m.slug
export const lessonUrl=(l,id='')=>'#/lesson/'+db.course.get(l.courseId).slug+'/'+encodeURIComponent(l.id)+(id?'/'+id:'')
export const taskCount=n=>n+' '+(n%100>=11&&n%100<=14?'задач':n%10===1?'задача':[2,3,4].includes(n%10)?'задачи':'задач')
export const courseUrl = c=>'#/course/'+c.slug
const forms=['материал','материала','материалов']
export const count = n=>n+' '+forms[n%100>=11&&n%100<=14?2:n%10===1?0:[2,3,4].includes(n%10)?1:2]
export function crumbs(list){
  return '<nav class="crumbs" aria-label="Путь страницы">'+[['Главная','#/'],...list].map(([title,url])=>
    url?`<a href="${esc(url)}">${esc(title)}</a>`:`<span>${esc(title)}</span>`).join(icon('ChevronRight',14))+'</nav>'
}
export function search(q='',course='',live=false){
  const placeholder=course?'Поиск в курсе '+db.course.get(course).title:matchMedia('(max-width:680px)').matches?'Поиск материалов':'Поиск по названию, теме или ключевым словам'
  return `<form role="search" class="search" data-course="${esc(course)}" data-live="${live}">
    ${icon('Search',23)}<input type="search" aria-label="${esc(placeholder)}" name="q" autocomplete="off" value="${esc(q)}" placeholder="${esc(placeholder)}">
    <button class="btn primary">Найти</button></form>`
}
export const download=(path,text)=>`<a class="btn" href="${esc(path)}" download>${icon('Download',17)}${esc(text)}</a>`
export function topic(m){
  const l=db.lesson.get(m.earliestLessonId)
  return esc(lessonName(l))+(l.status==='provisional'?' (предварительно)':'')
}
