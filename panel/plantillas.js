'use strict'
const presets=[
  ['Agresión escolar y apuestas en línea','AGRESIÓN_BULLYING',1,'JUEGO_ONLINE',3],
  ['06 · Victimización escolar y ciberacoso','VICTIMIZACIÓN_BULLYING',1,'VICTIMIZACIÓN_CYBERBULLYING',1],
  ['06 · Victimización escolar y calidad de vida','VICTIMIZACIÓN_BULLYING',1,'CALIDAD_VIDA','mean'],
  ['07 · Gasto en cajas y riesgo de juego','GASTO_LOOTBOX','positive','JUEGO_PROBLEMÁTICO','positive'],
  ['08 · Educación en el centro y edad del primer contacto','EDU_SEXUAL_01',1,'PORNO_02','mean'],
  ['08 · Educación en el centro y demanda de formación','EDU_SEXUAL_01',1,'EDU_SEXUAL_02',1],
  ['Satisfacción vital por sexo','SEXO',0,'NIVELES_SATISFACCIÓN','1|2|3'],
  ['Satisfacción vital y apuestas en línea','NIVELES_SATISFACCIÓN','1|2|3','JUEGO_ONLINE',3],
  ['06 · Calidad de vida según el tipo de acoso', 'SOLAPAMIENTO', '0|1|2|3', 'CALIDAD_VIDA', 'mean'],
  ['06 · Perfiles de acoso presencial y en línea','PERFILES_BULLYING','1|2|3|4','PERFILES_CYBERBULLYING','1|2|3|4'],
  ['06 · Victimización por curso','CURSO','0|1|2|3|4|5|6|8','SOLAPAMIENTO','1|2|3'],
  ['06 · Victimización por sexo','SEXO',0,'SOLAPAMIENTO','1|2|3'],
  ['07 · Riesgo de juego por tramo de gasto en cajas','GASTO_LOOTBOX','0|1|2|3|4','JUEGO_PROBLEMÁTICO','positive'],
  ['07 · Micropagos y riesgo de juego','MICROPAGOS','0|1|2|3|4','JUEGO_PROBLEMÁTICO','positive'],
  ['07 · Cajas gratuitas y calidad de vida','FREE_LOOTBOX',1,'CALIDAD_VIDA','mean'],
  ['07 · Cajas y uso problemático de redes','GASTO_LOOTBOX','positive','SOCIAL_MEDIA_DISORDER',1],
  ['07 · Redes y apoyo social','SOCIAL_MEDIA_DISORDER',1,'APOYO_SOCIAL','mean'],
  ['07 · Redes y malestar emocional','SOCIAL_MEDIA_DISORDER',1,'MALESTAR_EMOCIONAL',1],
  ['07 · Apuestas en línea y vida familiar','JUEGO_ONLINE','0|1|2|3','VIDA_FAMILIAR','mean'],
  ['07 · Apuestas presenciales y bienestar','JUEGO_PRESENCIAL','0|1|2|3','CALIDAD_VIDA','mean'],
  ['08 · Formación recibida por etapa','NIVEL_EDUCATIVO','0|1|2|3','EDU_SEXUAL_01',1],
  ['08 · Conversación en casa y primer contacto','EDU_SEXUAL_03','0|1|2','PORNO_02','mean'],
  ['08 · Trato percibido por sexo','SEXO',0,'PORNO_TRATO','0|1|2'],
  ['08 · Primer contacto por etapa','NIVEL_EDUCATIVO','0|1|2|3','PORNO_04','0|1|2'],
  ['Bienestar físico por sexo · Distribución por tramos','SEXO',0,'BIENESTAR_FÍSICO','bands'],
  ['08 · Formación en el centro y conversación en casa','EDU_SEXUAL_01',1,'EDU_SEXUAL_03','0|1|2']
]

function fillCatalog(){
  const select=$('preset')
  select.replaceChildren()
  const grouped={'General':'Perfiles y satisfacción','06':'06 · Acoso y ciberacoso','07':'07 · Cajas y apuestas','08':'08 · Educación afectivo-sexual'}
  for(const key of ['General','06','07','08']){
    const group=document.createElement('optgroup')
    group.label=grouped[key]
    presets.forEach(([label],i)=>{
      if((label.match(/^0[678]/)?.[0]||'General')===key)group.append(new Option(label,i))
    })
    select.append(group)
  }
  select.add(new Option('Cruce personalizado','custom'))
}

function showLibrary(){
  const cards=[
    ['06','Acoso y ciberacoso','resultados/06_acoso/index.html'],
    ['07','Cajas y apuestas','panel/07/index.html'],
    ['08','Educación afectivo-sexual','resultados/08_educacion/index.html']
  ]
  $('gallery').innerHTML=cards.map(([id,label,link])=>{
    const buttons=presets.map(([name],i)=>name.startsWith(id+' · ')?
      '<button data-preset="'+i+'">'+escapeText(name.slice(5))+'</button>':'').join('')
    return '<details><summary>'+id+' · '+label+'</summary><div>'+buttons+
      '<a href="'+link+'" target="_blank" rel="noopener">Ver estudio ↗</a> <a download href="resultados/infografias/'+id+'.svg">SVG general ↓</a></div></details>'
  }).join('')
  $('gallery').onclick=event=>{
    const button=event.target.closest('button[data-preset]')
    if(!button)return
    choose(+button.dataset.preset)
    render()
    button.closest('details').open=false
    $('previewCard').scrollIntoView({block:'start'})
  }
}
