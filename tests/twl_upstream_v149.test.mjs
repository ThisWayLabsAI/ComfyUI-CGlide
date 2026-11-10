import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
const source=readFileSync(new URL('../web/csglide_cast.js',import.meta.url),'utf8');
const part=(a,b)=>source.slice(source.indexOf(a),source.indexOf(b,source.indexOf(a)));
const stateCode=part('const alignFrames =','/* Same ordinal rules');
const {parseInitial}=new Function('MAX_IMAGES','MAX_VIDEOS','MAX_AUDIOS',stateCode+';return {parseInitial};')(9,3,3);

test('new upscale dimensions and continuation origin survive older project round trips',()=>{
 const state=parseInitial({width:448,height:800,up_width:1920,up_height:1088,ref_refine_scale:1,
  cont:{file:'take.mkv',upJoin:123,origin:{name:'take.mkv',subfolder:'Film',type:'output'}}});
 assert.deepEqual(parseInitial(JSON.stringify(state)),state);
 assert.equal(state.up_width,1920);assert.equal(state.up_height,1088);assert.equal(state.ref_refine_scale,1);
 assert.equal(state.cont.upJoin,123);assert.equal(parseInitial({}).up_width,0);
});

function recordHarness(){
 return new Function(`let raw=null;const localStorage={getItem:()=>raw,setItem:(k,v)=>raw=v};
 const window={addEventListener:()=>{}},paintTimeline=()=>{},uiDestroyed=false,shotLabel=s=>s.id;
 ${part('  const REC_STORE =','  function latentsCheck(')}
 return {put:storeRecord,merge:mergeStore};`)();
}
test('shared takes merge into both projects even when the storage text is unchanged',()=>{
 const h=recordHarness(),a={name:'Film',shots:[{id:'one'}]},b=structuredClone(a);
 h.put(a,a.shots[0],'lastOut',{name:'take.mkv',t:12,pick:true});
 assert.equal(h.merge(a),true);assert.equal(h.merge(b),true);assert.equal(h.merge(b),false);
 assert.equal(b.shots[0].lastOut.pick,true);assert.equal(b.shots[0].lastOut.t,12);
});
test('shared takes preserve a newer local choice and synchronize a later pin change',()=>{
 const h=recordHarness(),p={name:'Film',shots:[{id:'one',lastOut:{name:'manual.mkv',t:30,pick:true}}]};
 h.put(p,p.shots[0],'lastOut',{name:'older.mkv',t:20});assert.equal(h.merge(p),false);
 h.put(p,p.shots[0],'lastOut',{name:'manual.mkv',t:40});assert.equal(h.merge(p),true);
 assert.equal(p.shots[0].lastOut.pick,undefined);assert.equal(p.shots[0].lastOut.name,'manual.mkv');
});

function takesHarness(api){return new Function('api',`
 let p={name:'Film',idx:0,shots:[{id:'one',name:'One',state:{width:800,height:448},lastOut:{name:'old.mkv'}}]};
 const st={width:800,height:448},proj=()=>p,uiDestroyed=false;let latSig=null;
 const latKey=o=>o?.name||'',storeRecord=()=>{},shotLabel=s=>s.name,commit=()=>{},refreshLatentsSoon=()=>{};
 ${part('  const latSigOf =','  /* SHARED RENDER RECORDS.')}
 ${part('  async function newestTakes(','  async function assembleFilm(')}
 return {scan:()=>newestTakes(p,[0],false),p:()=>p,st,replace:()=>p={...p,shots:[]}};`)(api);}
test('take discovery respects a pin or canvas change made while the server responds',async()=>{
 for(const change of [h=>h.p().shots[0].lastOut.pick=true,h=>h.st.width=448,h=>h.replace()]){
 let finish;const h=takesHarness({fetchApi:()=>new Promise(r=>finish=r)});
 const pending=h.scan();change(h);const before=JSON.stringify(h.p());
 finish({status:200,json:async()=>({takes:[{name:'new.mkv',full:true,w:800,h:448}]})});
 await assert.rejects(pending,/changed/);assert.equal(JSON.stringify(h.p()),before);
 }
});
test('take discovery keeps a pinned take and selects the newest canvas-matching draft',async()=>{
 let calls=0;const h=takesHarness({fetchApi:async()=>{calls++;return {status:200,json:async()=>({takes:[
  {name:'up.mkv',upscale:true,w:1600,h:896,full:true},
  {name:'new.mkv',full:true,w:800,h:448},
 ]})}}});
 h.p().shots[0].lastOut.pick=true;await h.scan();assert.equal(calls,0);
 delete h.p().shots[0].lastOut.pick;await h.scan();assert.equal(h.p().shots[0].lastOut.name,'new.mkv');
});

function assemblyHarness(){return new Function(`
 const p={name:'Film',idx:1,shots:[0,1,2,3].map(i=>({id:String(i),name:'Clip '+i,link:i===1||i===3,off:false,lastOut:{name:i+'.mkv'}}))};
 const proj=()=>p,stash=()=>{},upscaleOn=()=>false,run=null,uiDestroyed=false,node={properties:{}},shotsOpen=false;
 let asmBusy=false,asmNote=null;const requests=[],alerts=[];
 const newestTakes=async()=>[],renderShots=()=>{},songClipFrames=()=>192,songOverlap=()=>22,overlapFrames=()=>39;
 const shotLabel=s=>s.name,videoPresetName=()=>'fixture',glideVideoWidget=()=>undefined,fmtSecs=String,showInGlideVideo=()=>{},glideBanner=()=>{};
 const alert=m=>alerts.push(m),api={fetchApi:async(path,opts)=>{requests.push(JSON.parse(opts.body));return{status:200,json:async()=>({name:'film.mkv',frames:362,seconds:15})}}};
 ${part('  function scopeRange(', '  /* One loop for every scope.')}
 ${part('  async function assembleFilm(', '  function videoPresetName(')}
 return {p,requests,alerts,assemble:scope=>assembleFilm({scope})};`)();}
test('Assemble this clip takes its linked chain and retains the saved overlap',async()=>{
 const h=assemblyHarness();await h.assemble('clip');
 assert.deepEqual(h.requests[0].clips.map(c=>[c.rec.name,c.linked,c.overlap]),[['0.mkv',false,22],['1.mkv',true,22]]);
 assert.equal(h.requests[0].fps,24);
});
test('Assemble skips disabled clips without creating links across them; missing renders refuse',async()=>{
 const h=assemblyHarness();h.p.shots[2].off=true;await h.assemble('all');
 assert.deepEqual(h.requests[0].clips.map(c=>[c.rec.name,c.linked]),[['0.mkv',false],['1.mkv',true],['3.mkv',false]]);
 const missing=assemblyHarness();delete missing.p.shots[0].lastOut;await missing.assemble('all');
 assert.equal(missing.requests.length,0);assert.equal(missing.alerts.length,1);
});

test('the studio width guard follows the node size rather than stale property-panel writes',()=>{
 const guard=new Function(part('function guardStudioWidth(', 'app.registerExtension({')+';return guardStudioWidth;')();
 const node={size:[980,700]},widget={width:100};guard(widget,node);
 widget.width=980;widget.width=300;assert.equal(widget.width,980);node.size[0]=1200;widget.width=1200;assert.equal(widget.width,1200);
});
