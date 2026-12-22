import projectRuns from '../lesson-project-runs.json' with {type:'json'}
import {consoleView} from '../runner/controller.js'
import directDownloads from '../lesson-downloads.json' with {type:'json'}
import nativeProjects from '../native-project-downloads.json' with {type:'json'}
import unityProjects from '../unity-project-supplements.json' with {type:'json'}
import platformerProjects from '../unity-platformer-supplements.json' with {type:'json'}
import rehearsalProjects from '../unity-rehearsal-supplements.json' with {type:'json'}
import browserProjects from '../unity-browser-supplements.json' with {type:'json'}
import consoleProjects from '../unity-console-supplements.json' with {type:'json'}
import {highlight,markdown} from './render.js'
import {download,esc,icon} from './ui.js'

const titleKey=value=>String(value??'').normalize('NFC').trim().toLowerCase().replace(/\.(?:md|zip)$/i,'')
const localPath=value=>typeof value==='string'&&value.startsWith('lesson-packs/')&&
  value.split('/').every(part=>/^[\p{L}\p{N}_-][\p{L}\p{N} ._-]*$/u.test(part))
const file=(path,label)=>localPath(path)?download(path,label):''
const pcTextPreviews=typeof __PC_TEXT_PREVIEWS__!=='undefined'?__PC_TEXT_PREVIEWS__:{}
const documentArchives=typeof __DOCUMENT_ARCHIVES__!=='undefined'?__DOCUMENT_ARCHIVES__:{}
const projectLabel=(path,starter=false)=>{
  if(documentArchives[path]==='brief')return starter?'Скачать условия для старта':'Скачать описание проекта'
  if(documentArchives[path]==='text-materials')return starter?'Скачать текстовые файлы для старта':'Скачать текстовые материалы проекта'
  return starter?'Скачать стартовый комплект':'Скачать проект'
}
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

// Drive keeps the old mini-stand titles for these three migrated projects.
const legacyProjectTitles={
  'game-development-drive-15ynYnDBDW5NJUp4BZCO8CDbyzWddjR-2':'Мини-стенд: световая станция',
  'game-development-drive-1fqDTLMELrvIoPwU-zWLVKlExn-Kc0GMS':'Мини-стенд: ворота в музее',
  'game-development-drive-1_CHjK7MRiQyVZanLI4gBU3MMfSRkCJTU':'Мини-стенд: возврат посылки'
}

export function createLessonPack(packs,id,section){
  const pack=getPack(packs,id)
  if(!pack||typeof pack!=='object')return null
  const direct=Object.hasOwn(directDownloads,id)?directDownloads[id]:null
  const projectRun=Object.hasOwn(projectRuns,id)?projectRuns[id]:null
  const localProjects=Object.hasOwn(nativeProjects,id)?nativeProjects[id]:null
  const office=direct?.project.endsWith('.pptx')?'PowerPoint (.pptx)':direct?.project.endsWith('.docx')?'Word (.docx)':'Excel (.xlsx)'
  const extension=office.slice(office.indexOf('('))
  const nativeFor=item=>localProjects&&Object.hasOwn(localProjects,item.projectPath)?localProjects[item.projectPath]:null
  const unityProject=Object.hasOwn(unityProjects,id)?unityProjects[id]:Object.hasOwn(platformerProjects,id)?platformerProjects[id]:Object.hasOwn(rehearsalProjects,id)?rehearsalProjects[id]:Object.hasOwn(browserProjects,id)?browserProjects[id]:Object.hasOwn(consoleProjects,id)?consoleProjects[id]:null
  const unityFor=item=>unityProject&&unityProject.original===item.projectPath&&unityProject.condition===item.taskPath?unityProject:null
  const projectFiles=item=>{
    const unity=unityFor(item)
    if(unity?.kind==='console-oop'&&localPath(unity.lab)&&localPath(unity.editable))return '<a class="btn" href="'+esc(unity.lab)+'" target="_blank" rel="noopener">'+icon('ExternalLink',17)+'Открыть браузерный тренажёр</a>'+
      file(unity.source,'Скачать готовый проект .NET 8 и тренажёр (.zip)')+file(unity.editable,'Скачать отдельный исходник C# (.cs)')+
      file(item.taskPath,'Скачать условие')+file(item.projectPath,'Скачать прежний пример C# (.zip)')
    if(unity&&(localPath(unity.editable)||unity.kind==='original-browser')&&localPath(unity.lab))return (unity.kind==='timers'?'<p class="hint">Мирный стенд таймеров для музейных открыток, не реализация боевой механики урока.</p>':'')+
      file(unity.source,unity.kind==='rehearsal'?'Скачать комплект для репетиции (.zip)':unity.kind==='original-browser'?'Скачать офлайн-тренажёр (.zip)':'Скачать исходники C# и тренажёр (.zip)')+
      file(unity.editable,unity.kind==='rehearsal'?'Скачать редактируемый план показа (.md)':'Скачать отдельный файл с правилами (.cs)')+
      `<a class="btn" href="${esc(unity.lab)}" target="_blank" rel="noopener">${icon('ExternalLink',17)}Открыть браузерный тренажёр</a>`+
      file(item.taskPath,'Скачать условие')+file(item.projectPath,'Скачать исходное описание (.zip)')
    if(unity&&localPath(unity.code)&&localPath(unity.lab))return (unity.peacefulAlternative===true?'<p class="hint">Отдельный мирный допматериал: цветные плитки, не реализация боевой системы урока.</p>':'')+
      file(unity.source,'Скачать исходники C# и тренажёр (.zip)')+file(unity.code,'Скачать отдельный файл с правилами (.cs)')+
      `<a class="btn" href="${esc(unity.lab)}" target="_blank" rel="noopener">${icon('ExternalLink',17)}Открыть браузерный тренажёр</a>`+
      file(item.taskPath,'Скачать условие')+file(item.projectPath,'Скачать исходное описание (.zip)')
    if(unity&&localPath(unity.lab))return file(unity.source,unity.consoleNet8===true?'Скачать проект для .NET 8 и тренажёр (.zip)':'Скачать исходники C# и тренажёр (.zip)')+
      `<a class="btn" href="${esc(unity.lab)}" target="_blank" rel="noopener">${icon('ExternalLink',17)}Открыть браузерный тренажёр</a>`+
      file(item.taskPath,'Скачать условие')+file(item.projectPath,'Скачать исходное описание (.zip)')
    if(direct)return file(direct.project,'Скачать заготовку проекта '+extension)+file(direct.example,'Скачать готовый пример '+extension)+(direct.practice&&!direct.project.endsWith('.pptx')?'':file(item.taskPath,'Скачать условие'))+(/^lesson-packs\/pc-06\/(27|28)\/excel-\d+-solved\.xlsx$/.test(direct.example)?file(item.projectPath,'Скачать пример и инструкцию (.zip)'):'')
    if(projectRun?.projectPath===item.projectPath)return file(projectRun.path,'Скачать готовую программу (.py)')+
      file(item.taskPath,'Скачать условие')+file(item.projectPath,'Скачать полный комплект (.zip)')
    const native=nativeFor(item)
    if(!native)return file(item.taskPath,'Скачать задание')+file(item.projectPath,projectLabel(item.projectPath))+file(item.starterPath,projectLabel(item.starterPath,true))
    const preview=native.find(asset=>localPath(asset.path)&&asset.path.endsWith('.html'))
    const see=preview?`<a class="btn" href="${esc(preview.path)}" target="_blank" rel="noopener">${icon('ExternalLink',17)}Посмотреть результат</a>`:''
    const bundleLabel=documentArchives[item.projectPath]==='brief'?projectLabel(item.projectPath):preview?.previewOnly===true?'Скачать комплект с HTML для работы без интернета (.zip)':'Скачать полный комплект (.zip)'
    const texts=native.filter(asset=>asset.previewOnly!==true&&Object.hasOwn(pcTextPreviews,asset.path)&&asset.path.replace(/[^/]+$/,'project-solutions.zip')===item.projectPath)
    if(texts.length){
      const directFirst=/^lesson-packs\/(?:pc-01\/0[1-4]|pc-02\/(?:07|10))\//.test(item.projectPath)
      const directFiles=native.filter(asset=>asset.previewOnly!==true).map(asset=>file(asset.path,asset.label)).join('')
      const bundle=file(item.projectPath,bundleLabel)
      return (directFirst?directFiles+bundle:bundle+directFiles)+
      texts.map(asset=>`<details class="pc-text-preview"><summary>${esc(asset.label.replace(/^Скачать /,'Открыть '))}</summary><pre>${esc(pcTextPreviews[asset.path])}</pre></details>`).join('')+
      file(item.taskPath,'Скачать условие')+file(item.starterPath,projectLabel(item.starterPath,true))
    }
    return native.filter(asset=>asset.previewOnly!==true).map(asset=>file(asset.path,asset.label)).join('')+see+file(item.taskPath,'Скачать условие')+file(item.projectPath,bundleLabel)+file(item.starterPath,projectLabel(item.starterPath,true))
  }
  const group=section==='tasks'||section==='extra'?pack[section]:null
  const dlLabel=Object.hasOwn(assetFiles,group?.assetsLabel)?group.assetsLabel:'Скачать учебные HTML'
  const exerciseItems=entries(group?.exercises)
  const projects=section==='projects'?entries(pack.projects):[]
  const selfCheck=pack.check&&typeof pack.check.title==='string'&&typeof pack.check.body==='string'?pack.check:null
  const check=selfCheck&&(section==='tasks'||(section==='resources'&&!entries(pack.tasks?.exercises).length))?selfCheck:null
  const titles=new Set([
    ...(exerciseItems.length?[group.taskTitle??(section==='tasks'?'Практические задания':'Дополнительные задания')]:[]),
    ...((id.startsWith('web-development-')||id.startsWith('pc-user-drive-'))&&section==='tasks'&&group?.solutionPath?['Готовые решения']:[]),
    ...(group?.assetsPath?[assetFiles[dlLabel]]:[]),
    ...(section==='tasks'&&exerciseItems.some(item=>item.previewPath)?['Образцы рисунков']:[]),
    ...(projects.length&&Object.hasOwn(legacyProjectTitles,id)?[legacyProjectTitles[id]]:[]),
    ...projects.flatMap(project=>project.starterPath?[project.title,project.title+' — стартовый комплект']:[project.title]),...((check||(section==='resources'&&selfCheck))?[selfCheck.title]:[])
  ].map(titleKey))
  const card=(item,key,controls,showSolution=true)=>{
    const solution=showSolution&&typeof item.solution==='string'&&item.solution.trim()?item.solution:null
    const hasPreview=localPath(item.previewPath)&&/\.(?:png|gif)$/.test(item.previewPath)
    const animation=hasPreview&&item.previewPath.endsWith('.gif')
    const preview=hasPreview&&(!animation||!matchMedia('(prefers-reduced-motion: reduce)').matches)
    const body=hasPreview?item.body.replace(/^!\[[^\]\n]*\]\((?:Изображения\/[^)\n]+|GIF\/[^)\n]+|Результат\.(?:png|gif))\) *$/gmu,''):item.body
    const lang=['bash','xml','plaintext'].includes(item.solutionLanguage)?item.solutionLanguage:'python'
    const token=`${section}-${key}`
    const unity=unityFor(item)
    const pythonProgram=nativeFor(item)?.find(asset=>asset.path.endsWith('.py'))
    const consoleProgram=pythonProgram && /^lesson-packs\/block-0[56]\//.test(pythonProgram.path)
    return `<details class="practice-card" name="lesson-pack-${esc(section)}" data-lesson-disclosure="card-${token}">
      <summary><span>${esc(item.title)}</span>${icon('ChevronDown',17)}</summary>
      <div class="practice-content">
        <div class="markdown">${markdown(body)}</div>
        ${preview?`<img class="practice-preview" loading="lazy" src="${esc(item.previewPath)}" alt="Пример результата: ${esc(item.title)}">`:''}
        ${animation&&!preview?file(item.previewPath,'Скачать GIF'):''}
        ${item.projectPath&&projectRun?.projectPath===item.projectPath?`<p class="hint">На Windows запусти скачанный файл командой <code>py -3 ${esc(projectRun.path.split('/').at(-1))}</code> из этой папки. Нужен Python 3, дополнительные библиотеки не нужны.</p>
        ${projectRun.inputs.length?`<details><summary>Посмотреть данные примера</summary><pre aria-label="Что вводит ученик"><code>${esc(projectRun.inputs.join('\n'))}</code></pre></details>`:''}
        <div data-project-run="${esc(id)}">${consoleView({id},true)}</div>`:''}
        ${pythonProgram?`<p class="hint">Скачай программу и открой её командой <code>py -3 ${esc(pythonProgram.path.split('/').at(-1))}</code> из папки загрузок. ${consoleProgram?'Нужен Python 3.10 или новее. Программа работает в терминале, дополнительные файлы не нужны.':'Нужен Python 3 с Tkinter. У программы откроется отдельное окно.'}</p>`:''}
        ${unity?.kind==='console-oop'?'<p class="hint">Консольный проект C#: нужен .NET 8 SDK, Unity не нужна. Распакуй комплект и из папки <code>solution</code> выполни <code>dotnet run --project Practice.csproj</code>. Браузерный тренажёр работает отдельно без установки и не выполняет C#.</p>':unity?.consoleNet8===true?'<p class="hint">Консольный проект C#: нужен .NET 8 SDK, Unity не нужна. Распакуй архив и из папки <code>solution</code> выполни <code>dotnet run --project SeatPlan.csproj -- 2 3</code>. Браузерный тренажёр работает отдельно, без установки.</p>':unity?.kind==='rehearsal'?'<p class="hint">Репетиция показа работает в браузере без Unity. Кадры в архиве сделаны в браузере, а не в Unity Editor. Готовой сцены Unity нет.</p>':unity?.kind==='original-browser'?'<p class="hint">В архиве браузерный тренажёр и инструкция. Готовой сцены Unity и исходников C# нет.</p>':unity?.kind==='browser-csharp'?'<p class="hint">В архиве офлайн-тренажёр и редактируемый пример C#. Готовой сцены Unity нет; импорт и запуск в Unity Editor не проверены.</p>':unity?'<p class="hint">В архиве редактируемые исходники C#, инструкция по настройке и офлайн-тренажёр. Готовой сцены Unity нет. Исходники нужно подключить в своей сцене; импорт и запуск в Unity Editor не проверены.</p>':''}
        ${controls?`<div class="actions practice-actions">${controls}</div>`:''}
        ${solution?`<details class="practice-answer" data-lesson-disclosure="answer-${token}">
          <summary><span class="answer-show">Показать решение</span><span class="answer-hide">Скрыть решение</span>${icon('ChevronDown',16)}</summary>
          ${lang==='plaintext'?`<div class="markdown">${markdown(solution)}</div>`:`<pre><code class="hljs language-${lang}">${highlight(solution,lang)}</code></pre>`}
        </details>`:''}
      </div>
    </details>`
  }

  let html=''
  if(exerciseItems.length){
    const files=direct?.practice
      ?file(section==='extra'?(direct.extra??direct.practice):direct.practice,'Скачать '+(section==='extra'?'доп. задания':'задания')+' в '+office)+file(group.solutionPath,'Скачать разборы')
      :file(group.taskPath,'Скачать все задания')+file(group.solutionPath,'Скачать решения')+file(group.assetsPath,dlLabel)
    html=`<section class="practice-pack panel" aria-label="${section==='tasks'?'Практические задания':'Дополнительные задания'}">
      ${files?`<div class="actions practice-downloads">${files}</div>`:''}
      ${typeof group.intro==='string'?`<details class="practice-card"><summary><span>Как начать</span>${icon('ChevronDown',17)}</summary><div class="practice-content markdown">${markdown(group.intro)}</div></details>`:''}
      ${exerciseItems.map((item,index)=>card(item,index,'')).join('')}
      ${check?card(check,'check',file(check.path,'Скачать самопроверку'),false):''}
    </section>`
  }else if(projects.length){
    html=`<section class="practice-pack panel" aria-label="Мини-проекты">
      ${projects.map((item,index)=>card(item,index,projectFiles(item))).join('')}
    </section>`
  }else if(check){
    html=`<section class="practice-pack panel" aria-label="Самопроверка">
      ${card(check,0,file(check.path,'Скачать самопроверку'),false)}
    </section>`
  }
  return (html||titles.size)?{html,hides(item){return !!item.sheet&&titles.has(titleKey(item.title))}}:null
}
