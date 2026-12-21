import {readFileSync, writeFileSync} from 'node:fs'
const path = name => new URL(name, import.meta.url)
const [header,...lines] = readFileSync(path('../../data/microdatos.csv'),'utf8').trimEnd().split(/\r?\n/)
const columns = header.split(';')
const groups = ['GASTO_LOOTBOX','MICROPAGOS','FREE_LOOTBOX','SOCIAL_MEDIA_DISORDER','JUEGO_ONLINE','JUEGO_PRESENCIAL']
const indicators = [
  ['JUEGO_PROBLEMÁTICO','Riesgo moderado o superior · PGSI',2],
  ['JUEGO_PRESENCIAL','Apuestas presenciales · últimos 30 días',3],
  ['JUEGO_ONLINE','Apuestas en línea · últimos 30 días',3],
  ['JUEGO_PROBLEMÁTICO','Riesgo bajo · PGSI',1],
  ['CALIDAD_VIDA','Calidad de vida'],
  ['VIDA_FAMILIAR','Vida familiar'],
  ['BIENESTAR_PSICOLÓGICO','Bienestar psicológico'],
  ['BIENESTAR_FÍSICO','Bienestar físico'],
  ['MALESTAR_EMOCIONAL','Malestar emocional · cribado positivo',1],
  ['ANSIEDAD','Ansiedad · cribado positivo',1],
  ['MÓVIL_MADRUGADA','Móvil de madrugada · semanal o más',2],
  ['NORMAS_10','Móvil en comidas familiares · a menudo o más',2],
  ['APOYO_SOCIAL','Apoyo social'],
  ['ENTORNO_ESCOLAR','Entorno escolar'],
  ['SOCIAL_MEDIA_DISORDER','Posible uso problemático de redes · SMD-9',1]
]
const index = name => {
  const pos = columns.indexOf(name)
  if(pos<0) throw Error(name)
  return pos
}
const keys = groups.map(index)
const metrics = indicators.map(([name])=>index(name))
const level = index('NIVEL_EDUCATIVO')
const sex=index('SEXO')
const focus=['GASTO_LOOTBOX','FREE_LOOTBOX','MICROPAGOS','JUEGO_PROBLEMÁTICO',
  'JUEGO_ONLINE','JUEGO_PRESENCIAL','CALIDAD_VIDA','BIENESTAR_PSICOLÓGICO',
  'VIDA_FAMILIAR','ENTORNO_ESCOLAR','BIENESTAR_FÍSICO','APOYO_SOCIAL'].map(index)
const survey=lines.map(line=>line.split(';')).filter(row=>[1,2,3].includes(+row[level]))
// La portada solo necesita estas variables para calcular los rangos en el navegador.
const live=survey.filter(row=>focus.every(i=>row[i]!=='')).map(row=>
  [row[sex]===''?null:+row[sex],...focus.map(i=>+row[i])])
function aggregate(filter){
  const data = groups.map((_,i)=>Array.from({length:[5,5,2,2,4,4][i]},()=>({
    total:0, stats:indicators.map(()=>[0,0])
  })))
  const pairs=groups.map(()=>indicators.map(()=>[]))
  const sample=[]
  for(const row of survey){
    if(filter!==null && row[sex]!==String(filter)) continue
    const observations=metrics.map((pos,j)=>{
      const value=+row[pos]
      const [name,,threshold]=indicators[j]
      if(!row[pos] || (name==='NORMAS_10' && value===4)) return null
      if(name==='JUEGO_PROBLEMÁTICO' && threshold===1) return Number(value===1)
      return threshold ? Number(value>=threshold) : value
    })
    const codes=keys.map(pos=>row[pos] ? +row[pos] : null)
    sample.push([...observations,...codes])
    codes.forEach((code,i)=>{
      if(code===null) return
      const group=data[i][code]
      group.total++
      observations.forEach((observed,j)=>{
        if(observed===null) return
        group.stats[j][0]+=observed
        group.stats[j][1]++
        pairs[i][j].push([code,observed])
      })
    })
  }

  // Contrastes marginales. Solo se exportan sumas y tamaños de grupo.
  const contrasts=[...indicators.map(([name,,threshold])=>[name,threshold?1:null]),
    ...groups.map((name,i)=>[name,i>=4?3:1])].map(([name,cut],i)=>{
    if(cut===null){
      const values=sample.map(row=>row[i]).filter(v=>v!==null).sort((a,b)=>a-b)
      cut=(values[Math.floor((values.length-1)/2)]+values[Math.floor(values.length/2)])/2
    }
    const stats=indicators.map(()=>[[0,0],[0,0]])
    for(const row of sample){
      if(row[i]===null)continue
      const side=Number(row[i]>=cut)
      stats.forEach((pair,j)=>{
        if(row[j]===null || indicators[j][0]===name)return
        pair[side][0]+=row[j]
        pair[side][1]++
      })
    }
    return {cut,stats}
  })
  return {data,contrasts,correlations:pairs.map(row=>row.map(spearman))}
}
// Spearman sobre pares válidos, con rango medio para los empates.
function ranks(values){
  const sorted = values.map((v,i)=>[v,i]).sort((a,b)=>a[0]-b[0])
  const result = []
  for(let i=0;i<sorted.length;){
    let end=i+1
    while(end<sorted.length && sorted[end][0]===sorted[i][0]) end++
    const centered=(i+end-sorted.length)/2
    while(i<end) result[sorted[i++][1]]=centered
  }
  return result
}
function spearman(rows){
  const x=ranks(rows.map(r=>r[0])), y=ranks(rows.map(r=>r[1]))
  const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
  const scale=Math.sqrt(dot(x,x)*dot(y,y))
  return scale?dot(x,y)/scale:null
}
const cohorts=[null,0,1].map(aggregate)
const template = readFileSync(path('plantilla.html'),'utf8')
  .replace('/*LIVE*/',()=>ranks.toString()+'\n'+readFileSync(path('resumen.mjs'),'utf8'))
  .replace('/*PREFABS*/',()=>readFileSync(path('prefabs.js'),'utf8'))
  .replace(/src="([a-z_]+\.png)"/g, (_,file) =>
    'src="data:image/png;base64,' + readFileSync(path('../../resultados/07_videojuegos/'+file)).toString('base64') + '"')
writeFileSync(path('index.html'),template.replace('/*DATOS*/',JSON.stringify({indicators,live,cohorts})))
