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

let showAll=false
const expanded=new Set()
el('more').onclick=()=>{
  showAll=!showAll
  render()
}
el('ranking').onclick=e=>{
  const button=e.target.closest('button[data-id]')
  if(!button)return
  const id=Number(button.dataset.id)
  if(expanded.has(id))expanded.delete(id)
  else expanded.add(id)
  render()
  el('ranking').querySelector('[data-id="'+id+'"]').focus({preventScroll:true})
}
function drawRanking(k,j,weights,grouping,metric,percent){
  const selected=weights.flatMap((w,i)=>w?[i]:[])
  selected.push(indicators.length+k)
  const list=[]
  for(const i of selected){
    const {cut,stats}=contrasts[i]
    const [[b,nb],[a,na]]=stats[j]
    if(!na || !nb)continue
    const isGroup=i>=indicators.length
    const name=isGroup?grouping:indicators[i][1]
    const limit=Number(cut.toFixed(5)).toString().replace('.',',')
    let sides=['Sí','No']
    if(isGroup && k<2)sides=['Con gasto','Sin gasto']
    else if(isGroup && k>=4)sides=['Últimos 30 días','Antes o nunca']
    else if(!isGroup && !indicators[i][2])sides=['≥ '+limit,'&lt; '+limit]
    const scale=percent?100:1
    const cell=(label,s,n)=>'<td>'+label+' · <b>'+fmt(scale*s/n,2)+(percent?' %':'')+
      '</b></td>'
    const base=(s,n)=>percent?fmt(s)+' casos de '+fmt(n):fmt(n)+' respuestas'
    const detail=sides[0]+' · '+base(a,na)+' &nbsp; | &nbsp; '+sides[1]+' · '+base(b,nb)
    list.push({i,detail,name,sides,first:fmt(scale*a/na,2),second:fmt(scale*b/nb,2),diff:scale*(a/na-b/nb),cells:cell(sides[0],a,na)+cell(sides[1],b,nb)})
  }
  list.sort((a,b)=>Math.abs(b.diff)-Math.abs(a.diff))
  el('target').textContent=metric+(percent?' · pp = puntos porcentuales':' · Media sobre 10')
  const max=Math.abs(list[0]?.diff||1)
  el('more').hidden=list.length<=3
  el('more').textContent=showAll?'Mostrar solo los 3 primeros':'Ver los '+list.length+' indicadores'
  const rows=list.slice(0,showAll?list.length:3).map(({i,detail,name,diff,cells})=>{
    const open=expanded.has(i)
    const toggle='<button data-id="'+i+'" aria-expanded="'+open+'">'+(open?'▾ ':'▸ ')+name+'</button>'
    const color=diff>0?'#9c431e':'#116781'
    const width=50*Math.abs(diff)/max
    const gap=(diff>0?'+':'')+fmt(diff,2)+(percent?' pp':' pts')
    return '<tr><th scope="row">'+toggle+'</th>'+cells+'<td style="color:'+color+'"><b>'+gap+
      '</b></td><td><div class="axis"><div style="background:'+color+';width:'+width+
      '%;margin-left:'+(diff<0?50-width:50)+'%"></div></div></td></tr>'+(open?'<tr class="extra"><td colspan="5">'+detail+'</td></tr>':'')
  }).join('')
  el('ranking').innerHTML=rows?'<table><thead><tr><th>Indicador</th><th>Grupo</th><th>Referencia</th>'+
    '<th>Grupo − referencia</th><th>← Menor · Mayor →</th></tr></thead><tbody>'+rows+'</tbody></table>':
    'Activa otro indicador para comparar.'
  if(!list.length)return
  const top=list[0]
  const unit=percent?' %':' sobre 10'
  const firstRow=' En la primera fila ('+top.name+'), '
  const help=[
    'Es la característica usada para dividir al alumnado en dos grupos. Pulsa una fila para consultar sus recuentos.',
    'Es el grupo que estudiamos.'+firstRow+'«'+top.sides[0].replace('&lt;','<')+'» obtiene '+top.first+unit+'.',
    'Es el grupo con el que comparamos el anterior.'+firstRow+'«'+top.sides[1].replace('&lt;','<')+'» obtiene '+top.second+unit+'.',
    'Restamos el resultado de referencia al del grupo.'+firstRow+'la diferencia es '+(top.diff>0?'+':'')+fmt(top.diff,2)+(percent?' puntos porcentuales.':' puntos sobre 10.')+' Se calcula antes de redondear.',
    'El centro marca cero. A la izquierda, el resultado del grupo es menor que el de referencia. A la derecha, es mayor. La barra más larga marca la mayor diferencia visible.'
  ]
  el('ranking').querySelectorAll('thead th').forEach((th,i)=>addHelp(th,help[i]))
}


const sectionHelp=[
  'Elige una configuración inicial, la variable que divide la muestra y el resultado que quieres comparar. Puedes cambiar cada selección por separado.',
  'La barra verde muestra el resultado observado. La naranja usa los pesos que elijas. Lee cada una en el eje de su color. ρ mide la asociación de Spearman y n indica cuántas respuestas válidas hay.',
  'Cada fila compara dos grupos para el mismo resultado. Primero aparece la mayor diferencia en valor absoluto. Pulsa el nombre del indicador para ver los recuentos.',
  'Un peso positivo incluye el indicador en el índice. Un peso de 2 le da el doble de importancia que uno de 1. El ranking usa las diferencias observadas sin multiplicarlas.',
  'Los porcentajes se calculan dividiendo los casos entre las respuestas válidas del grupo y multiplicando por 100. Para una media se divide la suma de puntuaciones entre las respuestas válidas.',
  'Estas gráficas resumen el estudio completo y permanecen fijas al cambiar los controles. Los hexágonos agrupan respuestas con puntuaciones similares.',
  'Aquí puedes consultar a quién incluye la muestra, qué significan los cribados y qué límites tienen las comparaciones.'
]
const familyHelp=[
  'Incluye el cribado de riesgo de juego y las apuestas con dinero en persona o en línea durante los últimos 30 días.',
  'Estas escalas van de 0 a 10. En el ranking se comparan las puntuaciones iguales o superiores a la mediana con las inferiores.',
  'El cribado señala posibles síntomas de ansiedad o malestar emocional. Un resultado positivo no equivale a un diagnóstico.',
  'Los indicadores miden el uso del móvil de madrugada, su presencia en comidas familiares y el cribado de uso problemático de redes.'
]
const helpDialog=el('helpDialog')
function addHelp(container,message){
  const title=container.textContent.trim()
  const button=document.createElement('button')
  button.type='button'
  button.className='info'
  button.textContent='i'
  button.setAttribute('aria-label','Información sobre '+title)
  button.setAttribute('aria-haspopup','dialog')
  button.onclick=event=>{
    event.preventDefault()
    event.stopPropagation()
    el('helpTitle').textContent=title
    el('helpText').textContent=message
    helpDialog.showModal()
  }
  container.append(button)
}
document.querySelectorAll('.fold > summary').forEach((summary,i)=>addHelp(summary,sectionHelp[i]))
helpDialog.onclick=event=>{
  if(event.target===helpDialog)helpDialog.close()
}
const overviewHelp=[
  'Incluimos alumnado de ESO, Bachillerato y FP con respuestas válidas en gasto, cribado de juego y bienestar. La calidad de vida ya viene calculada en el fichero.',
  'Cada cifra es la media de un área en la misma muestra. La media simple de las cinco áreas no reproduce la nota original.',
  'La correlación de Spearman va de −1 a 1. Un valor de 0,83 indica una asociación positiva fuerte. No significa que esa dimensión aporte el 83 % de la nota.',
  'Con gasto agrupa todos los importes superiores a cero. Las barras muestran el porcentaje con riesgo bajo o moderado dentro de cada tramo. La encuesta mide gasto, sin registrar la frecuencia de apertura.'
]
document.querySelectorAll('.overview h2').forEach((heading,i)=>addHelp(heading,overviewHelp[i]))
addHelp(document.querySelector('#heat summary'),'Busca una variable en la columna y otra en la fila. El azul indica que ambas tienden a aumentar juntas. El rojo indica que una tiende a disminuir cuando la otra aumenta. Cerca de cero la relación es débil. La matriz usa las categorías originales de la encuesta.')
