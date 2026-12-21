'use strict'
const $=id=>document.getElementById(id)
const fmt=(x,d=0)=>x.toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:true})
const escapeText=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const minimum=10
const vars={}
dictionary.forEach(([key,block,label,values],i)=>{
  const options=values.startsWith('numérica')?null:Object.fromEntries(values.split('|').map(v=>{
    const pos=v.indexOf('=')
    return [Number(v.slice(0,pos)),v.slice(pos+1).trim().replace('Vívctimas','Víctimas').replace(/^Si$/,'Sí')]
  }))
  vars[key]={key,block,label,options,i}
})
const presets=[
  ['Agresión escolar y apuestas en línea','AGRESIÓN_BULLYING',1,'JUEGO_ONLINE',3],
  ['06 · Victimización escolar y ciberacoso','VICTIMIZACIÓN_BULLYING',1,'VICTIMIZACIÓN_CYBERBULLYING',1],
  ['06 · Victimización escolar y calidad de vida','VICTIMIZACIÓN_BULLYING',1,'CALIDAD_VIDA','mean'],
  ['07 · Gasto en cajas y riesgo de juego','GASTO_LOOTBOX','positive','JUEGO_PROBLEMÁTICO','positive'],
  ['08 · Educación en el centro y edad del primer contacto','EDU_SEXUAL_01',1,'PORNO_02','mean'],
  ['08 · Educación en el centro y demanda de formación','EDU_SEXUAL_01',1,'EDU_SEXUAL_02',1]
]
const titles={perfiles:'Explorador de perfiles','06':'Acoso escolar y ciberacoso','07':'Cajas de botín y apuestas','08':'Educación afectivo-sexual y pornografía',analisis:'Análisis e infografías'}
const filters={sex:'SEXO',course:'CURSO',age:'EDAD'}
const normal=v=>v.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
const value=(row,key)=>row[vars[key].i]
const valid=(v,key)=>Number.isFinite(v)&&vars[key].options?.[v]!=='No aplica'
let rows,page,posterSVG
let editRequested=false
let lootSex=''
window.addEventListener('message',event=>{
  if(event.source===$('loot').contentWindow&&event.data?.type==='cg07-filter'
    &&['','0','1'].includes(event.data.sex))lootSex=event.data.sex
})
const selection=()=>[$('x').value,$('vx').value,$('y').value,$('vy').value]
function fill(node,items){
  node.replaceChildren(...items.map(([id,label])=>new Option(label,id)))
}
function choices(key){
  const v=vars[key]
  if(v.options)return Object.entries(v.options).filter(([,label])=>label!=='No aplica')
  return v.levels.map(n=>[n,key==='EDAD'&&n===17?'17 o más':String(n)])
}
function rules(axis){
  const key=$(axis).value
  const out=$('v'+axis)
  if(!key){out.replaceChildren();return}
  let items=choices(key)
  if(!vars[key].options){
    items=items.map(([n,label])=>[n,key==='EDAD'&&n===17?label:'≥ '+label])
    if(axis==='y')items.unshift(['mean','Media de las respuestas'])
  }else if(['GASTO_LOOTBOX','MICROPAGOS','JUEGO_PROBLEMÁTICO','JUEGO_ONLINE','JUEGO_PRESENCIAL'].includes(key)){
    items.unshift(['positive',key==='JUEGO_PROBLEMÁTICO'?'Algún riesgo':key.startsWith('JUEGO')?'Alguna vez':'Con gasto'])
  }
  fill(out,items)
  if(!vars[key].options && axis==='x')out.selectedIndex=Math.floor(items.length/2)
  if(vars[key].options && items.length===2 && items[0][0]==='0')out.selectedIndex=1
}
function search(axis,query=''){
  const node=$(axis)
  node.replaceChildren()
  const blocks=new Map()
  for(const v of Object.values(vars)){
    if(!normal(v.block+' '+v.label+' '+v.key).includes(normal(query)))continue
    if(!blocks.has(v.block)){
      const opt=document.createElement('optgroup')
      opt.label=v.block
      blocks.set(v.block,opt)
      node.append(opt)
    }
    blocks.get(v.block).append(new Option(v.label+' · '+v.key,v.key))
  }
  rules(axis)
}
function choose(index){
  const [,x,vx,y,vy]=presets[index]
  for(const [axis,key,criterion] of [['x',x,vx],['y',y,vy]]){
    $('search'+axis.toUpperCase()).value=''
    search(axis)
    $(axis).value=key
    rules(axis)
    $('v'+axis).value=criterion
  }
  $('preset').value=index
}
function matches(n,key,rule){
  if(rule==='positive')return n>0
  return vars[key].options?n===Number(rule):n>=Number(rule)
}
function meanUnit(key){
  if(key.startsWith('EDAD')||key==='PORNO_02')return 'años'
  return key==='HORAS_SEMANALES_VIDEOJUEGOS'?'horas':'puntos'
}
function describe(key,rule){
  if(rule==='positive')return key==='JUEGO_PROBLEMÁTICO'?'Algún riesgo':key.startsWith('JUEGO')?'Alguna vez':'Con gasto'
  if(rule==='mean')return 'Media ('+meanUnit(key)+')'
  if(key==='EDAD'&&rule==='17')return '17 o más'
  return vars[key].options?.[rule]??'≥ '+fmt(Number(rule),Number.isInteger(+rule)?0:3)
}
function describeOther(key,rule){
  if(rule==='positive')return key==='JUEGO_PROBLEMÁTICO'?'Sin riesgo':key.startsWith('JUEGO')?'Nunca':'Sin gasto'
  if(key==='EDAD'&&rule==='17')return 'Menos de 17'
  if(!vars[key].options)return describe(key,rule).replace('≥','<')
  const rest=choices(key).filter(([id])=>id!==rule)
  return rest.length===1?rest[0][1]:'Resto de respuestas'
}
const groupNames={
  AGRESIÓN_BULLYING:['Sin agresión semanal','Con agresión semanal'],
  VICTIMIZACIÓN_BULLYING:['Sin victimización semanal','Con victimización semanal'],
  EDU_SEXUAL_01:['Sin formación en el centro','Con formación en el centro']
}
function compare(list,config){
  const [x,vx,y,vy]=config
  const mean=vy==='mean'
  const groups=[{label:describe(x,vx),n:0,sum:0},{label:describeOther(x,vx),n:0,sum:0}]
  if(groupNames[x]){
    groups[0].label=groupNames[x][+vx]
    groups[1].label=groupNames[x][1-vx]
  }
  for(const row of list){
    const a=value(row,x),b=value(row,y)
    if(!valid(a,x)||!valid(b,y))continue
    if(y==='PORNO_02' && value(row,'PORNO_01')!==1)continue
    const g=groups[matches(a,x,vx)?0:1]
    g.n++
    g.sum+=mean?b:Number(matches(b,y,vy))
  }
  if(groups.some(g=>g.n<minimum))return null
  const max=mean?vars[y].levels.at(-1):100
  for(const g of groups){
    g.score=g.sum/g.n*(mean?1:100)
    g.width=100*g.score/max
    g.text=fmt(g.score,mean?2:1)+(mean?'':' %')
    g.base=mean?'n = '+fmt(g.n):fmt(g.sum)+' de '+fmt(g.n)
  }
  const diff=groups[0].score-groups[1].score
  const unit=mean?meanUnit(y):'puntos porcentuales'
  const gap=diff!==0&&Math.abs(diff)<0.01?'menos de 0,01 '+unit:
    (diff>0?'+':'')+fmt(diff,2)+' '+unit
  return {groups,gap,mean}
}
function population(){
  return rows.filter(r=>Object.entries(filters).every(([id,key])=>$(id).value===''||value(r,key)===+$(id).value))
}
function filterTitle(){
  return Object.keys(filters).filter(id=>$(id).value!=='').map(id=>(id==='age'?'Edad · ':'')+$(id).selectedOptions[0].text).join(' · ')||'Sin filtros demográficos'
}
function breakdown(list,config,result){
  const axis=$('axis').value
  const bars=choices(axis).map(([code,label])=>{
    const pair=compare(list.filter(r=>value(r,axis)===+code),config)
    if(!pair)return ''
    return '<div class="split"><b>'+escapeText(label)+'</b>'+pair.groups.map((g,i)=>
      `<div class="${i?'ref':''}"><b>${g.text}</b> <small>${g.base}</small><div class="track"><i style="width:${g.width}%"></i></div></div>`).join('')+'</div>'
  }).join('')
  $('breakdown').innerHTML=bars?'<div class="legend">'+result.groups.map(g=>'<span>'+escapeText(g.label)+'</span>').join('')+'</div>'+bars:'<p>Sin pares suficientes. Prueba otro desglose o amplía los filtros.</p>'
}
function study(list){
  if(page!=='06'&&page!=='08')return ''
  const bullying=page==='06'
  const table=bullying?[
    ['Ninguno',0,0],['Solo presencial',1,0],['Solo en línea',0,1],['Ambos',1,1]
  ].map(([label,a,b])=>{
    const sub=list.filter(r=>value(r,'VICTIMIZACIÓN_BULLYING')===a&&value(r,'VICTIMIZACIÓN_CYBERBULLYING')===b)
    return [label,sub,'CALIDAD_VIDA']
  }):['No recibió formación','Recibió formación'].map((label,i)=>
    [label,list.filter(r=>value(r,'EDU_SEXUAL_01')===i&&value(r,'PORNO_01')===1&&valid(value(r,'PORNO_02'),'PORNO_02')),'PORNO_02'])
  const total=table.reduce((n,[,g])=>n+g.length,0)
  const title=bullying?'Victimización semanal presencial y en línea':'Primer contacto con pornografía según la formación en el centro'
  const body=table.map(([name,g,key])=>{
    if(g.length<minimum)return '<tr><th>'+name+'</th><td colspan="3">Base insuficiente</td></tr>'
    const avg=g.reduce((s,r)=>s+value(r,key),0)/g.length
    return `<tr><th>${name}</th><td>${fmt(g.length)}</td><td>${fmt(100*g.length/total,1)} %</td><td>${fmt(avg,2)}</td></tr>`
  }).join('')
  const note=bullying?'Los dos indicadores recogen victimización semanal. La calidad de vida se mide de 0 a 10.':'Solo alumnado que declaró haber visto pornografía e indicó la edad de primer contacto. La formación corresponde al curso anterior y puede ser posterior al primer contacto.'
  const link=bullying?'resultados/06_acoso/index.html':'resultados/08_educacion/informe.md'
  return `<section><div class="line"><h2>${title}</h2><a href="${link}" target="_blank" rel="noopener">Informe completo ↗</a></div>
    <table><thead><tr><th>Grupo</th><th>Respuestas</th><th>Distribución</th><th>${bullying?'Calidad de vida':'Edad media (años)'}</th></tr></thead><tbody>${body}</tbody></table><p>${note}</p></section>`
}
function snapshot(list,[x,vx,y,vy]){
  const metrics=[
    ['CALIDAD_VIDA','mean','Calidad encuesta / 10'],
    ['VIDA_FAMILIAR','mean','Vida familiar / 10'],
    ['APOYO_SOCIAL','mean','Apoyo social / 10'],
    ['JUEGO_ONLINE','3','Apuestas online · 30 días'],
    ['JUEGO_PRESENCIAL','3','Apuestas presenciales · 30 días'],
    ['GASTO_LOOTBOX','positive','Gasto en cajas'],
    ['VICTIMIZACIÓN_CYBERBULLYING','1','Ciberacoso sufrido'],
    ['EDU_SEXUAL_02','1','Quieren más educación afectivo-sexual']
  ]
  const items=[]
  for(const [key,rule,label] of metrics){
    if(key===x||key===y&&rule===vy)continue
    const result=compare(list,[x,vx,key,rule])
    if(!result)continue
    const cells=result.groups.map(g=>'<td>'+g.text+'<small>'+g.base+'</small></td>').join('')
    items.push('<tr><th><button data-key="'+key+'" data-rule="'+rule+'">'+label+'</button></th>'+cells+'</tr>')
  }
  return items.length?'<h3>Otros indicadores del perfil</h3><table><thead><tr><th>Ver desglose ↓</th><th>Grupo</th><th>Referencia</th></tr></thead><tbody>'+items.join('')+'</tbody></table>':''
}
$('snapshot').onclick=e=>{
  const button=e.target.closest('button')
  if(!button)return
  $('searchY').value=''
  search('y')
  $('y').value=button.dataset.key
  rules('y')
  $('vy').value=button.dataset.rule
  $('preset').value='custom'
  render()
  $('question').scrollIntoView({block:'start'})
}
function render(){
  const list=population()
  const config=selection()
  const [x,vx,y,vy]=config
  $('size').innerHTML='<b>'+fmt(list.length)+'</b> estudiantes antes del cruce'
  $('study').innerHTML=study(list)
  const usable=x&&y&&vx&&vy&&x!==y
  const result=usable?compare(list,config):null
  $('graphs').hidden=!result
  $('make').disabled=!result
  $('poster').disabled=$('svg').disabled=$('png').disabled=!result
  $('question').textContent=usable?vars[y].label+' · '+describe(y,vy):'Elige dos variables distintas'
  $('scope').textContent=result?'Agrupación · '+vars[x].label+' · '+fmt(result.groups[0].n+result.groups[1].n)+' respuestas válidas de '+fmt(list.length):
    'Faltan datos válidos para comparar ambos grupos. Cambia las variables o amplía los filtros.'
  if(!result){$('poster').textContent=$('scope').textContent;return}
  $('comparison').innerHTML=result.groups.map((g,i)=>`<div class="bar ${i?'ref':''}"><div class="line"><b>${escapeText(g.label)}</b><strong>${g.text}</strong></div><div class="track"><i style="width:${g.width}%"></i></div><small>${g.base}</small></div>`).join('')
  $('gap').textContent='Diferencia entre grupos · '+result.gap
  $('snapshot').innerHTML=snapshot(list,config)
  breakdown(list,config,result)
  if(page==='analisis')drawPoster(result,config)
}
function drawPoster(result,[x,vx,y,vy]){
  const svgText=(s,left,top,size,color='#212824',weight=500)=>{
    const str=String(s)
    const fit=str.length*size*.61>1130?' textLength="1110" lengthAdjust="spacingAndGlyphs"':''
    return `<text x="${left}" y="${top}" font-size="${size}" font-weight="${weight}" fill="${color}"${fit}>${escapeText(str)}</text>`
  }
  const lines=result.groups.map((g,i)=>{
    const top=292+i*143
    const color=i?'#ae461e':'#17677a'
    return svgText(g.label,44,top,24,color,700)+svgText(g.text,963,top+47,42,color,700)+
      `<rect x="44" y="${top+18}" width="884" height="32" fill="#e1e6e2"/><rect x="44" y="${top+18}" width="${8.84*g.width}" height="32" fill="${color}"/>`+
      svgText(g.base,44,top+81,21)
  }).join('')
  posterSVG=`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="716" viewBox="0 0 1200 716" role="img" aria-label="Comparación de grupos" font-family="Segoe UI,Arial,sans-serif">
  <rect width="1200" height="716" fill="white"/><rect width="1200" height="165" fill="#202523"/>
  ${svgText('CODEGYM    /    '+filterTitle(),44,47,24,'#cef35a',700)}
  ${svgText(vars[y].label,44,99,36,'white',700)}
  ${svgText(describe(y,vy),44,140,24,'white')}
  ${svgText('Grupos según · '+vars[x].label,44,223,27,'#202523',700)}
  ${lines}<rect x="44" y="550" width="1112" height="66" fill="#e5f4c7"/>
  ${svgText('Diferencia entre grupos · '+result.gap,63,593,28,'#202523',700)}
  ${svgText('Fuente · Encuesta CodeGym. Respuestas válidas sin ponderar. Incluye registros sintéticos.',44,655,20)}
  ${svgText('Asociación descriptiva entre grupos. No predice casos individuales ni demuestra causalidad.',44,687,20)}
  </svg>`
  $('poster').innerHTML=posterSVG
}
function save(blob,name){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(blob)
  a.download=name
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
async function download(format){
  const file='CodeGym-'+$('x').value+'-'+$('y').value
  const blob=new Blob([posterSVG],{type:'image/svg+xml;charset=utf-8'})
  if(format==='svg')return save(blob,file+'.svg')
  const img=new Image()
  img.src=URL.createObjectURL(blob)
  await img.decode()
  const canvas=document.createElement('canvas')
  canvas.width=2400
  canvas.height=1432
  canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height)
  URL.revokeObjectURL(img.src)
  canvas.toBlob(png=>save(png,file+'.png'))
}
function route(){
  const target=location.hash.slice(1)
  const previous=page
  page=Object.hasOwn(titles,target)?target:'perfiles'
  const analysis=page==='analisis'
  $('dashboard').classList.toggle('analysis',analysis)
  $('current').textContent=page==='07'?'Cajas y apuestas':analysis?'Análisis e infografías':''
  $('heading').hidden=analysis
  $(analysis?'filters':'heading').append($('reset'))
  $('builder').open=false
  document.querySelector('header a').hidden=analysis
  $('title').textContent=titles[page]
  document.title=titles[page]+' · CodeGym'
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  })
  $('loot').hidden=page!=='07'
  $('dashboard').hidden=page==='07'
  window.scrollTo(0,0)
  if(page==='07'){
    if(!$('loot').hasAttribute('src'))$('loot').src='panel/07/index.html'
    return
  }
  if(previous==='07'&&page==='analisis'){
    choose(3)
    $('sex').value=lootSex
    $('age').value=$('course').value=''
  }
  $('results').hidden=page==='analisis'
  $('posters').hidden=page!=='analisis'
  if(page!=='analisis' && !editRequested){
    choose(page==='06'?1:page==='08'?4:0)
  }
  if(editRequested)$('builder').open=true
  editRequested=false
  render()
}
async function init(){
  const bytes=Uint8Array.from(atob(compressed),s=>s.charCodeAt(0))
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  const raw=await new Response(stream).text()
  rows=raw.trimEnd().split(/\r?\n/).slice(1).map(line=>Float64Array.from(line.split(';'),n=>n===''?NaN:Number(n)))
  for(const v of Object.values(vars)){
    if(!v.options)v.levels=[...new Set(rows.map(r=>r[v.i]).filter(Number.isFinite))].sort((a,b)=>a-b)
  }
  for(const [id,key] of Object.entries(filters)){
    fill($(id),[['','Todos'],...choices(key)])
    $(id).onchange=render
  }
  fill($('preset'),[...presets.map(([label],i)=>[i,label]),['custom','Cruce personalizado']])
  $('preset').onchange=()=>{
    if($('preset').value==='custom')$('builder').open=true
    else choose(+$('preset').value)
    render()
  }
  for(const axis of ['x','y']){
    const custom=()=>{$('preset').value='custom';render()}
    $('search'+axis.toUpperCase()).oninput=e=>{search(axis,e.target.value);custom()}
    $(axis).onchange=()=>{rules(axis);custom()}
    $('v'+axis).onchange=custom
  }
  $('axis').onchange=render
  $('reset').onclick=()=>{
    Object.keys(filters).forEach(id=>$(id).value='')
    $('axis').value='CURSO'
    choose(page==='06'?1:page==='08'?4:0)
    render()
  }
  $('open').onclick=()=>$('drawer').showModal()
  $('close').onclick=()=>$('drawer').close()
  $('drawer').onclick=e=>{if(e.target.closest('a')||e.clientX>$('drawer').offsetWidth)$('drawer').close()}
  $('make').onclick=()=>location.hash='analisis'
  $('edit').onclick=()=>{
    editRequested=true
    location.hash='perfiles'
  }
  $('poster').onclick=()=>{
    $('zoomImage').innerHTML=posterSVG
    $('zoom').showModal()
    $('zoomImage').scrollLeft=0
  }
  $('zoomClose').onclick=()=>$('zoom').close()
  $('svg').onclick=()=>download('svg')
  $('png').onclick=()=>download('png')
  $('gallery').innerHTML=[
    ['06','resultados/infografias/06.svg','Victimización en ambos ámbitos'],
    ['07','resultados/infografias/07.svg','Gasto y riesgo de juego'],
    ['08','resultados/infografias/08.svg','Educación y primer contacto']
  ].map(([id,path,label])=>`<a href="${path}" download><img loading="lazy" src="${path}" alt=""><span>${id} · ${label}</span><b aria-hidden="true">↓</b></a>`).join('')
  choose(0)
  window.onhashchange=route
  $('loading').hidden=true
  route()
}
init().catch(error=>{
  $('loading').textContent='No se pudo abrir la encuesta. Usa un navegador actualizado y conserva la carpeta panel junto al HTML.'
  console.error(error)
})
