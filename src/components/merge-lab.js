const scenarios=[[2,2,4,0],[4,4,4,4],[2,0,2,4]]
const labels=['2, 2, 4, пусто','4, 4, 4, 4','2, пусто, 2, 4']
const text=row=>row.map(n=>n||'пусто').join(' · ')
const rowMath=(row,reverse)=>{
  const contiguous=(reverse?[...row].reverse():row).filter(Boolean)
  const result=[]
  let score=0, merges=0
  for(let i=0;i<contiguous.length;i++){
    const n=contiguous[i]
    if(n===contiguous[i+1]){
      result.push(n*2)
      score+=n*2
      merges++
      i++
    }else result.push(n)
  }
  while(result.length<4)result.push(0)
  return [reverse?result.reverse():result,score,merges]
}

export function mergeLab(id){
  if(id!=='game-development-8404')return ''
  return `<section class="panel block editor-lab" data-merge-lab>
    <h3>Один ход, четыре клетки</h3>
    <p>Выбери ряд и предскажи итог хода. Здесь не появляется случайная клетка, поэтому видно только действие правила.</p>
    <div class="actions">${labels.map((n,i)=>`<button class="btn" type="button" data-merge-set="${i}" aria-pressed="${i===0}">${n}</button>`).join('')}</div>
    <p><strong>До хода:</strong> <span data-merge-before>${text(scenarios[0])}</span></p>
    <div class="actions">
      <button class="btn primary" type="button" data-merge-dir="left">Сдвинуть влево</button>
      <button class="btn" type="button" data-merge-dir="right">Сдвинуть вправо</button>
    </div>
    <p role="status" data-merge-answer>Сначала запиши свой прогноз.</p>
  </section>`
}

export function bindMergeLab(container){
  const lab=container.querySelector('[data-merge-lab]')
  if(!lab)return
  let selected=0
  lab.addEventListener('click',e=>{
    const button=e.target.closest('button')
    if(!button)return
    const status=lab.querySelector('[data-merge-answer]')
    if(button.dataset.mergeSet!==undefined){
      selected=Number(button.dataset.mergeSet)
      lab.querySelector('[data-merge-before]').textContent=text(scenarios[selected])
      for(const b of lab.querySelectorAll('[data-merge-set]'))b.setAttribute('aria-pressed',String(b===button))
      status.textContent='Сначала запиши свой прогноз.'
      return
    }
    const direction=button.dataset.mergeDir
    if(!direction)return
    const [row,score,merges]=rowMath(scenarios[selected],direction==='right')
    status.textContent='После хода: '+text(row)+'. Очки: '+score+'. Слияний: '+merges+'.'
  })
}
