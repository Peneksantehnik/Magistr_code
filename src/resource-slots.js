// Minimal build-owned slots let Drive-listed simulations reuse vetted assets; never a listing fallback.
export const resourceTypes=new Set(['educational-game','trainer','simulation','interactive','external-guide'])
export function resourceSlots(items,ids){
  return items.flatMap((m,order)=>{
    if(!ids.has(m.id)||!resourceTypes.has(m.type))return []
    const {id,courseId,slug,type,demo,source,license,preview}=m
    const slot={id,courseId,slug,type,order,source:{relation:source.relation},license:{mode:license.mode},
      demo:{type:demo.type,status:demo.status,launchMode:demo.launchMode}}
    if(demo.type!=='external'){
      slot.demo.path=demo.path
      for(const field of ['taskPath','solutionPaths','instructionsPath','downloadFiles','origin']){
        if(Object.hasOwn(m,field))slot[field]=m[field]
      }
      if(preview?.path)slot.preview={type:preview.type,path:preview.path}
      for(const field of ['path','mediaLicensePath'])if(license[field])slot.license[field]=license[field]
      if(demo.entryPolicy)slot.demo.entryPolicy=demo.entryPolicy
    }
    return [slot]
  })
}
