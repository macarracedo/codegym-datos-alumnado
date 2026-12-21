// La portada mantiene la misma muestra para calidad de vida y riesgo de juego.
export function overview(sample, indicators, spearman) {
  const pos = name => indicators.findIndex(([key]) => key === name)
  const quality = pos('CALIDAD_VIDA')
  const spend = indicators.length // primer código de agrupación: GASTO_LOOTBOX
  const risk = indicators.flatMap(([key], i) => key === 'JUEGO_PROBLEMÁTICO' ? [i] : [])
  const dimensions = [
    ['BIENESTAR_PSICOLÓGICO','Cómo se siente'],
    ['VIDA_FAMILIAR','Relación con la familia'],
    ['ENTORNO_ESCOLAR','Experiencia en el centro'],
    ['BIENESTAR_FÍSICO','Energía y actividad'],
    ['APOYO_SOCIAL','Apoyo de amistades']
  ]
  const fields = [quality, spend, ...risk, ...dimensions.map(([key]) => pos(key))]
  const rows = sample.filter(row => fields.every(i => row[i] != null))
  const fmt = (n,d=0) => n.toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:true})
  const mean = (subset,i) => fmt(subset.reduce((s,row)=>s+row[i],0)/subset.length,2)
  const areas = dimensions.map(([key,hint]) => {
    const i = pos(key)
    return {name:indicators[i][1],hint,score:mean(rows,i),
      rho:spearman(rows.map(row=>[row[quality],row[i]]))}
  }).sort((a,b)=>b.rho-a.rho)
  const summarize = subset => {
    const cases = subset.filter(row=>risk.some(i=>row[i])).length
    return {n:subset.length,score:mean(subset,quality),cases,rate:100*cases/subset.length}
  }
  const none = summarize(rows.filter(row=>row[spend]===0))
  const paid = summarize(rows.filter(row=>row[spend]>0))
  const levels = ['Sin gasto','Menos de 10 $','11 a 30 $','31 a 50 $','Más de 50 $']
  const bands = levels.map((label,i)=>({label,...summarize(rows.filter(row=>row[spend]===i))}))
  return `<div class="overview">
    <section class="summary">
      <h2>Calidad de vida media</h2>
      <div class="big">${mean(rows,quality)} <span>/ 10</span></div>
      <p>Nota original de la encuesta · ${fmt(rows.length)} estudiantes</p>
      <p class="note">Una puntuación más alta indica mejor calidad de vida. Los ajustes del panel avanzado no cambian esta nota.</p>
    </section>
    <section>
      <h2>1 · ¿Qué áreas se evalúan?</h2>
      <p class="note">Cinco áreas de KIDSCREEN-27 · Medias sobre 10</p>
      ${areas.map(a=>`<div class="area"><div>${a.name}<em>${a.hint}</em></div><b>${a.score}</b></div>`).join('')}
    </section>
    <section>
      <h2>2 · ¿Qué áreas se relacionan más con la nota?</h2>
      ${areas.map(a=>`<div class="relation"><span>${a.name}</span><div class="track"><div style="width:${100*a.rho}%"></div></div><b>${fmt(a.rho,2)}</b></div>`).join('')}
      <p class="note">Cuanto más cerca de 1, más tienden a subir juntas ambas notas. El diccionario no especifica cuánto pesa cada área en la nota final.</p>
    </section>
    <section class="risk">
      <h2>3 · ¿Qué cambia al gastar en cajas de botín?</h2>
      <div class="comparison"><div>
        <table><thead><tr><th>Indicador</th><th>Sin gasto</th><th>Con gasto</th></tr></thead>
        <tbody><tr><th>Estudiantes</th><td>${fmt(none.n)}</td><td>${fmt(paid.n)}</td></tr>
        <tr><th>Calidad de vida / 10</th><td>${none.score}</td><td>${paid.score}</td></tr>
        <tr><th>Riesgo de juego</th><td>${fmt(none.rate,1)} %</td><td>${fmt(paid.rate,1)} %</td></tr></tbody></table>
        <p><b>La calidad de vida media es similar.</b> El riesgo de juego aparece con más frecuencia entre quienes gastan.</p>
      </div><div>
        <b>Riesgo bajo o moderado según el gasto</b>
        ${bands.map(b=>`<div class="band"><span>${b.label}</span><div class="track"><div style="width:${b.rate}%"></div></div><b>${fmt(b.rate,1)} %</b><em>${fmt(b.cases)} de ${fmt(b.n)}</em></div>`).join('')}
      </div></div>
      <p class="note">El cribado de juego (PGSI) detecta señales de riesgo. No es un diagnóstico. Solo ${bands.at(-1).n} estudiantes declararon gastar más de 50 $. La comparación no demuestra que gastar cause el riesgo.</p>
    </section>
  </div>`
}
