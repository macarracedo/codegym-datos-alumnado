'use strict'
const dimensions={
  CALIDAD_VIDA:'calidad de vida relacionada con la salud',
  BIENESTAR_FÍSICO:'bienestar físico',
  BIENESTAR_PSICOLÓGICO:'bienestar psicológico',
  VIDA_FAMILIAR:'bienestar en la vida familiar',
  APOYO_SOCIAL:'apoyo social percibido',
  ENTORNO_ESCOLAR:'bienestar en el entorno escolar'
}
function scaleSummary(key){
  const v=vars[key]
  if(v.tenPoint)return 'KIDSCREEN-27 · 0–10 puntos. Una nota mayor indica mayor '+dimensions[key]+'.'
  if(v.options)return 'Categorías · '+Object.keys(v.options).length+' respuestas del cuestionario'
  const range=v.values.replace(/^numérica /,'')
  return v.label+' · '+range+' '+meanUnit(key)+(key==='EDAD'?' (17 incluye a mayores)':'')
}
function scaleDetails(key){
  if(!vars[key])return 'Selecciona una variable para consultar su escala.'
  const v=vars[key]
  if(v.tenPoint)return scaleSummary(key)+'\n\n0 es el mínimo, 5 el punto medio, 6 está un punto por encima de ese centro y 10 es el máximo. La escala acepta decimales. Un 6 no significa que el 60 % del alumnado tenga ese resultado.\n\nLos cortes solo sirven para comparar. El diccionario no asigna diagnósticos ni niveles de gravedad a esas cifras. El tramo de 5 a menos de 10 incluye 5 y 6. El 10 se cuenta aparte.'
  if(v.options){
    const labels=Object.entries(v.options).map(([code,text])=>code+' · '+text).join('\n')
    return v.label+'\n\n'+labels+'\n\nLos números identifican respuestas. No son puntos. Los valores ausentes y «No aplica» quedan fuera del cálculo.'
  }
  const years=meanUnit(key)==='años'
  return scaleSummary(key)+'\n\n'+(key==='EDAD'?'10 equivale a 10 años y 17 agrupa a quienes tienen 17 o más. La media usa el valor registrado.':
    years?'Un 6 indica que el hecho ocurrió a los 6 años. Un 10 significa a los 10 años.':
    '6 significa seis horas de juego a la semana y 10 significa diez horas semanales.')+
    '\n\nUn corte en 10 separa los valores inferiores a 10 de los que alcanzan o superan 10.'
}
function updateScales(x,y){
  for(const [axis,key] of [['x',x],['y',y]]){
    $('unit'+axis).textContent=key?scaleSummary(key):'Sin variable seleccionada'
  }
  const notes=[...new Set([x,y])].filter(key=>key&&!vars[key].options)
  $('scaleNote').replaceChildren()
  for(const key of notes){
    const line=document.createElement('p')
    line.textContent=scaleSummary(key)
    const info=document.createElement('span')
    info.dataset.info=key===x?'x':'y'
    line.append(info)
    $('scaleNote').append(line)
  }
}
const helpTopics={
  filters:['Filtros de población','Elige la población antes de comparar. Dos cursos marcados incluyen a estudiantes de cualquiera de esos cursos. Si marcas una edad, también deben cumplirla.\n\n«Todos» conserva las respuestas sin dato en ese filtro. El contador indica cuántas personas quedan antes de excluir los vacíos del cruce.'],
  presets:['Comparaciones','Una plantilla configura los grupos y el resultado. Puedes modificar ambos y conservar los filtros de población. Restablecer recupera la comparación inicial y quita los filtros.'],
  x:['¿Quién forma cada grupo?',()=> 'La primera variable separa al alumnado. En una variable binaria ves ambos grupos. Con varias categorías, marca las que quieras mostrar y elige su orden.\n\n'+scaleDetails($('x').value)],
  y:['¿Qué medimos?',()=> 'La segunda variable determina lo que se cuenta o promedia dentro de cada grupo. Marcar varias respuestas muestra una barra por respuesta.\n\n'+scaleDetails($('y').value)],
  compare:['Comparación de grupos',()=> 'Lee los recuentos bajo las barras. El porcentaje divide los casos por las respuestas válidas del mismo grupo. Porcentajes de dos grupos diferentes no se suman.\n\nUna diferencia entre porcentajes se expresa en puntos porcentuales y se calcula antes del redondeo.\n\n'+scaleDetails($('y').value)],
  snapshot:['Otros indicadores','Cada fila aplica otro resultado a los grupos elegidos. El número de respuestas puede cambiar entre filas. Pulsa el nombre del indicador para convertirlo en el resultado principal.'],
  axis:['Desglose demográfico','Cada fila repite la comparación dentro de un curso, sexo, edad o etapa. Cambia el selector para ver otra división. Las bases menores de 10 respuestas se ocultan. Una raya no equivale a cero.'],
  study:['Resumen del estudio',()=>page==='06'?'La victimización semanal puede ser presencial, en línea o ambas. Las cuatro filas son excluyentes. La última columna indica la calidad de vida media de cada perfil, sobre 10.':'Se incluye a quienes declararon haber visto pornografía e indicaron la edad de primer contacto. La formación del curso anterior pudo recibirse después de ese contacto.'],
  poster:['Infografía','La vista previa se actualiza al cambiar filtros, grupos y respuestas. Pulsa la imagen para ampliarla. Guarda un PNG para compartir la imagen o un SVG para conservar el formato vectorial.'],
  calculation:['Cómo se calcula',()=> 'La operación corresponde al primer resultado visible. Si ocultas una categoría, la base sigue incluyendo todas las respuestas válidas del grupo. En distribuciones completas se redondean los porcentajes para que sumen 100 %.\n\n'+scaleDetails($('y').value)],
  library:['Plantillas por estudio','Abre 06, 07 u 08 y pulsa una comparación para recalcularla con tu selección. «Ver estudio» abre el material de origen. El SVG general usa la muestra sin filtros.']
}
const helpBox=document.createElement('dialog')
helpBox.id='explanation'
helpBox.setAttribute('aria-labelledby','explanationTitle')
helpBox.innerHTML='<form method="dialog"><div class="line"><h2 id="explanationTitle"></h2><button autofocus>Cerrar</button></div><p></p></form>'
helpBox.onclick=e=>{if(e.target===helpBox)helpBox.close()}
document.body.append(helpBox)
function installHelp(){
  document.querySelectorAll('[data-info]:empty').forEach(slot=>{
    const [title,description]=helpTopics[slot.dataset.info]
    const b=document.createElement('button')
    b.type='button'
    b.className='explain'
    b.textContent='i'
    b.title=title
    b.setAttribute('aria-label','Información · '+title)
    b.setAttribute('aria-haspopup','dialog')
    b.onclick=e=>{
      e.stopPropagation()
      $('explanationTitle').textContent=title
      helpBox.querySelector('p').textContent=typeof description==='function'?description():description
      helpBox.showModal()
    }
    slot.append(b)
  })
}
