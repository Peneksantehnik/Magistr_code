import {highlight,markdown} from './render.js'
import {download,esc,icon} from './ui.js'

const titleKey=value=>String(value??'').normalize('NFC').trim().toLowerCase().replace(/\.(?:md|zip)$/i,'')
const localPath=value=>typeof value==='string'&&value.startsWith('lesson-packs/')&&
  value.split('/').every(part=>/^[\p{L}\p{N}_-][\p{L}\p{N} ._-]*$/u.test(part))
const file=(path,label)=>localPath(path)?download(path,label):''
const link=(path,label)=>path?`<a class="btn" href="${esc(path)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`:''
const editorActions=item=>link(item.editorHref,'Открыть материал')+link(item.editorSolution,'Открыть решение')+link(item.editorDemo,'Открыть демо')
const entries=value=>Array.isArray(value)?value.filter(item=>item&&typeof item.title==='string'&&typeof item.body==='string'):[]
const getPack=(packs,id)=>Object.hasOwn(packs,id)?packs[id]:null

const assetFiles={
  'Скачать изображения':'Изображения результата',
  'Скачать GIF':'GIF-анимации',
  'Скачать учебные файлы':'Исходные учебные файлы',
  'Скачать учебные HTML':'Учебные HTML',
  'Скачать стартовый комплект':'Стартовый комплект',
  'Скачать учебные данные':'Учебные данные'
}

export function createLessonPack(packs,id,section){
  const pack=getPack(packs,id)
  if(!pack||typeof pack!=='object')return null
  const group=section==='tasks'||section==='extra'?pack[section]:null
  const dlLabel=Object.hasOwn(assetFiles,group?.assetsLabel)?group.assetsLabel:'Скачать учебные HTML'
  const exerciseItems=entries(group?.exercises)
  const projects=section==='projects'?entries(pack.projects):[]
  const selfCheck=pack.check&&typeof pack.check.title==='string'&&typeof pack.check.body==='string'?pack.check:null
  const resources=section==='resources'?entries(pack.editorResources):[]
  const check=selfCheck&&(section==='tasks'||(section==='resources'&&!entries(pack.tasks?.exercises).length))?selfCheck:null
  const titles=new Set([
    ...(pack.editorOriginalTitles||[]), ...(exerciseItems.length?[group.taskTitle??(section==='tasks'?'Практические задания':'Дополнительные задания')]:[]),
    ...(group?.assetsPath?[assetFiles[dlLabel]]:[]),
    ...(section==='tasks'&&exerciseItems.some(item=>item.previewPath)?['Образцы рисунков']:[]),
    ...projects.flatMap(project=>project.starterPath?[project.title,project.title+' — стартовый комплект']:[project.title]),...((check||(section==='resources'&&selfCheck))?[selfCheck.title]:[])
  ].map(titleKey))
  const card=(item,key,controls,showSolution=true)=>{
    const solution=showSolution&&typeof item.solution==='string'&&item.solution.trim()?item.solution:null
    const hasPreview=localPath(item.previewPath)&&/\.(?:png|gif)$/.test(item.previewPath)
    const animation=hasPreview&&item.previewPath.endsWith('.gif')
    const preview=hasPreview&&(!animation||!matchMedia('(prefers-reduced-motion: reduce)').matches)
    const body=hasPreview?item.body.replace(/^!\[[^\]\n]*\]\((?:Изображения\/[^)\n]+|GIF\/[^)\n]+|Результат\.(?:png|gif))\) *$/gmu,''):item.body
    const lang=item.solutionLanguage==='bash'?'bash':'python'
    controls+=editorActions(item)
    const token=`${section}-${key}`
    return `<details class="practice-card" name="lesson-pack-${esc(section)}" data-lesson-disclosure="card-${token}">
      <summary><span>${esc(item.title)}</span>${icon('ChevronDown',17)}</summary>
      <div class="practice-content">
        ${item.description?`<p>${esc(item.description)}</p>`:''}
        <div class="markdown">${markdown(body)}</div>
        ${preview?`<img class="practice-preview" loading="lazy" src="${esc(item.previewPath)}" alt="Пример результата: ${esc(item.title)}">`:''}
        ${animation&&!preview?file(item.previewPath,'Скачать GIF'):''}
        ${controls?`<div class="actions practice-actions">${controls}</div>`:''}
        ${solution?`<details class="practice-answer" data-lesson-disclosure="answer-${token}">
          <summary><span class="answer-show">Показать решение</span><span class="answer-hide">Скрыть решение</span>${icon('ChevronDown',16)}</summary>
          <pre><code class="hljs language-${lang}">${highlight(solution,lang)}</code></pre>
        </details>`:''}
      </div>
    </details>`
  }

  let html=''
  if(exerciseItems.length){
    const files=file(group.taskPath,'Скачать все задания')+file(group.solutionPath,'Скачать решения')+file(group.assetsPath,dlLabel)
    html=`<section class="practice-pack panel" aria-label="${section==='tasks'?'Практические задания':'Дополнительные задания'}">
      ${files?`<div class="actions practice-downloads">${files}</div>`:''}
      ${typeof group.intro==='string'?`<details class="practice-card"><summary><span>Как начать</span>${icon('ChevronDown',17)}</summary><div class="practice-content markdown">${markdown(group.intro)}</div></details>`:''}
      ${exerciseItems.map((item,index)=>card(item,index,'')).join('')}
      ${check?card(check,'check',file(check.path,'Скачать самопроверку'),false):''}
    </section>`
  }else if(projects.length){
    html=`<section class="practice-pack panel" aria-label="Мини-проекты">
      ${projects.map((item,index)=>card(item,index,file(item.taskPath,'Скачать задание')+file(item.projectPath,'Скачать проект')+file(item.starterPath,'Скачать стартовый комплект'))).join('')}
    </section>`
  }else if(resources.length){
    html=`<section class="practice-pack panel" aria-label="Дополнительные материалы">
      ${resources.map((item,index)=>card(item,index,'')).join('')}
      ${check?card(check,'check',file(check.path,'Скачать самопроверку'),false):''}
    </section>`
  }else if(check){
    html=`<section class="practice-pack panel" aria-label="Самопроверка">
      ${card(check,0,file(check.path,'Скачать самопроверку'),false)}
    </section>`
  }
  return (html||titles.size)?{html,hides(item){return !!item.sheet&&titles.has(titleKey(item.title))}}:null
}
