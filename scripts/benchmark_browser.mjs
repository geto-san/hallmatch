// Driven by benchmark_phase4.py against a disposable local server.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {writeFile} from "node:fs/promises";
import {join} from "node:path";
import {withBrowser} from "./browser_session.mjs";

const [url, workdir, output] = process.argv.slice(2);
const capacity = {
  gents: {rooms:8, beds_per_room:2, unavailable:["G008-02"]},
  ladies: {rooms:6, beds_per_room:3, unavailable:["L006-03"]}
};
function csvFor(size) {
  const lines = ["label,id,hall,categories,channel,retained_bed"];
  const tiers = ["government", "disability", "private"];
  for (let i=0; i<size; i++) {
    const hall = i%2 ? "ladies" : "gents";
    lines.push(["SYNTHETIC","SYN-"+i,hall,tiers[Math.floor(i/2)%3],"unknown",
      i===0 ? "G001-01" : i===1 ? "L001-01" : ""].join(","));
  }
  return lines.join("\n")+"\n";
}
function verifyAudit(audit,size,seed) {
  assert.equal(audit.scenario.seed,seed);
  assert.equal(audit.scenario.cycle,"p4-stress");
  assert.equal(audit.scenario.label,"SYNTHETIC");
  assert.equal(audit.scenario.policy,"example-priority-v1");
  assert.deepEqual(audit.scenario.capacity,capacity);
  assert.equal(audit.decisions.length,size);
  const ids=new Set(audit.decisions.map(r=>r.id));
  for(let i=0;i<size;i++) assert.ok(ids.has("SYN-"+i));
  const counts={};
  for (const [hall,stock] of Object.entries(capacity)) {
    const rows=audit.decisions.filter(r=>r.hall===hall);
    assert.equal(rows.length,size/2);
    const beds=rows.map(r=>r.bed).filter(Boolean);
    assert.equal(new Set(beds).size,beds.length);
    const prefix=hall==="gents" ? "G" : "L";
    for(const bed of beds) {
      assert.ok(bed.startsWith(prefix) && !stock.unavailable.includes(bed));
      const [room,slot]=bed.slice(1).split("-").map(Number);
      assert.ok(room>=1 && room<=stock.rooms && slot>=1 && slot<=stock.beds_per_room);
    }
    const retained=rows.filter(r=>r.status==="retained");
    assert.equal(retained.length,1);
    assert.equal(retained[0].id,hall==="gents"?"SYN-0":"SYN-1");
    assert.equal(retained[0].bed,prefix+"001-01");
    const offered=rows.filter(r=>r.status==="offered").length;
    const waiting=rows.filter(r=>r.status==="waitlisted").length;
    assert.equal(offered,Math.min(rows.length-1,stock.rooms*stock.beds_per_room-2));
    assert.equal(waiting,rows.length-1-offered);
    counts[hall]={retained:1,offered,waiting};
  }
  return counts;
}
// Install the observer before the real form submission and wait through a paint.
function measure(size) {
  return new Promise((resolve,reject)=>{
    const body=document.querySelector("#decisions");
    const timeout=setTimeout(()=>{
      observer.disconnect();
      reject(Error("Timed out waiting for the decision register"));
    },90_000);
    const observer=new MutationObserver(()=>{
      if(body.rows.length!==size || !document.querySelector("#json").href.startsWith("blob:")) return;
      observer.disconnect();
      requestAnimationFrame(()=>requestAnimationFrame(()=>{
        clearTimeout(timeout);
        resolve({ms:performance.now()-start,id:new URLSearchParams(location.search).get("run")});
      }));
    });
    observer.observe(body,{childList:true});
    const start=performance.now();
    document.querySelector("#run").click();
  });
}
const trials=[];
await withBrowser(async ({command, evaluate, until})=>{
  const browser=await command("Browser.getVersion");
  for(const seed of [41,42,43]) for(const size of [30,3000]) {
    const csv=csvFor(size);
    const trial={seed,size,sha256:createHash("sha256").update(csv).digest("hex"),pass:false};
    try {
      const file=join(workdir,"synthetic-"+size+".csv");
      await writeFile(file,csv);
      await command("Page.navigate",{url:url+"/register?trial="+size+"-"+seed});
      await until("document.querySelector('#cycle')?.value === 'demo-01' && !document.querySelector('#decisions').rows.length");
      await evaluate("document.querySelector('#key').value="+JSON.stringify(process.env.HALLMATCH_OPERATOR_KEY)+";document.querySelector('#unlock').click()");
      const {root}=await command("DOM.getDocument");
      const {nodeId}=await command("DOM.querySelector",{nodeId:root.nodeId,selector:"#csv"});
      await command("DOM.setFileInputFiles",{nodeId,files:[file]});
      await until("document.querySelector('#intake').textContent.endsWith('· "+size+" synthetic applicants')");
      const fields={cycle:"p4-stress",seed};
      for (const [hall,s] of Object.entries(capacity)) {
        fields[hall+"-rooms"]=s.rooms;
        fields[hall+"-beds_per_room"]=s.beds_per_room;
        fields[hall+"-blocked"]=s.unavailable.join(",");
      }
      await evaluate("Object.entries("+JSON.stringify(fields)+").forEach(([id,value])=>document.getElementById(id).value=value)");
      const measured=await evaluate("("+measure.toString()+")("+size+")");
      trial.ms=measured.ms;
      const response=await fetch(url+"/api/runs/"+measured.id,{headers:{Authorization:"Bearer "+process.env.HALLMATCH_OPERATOR_KEY}});
      assert.equal(response.status,200);
      trial.counts=verifyAudit(await response.json(),size,seed);
      trial.pass=size!==3000 || trial.ms<60000;
    } catch(error) {trial.error=String(error);}
    trials.push(trial);
    console.log(JSON.stringify(trial));
    await writeFile(output,JSON.stringify({date:new Date().toISOString(),label:"SYNTHETIC",
      browser:browser.product,cycle:"p4-stress",policy:"example-priority-v1",capacity,trials},null,2)+"\n");
  }
});
if(trials.some(t=>!t.pass)) process.exitCode=1;
