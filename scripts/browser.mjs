import {chromium} from '../work/qa/node_modules/playwright-core/index.mjs';
import binary from '../work/qa/node_modules/@sparticuz/chromium/build/index.js';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict'
import fs from 'node:fs'
binary.setGraphicsMode=false
const bin=await binary.executablePath()
const browser=await chromium.launch({executablePath:bin,headless:true,args:binary.args})
try{
let tests=[]
for(let [width,height] of [[1360,980],[390,844]]){
 const context=await browser.newContext({viewport:{width,height},offline:true})
 let page=await context.newPage()
 const errs=[]
 page.on('pageerror',x=>errs.push(x.message))
 await page.goto(pathToFileURL(process.cwd()+'/FAILURE_GALLERY.html').href+'#023')
 await page.waitForSelector('#panel svg',{timeout:8000})
 assert.match(await page.locator('#current').innerText(),/023/)
 assert.equal(await page.locator('#rows button').count(),100)
 await page.screenshot({path:'work/gallery-'+width+'.png'})
 let result=await page.evaluate(()=>{
    let issues=[]
    for(let i=0;i<100;i++){
       show(i)
       let s=document.querySelector('article svg')
       if(!s||!s.querySelector('.itemA')||D[i].parts.length>1&&!s.querySelector('.itemB'))issues.push([i+1,'invisible item'])
       if(document.documentElement.scrollWidth>innerWidth)issues.push([i+1,'width'])
       if(s.innerHTML.match(/NaN|Infinity/))issues.push([i+1,'invalid'])
    }
    show(0);return issues
 })
 await page.locator('#next').click();assert.match(await page.locator('#current').innerText(),/002/)
 await page.locator('#kind').selectOption('Verified geometric repair')
 let hits=await page.locator('#rows button').count()
 assert(hits>0);await page.locator('#find').fill('no-match-zzz');assert.equal(await page.locator('#rows button').count(),0)
 await page.locator('#clear').click();await page.locator('button[data-i="85"]').click();assert.match(await page.locator('#current').innerText(),/086/)
 await page.locator('#rule').selectOption('shorting_items');assert.equal(await page.locator('#rows button').count(),9)
 console.log(width,result,errs,hits);tests.push({width,height,issues:result,errors:errs,verified:hits})
 await context.close()
}
fs.writeFileSync('evidence/browser.json',JSON.stringify(tests,null,2))
}finally{await browser.close()}
