const assert=require('node:assert/strict');
const fs=require('node:fs');
const src=fs.readFileSync(__dirname+'/weekly-view.js','utf8');
class Node {
  children=[];style={};
  replaceChildren(){this.children=[]}
  append(child){this.children.push(child)}
  setAttribute(k,v){this[k]=v}
  get text(){return [this.textContent,...this.children.map(c=>c.text)].join(' ')}
}
global.document={createElement:()=>new Node()};
const {WeeklyView,zpDaysOfWeek}=new Function(src+';return {WeeklyView,zpDaysOfWeek}')();
const p={index:0,name:'Zirkulationspumpe',slots:2,days:7,states:2,step_minutes:15};
const snap={program:p,captured_at:new Date().toISOString(),week:Array.from({length:7},(_,day)=>({day,entries:[
  {slot:0,start:'00:00',end:'11:00',state:0},{slot:1,start:'11:00',end:'24:00',state:1}]}))};
assert.equal(zpDaysOfWeek(snap,p).some(d=>d.overlap),false);
assert.throws(()=>zpDaysOfWeek({...snap,week:snap.week.slice(1)},p));
assert.throws(()=>zpDaysOfWeek(snap,{...p,index:1}));
const bad=structuredClone(snap);
bad.week[0].entries[1].end='24:10';
assert.throws(()=>zpDaysOfWeek(bad,p));
const root=new Node(), view=new WeeklyView(root),calls=[];
const ha={user:{id:'u',is_admin:false},entities:{sensor:{config_entry_id:'entry'}},
  states:{sensor:{state:'success',last_updated:new Date().toISOString()}},
  async callWS(msg){calls.push(msg);return {response:msg.service_data.program===0?snap:{programs:[p]}}}};
const tick=()=>new Promise(r=>setImmediate(r));
(async()=>{
  view.update(ha,'sensor',0);
  assert.equal(root.children.length,0);
  ha.user.is_admin=true;
  view.update(ha,'sensor',0);
  assert.equal(calls.length,0);
  ha.states.sensor.last_updated='2000-01-01T00:00:00Z';
  view.request();
  assert.equal(calls.length,0);
  ha.states.sensor.last_updated=new Date().toISOString();
  view.update(ha,'sensor',0);
  await tick();
  assert.match(root.text,/ZP Zirk/);
  view.request(p);view.request(p);
  await tick();
  assert.equal(calls.length,2);
  assert.deepEqual(calls[1].service_data,{config_entry_id:'entry',program:0});
  assert.ok(calls.every(c=>c.service==='native_schedule_snapshot' && c.return_response));
  assert.match(root.text,/Montag.*Zirkulation AUS.*Zirkulation AN.*Sonntag/);
  view.update(ha,'sensor',1);
  assert.match(root.text,/Monday.*Circulation OFF.*Sunday/);
  assert.equal(calls.length,2);
  snap.week[0].entries[1].start='00:00';
  for(const name of ['Heizung','Warmwasser','Mischer 1','Mischer 2']){
    p.name=name;view.update(ha,'sensor',0);view.request(p);await tick();
    assert.match(root.text,/Überlappende/);
    assert.match(root.text,name==='Warmwasser'?/Warmwasser EIN/:/ABSENKEN/);
  }
  ha.user.is_admin=false;
  view.update(ha,'sensor',0);
  assert.equal(view.cache.size,0);
  assert.equal(root.children.length,0);
  ha.user.is_admin=true;
  ha.entities.sensor={device_id:'device'};
  ha.callWS=async msg=>{
    assert.deepEqual(msg,{type:'config/entity_registry/get',entity_id:'sensor'});
    return {entity_id:'sensor',platform:'ha_heliotherm',config_entry_id:'resolved'};
  };
  view.update(ha,'sensor',0);
  await tick();
  assert.equal(view.owner,'resolved');
  assert.match(root.text,/Programme laden/);
  console.log('Schedule tests passed');
})().catch(err=>{console.error(err);process.exitCode=1});
