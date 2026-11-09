import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const source = readFileSync(new URL("../web/csglide_cast.js", import.meta.url), "utf8");
const part = (a, b) => source.slice(source.indexOf(a), source.indexOf(b, source.indexOf(a)));

function tags(mode = "ref2va") {
  const st = { mode, slots: { images: [{ file: "identity.png" }], videos: [], audios: [] } };
  const rows = mode === "fl2va"
    ? [{ token: "@first", tag: "<Picture 1>", kind: "image", from: "first frame" }]
    : [{ token: "@image1", tag: "<Picture 1>", kind: "image", from: "image 1" }];
  return new Function("st", "presentation", "fileForToken", "tokenOf", "ta",
    part('  /* ---- raw tags:', '  function attachPromptAutocomplete(')
      + ";return {rawItems, subjectSource, resolveRef};")(
    st, () => ({ rows }), () => "identity.png", row => row.token,
    { value: "<Subject 99> stale native text" });
}

test("raw suggestions use the requesting editor's subjects and resolve their references", () => {
  const h = tags();
  const items = h.rawItems("sub", "<Subject 2> is @image1\n<Subject 5> watches.\n<sub");
  assert.deepEqual(items.map(x => x.token), ["<Subject 2>", "<Subject 5>", "<Subject 6>"]);
  assert.equal(items[0].file, "identity.png");
  assert.equal(items[0].kind, "image");
  assert.equal(items[1].kind, "subject");
  assert.equal(items[2].isNew, true);
  assert.deepEqual(h.rawItems("pic", "").map(x => x.token), ["<Picture 1>"]);
  assert.equal(h.subjectSource(2, "<Subject 2> is <Picture 1>"), "<Picture 1>");
});

test("First/Last raw suggestions contain only the available reference tags", () => {
  assert.deepEqual(tags("fl2va").rawItems("", "<Subject 2>").map(x => x.token), ["<Picture 1>"]);
});

function latentHarness() {
  return new Function("api", `
    let p = {name:"Film",shots:[{name:"One",state:{},lastOut:{name:"old.mkv"}}]};
    let commits=0, paints=0, tlSig=""; const st={width:800,height:448};
    const window={addEventListener:()=>{}}, localStorage={getItem:()=>null,setItem:()=>{}};
    const proj=()=>p, shotLabel=s=>s.name, commit=()=>commits++, paintTimeline=()=>paints++;
    ${part('  let latStatus =', '  const commit =')}
    return {refresh:refreshLatents, project:()=>p, replace:()=>{p={...p,shots:[]}},
      destroy:()=>{uiDestroyed=true;latRequest++}, counts:()=>({commits,paints}),
      status:()=>latOf(p.shots[0])};
  `);
}

function delayedScan() {
  let finish;
  const result = new Promise(resolve => { finish = resolve; });
  const h = latentHarness()({fetchApi: () => result});
  const respond = name => finish({status:200,json:async()=>({status:[
    {found:true,full:true,tail:true,rec:{name,subfolder:"Film",type:"output"}}
  ]})});
  return {h, respond};
}

test("latent recovery records a matching scan and paints its full latent status", async () => {
  const {h,respond}=delayedScan(); const pending=h.refresh();respond("recovered.mkv");await pending;
  assert.equal(h.project().shots[0].lastOut.name,"recovered.mkv");
  assert.equal(h.status().full,true);assert.deepEqual(h.counts(),{commits:1,paints:1});
});

test("latent recovery ignores scans invalidated by project replacement, edits, or destruction", async () => {
  for (const change of [h=>h.replace(),h=>h.project().shots[0].lastOut.name="new.mkv",h=>h.project().shots[0].lastOut.pick=true,h=>h.project().shots[0].state.width=448,h=>h.destroy()]) {
    const {h,respond}=delayedScan(); const pending=h.refresh(); change(h);
    const before=JSON.stringify(h.project());respond("stale.mkv");await pending;
    assert.equal(JSON.stringify(h.project()),before);assert.deepEqual(h.counts(),{commits:0,paints:0});
  }
});

test("a later latent scan wins when responses arrive in reverse order", async () => {
  const resolvers=[];
  const h=latentHarness()({fetchApi:()=>new Promise(resolve=>resolvers.push(resolve))});
  const first=h.refresh(), second=h.refresh();
  const reply=name=>({status:200,json:async()=>({status:[{found:true,full:true,rec:{name}}]})});
  resolvers[1](reply("latest.mkv"));await second;resolvers[0](reply("old.mkv"));await first;
  assert.equal(h.project().shots[0].lastOut.name,"latest.mkv");assert.equal(h.counts().commits,1);
});

test("latent save mode defaults to full and preserves explicit tail/off preferences", () => {
  const node={properties:{}};
  const mode=new Function("node",part('  const saveLatentMode =','  /* LATENT BAND.')+';return saveLatentMode;')(node);
  assert.equal(mode(),"full");
  for(const value of ["tail","off","invalid"]){node.properties.gcast_settings={saveLatent:value};assert.equal(mode(),value==="invalid"?"full":value);}
});
