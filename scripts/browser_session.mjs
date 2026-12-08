// Run against the local HallMatch demo. No browser automation packages required.
import {spawn} from "node:child_process";
import {mkdtemp, rm} from "node:fs/promises";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {setTimeout as delay} from "node:timers/promises";


export async function withBrowser(task) {
  const profile = await mkdtemp(join(tmpdir(), "hallmatch-chrome-"));
  const chrome = spawn("google-chrome-stable", ["--headless", "--disable-gpu", "--no-first-run",
    "--disable-background-networking", "--disable-sync", "--remote-debugging-pipe",
    "--user-data-dir=" + profile, "about:blank"], {stdio: ["ignore","ignore","inherit","pipe","pipe"]});
  const pending = new Map();
  let sequence = 0, buffer = "", sessionId;
  chrome.stdio[4].setEncoding("utf8");
  chrome.stdio[4].on("data", chunk => {
    buffer += chunk;
    let end;
    while ((end = buffer.indexOf("\0")) >= 0) {
      const message = JSON.parse(buffer.slice(0,end));
      buffer = buffer.slice(end+1);
      const callback = pending.get(message.id);
      if (callback) {
        pending.delete(message.id);
        callback(message);
      }
    }
  });
  function command(method, params = {}, session = sessionId) {
    const id = ++sequence;
    return new Promise((done,fail) => {
      const timeout = setTimeout(() => fail(Error("Timed out: " + method)), 100_000);
      pending.set(id, reply => {
        clearTimeout(timeout);
        if (reply.error) fail(Error(reply.error.message));
        else done(reply.result);
      });
      chrome.stdio[3].write(JSON.stringify({id,sessionId:session,method,params}) + "\0");
    });
  }
  async function evaluate(expression) {
    const output = await command("Runtime.evaluate", {expression, returnByValue:true, awaitPromise:true});
    if (output.exceptionDetails) throw Error(output.exceptionDetails.text);
    return output.result.value;
  }
  async function until(expression) {
    for (let i=0; i<80; i++) {
      if (await evaluate(expression)) return;
      await delay(75);
    }
    throw Error("Condition failed: " + expression);
  }
  try {
    const {targetId} = await command("Target.createTarget",{url:"about:blank"});
    ({sessionId} = await command("Target.attachToTarget",{targetId,flatten:true}));
    await command("Emulation.setDeviceMetricsOverride",{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
    return await task({command, evaluate, until});
  } finally {
    chrome.kill();
    if (chrome.exitCode===null && chrome.signalCode===null) await new Promise(done => chrome.once("exit",done));
    await rm(profile,{recursive:true,force:true,maxRetries:4,retryDelay:100});
  }
}
