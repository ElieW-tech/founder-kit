// Headless Chrome smoke test in the Linux CI environment, no live website access.
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const {resolve}=require("node:path");
const {chromium}=require("playwright-core");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||"/usr/bin/google-chrome",args:["--allow-file-access-from-files"]});
 try {
   const page=await browser.newPage({viewport:{width:1190,height:880},locale:"en-US"});
   const errors=[];
   page.on("pageerror",err=>errors.push(err.message));
   await page.route(/^https?:/,route=>{errors.push("Unexpected request");route.abort();});
   await page.goto(pathToFileURL(resolve("docs/index.html")).href);
   await page.waitForSelector("#graph svg",{timeout:5000});
   assert.match(await page.innerText("#verdict"),/3,400/);
   await page.fill('[name=budget]',"20000");
   assert.match(await page.innerText("#verdict"),/600/);
   await page.click("#reset");
   await page.screenshot({path:"/tmp/calculator.png"});
   await page.click("#language");
   assert.match(await page.innerText("#verdict"),/Не хватает/);
   for(const btn of await page.locator("#models button").all()){
      // Buttons are redrawn on each change. Locator indices remain stable.
      await btn.click();
      assert.equal(await page.locator("#graph circle").count(),13);
   }
   await page.fill("#answers","1,2,3,4\n2,3,4,5\nbad");
   assert.match(await page.innerText("#counts"),/Принято 2 · Исключено 1/);
   assert.equal(await page.locator("#priceGraph polyline").count(),4);
   const pending=page.waitForEvent("download",{timeout:5000});
   await page.click("#json");
   const download=await pending;
   await download.saveAs("/tmp/web-numbers.json");
   await page.fill('[name=price]',"-5");
   assert.equal(await page.isDisabled("#json"),true);
   await page.click("#reset");
   for(const width of [375,768,860,1280]){
     await page.setViewportSize({width,height:810});
     assert(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1),String(width));
   }
   await page.setViewportSize({width:1090,height:802});
   await page.goto(pathToFileURL("/tmp/founder-report.html").href);
   assert.equal(await page.locator("svg").count(),2);
   await page.screenshot({path:"/tmp/preview.png"});
   await page.goto(pathToFileURL(resolve("downloads/founder-calculator.html")).href);
   await page.waitForSelector("#graph circle",{timeout:5000});
   assert.match(await page.innerText("#verdict"),/3,400/);
   await page.click("#language");
   assert.match(await page.innerText("#verdict"),/Не хватает/);
   assert.deepEqual(errors,[]);
   if(process.env.CHECK_PAGES==="1"){
     const live=await browser.newPage({locale:"en-US"});
     const response=await live.goto("https://eliew-tech.github.io/founder-kit/");
     assert.equal(response.status(),200);
     await live.waitForSelector("#graph circle",{timeout:12000});
     assert.match(await live.innerText("#verdict"),/3,400/);
     await live.click("#language");
     assert.match(await live.innerText("#verdict"),/Не хватает/);
     console.log("Live Pages checked in English and Russian");
   }
 } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
