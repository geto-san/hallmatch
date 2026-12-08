"use strict";
const el = id => document.getElementById(id);
const halls = {gents: "Gents’", ladies: "Ladies’"};
let applicants = [], current = null, sample, downloadURL, importVersion = 0;
let accessKey = "";

async function request(path, body) {
  const options = {headers: {}};
  if (accessKey) options.headers.Authorization = "Bearer " + accessKey;
  if (body !== undefined) {
    options.method = "POST";
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  const value = await response.json();
  if (!response.ok) {
    const detail = Array.isArray(value.detail) ? value.detail.map(issue =>
      issue.loc.slice(1).join(".") + " " + issue.msg).join("; ") : value.detail;
    throw new Error(detail || "The request failed.");
  }
  return value;
}
function cell(row, value) {
  const td = row.insertCell();
  td.textContent = value;
  return td;
}
for (const [hall, label] of Object.entries(halls)) {
  const row = el("stock").insertRow();
  cell(row, label);
  for (const [key, min, max] of [["rooms", 0, 999], ["beds_per_room", 1, 99]]) {
    const input = document.createElement("input");
    Object.assign(input, {id: hall + "-" + key, type: "number", min, max, step: 1, required: true});
    input.setAttribute("aria-label", label + " " + key.replaceAll("_", " "));
    row.insertCell().append(input);
  }
}
function capacity() {
  const stock = {};
  for (const hall of Object.keys(halls)) {
    stock[hall] = {
      rooms: el(hall + "-rooms").valueAsNumber,
      beds_per_room: el(hall + "-beds_per_room").valueAsNumber,
      unavailable: el(hall + "-blocked").value.split(",").map(s => s.trim()).filter(Boolean)
    };
  }
  return stock;
}
function capacitySummary(stock) {
  return Object.entries(stock).map(([hall,s]) =>
    halls[hall] + " " + s.rooms + " × " + s.beds_per_room +
    (s.unavailable?.length ? " (" + s.unavailable.length + " unavailable)" : "")).join(" · ");
}
function loadSettings(s) {
  el("cycle").value = s.cycle;
  el("seed").value = s.seed;
  for (const hall of Object.keys(halls)) {
    const stock = s.capacity[hall];
    el(hall + "-rooms").value = stock.rooms;
    el(hall + "-beds_per_room").value = stock.beds_per_room;
    el(hall + "-blocked").value = (stock.unavailable || []).join(", ");
  }
  el("capacity-summary").textContent = capacitySummary(s.capacity);
}
function fillSelect(id, rows) {
  el(id).replaceChildren(...rows.map(r => new Option(r.id + " · " + (r.bed || halls[r.hall]), r.id)));
}
function changeChoices() {
  const override = el("action").value === "override";
  const source = current.decisions.find(r => r.id === el("source").value);
  const eligible = current.decisions.filter(r => r.status === "waitlisted" && r.hall === source?.hall);
  fillSelect("target", eligible);
  el("replacement").hidden = !override;
  el("target").required = override;
  el("apply").disabled = !source || (override && !eligible.length);
  el("change-message").textContent = !source ? "No active offer to review." :
    (override && !eligible.length ? "No replacement is waiting in this hall." : "");
}
function showReport(run) {
  current = run;
  el("report").hidden = false;
  const counts = {};
  const rows = document.createDocumentFragment();
  for (const decision of run.decisions) {
    const row = document.createElement("tr");
    for (const v of [decision.id, halls[decision.hall], decision.tier, decision.channel,
                     decision.bed || "—", decision.status, decision.basis]) cell(row, v);
    rows.append(row);
    counts[decision.status] = (counts[decision.status] || 0) + 1;
  }
  el("decisions").replaceChildren(rows);
  el("summary").textContent = Object.entries(counts).map(([status,n]) => n + " " + status).join(" · ");
  const s = run.scenario;
  el("snapshot").textContent = [s.label, s.cycle, capacitySummary(s.capacity), s.policy,
                               "seed " + s.seed, "revision " + run.revision].join(" · ");
  fillSelect("source", run.decisions.filter(r => r.status === "offered"));
  changeChoices();
  el("events").replaceChildren();
  for (const event of run.events) {
    const item = document.createElement("li");
    const moves = event.before.map((old,i) => old.id + " " + old.status + " → " +
      event.after[i].status + " (" + (old.bed || event.after[i].bed) + ")");
    item.textContent = [event.at, event.action, moves.join(", "), event.reason].join(" · ");
    el("events").append(item);
  }
  if (!run.events.length) el("events").textContent = "No changes recorded.";
  if (downloadURL) URL.revokeObjectURL(downloadURL);
  downloadURL = URL.createObjectURL(new Blob([JSON.stringify(run,null,2)], {type:"application/json"}));
  el("json").href = downloadURL;
  history.replaceState(null, "", "?run=" + encodeURIComponent(run.id) + "#audit");
}
function setList(list, name) {
  applicants = list;
  el("intake").textContent = list.length ? name + " · " + list.length + " synthetic applicants" : name;
  el("run").disabled = !list.length;
}
el("example").onclick = () => {
  if (!sample) return;
  importVersion++;
  el("csv").value = "";
  loadSettings(sample);
  setList(sample.applicants, "Example loaded");
  el("message").textContent = "";
};
el("csv").onchange = async () => {
  const file = el("csv").files[0];
  const version = ++importVersion;
  setList([], "Reading applicant list…");
  if (!file) return setList([], "Choose a CSV or load the example.");
  try {
    const list = await request("/api/import", {csv: await file.text()});
    if (version === importVersion) setList(list,file.name);
  } catch (e) {
    if (version === importVersion) setList([],e.message);
  }
};
el("setup").oninput = () => el("capacity-summary").textContent = capacitySummary(capacity());
el("setup").onsubmit = async event => {
  event.preventDefault();
  el("run").disabled = true;
  el("message").textContent = "Allocating…";
  try {
    const run = await request("/api/runs",{label:"SYNTHETIC", policy:sample.policy, cycle:el("cycle").value,
      seed:el("seed").valueAsNumber, capacity:capacity(), applicants});
    showReport(run);
    el("message").textContent = "Allocation saved.";
    el("audit").scrollIntoView();
  } catch (e) { el("message").textContent = e.message; }
  finally { el("run").disabled = !applicants.length; }
};
el("source").onchange = el("action").onchange = changeChoices;
el("change").onsubmit = async event => {
  event.preventDefault();
  el("apply").disabled = true;
  const action = el("action").value;
  try {
    const updated = await request("/api/runs/" + current.id + "/changes",{
      revision:current.revision, action, source:el("source").value,
      target:action === "override" ? el("target").value : null, reason:el("reason").value});
    showReport(updated);
    el("reason").value = "";
    el("message").textContent = "Change recorded.";
  } catch (e) { changeChoices(); el("change-message").textContent = e.message; }
};
async function reload() {
  const id = new URLSearchParams(location.search).get("run");
  if (!id) return;
  try { showReport(await request("/api/runs/" + encodeURIComponent(id))); }
  catch (e) { el("message").textContent = e.message; }
}
el("refresh").onclick = reload;
el("unlock").onclick = () => {
  accessKey = el("key").value;
  el("key").value = "";
  el("access").open = false;
  el("message").textContent = "Session key set.";
  reload();
};
(async () => {
  try {
    sample = await request("/api/example");
    loadSettings(sample);
    await reload();
  } catch (e) { el("message").textContent = e.message; }
})();
