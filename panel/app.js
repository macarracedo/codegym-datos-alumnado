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
  vars[key]={key,block,label,values,options,i,tenPoint:values.startsWith('numérica 0.0–10.0')}
})
// Dos indicadores binarios completos. 1 = presencial, 2 = en línea, 3 = ambos.
vars.SOLAPAMIENTO={key:'SOLAPAMIENTO',block:'Violencia y acoso',label:'Victimización semanal por ámbito',
  options:{0:'Ningún ámbito',1:'Solo presencial',2:'Solo en línea',3:'Ambos ámbitos'}}
const titles={perfiles:'Explorador de perfiles','06':'Acoso escolar y ciberacoso','07':'Cajas de botín y apuestas','08':'Educación afectivo-sexual y pornografía',analisis:'Análisis e infografías'}
const filters={sex:'SEXO',course:'CURSO',age:'EDAD'}
const normal=v=>v.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
function value(row,key){
  if(key==='SOLAPAMIENTO')return row[vars.VICTIMIZACIÓN_BULLYING.i]+2*row[vars.VICTIMIZACIÓN_CYBERBULLYING.i]
  return row[vars[key].i]
}
const valid=(v,key)=>Number.isFinite(v)&&vars[key].options?.[v]!=='No aplica'
let rows,page,posterSVG
let editRequested=false
let lootSex=''
window.addEventListener('message',event=>{
  if(event.source===$('loot').contentWindow&&event.data?.type==='cg07-filter'
    &&['','0','1'].includes(event.data.sex))lootSex=event.data.sex
})
const selection=()=>[$('x').value,criterion('x'),$('y').value,criterion('y')]
function fill(node,items){
  node.replaceChildren(...items.map(([id,label])=>new Option(label,id)))
}
function choices(key){
  const v=vars[key]
  if(v.options)return Object.entries(v.options).filter(([,label])=>label!=='No aplica')
  return v.levels.map(n=>[n,key==='EDAD'&&n===17?'17 o más':String(n)])
}
// Cada valor válido entra en un único tramo, incluidos los extremos 5 y 10.
const scoreBands=['Menos de 5','De 5 a menos de 10','Exactamente 10']
function splitLabels(key,rule){
  const n=Number(rule)
  const cut=n.toLocaleString('es-ES',{maximumFractionDigits:5})
  const unit=meanUnit(key)
  return ['Menos de '+cut+' '+unit,vars[key].tenPoint&&n===10?'Exactamente 10 puntos':cut+' '+unit+' o más']
}
function intervals(key,rule){
  if(vars[key].options||rule==='mean')return null
  return rule==='bands'?scoreBands:splitLabels(key,rule)
}
function bandIndex(n,rule){
  if(rule==='bands')return n<5?0:n<10?1:2
  return Number(n>=Number(rule))
}
function rules(axis){
  const key=$(axis).value
  const out=$('v'+axis)
  if(!key){out.replaceChildren();configureCategories(axis);return}
  let items=choices(key)
  if(!vars[key].options){
    items=items.slice(1).map(([n])=>[n,splitLabels(key,n).join(' / ')])
    if(axis==='y')items.unshift(['mean','Media de las respuestas'])
    if(vars[key].tenPoint)items.unshift(['bands','Tres tramos · menos de 5 / de 5 a menos de 10 / 10'])
  }else if(['GASTO_LOOTBOX','MICROPAGOS','JUEGO_PROBLEMÁTICO','JUEGO_ONLINE','JUEGO_PRESENCIAL'].includes(key)){
    items.unshift(['positive',key==='JUEGO_PROBLEMÁTICO'?'Algún riesgo':key.startsWith('JUEGO')?'Alguna vez':'Con gasto'])
  }
  if(axis==='x')$('xRule').textContent=!vars[key].options?'Tramos que se comparan':items.length===2?'Primer grupo · se compara con el otro':'Grupos que se muestran por separado'
  else $('yRule').textContent=vars[key].options?'Respuestas que se cuentan en cada grupo':'Cómo mostrar los resultados'
  fill(out,items.map(([id,label])=>[id,answerLabel(key,id,label)]))
  if(!vars[key].options && !vars[key].tenPoint && axis==='x')out.selectedIndex=Math.floor(items.length/2)
  if(vars[key].options && items.length===2 && items[0][0]==='0')out.selectedIndex=1
  configureCategories(axis)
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
    blocks.get(v.block).append(new Option(v.label,v.key))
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
    configureCategories(axis,criterion)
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
  if(rule.includes('|'))return 'Distribución por respuesta'
  if(rule==='positive')return key==='JUEGO_PROBLEMÁTICO'?'Algún riesgo':key.startsWith('JUEGO')?'Alguna vez':'Con gasto'
  if(rule==='mean')return 'Media ('+meanUnit(key)+')'
  if(key==='EDAD'&&rule==='17')return '17 o más'
  return vars[key].options?answerLabel(key,rule,vars[key].options[rule]):'≥ '+fmt(Number(rule),Number.isInteger(+rule)?0:3)
}
function describeOther(key,rule){
  if(rule==='positive')return key==='JUEGO_PROBLEMÁTICO'?'Sin riesgo':key.startsWith('JUEGO')?'Nunca':'Sin gasto'
  if(key==='EDAD'&&rule==='17')return 'Menos de 17'
  if(!vars[key].options)return describe(key,rule).replace('≥','<')
  const rest=choices(key).filter(([id])=>!rule.split('|').includes(id))
  return rest.length===1?answerLabel(key,...rest[0]):'Resto de respuestas'
}
// Redondeo por restos mayores. Solo cambia las etiquetas de distribuciones completas.
function roundDistribution(group){
  const shares=group.series.map(item=>({
    item, tenths:Math.floor(item.sum*1000/group.n), remainder:(item.sum*1000)%group.n
  }))
  const missing=1000-shares.reduce((sum,part)=>sum+part.tenths,0)
  shares.sort((a,b)=>b.remainder-a.remainder||a.item.label.localeCompare(b.item.label,'es'))
  shares.forEach(({item,tenths},i)=>item.text=fmt((tenths+Number(i<missing))/10,1)+' %')
}
// Las categorías seleccionadas en X son grupos distintos. En Y comparten denominador.
function compare(list,[x,vx,y,vy]){
  const mean=vy==='mean'
  const outcomes=vy.split('|')
  const xBands=intervals(x,vx),yBands=intervals(y,vy)
  const separate=vx.startsWith('set:')
  const codes=separate?vx.slice(4).split('|'):null
  const labels=xBands||(separate?codes.map(code=>describe(x,code)):
    [describe(x,vx),describeOther(x,vx)])
  const responses=yBands||outcomes.map(rule=>describe(y,rule))
  const groups=labels.map(label=>({label,n:0,series:responses.map(label=>({label,sum:0}))}))
  for(const row of list){
    const a=value(row,x),b=value(row,y)
    if(!valid(a,x)||!valid(b,y))continue
    if(y==='PORNO_02' && value(row,'PORNO_01')!==1)continue
    const index=xBands?bandIndex(a,vx):separate?codes.indexOf(String(a)):Number(!matches(a,x,vx))
    if(index<0)continue
    const group=groups[index]
    group.n++
    if(yBands)group.series[bandIndex(b,vy)].sum++
    else outcomes.forEach((rule,i)=>group.series[i].sum+=mean?b:Number(matches(b,y,rule)))
  }
  if(!separate&&!xBands&&groups.some(g=>g.n<minimum))return null
  const visible=groups.filter(g=>g.n>=minimum)
  if(!visible.length)return null
  const fullDistribution=!!yBands||(outcomes.length>1&&outcomes.length===choices(y).length)
  for(const g of visible){
    for(const item of g.series){
      item.score=item.sum/g.n*(mean?1:100)
      item.width=mean?100*item.score/vars[y].levels.at(-1):item.score
      item.text=fmt(item.score,mean?2:1)+(mean?'':' %')
      item.base=mean?'n = '+fmt(g.n):fmt(item.sum)+' de '+fmt(g.n)
    }
    if(fullDistribution)roundDistribution(g)
    const {score,width,text,base}=g.series[0]
    Object.assign(g,{score,width,text,base})
  }
  const multiple=responses.length>1
  const total=visible.reduce((n,g)=>n+g.n,0)
  const omitted=groups.length-visible.length
  let gap=''
  if(!multiple&&visible.length===2){
    const diff=visible[0].score-visible[1].score
    const unit=mean?meanUnit(y):'puntos porcentuales'
    gap=diff!==0&&Math.abs(diff)<0.01?'menos de 0,01 '+unit:(diff>0?'+':'')+fmt(diff,2)+' '+unit
  }
  const summary=gap?'Primer grupo − segundo grupo · '+gap:fmt(total)+' respuestas válidas'+
    (multiple?' · Porcentajes dentro de cada grupo':'')
  const reading=mean?'Cada media se calcula dentro de su grupo.':
    fullDistribution?'Cada respuesta se cuenta una vez. Los porcentajes se redondean para sumar el 100 % de cada grupo.':
    multiple?'Cada grupo tiene su propia base. Si ocultas categorías, el total visible puede ser inferior al 100 %.':
    'Cada porcentaje usa el total de su propio grupo. Los porcentajes de grupos distintos no se suman.'
  return {groups:visible,mean,multiple,total,gap,summary,omitted,reading,distribution:fullDistribution}
}
const palette=['#17677a','#ae461e','#7551a0','#397537','#854463','#62572e']
const color=i=>palette[i%palette.length]
function breakdown(list,config,result){
  const axis=$('axis').value
  const bars=choices(axis).map(([code,label])=>{
    const pair=compare(list.filter(r=>value(r,axis)===+code),config)
    if(!pair)return ''
    const cells=result.groups.map((group,i)=>{
      const g=pair.groups.find(item=>item.label===group.label)
      if(!g)return '<td>—</td>'
      return '<td>'+g.series.map((item,k)=>
        `<div>${result.multiple?escapeText(item.label)+' · ':''}<b>${item.text}</b> <small>${item.base}</small><div class="track"><i style="width:${item.width}%;background:${color(result.multiple?k:i)}"></i></div></div>`).join('')+'</td>'
    }).join('')
    return '<tr><th>'+escapeText(label)+'</th>'+cells+'</tr>'
  }).join('')
  $('breakdown').innerHTML=bars?'<table><thead><tr><th>'+escapeText($('axis').selectedOptions[0].text)+'</th>'+
    result.groups.map(g=>'<th>'+escapeText(g.label)+'</th>').join('')+'</tr></thead><tbody>'+bars+'</tbody></table>':
    '<p>Sin grupos suficientes. Prueba otro desglose o amplía los filtros.</p>'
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
  const link=bullying?'resultados/06_acoso/index.html':'resultados/08_educacion/index.html'
  const figures=bullying?[
    ['resultados/06_acoso/06_bullying_solapamiento.png','Solapamiento entre acoso presencial y ciberacoso'],
    ['resultados/06_acoso/06_calidad_vida.png','Calidad de vida según victimización'],
    ['resultados/06_acoso/06_cruce_perfiles.png','Cruce de perfiles de acoso y ciberacoso']
  ]:[
    ['resultados/08_educacion/figuras/01_panorama_etapas.png','Panorama por etapas'],
    ['resultados/08_educacion/figuras/02_trato_desigual_sexo_curso.png','Trato desigual por sexo y curso'],
    ['resultados/08_educacion/figuras/03_forest_plot_or.png','Forest plot de odds ratios'],
    ['resultados/08_educacion/figuras/04_combinada_y_normas07.png','Combinada y normas'],
    ['resultados/08_educacion/complementario/grafico_01_educacion_porno.png','Educación afectivo-sexual y pornografía'],
    ['resultados/08_educacion/complementario/grafico_02_edad_primer_contacto.png','Edad de primer contacto'],
    ['resultados/08_educacion/complementario/grafico_03_movil_vs_porno.png','Uso de móvil frente a pornografía']
  ]
  const gallery=`<details style="margin-top:10px"><summary>Gráficas del estudio (${figures.length})</summary><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-top:8px">${figures.map(([src,alt])=>`<a href="${src}" target="_blank" rel="noopener"><img src="${src}" alt="${alt}" loading="lazy" style="width:100%;height:auto;border:1px solid #d5dbd7;border-radius:3px"></a>`).join('')}</div></details>`
  return `<section><div class="line"><h2>${title}<span data-info="study"></span></h2><a href="${link}" target="_blank" rel="noopener">Informe completo ↗</a></div>
    <table><thead><tr><th>Grupo</th><th>Respuestas</th><th>Distribución</th><th>${bullying?'Calidad de vida':'Edad media (años)'}</th></tr></thead><tbody>${body}</tbody></table><p>${note}</p>${gallery}</section>`
}
function snapshot(list,[x,vx,y,vy],groups){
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
    const cells=groups.map(({label})=>{
      const g=result.groups.find(item=>item.label===label)
      return g?'<td>'+g.text+'<small>'+g.base+'</small></td>':'<td>—</td>'
    }).join('')
    items.push('<tr><th><button data-key="'+key+'" data-rule="'+rule+'">'+label+'</button></th>'+cells+'</tr>')
  }
  return items.length?'<h3>Otros indicadores del perfil<span data-info="snapshot"></span></h3><table><thead><tr><th>Ver desglose ↓</th>'+groups.map(g=>'<th>'+escapeText(g.label)+'</th>').join('')+'</tr></thead><tbody>'+items.join('')+'</tbody></table>':''
}
$('snapshot').onclick=e=>{
  const button=e.target.closest('button')
  if(!button?.dataset.key)return
  $('searchY').value=''
  search('y')
  $('y').value=button.dataset.key
  rules('y')
  $('vy').value=button.dataset.rule
  configureCategories('y',button.dataset.rule)
  $('preset').value='custom'
  render()
  $('question').scrollIntoView({block:'start'})
}
function render(){
  const list=population()
  const config=selection()
  const [x,vx,y,vy]=config
  describeSelection(config)
  updateScales(x,y)
  $('size').innerHTML='<b>'+fmt(list.length)+'</b> estudiantes antes del cruce'
  $('study').innerHTML=study(list)
  const usable=x&&y&&vx&&vy&&x!==y
  const result=usable?compare(list,config):null
  $('graphs').hidden=!result
  if(!result)$('results').append($('study'))
  else $('primaryColumn').append($('study'))
  $('make').disabled=!result
  $('poster').disabled=$('svg').disabled=$('png').disabled=!result
  $('question').textContent=usable?outcomeTitle(y,vy):'Elige dos variables distintas'
  $('scope').textContent=result?'Agrupación · '+vars[x].label+' · '+fmt(result.total)+' respuestas válidas de '+fmt(list.length):
    'Faltan datos válidos para comparar ambos grupos. Cambia las variables o amplía los filtros.'
  installHelp()
  if(!result){
    const reason=!vx||!vy?'Selecciona al menos una categoría por variable.':
      x===y?'Elige dos variables distintas.':$('scope').textContent
    $('calculation').replaceChildren()
    $('scope').textContent=$('poster').textContent=reason
    return
  }
  if(page==='analisis'){
    drawPoster(result,config)
    installHelp()
    return
  }
  $('baseNote').textContent=result.reading
  $('comparison').innerHTML=result.groups.map((g,i)=>{
    const stack=result.distribution?'<div class="stack" aria-hidden="true">'+g.series.map((item,k)=>
      '<i style="width:'+item.width+'%;background:'+color(k)+'"></i>').join('')+'</div>':''
    const items=g.series.map((item,k)=>{
      const swatch=result.distribution?'<i class="swatch" style="background:'+color(k)+'"></i>':''
      const track=result.distribution?'':'<div class="track"><i style="width:'+item.width+'%;background:'+color(result.multiple?k:i)+'"></i></div>'
      return '<div class="line"><span>'+swatch+(result.multiple?escapeText(item.label):'')+'</span><strong>'+item.text+'</strong></div>'+
        track+'<small>'+item.base+'</small>'
    }).join('')
    return '<div class="bar"><b>'+escapeText(g.label)+'</b>'+stack+items+'</div>'
  }).join('')
  if(!result.mean && !result.distribution){
    const extra=result.groups.map((g,i)=>{
      if(result.multiple){
        const total=g.series.reduce((s,item)=>s+item.sum,0)
        const segs=total?g.series.map((item,k)=>{
          const pct=item.sum*100/total
          return '<i title="'+escapeText(item.label)+': '+fmt(pct,1)+' %" style="width:'+pct.toFixed(2)+'%;background:'+color(k)+'"></i>'
        }).join(''):''
        const legend=total?g.series.map((item,k)=>'<span><b class="swatch" style="background:'+color(k)+'"></b>'+escapeText(item.label)+' · '+fmt(item.sum*100/total,1)+' %</span>').join(' '):'Sin casos en el grupo'
        return '<div class="bar"><b>'+escapeText(g.label)+'</b><div class="stack" aria-hidden="true">'+segs+'</div><small>'+legend+'</small></div>'
      }
      const item=g.series[0]
      const pct=Math.max(0,Math.min(100,item.width))
      const rest=100-pct
      const shade=color(i)
      return '<div class="bar"><b>'+escapeText(g.label)+'</b><div class="stack" aria-hidden="true">'+
        '<i title="Cumple: '+fmt(pct,1)+' %" style="width:'+pct.toFixed(2)+'%;background:'+shade+'"></i>'+
        '<i title="Resto: '+fmt(rest,1)+' %" style="width:'+rest.toFixed(2)+'%;background:#d5dbd7"></i></div>'+
        '<small><b class="swatch" style="background:'+shade+'"></b>'+escapeText(item.label)+' · '+fmt(pct,1)+' % &nbsp; <b class="swatch" style="background:#d5dbd7"></b>Resto · '+fmt(rest,1)+' %</small></div>'
    }).join('')
    $('comparison').innerHTML+='<div class="extraStack"><h3>Vista proporcional (suma 100 % por grupo)</h3><p class="hint">Cada barra escala al 100 % para facilitar la comparación visual entre grupos.</p>'+extra+'</div>'
  }
  $('gap').textContent=result.summary+(result.omitted?' · Grupos con base insuficiente: '+result.omitted:'')
  $('snapshot').innerHTML=snapshot(list,config,result.groups)||'<p>Sin indicadores adicionales para esta selección.</p>'
  breakdown(list,config,result)
  installHelp()
}
function route(){
  if(location.hash==='#07')location.replace('#cajas-y-apuestas')
  const target=location.hash==='#cajas-y-apuestas'?'07':location.hash.slice(1)
  const previous=page
  page=Object.hasOwn(titles,target)?target:'perfiles'
  const analysis=page==='analisis'
  $('dashboard').classList.toggle('analysis',analysis)
  $('current').textContent=titles[page]
  document.querySelectorAll('.checks[open]').forEach(menu=>menu.open=false)
  $('builder').open=analysis
  document.querySelector('header a').hidden=analysis
  $('title').textContent=titles[page]
  document.title=titles[page]+' · CodeGym'
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash===(page==='07'?'#cajas-y-apuestas':'#'+page))a.setAttribute('aria-current','page')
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
    setChecks('sex',lootSex===''?[]:[lootSex])
    setChecks('age',[])
    setChecks('course',[])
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
    buildChecks(id,choices(key))
  }
  fillCatalog()
  $('preset').onchange=()=>{
    if($('preset').value==='custom')$('builder').open=true
    else {choose(+$('preset').value);if(+$('preset').value>=6)$('builder').open=true}
    render()
  }
  for(const axis of ['x','y']){
    const custom=()=>{$('preset').value='custom';render()}
    $('search'+axis.toUpperCase()).oninput=e=>{search(axis,e.target.value);custom()}
    $(axis).onchange=()=>{rules(axis);custom()}
    $('v'+axis).onchange=custom
    $('order'+axis).onchange=custom
  }
  $('axis').onchange=render
  $('reset').onclick=()=>{
    Object.keys(filters).forEach(id=>setChecks(id,[]))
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
    $('zoomImage').scrollTop=0
  }
  $('zoomClose').onclick=()=>$('zoom').close()
  $('zoom').onclick=event=>{
    if(event.target.closest('svg,button'))return
    $('zoom').close()
  }
  $('svg').onclick=()=>download('svg')
  $('png').onclick=()=>download('png')
  showLibrary()
  choose(0)
  window.onhashchange=route
  $('loading').hidden=true
  route()
}
init().catch(error=>{
  $('loading').textContent='No se pudo abrir la encuesta. Usa un navegador actualizado y conserva la carpeta panel junto al HTML.'
  console.error(error)
})
