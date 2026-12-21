const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const out=process.argv[2]||require('node:os').tmpdir()
;(async()=>{
 const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'msedge'})
 try{
 const page=await browser.newPage({viewport:{width:1440,height:960}})
 page.setDefaultTimeout(5000)
 const errors=[]
 page.on('pageerror',err=>{errors.push(err.message);console.error(err)})
 const snap=name=>page.screenshot({path:path.join(out,name+'.png'),fullPage:true})
 await page.goto(pathToFileURL(path.resolve('index.html')).href)
 await page.waitForSelector('#comparison .bar',{timeout:5000})
 await snap('main')
 assert.equal(await page.locator('#x option').count(),179)
 const text=await page.textContent('#comparison')
 assert.match(text,/67 de 1.206/)
 assert.match(text,/108 de 6.980/)
 async function go(hash){
   await page.click('#open')
   await page.click('nav a[href="#'+hash+'"]')
   await page.waitForFunction(h=>page===h,hash)
 }
 assert.equal(await page.evaluate(()=>Object.values(vars).every(v=>rows.every(r=>{
  const n=r[v.i]
  return !Number.isFinite(n)||!v.options||Object.hasOwn(v.options,n)
 }))),true)
 assert.ok(await page.evaluate(()=>Object.keys(vars).every(key=>{
   const levels=choices(key)
   const [first]=levels[0]
   const config=key==='SEXO'?['CURSO','2',key,String(first)]:['SEXO','1',key,vars[key].options?String(first):'mean']
   const pair=compare(rows,config)
   return pair&&pair.groups.every(g=>Number.isFinite(g.score)&&g.width>=0&&g.width<=100.001)
 })))
 await page.click('#snapshot button')
 assert.equal(await page.inputValue('#y'),'CALIDAD_VIDA')
 await go('06')
 assert.match(await page.textContent('#study'),/748/)
 assert.match(await page.textContent('#comparison'),/748 de 3.100/)
 await snap('study')
 await go('08')
 assert.match(await page.textContent('#study'),/11,68/)
 await page.click('#make')
 await page.waitForSelector('#poster svg')
 await snap('poster')
 for(const type of ['svg','png']){
  const [file]=await Promise.all([page.waitForEvent('download',{timeout:5000}),page.click('#'+type)])
  await file.saveAs(path.join(out,'example.'+type))
 }
 if(process.argv.includes('--export')){
   for(const [id,index] of [['06',1],['07',3],['08',4]]){
     await page.selectOption('#preset',String(index))
     const svg=await page.evaluate(()=>posterSVG)
     require('node:fs').writeFileSync('resultados/infografias/'+id+'.svg',svg+'\n')
   }
 }
 await page.click('#edit')
 await page.waitForFunction(()=>page==='perfiles')
 assert.equal(await page.inputValue('#y'),'PORNO_02')
 await go('07')
 await page.frameLocator('#loot').locator('#matrix td').first().waitFor({timeout:8000})
 assert.equal(await page.frameLocator('#loot').locator('#suite').isVisible(),false)
 await page.frameLocator('#loot').getByText('Mujeres',{exact:true}).first().click()
 await go('analisis')
 assert.equal(await page.inputValue('#sex'),'1')
 assert.equal(await page.inputValue('#x'),'GASTO_LOOTBOX')
 await page.click('#reset')
 await go('perfiles')
 await page.selectOption('#course','0')
 assert.equal(await page.locator('#graphs').isVisible(),false)
 await page.click('#reset')
 await page.click('#builder summary')
 await page.fill('#searchX','AGRESIÓN_BULLYING')
 await page.selectOption('#x','AGRESIÓN_BULLYING')
 await page.selectOption('#y','CALIDAD_VIDA')
 await page.selectOption('#sex','1')
 assert.ok((await page.textContent('#comparison')).includes('n ='))
 await page.setViewportSize({width:390,height:844})
 await snap('mobile')
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390)
 assert.deepEqual(errors,[])
 console.log('OK')
 } finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
