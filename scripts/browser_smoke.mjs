import assert from "node:assert/strict";
import {writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {withBrowser} from "./browser_session.mjs";

await withBrowser(async ({command, evaluate, until}) => {
  await command("Page.navigate",{url:"http://127.0.0.1:8876/register"});
  await until("document.querySelector('#cycle')?.value === 'demo-01'");
  await evaluate("document.querySelector('#key').value="+JSON.stringify(process.env.HALLMATCH_OPERATOR_KEY)+";document.querySelector('#unlock').click()");
  const {root} = await command("DOM.getDocument");
  const {nodeId} = await command("DOM.querySelector",{nodeId:root.nodeId,selector:"#csv"});
  await command("DOM.setFileInputFiles",{nodeId,files:[resolve("data/synthetic/applicants.csv")]});
  await until("document.querySelector('#intake').textContent.includes('7 synthetic applicants')");
  await evaluate("document.querySelector('#ladies-rooms').value=2; document.querySelector('#run').click()");
  await until("document.querySelectorAll('#decisions tr').length === 7");
  assert.match(await evaluate("document.querySelector('#snapshot').textContent"), /Ladies’ 2 × 2/);
  await evaluate("document.querySelector('#source').value='SYN-002'; document.querySelector('#source').dispatchEvent(new Event('change')); document.querySelector('#target').value='SYN-004'; document.querySelector('#reason').value='Synthetic browser review'; document.querySelector('#apply').click()");
  await until("document.querySelector('#events').textContent.includes('Synthetic browser review')");
  await command("Page.reload");
  await until("document.querySelector('#unlock')");
  await evaluate("document.querySelector('#key').value="+JSON.stringify(process.env.HALLMATCH_OPERATOR_KEY)+";document.querySelector('#unlock').click()");
  await until("document.querySelector('#snapshot')?.textContent.includes('revision 1')");
  assert.match(await evaluate("document.querySelector('#events').textContent"), /SYN-004 waitlisted → offered/);
  await command("Emulation.setDeviceMetricsOverride",{width:390,height:844,deviceScaleFactor:1,mobile:true});
  assert.equal(await evaluate("document.documentElement.scrollWidth <= innerWidth"), true);
  if (process.argv[2]) {
    const shot = await command("Page.captureScreenshot",{format:"png"});
    await writeFile(process.argv[2],Buffer.from(shot.data,"base64"));
  }
  console.log("Browser passed: CSV upload, changed hall capacity, seven decisions, reasoned override, persistent audit on reload, mobile width.");
  console.log(await evaluate("document.querySelector('#snapshot').textContent"));
});
