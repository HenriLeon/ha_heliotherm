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
  const editor=new WeeklyView(new Node());
  editor.node.isConnected=true;
  const program={...p,name:'Zirkulationspumpe',index:1,slots:7,states:2};
  function week(start){
    const times=['00:00',start,'08:00','24:00','24:00','24:00','24:00','24:00'];
    return {program,captured_at:new Date().toISOString(),edit_token:'a'.repeat(32),
      week:Array.from({length:7},(_,day)=>({day,entries:times.slice(1).map((end,slot)=>({
        slot,start:times[slot],end,state:Number(slot===1)}))}))};
  }
  const requests=[];
  ha.entities.sensor.config_entry_id='entry';
  ha.callWS=async m=>{
    requests.push(m);
    const response=week('06:00');
    if(m.service==='native_circulation_change'){
      response.week[4]=week('06:15').week[4];
      response.outcome='confirmed';
    }
    return {response};
  };
  ha.states.sensor.last_updated=new Date().toISOString();
  editor.update(ha,'sensor',0);
  editor.request(program);
  await tick();
  editor.preview(4,'start',15);
  assert.match(editor.node.text,/Freitag · Zirkulation AN.*06:00–08:00 → 06:15–08:00/);
  assert.equal(requests.length,1);
  const draft=editor.draft;
  ha.states.sensor.last_updated='2000-01-01T00:00:00Z';
  await editor.commit(draft);
  assert.equal(requests.length,1);
  ha.states.sensor.last_updated=new Date().toISOString();
  await Promise.all([editor.commit(draft),editor.commit(draft)]);
  assert.equal(requests.length,2);
  assert.deepEqual(requests[1].service_data,{config_entry_id:'entry',edit_token:'a'.repeat(32),
    day:4,edge:'start',delta:15,confirmation:true});
  assert.equal(editor.outcome,'confirmed');
  assert.equal(editor.cache.get(1).token,undefined);
  assert.match(editor.node.text,/gesamte Woche/);
  const unused={...program,index:4,name:'Mischer 2',states:3};
  const defaults={...week('06:00'),program:unused,schedule_only:true,edit_blocked:'layout'};
  delete defaults.edit_token;
  for(const row of defaults.week) for(const slot of row.entries)
    Object.assign(slot,{start:'00:00',end:'24:00',state:0});
  const reads=[];
  ha.callWS=async m=>{reads.push(m.service);return {response:defaults}};
  editor.request(unused);
  await tick();
  assert.match(editor.node.text,/keine Korrektur/);
  assert.doesNotMatch(editor.node.text,/Überlappende|Schaltzeit bearbeiten/);
  editor.update(ha,'sensor',1);
  assert.match(editor.node.text,/No correction/);
  editor.update(ha,'sensor',0);
  defaults.week[6].entries[6].state=1;
  editor.request(unused);
  await tick();
  assert.match(editor.node.text,/Überlappende/);
  defaults.week[6].entries[6].state=0;
  defaults.schedule_only=false;
  editor.request(unused);
  await tick();
  assert.match(editor.node.text,/Überlappende/);
  assert.deepEqual(reads,Array(3).fill('native_schedule_snapshot'));
  for(const [index,name] of [[0,'Warmwasser'],[2,'Heizung'],[3,'Mischer 1'],[4,'Mischer 2']]){
    const meta={...program,index,name,states:index?3:2};
    const find=(node,text)=>node.textContent===text?node:node.children.map(n=>find(n,text)).find(Boolean);
    const click=text=>find(editor.node,text).onclick();
    ha.callWS=async m=>{
      requests.push(m);
      const response={...week('06:00'),program:meta};
      const slots=week('06:15').week[0].entries.slice(0,2);
      if(m.service==='native_schedule_snapshot'){
        response.choices=[{day:0,move:'0:15',slots}];
        response.schedule_only=index===4;
      }else{
        response.week[0].entries.splice(0,2,...slots);
        response.outcome='confirmed';
        if(index===4) response.week[6].entries[6].state=1;
      }
      return {response};
    };
    editor.request(meta);
    await tick();
    const count=requests.length;
    for(let i=0;i<2;i++){
      click('Schaltzeit bearbeiten');
      click('06:00 → 06:15 · '+(index===0?'Warmwasser EIN':index===2?'Heizung ABSENKEN':'Mischer ABSENKEN'));
      assert.match(editor.node.text,/Montag · Vorschau/);
      if(index===4) assert.match(editor.node.text,/Nur Zeitprogramm · Mischer 2/);
      if(i===0) click('Abbrechen');
    }
    assert.equal(requests.length,count);
    await editor.commit(editor.draft);
    assert.equal(requests.at(-1).service,'native_weekly_change');
    assert.deepEqual(requests.at(-1).service_data,{config_entry_id:'entry',edit_token:'a'.repeat(32),
      program:index,day:0,move:'0:15',confirmation:true});
    assert.equal(editor.outcome,index===4?'uncertain':'confirmed');
  }
  console.log('Schedule tests and controlled circulation confirmation passed');
})().catch(err=>{console.error(err);process.exitCode=1});
