"use strict";
const el = id => document.getElementById(id);
const halls = {gents: "Gents’ hall", ladies: "Ladies’ hall"};
const statuses = {submitted:"Application submitted", offered:"Bed offered", accepted:"Offer accepted",
  occupied:"Checked in", retained:"Continuing resident", waitlisted:"On the waiting list",
  departed:"Checked out", declined:"Offer declined", forfeited:"Offer forfeited", review:"Under review",closed:"Intake closed"};
const actions = {"retain":"Confirm retained bed","check-in":"Register residence","check-out":"Check out",
  override:"Reassign offer",forfeit:"Confirm forfeiture"};
let hall,feeLabel;
let key = "", current = null, selected = null, requestNumber = 0;
function node(tag,text) {
  const item = document.createElement(tag);
  item.textContent = text;
  return item;
}
function notify(message) { el("notice").textContent = message; }
async function api(path="",method="GET",body,headers={}) {
  const options = {method,headers:{...headers},cache:"no-store"};
  if (current && /\/(capacity|publish|actions|import|close)$/.test(path)) options.headers["X-Desk-Revision"]=String(current.revision);
  if (key) options.headers.Authorization = "Bearer " + key;
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch("/api/housing"+path,options);
  const data = await response.json();
  if (!response.ok) throw Error(Array.isArray(data.detail) ?
    data.detail.map(v=>v.loc.slice(1).join(".")+" "+v.msg).join(". ") : data.detail);
  return data;
}
function listen(id,event,fn) {
  el(id).addEventListener(event,async e=>{
    e.preventDefault();
    try { await fn(e); } catch(err) { notify(err.message); }
  });
}
function selectOptions(select,choices,value) {
  select.replaceChildren(...choices.map(([id,label])=>new Option(label,id)));
  if (choices.some(([id])=>id===value)) select.value=value;
}
async function list(preferred) {
  const items=await api();
  items.sort((a,b)=>Number(a.closed)-Number(b.closed));
  el("intake-tools").hidden=!items.length;
  el("onboarding").hidden=Boolean(items.length);
  el("new-intake").hidden=items.some(i=>!i.closed);
  const select=el("desk-intake");
  selectOptions(select,items.map(i=>[i.cycle,i.cycle]),preferred||select.value);
}
function stockFields(id, data) {
  const container=el(id); container.replaceChildren();
  {
    const group=node("fieldset",""); group.append(node("legend","Room capacity"));
    const pair=node("div",""); pair.className="pair";
    for(const [field,text,max,min] of [["rooms","Rooms",999,0],["beds_per_room","Beds per room",99,1],["unavailable","Unavailable bed IDs",0,0]]){
      const label=node("label",text),input=document.createElement("input");
      input.name=hall+"-"+field;
      if(max) Object.assign(input,{type:"number",min,max,required:true,value:data[hall][field]});
      else {input.value=(data[hall].unavailable||[]).join(", ");input.placeholder="Optional, comma-separated";}
      label.append(input);pair.append(label);
    }
    group.append(pair);container.append(group);
  }
}
function getStock(form) {
  const fields=new FormData(form),capacity={};
  const h=hall; capacity[h]={
    rooms:Number(fields.get(h+"-rooms")),beds_per_room:Number(fields.get(h+"-beds_per_room")),
    unavailable:fields.get(h+"-unavailable").split(",").map(x=>x.trim()).filter(Boolean)};
  return capacity;
}
function available(row) {
  if(current.closed) return [];
  if(!current.published) return ["retain"];
  if(["occupied","retained"].includes(row.status) && !current.registrations?.[row.id]) return ["check-in","check-out"];
  return {offered:["check-in","override","forfeit"],accepted:["check-in","forfeit"],retained:["check-out"],occupied:["check-out"]}[row.status]||[];
}
function drawRoster(){
  const term=el("search").value.trim().toUpperCase();
  const rows=current.published?current.decisions:current.proposals;
  const entries=rows.filter(r=>r.id.includes(term)||(r.bed||"").includes(term));
  const body=el("roster");body.replaceChildren();
  for(const r of entries){
    const tr=body.insertRow();
    for(const value of [r.id,(current.published?"":"Proposed · ")+statuses[r.status],r.bed||"—"]) tr.insertCell().textContent=value;
    const cell=tr.insertCell();
    if(available(r).length){
      const button=node("button","Manage"); button.className="secondary";
      button.onclick=()=>{selected=r;el("action-form").hidden=false;el("action-heading").textContent=r.id;
        selectOptions(el("desk-action"),available(r).map(a=>[a,actions[a]]));
        el("reason").value="";el("retained-bed").value=r.bed||"";drawAction();el("desk-action").focus();};
      cell.append(button);
    }
  }
  el("roster-empty").textContent=entries.length?"":term?"No matching application.":"Record a student to calculate the first placement.";
}
function drawAction(){
  const a=el("desk-action").value;
  el("bed-label").hidden=a!=="retain";el("retained-bed").required=a==="retain";
  el("target-label").hidden=a!=="override";el("target").required=a==="override";
  selectOptions(el("target"),current.decisions.filter(r=>r.hall===selected.hall && r.status==="waitlisted").map(r=>[r.id,r.id]));
}
function drawRoom(){
  const h=hall,s=current.capacity[h],field=el("room-number");
  field.max=s.rooms;const room=Number(field.value),panel=el("room-beds");panel.replaceChildren();
  if(!s.rooms || room<1 || room>s.rooms || !Number.isInteger(room)){
    panel.textContent=s.rooms?"Choose a room from 1 to "+s.rooms+".":"No rooms configured in this hall.";return;
  }
  const claims=new Map((current.published?current.decisions:current.applicants.map(p=>({id:p.id,bed:p.retained_bed,status:"retained"}))).filter(r=>r.bed).map(r=>[r.bed,r]));
  for(let i=1;i<=s.beds_per_room;i++){
    const id=h[0].toUpperCase()+String(room).padStart(3,"0")+"-"+String(i).padStart(2,"0");
    const claim=claims.get(id), item=node("div",id);item.className="bed";
    item.append(node("small",claim?statuses[claim.status]+" · "+claim.id:s.unavailable.includes(id)?"Unavailable":"Vacant"));panel.append(item);
  }
}
function drawIndicators(data){
  const stock=data?.capacity[hall];
  const usable=stock ? stock.rooms*stock.beds_per_room-new Set(stock.unavailable).size : null;
  const rows=data?.decisions || [];
  const occupied=data?.published ? rows.filter(r=>["occupied","retained"].includes(r.status)).length
    : (data?.applicants||[]).filter(p=>p.retained_bed).length;
  const reserved=rows.filter(r=>["offered","accepted"].includes(r.status)).length;
  const values=[
    ["Vacant beds",usable===null ? null : usable-occupied-reserved,usable===null?"Usable and unassigned":"of "+usable+" usable beds"],
    ["Occupied beds",occupied,"Checked in or retained"],
    ["Reserved beds",reserved,"Offered or accepted"],
    ["Waiting list",rows.filter(r=>r.status==="waitlisted").length,"Awaiting a bed"]
  ];
  el("capacity-summary-live").replaceChildren(...values.map(([label,value,detail])=>{
    const box=node("article","");
    box.append(node("h2",label),node("strong",data?String(value):"—"),node("small",detail));
    return box;
  }));
}
function showPanel(name){
  for(const tab of document.querySelectorAll("[data-panel]")){
    const active=tab.dataset.panel===name;
    tab.setAttribute("aria-pressed",String(active));
    el(tab.dataset.panel+"-panel").hidden=!active;
  }
}
for(const tab of document.querySelectorAll("[data-panel]")) tab.onclick=()=>showPanel(tab.dataset.panel);
showPanel("applications");
async function desk(){
  const turn=++requestNumber,id=el("desk-intake").value;
  el("desk-data").hidden=true;current=null;selected=null;el("stage").hidden=true;
  drawIndicators(null);
  if(!id)return;
  const data=await api("/"+id);
  if(turn!==requestNumber)return;
  current=data;
  el("desk-data").hidden=false;el("action-form").hidden=true;el("stage").hidden=false;
  el("stage").textContent=data.closed?"Archived":data.published?"Offers published":"Applications open";
  el("batch").hidden=el("manage-stock").hidden=el("publish-area").hidden=data.published || data.closed;el("publish").disabled=!data.applicants.length;
  el("close-intake").hidden=Boolean(data.closed);
  stockFields("edit-stock",data.capacity);
  drawIndicators(data);
  el("history").replaceChildren(...data.events.slice().reverse().map(e=>node("li",[e.at,e.action,e.student,e.reason].filter(Boolean).join(" · "))));
  el("entry").hidden=data.closed||data.published;
  el("allocation-note").textContent=data.published?"":"Proposed placements update as records arrive. Finalise the intake before registering residents.";
  el("fees").replaceChildren();
  for(const fee of data.charges){
    const tr=el("fees").insertRow();for(const value of [fee.student,fee.reference,fee.currency+" "+fee.amount.toLocaleString("en-UG")])tr.insertCell().textContent=value;
  }
  el("fee-count").textContent=data.charges.length+" registered stay charge(s) in this intake.";
  el("fee-export").disabled=!data.charges.length;
  drawRoster();drawRoom();
}
listen("login","submit",async()=>{
  key=el("staff-key").value;
  try {await list();await desk();}
  catch(err){key="";throw err;}
  el("staff-key").value="";el("signin").hidden=true;el("desk").hidden=false;notify("");
});
listen("logout","click",()=>{key="";location.reload();});
listen("directory","click",async()=>{
  const form=el("application"),id=form.elements.id.value;
  if(!form.elements.id.reportValidity())return;
  el("directory-result").textContent="";
  const res=await fetch("/api/directory/"+encodeURIComponent(id),{headers:{Authorization:"Bearer "+key},cache:"no-store"});
  const data=await res.json();if(!res.ok)throw Error(data.detail||"Directory lookup failed.");
  form.elements.sponsorship.value=data.sponsorship;
  form.elements.access.checked=data.access_needs;
  el("directory-result").textContent="Matched "+id+" in "+data.source+". Review the details before saving.";
});
listen("application","submit",async()=>{
  const d=new FormData(el("application"));
  await api("/"+current.cycle+"/applications","POST",{id:d.get("id"),hall,sponsorship:d.get("sponsorship"),access_needs:d.has("access"),source:d.get("source")});
  el("application").reset();el("directory-result").textContent="";await desk();notify("Student recorded. Proposed placements updated.");
});
listen("create","submit",async()=>{
  const d=new FormData(el("create"));
  const s=await api("","POST",{cycle:d.get("cycle"),seed:Number(d.get("seed")),capacity:getStock(el("create"))});
  await list(s.cycle);el("new-intake").open=false;await desk();notify("Applications are open.");
});
function download(name,text,type){
  const url=URL.createObjectURL(new Blob([text],{type}));
  const link=document.createElement("a");
  link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
listen("batch-form","submit",async()=>{
  const cycle=current.cycle,file=el("batch-file").files[0];
  const result=await api("/"+cycle+"/import","POST",{csv:await file.text()});
  el("batch-form").reset();await desk();notify(result.count+" records imported. Proposed placements updated.");
});
listen("close-intake","click",async()=>{
  if(!confirm("Archive this intake? Waiting applications will close. Occupied and retained beds will carry forward to the next intake."))return;
  const cycle=current.cycle;await api("/"+cycle+"/close","POST");await list(cycle);await desk();notify("Intake archived.");
});
listen("export","click",()=>download(current.cycle+"-housing.json",JSON.stringify(current,null,2),"application/json"));
listen("stock","submit",async()=>{await api("/"+current.cycle+"/capacity","PUT",{capacity:getStock(el("stock"))});await desk();notify("Inventory saved.");});
listen("publish","click",async()=>{
  if(!confirm("Finalise placements for this intake?"))return;
  const id=current.cycle;await api("/"+id+"/publish","POST");await list(id);await desk();notify("Allocations finalised. Register residence when occupancy is confirmed.");
});
listen("action-form","submit",async()=>{
  const a=el("desk-action").value;
  if(a==="check-in" && !confirm("Register this resident and record the "+feeLabel+" housing charge for this stay?"))return;
  await api("/"+current.cycle+"/actions","POST",{id:selected.id,action:a,reason:el("reason").value,
    target:a==="override"?el("target").value:null,bed:a==="retain"?el("retained-bed").value:null});await desk();notify("Change recorded.");
});
listen("fee-export","click",()=>download(current.cycle+"-housing-fees.json",JSON.stringify({label:"SYNTHETIC",lines:current.charges},null,2),"application/json"));
listen("refresh","click",async()=>{await list();await desk();notify("Desk refreshed.");});
listen("desk-intake","change",desk);listen("search","input",drawRoster);listen("room-number","input",drawRoom);
listen("desk-action","change",drawAction);
(async()=>{const profile=await (await fetch("/api/desk-profile")).json();hall=profile.hall;feeLabel=profile.fee.currency+" "+profile.fee.amount.toLocaleString("en-UG");el("hall-name").textContent=profile.name;document.title=profile.name+" | HallMatch";const example=await fetch("/api/example");stockFields("create-stock",(await example.json()).capacity);})().catch(e=>notify(e.message));
