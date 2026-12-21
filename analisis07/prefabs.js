const builtins=presets.length
const storageKey='codegym07.prefabs.v1'
const statusLine=el('status')
function addPrefab(record){
  preset.add(new Option('★ '+record[0],presets.length))
  presets.push(record)
}
try{
  const saved=JSON.parse(localStorage.getItem(storageKey)||'[]')
  for(const record of saved){
    const [name,g,m,w]=record
    if(typeof name==='string' && data[g] && indicators[m] && Array.isArray(w)) addPrefab(record)
  }
}catch{statusLine.textContent='No se pudieron leer las configuraciones locales.'}
function persist(){
  try{
    localStorage.setItem(storageKey,JSON.stringify(presets.slice(builtins)))
    statusLine.textContent='Configuraciones guardadas en este navegador.'
  }catch{statusLine.textContent='Almacenamiento bloqueado. Los cambios solo durarán esta sesión.'}
}
el('save').onclick=()=>{
  const title=prompt('Nombre de la configuración')?.trim()
  if(!title)return
  addPrefab([title,group.selectedIndex,measure.selectedIndex,sliders.map(s=>+s.value)])
  preset.selectedIndex=presets.length-1
  persist()
  applyPreset()
}
el('remove').onclick=()=>{
  const i=preset.selectedIndex
  if(i<builtins || !confirm('¿Eliminar «'+presets[i][0]+'»?'))return
  presets.splice(i,1)
  preset.remove(i)
  preset.selectedIndex=0
  persist()
  applyPreset()
}

function drawChart(k,j,labels,values,scores,weights,grouping,metric){
  const rows=data[k], percent=!!indicators[j][2], rho=correlations[k][j]
  const n=rows.reduce((s,row)=>s+row.stats[j][1],0)
  const blue='#08796d', orange='#bc552e'
  const text=(x,y,t,color='#163937',size=14,anchor='middle')=>
    `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" text-anchor="${anchor}">${t}</text>`
  let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 310" width="100%" font-family="system-ui,sans-serif" role="img" aria-label="Resultados observados e índice por grupo"><rect width="1100" height="310" fill="white"/>'
  svg+=text(15,24,grouping+' → '+metric,blue,18,'start')
  svg+=text(1080,24,'ρ = '+(rho===null?'—':fmt(rho,3))+'   ·   n = '+fmt(n),blue,18,'end')
  svg+=text(15,50,percent?'● Observado (%)':'● Media observada (0–10)',blue,15,'start')
  svg+=text(290,50,scores.length?'● Índice exploratorio (0–100)':'Índice desactivado',orange,15,'start')
  for(let i=0;i<=4;i++){
    const y=246-40*i
    svg+='<path d="M66 '+y+'H1030" stroke="#d7e3df"/>'
    svg+=text(38,y+5,fmt(i*(percent?25:2.5),!percent&&i%2?1:0),blue)
    if(scores.length)svg+=text(1060,y+5,i*25,orange)
  }
  rows.forEach(({stats},i)=>{
    const x=66+964*(i+.5)/rows.length
    const [sum,count]=stats[j]
    function column(center,value,label,color){
      const h=1.6*value
      return `<rect x="${center-34}" y="${246-h}" width="68" height="${h}" rx="3" fill="${color}"/>`+
        text(center,239-h,label,color)
    }
    if(count)svg+=column(x-(scores.length?38:0),sum/count*(percent?100:10),values[i],blue)
    if(scores.length)svg+=column(x+38,scores[i],fmt(scores[i],2),orange)
    svg+=text(x,270,labels[i])+text(x,291,'n = '+fmt(count))
  })
  el('preview').innerHTML=svg+'</svg>'
}
let directory
el('folder').hidden=!window.showDirectoryPicker
el('folder').onclick=async()=>{
  try{
    directory=await window.showDirectoryPicker({mode:'readwrite'})
    statusLine.textContent='Destino de los SVG: '+directory.name
  }catch(e){if(e.name!=='AbortError')statusLine.textContent='No se pudo abrir la carpeta. Usa la descarga SVG.'}
}
el('export').onclick=async()=>{
  const svg=el('preview').firstElementChild.cloneNode(true)
  svg.setAttribute('width','1100')
  svg.setAttribute('height','310')
  const file='grafica-'+group.selectedIndex+'-'+measure.selectedIndex+'-'+Date.now()+'.svg'
  const blob=new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml'})
  if(directory){
    try{
      const handle=await directory.getFileHandle(file,{create:true})
      const writer=await handle.createWritable()
      await writer.write(blob)
      await writer.close()
      statusLine.textContent='Guardado en '+directory.name+'/'+file
      return
    }catch{directory=null}
  }
  const link=document.createElement('a')
  link.href=URL.createObjectURL(blob)
  link.download=file
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),10000)
  statusLine.textContent='Descarga solicitada: '+file
}

function drawRanking(k,j,weights,grouping,metric,percent){
  const unit=percent?' pp':' puntos'
  const scale=percent?100:1
  const selected=weights.flatMap((w,i)=>w?[i]:[])
  selected.push(indicators.length+k)
  const list=[]
  for(const i of selected){
    const {cut,stats}=contrasts[i]
    const [[b,nb],[a,na]]=stats[j]
    if(!na || !nb)continue
    const isGroup=i>=indicators.length
    const name=isGroup?grouping:indicators[i][1]
    let sides=['Sí','No']
    if(isGroup && k<2)sides=['Con gasto','Sin gasto']
    else if(isGroup && k>=4)sides=['Últimos 30 días','Antes o nunca']
    else if(!isGroup && !indicators[i][2])sides=['≥ '+fmt(cut,4),'< '+fmt(cut,4)]
    const value=(s,n)=>fmt(scale*s/n,2)+(percent?' %':'')+' ('+(percent?fmt(s)+' / ':'n = ')+fmt(n)+')'
    list.push({name,diff:scale*(a/na-b/nb),detail:'A · '+sides[0]+': '+value(a,na)+' &nbsp; B · '+sides[1]+': '+value(b,nb)})
  }
  list.sort((a,b)=>Math.abs(b.diff)-Math.abs(a.diff))
  el('target').textContent=metric+' · '+(percent?'Diferencia en puntos porcentuales (pp)':'Diferencia de medias sobre 10')+' · A menos B'
  const max=Math.abs(list[0]?.diff||1)
  el('ranking').innerHTML=[1,-1].map(sign=>{
    const color=sign>0?'#9c431e':'#116781'
    const items=list.filter(item=>item.diff*sign>0)
    return '<div><h3 style="color:'+color+'">'+(sign>0?'↑ Mayor en A':'↓ Menor en A')+'</h3>'+
      (items.map(({name,diff,detail})=>
        '<article><strong style="color:'+color+'">'+(sign>0?'+':'')+fmt(diff,2)+unit+'</strong>'+
        name+'<div class="track"><div style="background:'+color+';width:'+100*Math.abs(diff)/max+'%"></div></div>'+
        '<span class="note">'+detail+'</span></article>').join('')||'Sin diferencias en esta dirección.')+'</div>'
  }).join('')
}
