import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=swiftshader']});
const page=await browser.newPage({viewport:{width:1940,height:1120}});
page.on('pageerror',e=>console.error(e));
await page.goto('file://'+process.cwd()+'/scene/environment/index.html',{waitUntil:'networkidle'});
await page.waitForTimeout(5000);await mkdir('out',{recursive:true});
for(let i=0;i<await page.locator('figure').count();i++)await page.locator('figure').nth(i).screenshot({path:`out/environment-${String(i+1).padStart(2,'0')}.png`});
await browser.close();