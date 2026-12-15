export const approved = __DEMOS__
export const types = {'educational-game':'Игра',exercise:'Задание',trainer:'Тренажёр',simulation:'Симулятор',
  interactive:'Интерактив',challenge:'Челлендж',experiment:'Эксперимент','mini-project':'Мини-проект','external-guide':'Руководство'}
export const levels = ['','Закрепление','Практика','Углубление','Развитие','Исследование']
export const times = {'up-to-5':'До 5 минут','5-15':'5–15 минут','15-30':'15–30 минут','30-60':'30–60 минут','one-lesson':'Один урок','multi-lesson':'Несколько уроков'}
export const statuses = {confirmed:'Подтверждённые темы',provisional:'Предварительные темы',enrichment:'За пределами курса'}
export const db={}
const byOrder=(a,b)=>a.sortOrder-b.sortOrder
const index = rows=>new Map(rows.map(row=>[row.id,row]))
const norm = s=>s.toLowerCase().replaceAll('ё','е').trim()
export const words = s=>norm(s).match(/[\p{L}\d+#]+/gu)||[]
export const strong = m=>m.audience.includes('strong')
export const lessonName = l=>[l.displayNumber,l.title].filter(Boolean).join(' · ')
export async function load(){
  const [courses,lessons,categories,items,tasks]=await Promise.all(['data/courses','data/lessons','data/categories','data/materials','practice/index'].map(async name=>{
    const res=await fetch(name+'.json')
    if(!res.ok) throw new Error(name)
    return res.json()
  }))
  Object.assign(db,{courses:courses.filter(c=>[...items,...tasks].some(m=>m.courseId===c.id)),items,tasks,
    task:index(tasks),
    course:index(courses),lesson:index(lessons),category:index(categories)})
  for(const [name,field,rows] of [['lessons','lessonIds',lessons],['categories','categoryIds',categories]]){
    db[name]=rows.sort(byOrder).filter(row=>{
      row.count=items.filter(m=>m[field].includes(row.id)).length
      if(name==='lessons')row.tasks=tasks.filter(t=>t.lessonId===row.id)
      return row.count||row.tasks?.length
    })
  }
  for(const t of tasks){
    const l=db.lesson.get(t.lessonId)
    t.search=norm([t.title,t.statement,t.expected,t.input,...t.knowledge,l.title,l.displayNumber,db.course.get(t.courseId).title,
      t.levelName,t.group==='strong'?'для сильных учеников':'обычная практика',
      approved[t.id]?'запуск в браузере':'','задания с решениями',l.title.includes('Цикл ')?'циклы':''].join(' '))
  }
  for(const m of items){
    const topics=m.lessonIds.map(id=>db.lesson.get(id).title)
    const cats=m.categoryIds.map(id=>db.category.get(id).title)
    m.search=norm([m.title,m.description,db.course.get(m.courseId).title,...topics,...cats,...m.tags,
      ...m.prerequisites,m.expectedResult,m.preview.type==='text'&&!m.taskPath?m.preview.text:'',types[m.type],strong(m)?'для сильных учеников':'',
      approved[m.id]?'запуск в браузере':'',m.taskPath?'задания с решениями':'',
      topics.some(t=>t.includes('Цикл '))?'циклы':''].join(' '))
  }
}
export function filter(p){
  const query=words(p.q||'')
  if(['practice','ordinary','strong'].includes(p.scope))return []
  return db.items.filter(m=>
    (!p.scope||p.scope==='materials'||(p.scope==='external'&&!m.taskPath)||(p.scope==='projects'&&m.type==='mini-project'))&&
    (!p.course||m.courseId===p.course)&&(!p.lesson||m.lessonIds.includes(p.lesson))&&
    (!p.category||m.categoryIds.includes(p.category))&&(!p.level||m.difficulty===+p.level)&&
    (!p.time||m.duration.bucket===p.time)&&(!p.type||m.type===p.type)&&
    (!p.strong||strong(m))&&(!p.run||approved[m.id])&&(!p.tasks||m.taskPath)&&
    (!p.install||String(m.installRequired)===p.install)&&query.every(t=>m.search.includes(t)))
}

export function practice(p){
  if(p.category||p.type&&p.type!=='exercise'||['external','projects','materials'].includes(p.scope))return []
  const query=words(p.q||'')
  return db.tasks.filter(t=>
    (!p.course||t.courseId===p.course)&&(!p.lesson||t.lessonId===p.lesson)&&
    (!p.scope||p.scope==='practice'||t.group===p.scope)&&(!p.strong||t.group==='strong')&&
    (!p.run||approved[t.id])&&(!p.level||t.level===+p.level)&&
    (!p.install||String(t.mode!=='console')===p.install)&&
    (!p.time||(t.minutes<=5?'up-to-5':t.minutes<=15?'5-15':'15-30')===p.time)&&
    query.every(w=>t.search.includes(w)))
}
