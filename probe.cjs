// Read-only replay of the schema probe. A fresh, empty home excludes local wallets and API keys.
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const lines = require("node:readline");
const {spawn} = require("node:child_process");
const assert = require("node:assert/strict");

const tmp = fs.mkdtempSync(path.join(os.tmpdir(),"sensor-probe-"));
const exe = path.resolve(__dirname,"node_modules/@telegraphprotocol/telegraph-protocol-mcp/dist/index.js");
const env = {TELEGRAPH_HOME:tmp,HOME:tmp,USERPROFILE:tmp};
if (process.env.SystemRoot) env.SystemRoot = process.env.SystemRoot;
const server = spawn(process.execPath,[exe],{env,stdio:["pipe","pipe","inherit"]});
const ask = (id,method,params) => server.stdin.write(JSON.stringify({jsonrpc:"2.0",id,method,params})+"\n");
const reader = lines.createInterface({input:server.stdout});
const timer = setTimeout(()=>server.kill(),30000);
process.exitCode = 1;
server.on("exit",()=>{
  clearTimeout(timer);
  try { fs.rmdirSync(tmp); } catch { /* Leave unexpected contents untouched. */ }
});
const intent = "SENSOR_TELEMETRY_VERIFY_GENERAL";
reader.on("line",line=>{
  const response = JSON.parse(line);
  if (response.id===1) {
    assert.equal(response.result.serverInfo.version,"2.4.4");
    ask(undefined,"notifications/initialized",{});
    ask(2,"tools/call",{name:"telegraph_intent",arguments:{intent}});
  } else if (response.id===2) {
    try {
      assert(!response.result.isError);
      const r = JSON.parse(response.result.content[0].text);
      assert.equal(r.intent,intent);
      assert.equal(r.kind,"judgment");
      assert.deepEqual(r.params.filter(x=>x.required).map(x=>x.name).sort(),["metric","sensor"]);
      assert(r.answer_fields.some(x=>x.name==="value" && x.type==="number"));
      assert(r.answer_fields.some(x=>x.name==="observed_at" && x.type==="datetime"));
      console.log(JSON.stringify({intent:r.intent,kind:r.kind,params:r.params,answer_fields:r.answer_fields},null,2));
      process.exitCode=0;
    } finally {
      server.kill();
    }
  }
});
ask(1,"initialize",{protocolVersion:"2025-06-18",capabilities:{},clientInfo:{name:"sensor-row-check",version:"1.0.0"}});
