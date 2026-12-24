import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const browser = await chromium.launch({channel:'chrome'})
try {
 const page = await browser.newPage({viewport:{width:1100,height:760}})
 page.setDefaultTimeout(5000)
 const base='http://127.0.0.1:8000'
 assert.equal((await page.request.get(base+'/me')).status(),401)
 let loggedOut=false
 await page.route('**/*', async route=>{
   const req=route.request(), path=new URL(req.url()).pathname
   if(path==='/login') return route.fulfill({json:{access_token:'fake'}})
   if(['/me','/chat','/logout'].includes(path)) {
     assert.equal(req.headers().authorization,'Bearer fake')
     if(path==='/logout'){loggedOut=true;return route.fulfill({status:204})}
     return route.fulfill({json:path==='/me'?{role:'employee'}:{answer:'Test [GEN-01] [GEN-02] [GEN-01]'}})
   }
   await route.continue()
 })
 await page.goto(base+'/app/')
 await page.getByText('dayglintRAG').waitFor()
 await page.screenshot({path:'/private/tmp/dayglint-login.png'})
 await page.getByLabel('Work email').fill('test@example.invalid')
 await page.getByLabel('Password').fill('fake')
 await page.getByText('AUTHENTICATE',{exact:true}).click()
 await page.getByText('Role: Employee').waitFor()
 await page.getByText('When is the winter recharge?').click()
 await page.getByLabel('Send question').click()
 await page.getByText('Sources: GEN-01, GEN-02').waitFor()
 await page.setViewportSize({width:390,height:720})
 await page.screenshot({path:'/private/tmp/dayglint-chat.png'})
 await page.getByLabel('Sign out').click()
 await page.getByText('dayglintRAG').waitFor()
 assert.ok(loggedOut)
 console.log('Login, role, chat, citations and logout passed')
} finally {await browser.close()}
