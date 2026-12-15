import {chromium} from '../../work/qa/node_modules/playwright-core/index.mjs'
import binary from '../../work/qa/node_modules/@sparticuz/chromium/build/index.js'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import fs from 'node:fs'
binary.setGraphicsMode=false
const bin=await binary.executablePath()
const browser=await chromium.launch({executablePath:bin,headless:true,args:binary.args})
const report=[]
try{
 for(let [width,height] of [[1380,1200],[390,844]]){
  const context=await browser.newContext({viewport:{width,height},offline:true})
  const page=await context.newPage(),errors=[]
  page.on('pageerror',x=>errors.push(x.message))
  await page.goto(pathToFileURL(process.cwd()+'/phase-0b/MOVEMENT_HEATMAPS.html').href+'#10')
  await page.waitForSelector('#plot svg',{timeout:10000})
  assert.equal(await page.locator('#board').inputValue(),'9')
  assert.equal(await page.locator('#rows button').count(),14)
  await page.locator('#next').click()
  assert.equal(await page.locator('#board').inputValue(),'10')
  await page.locator('#prev').click()
  const checked=await page.evaluate(()=>{
    let n=0;
    for(let k=0;k<14;k++){
      draw(k)
      if(document.documentElement.scrollWidth>innerWidth)throw new Error('Overflow '+k)
      for (let b of $('buttons').children) {
        b.click()
        if(!b.classList.contains('on'))throw new Error('button mismatch')
      }
      for(let elem of document.querySelectorAll('#plot text')){
        const b=elem.getBBox()
        if(!elem.hasAttribute('transform')&&(b.x<0||b.x+b.width>1232))throw new Error('Truncated label '+elem.textContent)
      }
      for(let c of [[-20,-20],[20,20],[0,0],[4,3],[-1,-2]]){
        for(let X of [83,691]){
          const el=plot.querySelector('svg')
          const p=new DOMPoint(X+246+c[0]*12,396-c[1]*12).matrixTransform(el.getScreenCTM())
          el.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:p.x,clientY:p.y}))
          if($('x').value!=c[0]||$('y').value!=c[1])throw new Error('axis mismatch')
          n++
        }
      }
    }
    draw(13);cell(0,-18);
    if (!$('sensitive').open||!$('aux').querySelector('svg')||!$('alternate').innerText.includes('verified local improvement')||!$('note').innerText.includes('changed')) throw new Error('Alternate reference missing')
    draw(9);cell(12,10);return n;
  })
  assert.match(await page.locator('#move').innerText(),/A17 A42 A91/)
  assert.match(await page.locator('#reward').innerText(),/0 0 0 0 0/)
  await page.screenshot({path:'work/phase0b-'+width+'.png'})
  assert.deepEqual(errors,[])
  report.push({width,height,boards:14,cell_probes:checked,errors})
  await context.close()
 }
 fs.writeFileSync('phase-0b/data/browser.json',JSON.stringify(report,null,1)+'\n')
 console.log(report)
}finally{await browser.close()}
