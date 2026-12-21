'use strict'
;(()=>{
  const find=selector=>document.querySelector(selector)
  const start=find('#tourStart')
  const isStudy=!!find('#livePanel')
  start.innerHTML='<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M1 8 12 3 23 8 12 13Z M5 10v6q7 6 14 0v-6 M22 9v8m-1 2 1-2 1 2"/></svg><span>Tutorial</span>'
  const tip=document.createElement('aside')
  tip.id='walk'
  tip.hidden=true
  tip.setAttribute('aria-label','Tutorial interactivo')
  tip.innerHTML='<div class="walkTop"><b></b><button type="button" class="exit">Salir ✕</button></div><div aria-live="polite"><strong></strong><p></p></div><div class="walkButtons"><button class="prev">Atrás</button><button class="next"></button></div>'
  document.body.append(tip)
  const prev=tip.querySelector('.prev')
  const next=tip.querySelector('.next')
  const drawer=find('#drawer')
  let steps=[],index=-1,target,listen,frame
  const menu=[
    ['#open','Elige una herramienta','Pulsa ☰. El menú reúne los perfiles, los tres estudios y las infografías.','click'],
    ['#close','Vuelve al panel','Pulsa ✕ para seguir aquí. Si eliges otra herramienta, reinicia la guía desde su birrete.','click']
  ]
  const common=[
    ['#course summary','Filtra la población','Pulsa el selector de curso para ver las casillas.','click'],
    ['#course .checkMenu','Prueba un filtro','Marca o desmarca un curso. Puedes combinar varios y añadir edades o sexo. Los cambios se conservan al salir.','change'],
    ['#preset','Elige una comparación','Abre la lista y elige una plantilla. Prueba «Bienestar físico por sexo» para ver los tramos de 0 a 10.','change']
  ]
  const variables=[
    ['#x','1 · Forma los grupos','Selecciona la variable que separa a los grupos. Debajo decides qué categorías mostrar. La ⓘ explica los códigos o la escala.','change'],
    ['#y','2 · Elige el resultado','Selecciona qué quieres medir. Al elegir una escala puedes cambiar entre media y tramos.','change'],
    ['#yRule','3 · Lee los niveles','Revisa las opciones de debajo. Con casillas puedes escoger varias respuestas y ordenar los niveles. Las escalas numéricas ofrecen intervalos sin solapamiento.']
  ]
  const profiles=[
    ['#builder summary','Ajusta el cruce','Pulsa aquí para cambiar las dos variables y sus categorías.','click'],
    ...variables,
    ['#pairCard','Lee cada grupo','Mira primero el nombre del grupo. Cada porcentaje usa las respuestas válidas de ese grupo. Pulsa la ⓘ para consultar la escala.'],
    ['#snapshot','Compara otros resultados','Pulsa el nombre de un indicador para verlo en la gráfica principal.','click','button[data-key]'],
    ['#axis','Desglosa la comparación','Elige otra distribución, como edad o etapa. Cada fila usa su propia base.','change'],
    ['#make','Crea tu infografía','Pulsa «Crear infografía» para llevarte el cruce. Una vez allí, el birrete explica cómo exportar.','click']
  ]
  const analysis=[
    ...variables,
    ['#poster','Revisa la vista previa','Pulsa la infografía para ampliarla. Ciérrala con Escape, el botón de cierre o pulsando fuera.','click'],
    ['#calculation','Comprueba el cálculo','Lee la operación de la primera barra. La ⓘ explica la unidad y las respuestas incluidas.'],
    ['#gallery','Explora las plantillas','Abre un estudio para ver sus comparaciones. Cada plantilla usa tus filtros actuales.','click','summary'],
    ['.actions','Guarda o sigue explorando','PNG sirve para presentaciones y SVG conserva la calidad al ampliar. «Ver desglose» vuelve al explorador.']
  ]
  const study=[
    ['.switch','Filtra por sexo','Selecciona otro grupo para actualizar los recuentos, la tabla y la matriz.','change'],
    ['#bands','Lee las barras','Cada tramo divide los casos de riesgo entre quienes respondieron en ese tramo de gasto.'],
    ['#compare','Compara el gasto','Las columnas separan a quienes gastan en cajas de quienes no gastan. Las notas se expresan sobre 10.'],
    ['#matrix','Cruza dos indicadores','Pulsa una celda. Las cabeceras iluminadas identifican la fila y la columna. El signo indica la dirección de la asociación.','click','td'],
    ['#balance','Cambia la importancia','Mueve un deslizador para modificar la nota personalizada. Un peso de 5 indica importancia relativa, no una nota sobre 10.','change'],
    ['#advanced > summary','Abre las herramientas avanzadas','Pulsa para explorar otras relaciones, ver los recuentos o exportar gráficas.','click']
  ]
  function place(){
    if(!target||!target.isConnected||tip.hidden)return
    const box=target.getBoundingClientRect()
    const margin=10
    const width=tip.offsetWidth,height=tip.offsetHeight
    const left=Math.max(margin,Math.min(innerWidth-width-margin,box.left))
    const below=innerHeight-box.bottom
    let top=below>height+20?box.bottom+12:box.top>height+20?box.top-height-12:
      box.top+box.height/2>innerHeight/2?margin:innerHeight-height-margin
    tip.style.left=left+'px'
    tip.style.top=Math.max(margin,Math.min(innerHeight-height-margin,top))+'px'
  }
  function clean(){
    cancelAnimationFrame(frame)
    if(listen)listen.abort()
    if(target)target.classList.remove('walkTarget')
    target=null
  }
  function stop(){
    clean()
    tip.hidden=true
    index=-1
    document.body.append(tip)
    if(drawer?.open)drawer.close()
    find('#course')?.removeAttribute('open')
    start.setAttribute('aria-pressed','false')
  }
  function show(n){
    clean()
    if(n<0||n>=steps.length)return stop()
    const [selector,title,copy,event,child]=steps[n]
    const direction=n<index?-1:1
    index=n
    const inside=selector==='#close'
    if(inside&&!drawer.open)drawer.showModal()
    if(!inside&&drawer?.open)drawer.close()
    if(!isStudy){
      find('#course').open=selector==='#course .checkMenu'
      if(selector==='#builder summary')find('#builder').open=false
      if(variables.some(step=>step[0]===selector))find('#builder').open=true
    }
    const node=find(selector)
    if(!node||!node.getClientRects().length||node.disabled){
      if(selector==='#pairCard'&&!find('#scope').hidden){
        steps[n]=['#scope','Revisa la selección','Si faltan respuestas, amplía los filtros o pulsa Restablecer.']
        return show(n)
      }
      return show(n+direction)
    }
    target=node
    node.classList.add('walkTarget')
    ;(inside?drawer:document.body).append(tip)
    tip.hidden=false
    tip.querySelector('b').textContent='Paso '+(n+1)+' de '+steps.length
    tip.querySelector('strong').textContent=title
    tip.querySelector('p').textContent=copy
    prev.disabled=n===0
    next.textContent=n===steps.length-1?'Finalizar':event?'Saltar paso':'Siguiente'
    node.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})
    place()
    listen=new AbortController()
    if(event)node.addEventListener(event,e=>{
      if(child&&!e.target.closest(child))return
      frame=requestAnimationFrame(()=>show(n+1))
    },{signal:listen.signal,capture:true})
  }
  function begin(){
    if(index>=0)return stop()
    if(isStudy)steps=[...study]
    else{
      const editor=location.hash==='#analisis'
      const extra=find('#study h2')?[['#study','Datos del estudio','Este resumen se recalcula con los filtros de población. La ⓘ explica qué respuestas incluye.']]:[]
      steps=[...menu,...common,...(editor?analysis:[...extra,...profiles])]
    }
    start.setAttribute('aria-pressed','true')
    show(0)
  }
  start.onclick=()=>{
    if(!isStudy&&!find('#loot').hidden){
      find('#loot').contentWindow.postMessage('cg-tutorial','*')
      return
    }
    begin()
  }
  if(isStudy)window.addEventListener('message',e=>{
    if(e.source!==parent)return
    if(e.data==='cg-tutorial')begin()
    if(e.data==='cg-stop')stop()
  })
  prev.onclick=()=>show(index-1)
  next.onclick=()=>show(index+1)
  tip.querySelector('.exit').onclick=stop
  window.addEventListener('hashchange',()=>{
    if(index>=0)stop()
    find('#loot')?.contentWindow?.postMessage('cg-stop','*')
  })
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&index>=0&&!find('dialog[open]:not(#drawer)')){
      e.preventDefault()
      stop()
    }
  })
  window.addEventListener('resize',place)
  document.addEventListener('scroll',place,true)
})()
