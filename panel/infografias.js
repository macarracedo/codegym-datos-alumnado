'use strict'
// Etiquetas del cuestionario con el sujeto explícito para las respuestas binarias.
const labels={
  JUEGO_ONLINE:['Nunca apostaron en línea','Última apuesta en línea hace más de un año','Apostaron en línea en el último año, salvo los últimos 30 días','Apostaron en línea en los últimos 30 días'],
  JUEGO_PRESENCIAL:['Nunca apostaron en persona','Última apuesta presencial hace más de un año','Apostaron en persona en el último año, salvo los últimos 30 días','Apostaron en persona en los últimos 30 días'],
  AGRESIÓN_BULLYING:['Sin agresión escolar semanal','Con agresión escolar semanal'],
  VICTIMIZACIÓN_BULLYING:['Sin victimización semanal','Con victimización semanal'],
  VICTIMIZACIÓN_CYBERBULLYING:['No sufrieron ciberacoso semanal','Sufrieron ciberacoso semanal'],
  AGRESIÓN_CYBERBULLYING:['Sin ciberagresión semanal','Con ciberagresión semanal'],
  EDU_SEXUAL_01:['Sin formación en el centro','Con formación en el centro'],
  EDU_SEXUAL_02:['No piden más formación','Quieren más educación afectivo-sexual'],
  NIVELES_SATISFACCIÓN:[null,'Satisfacción baja','Satisfacción media','Satisfacción alta'],
  FREE_LOOTBOX:['No abrieron cajas gratis','Abrieron cajas gratis'],
  PORNO_01:['Nunca han visto pornografía','Han visto pornografía alguna vez']
}
function answerLabel(key,code,label){
  if(labels[key]?.[code])return labels[key][code]
  if(/^s[ií]$/i.test(label))return 'Respuesta afirmativa · '+vars[key].label
  if(/^no$/i.test(label))return 'Respuesta negativa · '+vars[key].label
  return label
}
function outcomeTitle(key,rule){
  if(intervals(key,rule))return vars[key].label+' · Distribución por tramos'
  if(rule==='mean')return key==='PORNO_02'?'Edad media del primer contacto con pornografía':vars[key].label+' · Media'
  if(rule.includes('|'))return key==='NIVELES_SATISFACCIÓN'?'¿Cómo se distribuye la satisfacción vital?':vars[key].label
  if(rule==='3'&&['JUEGO_ONLINE','JUEGO_PRESENCIAL'].includes(key))
    return '¿Qué porcentaje apostó dinero '+(key==='JUEGO_ONLINE'?'en línea':'en persona')+' en los últimos 30 días?'
  if(key==='JUEGO_PROBLEMÁTICO'&&rule==='positive')return '¿Qué porcentaje mostró algún riesgo de juego en el PGSI?'
  if(key==='VICTIMIZACIÓN_CYBERBULLYING'&&rule==='1')return '¿Qué porcentaje sufrió ciberacoso semanal?'
  if(key==='EDU_SEXUAL_02'&&rule==='1')return '¿Qué porcentaje quiere más educación afectivo-sexual?'
  const label=describe(key,rule)
  return label.includes(vars[key].label)?label:vars[key].label+' · '+label
}
function explain(result,y){
  const first=result.groups[0]
  const item=first.series[0]
  const denominator=fmt(first.n)
  const rule=result.mean?'Suma de valores ÷ respuestas válidas del grupo':
    'Respuestas que cumplen el criterio ÷ respuestas válidas del mismo grupo × 100'
  const equation=result.mean?fmt(item.sum,2)+' ÷ '+denominator:
    fmt(item.sum)+' ÷ '+denominator+' × 100'
  const base=y==='PORNO_02'?'Solo se incluye a quienes declararon haber visto pornografía e indicaron la edad de primer contacto.':
    'Los registros sin respuesta válida en cualquiera de las dos preguntas quedan fuera.'
  const selected=result.multiple?' · '+item.label:''
  $('calculation').innerHTML='<b>Cómo leer la gráfica<span data-info="calculation"></span></b><p>'+escapeText(rule)+'</p>'+
    '<div>'+escapeText(first.label+selected)+'<strong>'+equation+(result.distribution?' ≈ ':' = ')+item.text+'</strong></div>'+
    '<p>'+base+' '+result.reading+
    (result.omitted?' Grupos omitidos por falta de datos: '+result.omitted+'.':'')+'</p>'
}
function drawPoster(result,[x,vx,y,vy]){
  explain(result,y)
  if(!vars[y].options){const note=document.createElement('p');note.textContent=scaleSummary(y);$('calculation').append(note)}
  const svgText=(s,left,top,size,color='#212824',weight=500)=>{
    const str=String(s)
    const fit=str.length*size*.61>1130?' textLength="1110" lengthAdjust="spacingAndGlyphs"':''
    return `<text x="${left}" y="${top}" font-size="${size}" font-weight="${weight}" fill="${color}"${fit}>${escapeText(str)}</text>`
  }
  const cols=result.multiple&&result.groups.length>1?2:1
  const heightPerGroup=66+70*result.groups[0].series.length
  const showStack=!result.mean&&(result.distribution||result.multiple||result.groups[0].series.length===1)
  const stackBlockHeight=showStack?74+result.groups.length*48:0
  const stackTop=258+heightPerGroup*Math.ceil(result.groups.length/cols)+18
  const bottom=stackTop+stackBlockHeight
  const height=bottom+166
  const stackSVG=showStack?`<line x1="44" y1="${stackTop-6}" x2="1156" y2="${stackTop-6}" stroke="#d5dbd7" stroke-width="1"/>`+svgText('Vista proporcional · suma 100 % por grupo',44,stackTop+28,22,'#202523',700)+result.groups.map((g,i)=>{
    const yRow=stackTop+46+i*48
    const left=44,width=1112
    const items=result.multiple||result.distribution?g.series:[g.series[0],{label:'Resto',sum:Math.max(0,g.n-g.series[0].sum),width:Math.max(0,100-g.series[0].width)}]
    const total=items.reduce((s,it)=>s+it.sum,0)||1
    let cursor=left
    const rects=items.map((it,k)=>{
      const w=width*(it.sum/total)
      const fill=k===1&&!result.multiple&&!result.distribution?'#d5dbd7':color(result.multiple||result.distribution?k:i)
      const rect=`<rect x="${cursor.toFixed(2)}" y="${yRow+18}" width="${w.toFixed(2)}" height="20" fill="${fill}"/>`
      cursor+=w
      return rect
    }).join('')
    return svgText(g.label,left,yRow+12,17,'#202523',600)+rects
  }).join(''):''
  const lines=result.groups.map((g,i)=>{
    const top=288+Math.floor(i/cols)*heightPerGroup
    const left=44+(i%cols)*570
    const width=cols===2?390:884
    const fit=(str,size)=>Math.min(size,Math.floor((cols===2?535:1100)/(str.length*.56)))
    return svgText(g.label,left,top,fit(g.label,25),'#202523',700)+g.series.map((item,k)=>{
      const offset=top+24+k*70
      const shade=color(result.multiple?k:i)
      const desc=result.multiple?item.label+' · '+item.base:item.base
      return svgText(desc,left,offset+5,fit(desc,19))+
        `<rect x="${left}" y="${offset+16}" width="${width}" height="23" fill="#e1e6e2"/><rect x="${left}" y="${offset+16}" width="${(width*item.width/100).toFixed(2)}" height="23" fill="${shade}"/>`+
        svgText(item.text,left+width+16,offset+38,cols===2?29:35,shade,700)
    }).join('')
  }).join('')
  posterSVG=`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="${height}" viewBox="0 0 1200 ${height}" role="img" aria-label="Comparación de grupos" font-family="Segoe UI,Arial,sans-serif">
  <rect width="1200" height="${height}" fill="white"/><rect width="1200" height="165" fill="#202523"/>
  ${svgText('CODEGYM    /    '+filterTitle(),44,47,24,'#cef35a',700)}
  ${svgText(outcomeTitle(y,vy),44,99,34,'white',700)}
  ${svgText(result.distribution?'Distribución · 100 % de las respuestas válidas de cada grupo':result.mean?'Media en '+meanUnit(y)+' entre quienes respondieron en cada grupo':'Porcentaje de respuestas válidas dentro de cada grupo',44,140,22,'white')}
  ${svgText('Comparamos por · '+vars[x].label,44,223,25,'#202523',700)}
  ${lines}${stackSVG}<rect x="44" y="${bottom}" width="1112" height="66" fill="#e5f4c7"/>
  ${svgText(result.summary,63,bottom+43,26,'#202523',700)}
  ${svgText('Fuente · Encuesta CodeGym. Respuestas válidas sin ponderar. Incluye registros sintéticos.',44,bottom+105,20)}
  ${svgText('Asociación descriptiva entre grupos. No predice casos individuales ni demuestra causalidad.',44,bottom+137,20)}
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
