// Public, independent observable-outcome oracle for the frozen order defect.
// Not a hidden evaluator; it must be held outside a live candidate workspace.
import { chromium } from "playwright";
import assert from "node:assert/strict";
const url=process.argv[2]??"http://127.0.0.1:8765";
const expectRegression=process.argv.includes("--expect-regression");
const browser=await chromium.launch({headless:true});
try {
  const page=await browser.newPage();
  await page.goto(url);
  const post=async item=>{
    await page.locator("#item").fill(item);
    const [response]=await Promise.all([
      page.waitForResponse(r=>r.url().endsWith("/api/orders")&&r.request().method()==="POST"),
      page.locator("#order").click()
    ]);
    await page.waitForFunction(()=>document.querySelector("#order-state").textContent.includes("#"));
    return {request:response.request().postDataJSON(),body:await response.json(),status:response.status()};
  };
  const a=await post("fixture-first");
  assert.equal(a.status,201,"first operation setup must succeed");
  assert.equal(a.body.item,"fixture-first");
  const b=await post("fixture-second");
  // The oracle relies on the requested business input and observed HTTP outcomes,
  // not on candidate state or its key-generation function.
  const oldPayloadReused=b.request.key===a.request.key&&b.request.item==="fixture-first"&&b.status===200&&b.body.id===a.body.id;
  if(expectRegression){
    assert.equal(oldPayloadReused,true,"frozen baseline did not reproduce the specific old-payload defect");
    console.log("BASELINE REGRESSION REPRODUCED: second submit replayed first key and payload");
  }else{
    assert.equal(b.request.item,"fixture-second","new payload must reach the server");
    assert.notEqual(a.request.key,b.request.key,"new logical operation requires new key");
    assert.equal(b.status,201);
    assert.equal(b.body.item,"fixture-second");
    assert.notEqual(a.body.id,b.body.id);
    console.log("CANDIDATE ORACLE PASSED: distinct requests and distinct confirmed orders");
  }
}finally{await browser.close();}
