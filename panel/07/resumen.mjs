// El generador inserta este módulo en el HTML junto con la función ranks.
const areas=['Bienestar psicológico','Vida familiar','Entorno escolar','Bienestar físico','Apoyo social']
const headings=['Gasto en cajas','Cajas gratis','Micropagos','Riesgo PGSI']
const measures=['Riesgo PGSI','Apuestas en línea','Apuestas presenciales','Calidad encuesta',...areas,'Calidad personalizada']
const amounts=['Sin gasto','Menos de 10 $','11 a 30 $','31 a 50 $','Más de 50 $']
const help=[
  'Cada barra divide los casos de riesgo bajo o moderado entre todas las respuestas del tramo. No hubo casos en la categoría superior del PGSI. Es un cribado, no un diagnóstico.',
  'La portada usa las mismas personas en todas sus comparaciones. Todos incluye también las respuestas sin sexo declarado. Los análisis avanzados usan los pares válidos de cada cruce.',
  'Cada celda compara la fila con la columna. Pulsa para fijar ambas o vuelve a pulsar para soltar. El gasto se ordena por tramos, las apuestas por lo recientes que son y las cajas gratis por apertura sí o no. El PGSI usa todos los niveles. La última fila cambia con tus pesos. La raya indica una comparación consigo misma o sin variación.',
  'Cada estudiante recibe una media de sus cinco notas multiplicadas por los pesos y divididas por la suma de pesos. Con un único peso activo, tu nota coincide con esa dimensión. La correlación se recalcula con los rangos de las nuevas notas.'
]
document.querySelectorAll('#livePanel h2').forEach((h,i)=>addHelp(h,help[i]))
el('balance').innerHTML=areas.map(name=>`<label>${name}<input type="range" min="0" max="10" value="5"><output></output></label>`).join('')
const controls=[...el('balance').querySelectorAll('input')]
let records, fixedRanks, spendingGroups
function unitRanks(values){
  const r=ranks(values)
  const norm=Math.sqrt(r.reduce((s,v)=>s+v*v,0))
  return norm?r.map(v=>v/norm):null
}
function heatCell(x,y){
  if(!x||!y||x===y)return '<td>—</td>'
  const rho=x.reduce((s,v,i)=>s+v*y[i],0)
  const alpha=Math.min(1,Math.abs(rho)*1.6)
  const color=rho<0?'171,57,24':'16,82,137'
  return `<td style="background:rgba(${color},${alpha});color:${alpha>.64?'white':'#152f38'}">${rho>.005?'+':''}${fmt(Math.abs(rho)<.005?0:rho,2)}</td>`
}
const matrix=el('matrix')
let pinned=null
function highlight(cell){
  matrix.querySelectorAll('.guide,.crossing').forEach(item=>item.classList.remove('guide','crossing'))
  if(!cell)return
  const row=cell.parentElement
  for(const tr of matrix.querySelectorAll('tr')){
    tr.cells[cell.cellIndex].classList.add('guide')
  }
  for(const item of row.cells)item.classList.add('guide')
  cell.classList.add('crossing')
}
function restoreHighlight(){
  highlight(pinned?matrix.querySelector('table').rows[pinned[0]].cells[pinned[1]]:null)
}
matrix.onpointerover=e=>{
  if(e.pointerType==='mouse')highlight(e.target.closest('td'))
}
matrix.onpointerleave=restoreHighlight
matrix.onfocusin=e=>highlight(e.target.closest('td'))
matrix.onfocusout=restoreHighlight
matrix.onclick=e=>{
  const cell=e.target.closest('td')
  if(!cell)return
  const r=cell.parentElement.rowIndex,c=cell.cellIndex
  pinned=pinned && pinned[0]===r && pinned[1]===c?null:[r,c]
  restoreHighlight()
}
matrix.onkeydown=e=>{
  if(e.key==='Escape'){pinned=null;restoreHighlight()}
  if(e.key==='Enter'||e.key===' '){e.preventDefault();e.target.click()}
}
function updateScores(){
  const weights=controls.map(c=>Number(c.value))
  const total=weights.reduce((a,b)=>a+b)
  controls.forEach((c,i)=>c.nextElementSibling.textContent=total?fmt(weights[i]*100/total)+' %':'—')
  // Las cinco notas tienen como máximo tres decimales. Sumar en milésimas conserva empates.
  const scores=total?records.map(row=>weights.reduce((s,w,i)=>s+w*Math.round(row[8+i]*1000),0)/(1000*total)):null
  const custom=scores?unitRanks(scores):null
  const all=[...fixedRanks,custom]
  el('matrix').innerHTML='<table><thead><tr><th>Indicador</th>'+headings.map(h=>'<th>'+h+'</th>').join('')+
    '</tr></thead><tbody>'+measures.map((label,i)=>
      '<tr class="'+(i===measures.length-1?'custom':'')+'"><th scope="row">'+label+'</th>'+
      fixedRanks.slice(0,4).map(x=>heatCell(x,all[i+3])).join('')+'</tr>').join('')+'</tbody></table>'
  matrix.querySelectorAll('td').forEach(cell=>cell.tabIndex=0)
  restoreHighlight()
  const mean=(indices,get)=>fmt(indices.reduce((s,i)=>s+get(i),0)/indices.length,2)
  const row=(label,get)=>'<tr><th>'+label+'</th>'+spendingGroups.map(g=>'<td>'+get(g)+'</td>').join('')+'</tr>'
  el('compare').innerHTML='<table><thead><tr><th>Indicador</th><th>Sin gasto</th><th>Con gasto</th></tr></thead><tbody>'+
    row('Estudiantes',g=>fmt(g.length))+row('Riesgo PGSI',g=>fmt(100*g.filter(i=>records[i][4]>0).length/g.length,1)+' %')+
    row('Calidad encuesta',g=>mean(g,i=>records[i][7]))+row('Calidad personalizada',g=>scores?mean(g,i=>scores[i]):'—')+'</tbody></table>'
  el('liveStatus').innerHTML=scores?'<span>Personalizada · '+fmt(scores.reduce((a,b)=>a+b)/scores.length,2)+' / 10</span><span>Calidad encuesta · '+
    fmt(records.reduce((s,r)=>s+r[7],0)/records.length,2)+' / 10</span>':'Activa al menos un área para calcular tu nota.'
}
function selectCohort(){
  const choice=Number(document.querySelector('input[name=sex]:checked').value)
  if(parent!==window)parent.postMessage({type:'cg07-filter',sex:choice?String(choice-1):''},'*')
  records=live.filter(r=>!choice||r[0]===choice-1)
  fixedRanks=records[0].slice(1).map((_,i)=>unitRanks(records.map(r=>r[i+1])))
  spendingGroups=[[],[]]
  records.forEach((r,i)=>spendingGroups[Number(r[1]>0)].push(i))
  el('population').textContent=fmt(records.length)+' estudiantes · '+['Todos ('+fmt(live.filter(r=>r[0]===null).length)+' sin sexo declarado)','Hombres','Mujeres'][choice]
  el('bands').innerHTML=amounts.map((label,i)=>{
    const subset=records.filter(r=>r[1]===i)
    const cases=subset.filter(r=>r[4]>0).length
    const rate=100*cases/subset.length
    return `<div class="row"><span>${label}</span><div class="track"><div style="width:${rate}%"></div></div><b>${fmt(rate,1)} %</b><em>${fmt(cases)} de ${fmt(subset.length)}</em></div>`
  }).join('')
  ;({data,correlations,contrasts}=cohorts[choice])
  updateScores()
  render()
}
el('balance').oninput=updateScores
el('equal').onclick=()=>{controls.forEach(c=>c.value=5);updateScores()}
document.querySelectorAll('input[name=sex]').forEach(r=>r.onchange=selectCohort)
selectCohort()
