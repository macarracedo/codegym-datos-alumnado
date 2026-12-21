'use strict'
// Un conjunto vacío en un filtro demográfico equivale a no restringir la muestra.
const demographic={sex:'Sexo',course:'Curso',age:'Edad'}
const checkedValues=id=>Array.from($(id).querySelectorAll('input:checked'),box=>box.value)
function setChecks(id,values){
  $(id).selection=values
  const boxes=$(id).querySelectorAll('input')
  const labels=[]
  for(const box of boxes){
    box.checked=values.includes(box.value)
    if(box.checked)labels.push(box.parentElement.textContent)
  }
  const caption=labels.join(', ')||(!demographic[id]?'Elige categorías':'Todos')
  const summary=$(id).querySelector('summary')
  summary.textContent=caption
  summary.title=caption
  summary.setAttribute('aria-label',(demographic[id]||(id==='profileValues'?'Grupos':'Resultados'))+' · '+caption)
}
function buildChecks(id,items,values=[]){
  const root=$(id)
  const menu=document.createElement('div')
  menu.className='checkMenu'
  const clear=document.createElement('button')
  clear.textContent=!demographic[id]?'Desmarcar todo':'Todos · quitar filtro'
  clear.type='button'
  if(!demographic[id]){
    const all=document.createElement('button')
    all.textContent='Todas las categorías'
    all.type='button'
    all.onclick=()=>change(items.map(([code])=>String(code)).filter(code=>code!=='positive'))
    menu.append(all)
  }
  menu.append(clear)
  for(const [code,label] of items){
    const row=document.createElement('label')
    const box=document.createElement('input')
    box.type='checkbox'
    box.value=code
    row.append(box,label)
    menu.append(row)
  }
  root.replaceChildren(document.createElement('summary'),menu)
  setChecks(id,values)
  function change(selection){
    setChecks(id,selection)
    if(!demographic[id])$('preset').value='custom'
    render()
  }
  clear.onclick=()=>change([])
  menu.onchange=event=>{
    let codes=root.selection.filter(code=>checkedValues(id).includes(code))
    if(event.target.checked)codes.push(event.target.value)
    if(event.target.checked){
      codes=event.target.value==='positive'?['positive']:codes.filter(code=>code!=='positive')
    }
    change(codes)
  }
  root.ontoggle=()=>{
    if(root.open)document.querySelectorAll('.checks[open]').forEach(other=>{
      if(other!==root)other.open=false
    })
  }
}
function closeChecks(event){
  for(const menu of document.querySelectorAll('.checks[open]')){
    if(!menu.contains(event.target))menu.open=false
  }
}
document.addEventListener('click',closeChecks)
document.addEventListener('focusin',closeChecks)
document.addEventListener('keydown',event=>{
  if(event.key!=='Escape')return
  const menu=document.querySelector('.checks[open]')
  if(menu){menu.open=false;menu.querySelector('summary').focus()}
})
function population(){
  const active=Object.entries(filters).map(([id,key])=>[key,new Set(checkedValues(id).map(Number))])
    .filter(([,values])=>values.size)
  return rows.filter(r=>active.every(([key,values])=>values.has(value(r,key))))
}
function filterTitle(){
  return Object.entries(filters).flatMap(([id,key])=>{
    const codes=checkedValues(id)
    if(!codes.length)return []
    const names=choices(key).filter(([code])=>codes.includes(String(code))).map(([,label])=>label)
    return [demographic[id]+' · '+names.join(', ')]
  }).join('   /   ')||'Sin filtros demográficos'
}
function configureCategories(axis,initial){
  const key=$(axis).value
  const picker=$(axis==='x'?'profileValues':'outcomeValues')
  const select=$('v'+axis)
  const multiple=key&&vars[key].options&&choices(key).length>2
  $('sort'+axis).hidden=!multiple
  $('order'+axis).value='default'
  picker.hidden=!multiple
  picker.open=false
  select.hidden=!!multiple
  if(!multiple)return
  const items=Array.from(select.options,opt=>[opt.value,opt.text])
  const codes=initial!==undefined?String(initial).split('|'):choices(key).map(([id])=>String(id))
  buildChecks(picker.id,items,codes)
}
function criterion(axis){
  const picker=$(axis==='x'?'profileValues':'outcomeValues')
  if(picker.hidden)return $('v'+axis).value
  const order=$('order'+axis).value
  const codes=order==='chosen'?[...picker.selection]:checkedValues(picker.id)
  if(order==='reverse')codes.reverse()
  if(!codes.length)return ''
  if(codes[0]==='positive')return 'positive'
  return axis==='x'?'set:'+codes.join('|'):codes.join('|')
}

function describeSelection([x,vx,y,vy]){
  const summaries=[]
  for(const [axis,key,rule] of [['x',x,vx],['y',y,vy]]){
    const hint=$('hint'+axis)
    if(!key||!rule){
      hint.textContent=key?'Marca al menos una categoría.':'Busca otra variable.'
      continue
    }
    const group=axis==='x'
    const multiple=!$(group?'profileValues':'outcomeValues').hidden
    const bands=intervals(key,rule)
    if(bands){
      const labels=bands.join(' · ')
      hint.textContent=labels+'. Cada respuesta pertenece a un solo tramo.'
      summaries.push('<span><b>'+(group?'Grupos':'Resultado')+'</b> '+escapeText(labels)+'</span>')
      continue
    }
    const names=rule.replace(/^set:/,'').split('|').map(code=>describe(key,code))
    if(group&&!multiple)names.push(describeOther(key,rule))
    if(group&&multiple&&rule==='positive')names.push(describeOther(key,rule))
    const ordered=names.join(' → ')
    const picker=$(group?'profileValues':'outcomeValues')
    if(multiple){
      picker.querySelector('summary').textContent=names.join(', ')
      picker.querySelector('summary').title=ordered
      picker.querySelector('summary').setAttribute('aria-label',(group?'Grupos':'Resultados')+' · '+ordered)
    }
    if(multiple){
      const order=$('order'+axis)
      order.parentElement.hidden=rule==='positive'
      order.options[0].textContent=key==='NIVELES_SATISFACCIÓN'?'Baja → media → alta':'Del cuestionario'
      order.options[1].textContent=key==='NIVELES_SATISFACCIÓN'?'Alta → media → baja':'Inverso'
    }
    if(multiple&&rule!=='positive'){
      hint.textContent=(group?'Un grupo por casilla. ':'Una barra por respuesta, sobre el total válido del grupo. ')+ordered
    }else if(group){
      hint.textContent='Comparamos '+names[0]+' con '+names[1]+'. El orden fija el signo de la diferencia.'
    }else{
      hint.textContent=rule==='mean'?'Suma de valores dividida entre las respuestas válidas del grupo.':
        'Se cuenta «'+names[0]+'» entre quienes respondieron en cada grupo.'
    }
    summaries.push('<span><b>'+(group?'Grupos':'Resultado')+'</b> '+escapeText(ordered)+'</span>')
  }
  $('criteria').innerHTML=summaries.join('')
}
