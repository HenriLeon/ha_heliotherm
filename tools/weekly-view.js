// In-memory snapshots. Only a separate, explicit circulation confirmation can write.
const zpDays = [
  ['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'],
  ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
];
const zpLabels = {
  Zirkulationspumpe: [['ZP Zirk. Pu.','Zirkulation AUS','Zirkulation AN'],['Circulation','Circulation OFF','Circulation ON']],
  Warmwasser: [['ZP Warmwasser','Warmwasser AUS','Warmwasser EIN'],['Hot water','Hot water OFF','Hot water ON']],
  Heizung: [['ZP Heizung','Heizung NORMAL','Heizung ABSENKEN'],['Heating','Heating NORMAL','Heating SETBACK']],
  ...Object.fromEntries([1,2].map(n=>['Mischer '+n,[
    ['ZP Mischer '+n,'Mischer NORMAL','Mischer ABSENKEN'],
    ['Mixer '+n,'Mixer NORMAL','Mixer SETBACK']]]))
};
function zpMinutes(time) {
  if(!/^(?:[01]?\d|2[0-3]):[0-5]?\d$|^24:00$/.test(time)) throw Error('time');
  const [h,m]=time.split(':').map(Number);
  return h*60+m;
}
function zpDaysOfWeek(snapshot,expected){
  const {program,week,captured_at}=snapshot;
  if(!Number.isFinite(Date.parse(captured_at)) || program.index!==expected.index ||
    program.name!==expected.name || program.days!==7 || program.slots!==expected.slots ||
    !Number.isInteger(program.slots) || program.slots<1 || program.slots>7 ||
    !Array.isArray(week) || week.length!==7) throw Error('programme');
  return week.map(({day,entries},i)=>{
    if(day!==i || !Array.isArray(entries) || entries.length!==program.slots) throw Error('day');
    let overlap=false,until=0;
    const slots=entries.map(({slot,start,end,state},j)=>{
      const a=zpMinutes(start),b=zpMinutes(end);
      if(slot!==j || b<a || !Number.isInteger(state) || state<0 || state>=program.states) throw Error('slot');
      if(a!==b){
        if(a<until) overlap=true;
        until=Math.max(until,b);
      }
      return {slot,start,end,state,a,b};
    });
    return {day,slots,overlap};
  });
}
class WeeklyView {
  constructor(node){
    this.node=node;
    this.cache=new Map();
  }
  clear(){
    clearTimeout(this.submitTimer);
    this.draft=null;
    this.outcome=null;
    this.submitButton=null;
    clearTimeout(this.timer);
    this.job=null;
    this.cache.clear();
    this.programs=null;
    this.selected=null;
    this.error=false;
    this.node.replaceChildren();
  }
  update(ha,entity,l){
    const ref=ha.entities?.[entity];
    const identity=ha.user?.is_admin && ha.states[entity] ?
      JSON.stringify([ha.user.id,entity,ref?.device_id]) : null;
    if(identity!==this.identity){
      this.identity=identity;
      this.resolved=null;
      this.lookup=null;
    }
    const owner=ref?.config_entry_id || this.resolved;
    const allowed=ha.user?.is_admin && owner && ha.states[entity];
    const key=allowed?JSON.stringify([owner,ha.user.id,entity]):null;
    const changed=this.key!==key || this.l!==l;
    if(this.key!==key) this.clear();
    Object.assign(this,{key,ha,owner,entity,l});
    if(!key){
      if(identity && !this.lookup){
        const lookup=this.lookup={};
        ha.callWS({type:'config/entity_registry/get',entity_id:entity}).then(entry=>{
          if(lookup!==this.lookup || this.key) return;
          if(entry.entity_id!==entity || entry.platform!=='ha_heliotherm' || !entry.config_entry_id)
            throw Error('entry');
          this.resolved=entry.config_entry_id;
          this.update(this.ha,entity,this.l);
        }).catch(()=>{
          if(lookup===this.lookup && !this.key)
            this.node.textContent=this.l?'Schedule entry unavailable':'Zeitprogramme · Eintrag nicht verfügbar';
        });
      }else if(!identity) this.node.replaceChildren();
      return;
    }
    if(changed) this.draw();
    this.updateButton();
    this.dispatch();
  }
  request(program){
    if(this.job || !this.key) return;
    this.draft=null;
    if(this.outcome!=='uncertain') this.outcome=null;
    this.error=false;
    const job=this.job={program};
    this.timer=setTimeout(()=>{
      if(job===this.job && !job.sent){this.job=null;this.error=true;this.draw()}
    },45000);
    this.draw();
    this.dispatch();
  }
  async dispatch(){
    const job=this.job;
    if(!job || job.sent) return;
    // Status attributes update after foreground and background reads have finished.
    const status=this.ha.states[this.entity];
    const age=Date.now()-Date.parse(status.last_updated);
    if(status.state!=='success' || !(age>=0 && age<8500)) return;
    job.sent=true;
    clearTimeout(this.timer);
    this.draw();
    try{
      const data={config_entry_id:this.owner};
      if(job.program) data.program=job.program.index;
      const {response}=await this.ha.callWS({type:'call_service',domain:'ha_heliotherm',
        service:'native_schedule_snapshot',service_data:data,return_response:true});
      if(job!==this.job) return;
      if(job.program){
        const days=zpDaysOfWeek(response,job.program);
        this.cache.set(job.program.index,{days,stamp:response.captured_at,token:response.edit_token});
        this.selected=job.program;
        this.raw=false;
      }else{
        const list=response.programs;
        if(!Array.isArray(list)||list.length>16||list.some((p,i)=>p.index!==i || typeof p.name!=='string')) throw Error('list');
        this.cache.clear();
        this.programs=list;
        this.selected=null;
      }
    }catch{if(job===this.job) this.error=true}
    finally{if(job===this.job){this.job=null;this.draw()}}
  }
  canSubmit(){
    const s=this.ha.states[this.entity],age=Date.now()-Date.parse(s?.last_updated);
    return s?.state==='success' && age>=0 && age<4500 && this.node.isConnected;
  }
  updateButton(){
    if(!this.submitButton) return;
    clearTimeout(this.submitTimer);
    const ok=this.canSubmit();
    if(ok) this.submitTimer=setTimeout(()=>this.updateButton(),500);
    this.submitButton.disabled=!ok;
    this.submitButton.textContent=ok?
      (this.l?'Confirm change on heat pump':'Änderung an Wärmepumpe bestätigen'):
      (this.l?'Wait for next polling window …':'Warte auf nächste Abfrage …');
  }
  preview(day,edge,delta){
    const item=this.cache.get(1);
    if(this.job || !item?.token || this.selected?.index!==1) return;
    const slot=item.days[day].slots[1];
    const a=slot.a+(edge==='start'?delta:0),b=slot.b+(edge==='end'?delta:0);
    if(a<=0 || b>=1440 || a>=b) return;
    const time=n=>String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0');
    this.draft={day,edge,delta,from:slot.start+'–'+slot.end,to:time(a)+'–'+time(b),token:item.token};
    this.draw();
  }
  async commit(draft){
    const item=this.cache.get(1);
    if(this.job || draft!==this.draft || !draft || this.selected?.index!==1 ||
       item?.token!==draft.token || !this.canSubmit()){this.updateButton();return}
    const {day,edge,delta,token}=draft;
    delete item.token;
    this.draft=null;
    const job=this.job={write:true,sent:true};
    this.draw();
    try{
      const {response}=await this.ha.callWS({type:'call_service',domain:'ha_heliotherm',
        service:'native_circulation_change',return_response:true,
        service_data:{config_entry_id:this.owner,day,edge,delta,edit_token:token,confirmation:true}});
      if(job!==this.job) return;
      if(response.outcome==='confirmed'){
        const days=zpDaysOfWeek(response,this.selected);
        if(days[day].slots[1].start+'–'+days[day].slots[1].end!==draft.to) throw Error('readback');
        this.cache.set(1,{days,stamp:response.captured_at});
        this.outcome='confirmed';
      }else this.outcome=response.outcome==='stale'||response.outcome==='refused'?'refused':'uncertain';
    }catch{if(job===this.job)this.outcome='uncertain'}
    finally{if(job===this.job){this.job=null;this.draw()}}
  }
  editPanel(panel,add,button,t){
    const item=this.cache.get(1);
    if(this.job || !item?.token || this.outcome==='uncertain') return;
    const ed=add(panel,'div',null,'zpedit');
    if(!this.draft){
      button(ed,t('Schaltzeit bearbeiten','Edit switching time'),()=>{this.draft={choose:true};this.draw()});
      return;
    }
    const d=this.draft;
    if(d.choose){
      add(ed,'strong',t('Einen Schaltpunkt um 15 Minuten verschieben','Shift one switching time by 15 minutes'));
      add(ed,'p',t('Die Freigabe gilt drei Minuten ab Abruf. Danach Woche neu lesen.',
        'Approval expires three minutes after reading. Refresh the week after expiry.'));
      const select=add(ed,'select');
      select.setAttribute('aria-label',t('Wochentag','Weekday'));
      for(const row of item.days){
        const s=row.slots[1];
        add(select,'option',zpDays[this.l][row.day]+' · '+s.start+'–'+s.end).value=String(row.day);
      }
      const group=add(ed,'div',null,'zpnav');
      const choices=[];
      for(const edge of ['start','end']) for(const delta of [-15,15]){
        const title=edge==='start'?t('Beginn','Start'):t('Ende','End');
        const b=button(group,title+(delta>0?' +15 min':' −15 min'),()=>this.preview(Number(select.value),edge,delta));
        choices.push(()=>{const s=item.days[Number(select.value)].slots[1];
          const a=s.a+(edge==='start'?delta:0),z=s.b+(edge==='end'?delta:0);
          b.disabled=a<=0||z>=1440||a>=z});
      }
      select.onchange=()=>choices.forEach(f=>f());
      select.value='0';
      select.onchange();
    }else{
      add(ed,'strong',zpDays[this.l][d.day]+t(' · Zirkulation AN',' · Circulation ON'));
      add(ed,'p',d.from+' → '+d.to);
      add(ed,'p',t('Zwei getrennte Schreibvorgänge am Regler. Bei Abbruch kann eine Lücke bleiben. Schaltuhr (SP51) muss auf Ja stehen.',
        'Two separate controller writes. Interruption can leave a gap. Timer (SP51) must be enabled.'));
      this.submitButton=button(ed,'',()=>this.commit(d));
      this.updateButton();
    }
    button(ed,t('Abbrechen','Cancel'),()=>{this.draft=null;this.draw()});
  }
  draw(){
    clearTimeout(this.submitTimer);
    this.submitButton=null;
    const l=this.l,t=(de,en)=>l?en:de,root=this.node;
    const add=(parent,tag,text,cls)=>{
      const e=document.createElement(tag);
      if(text!=null) e.textContent=text;
      if(cls) e.className=cls;
      parent.append(e);
      return e;
    };
    const button=(parent,text,fn)=>{
      const e=add(parent,'button',text);
      e.disabled=!!this.job;
      e.onclick=fn;
      return e;
    };
    const label=(p,k)=>Object.hasOwn(zpLabels,p.name)?zpLabels[p.name][l][k]:null;
    root.replaceChildren();
    const panel=add(root,'details');
    panel.open=!!this.open;
    panel.ontoggle=()=>{if(panel.isConnected)this.open=panel.open};
    add(panel,'summary',t('Zeitprogramme · Wochenansicht','Schedules · Week view'));
    add(panel,'p',t('Nur ZP Zirk. Pu. ist bearbeitbar. Der Regler kann auch inaktive Kreise melden.',
      'Only circulation supports editing. The controller may list inactive circuits.'));
    const nav=add(panel,'div',null,'zpnav');
    button(nav,this.programs?t('Liste erneuern','Refresh list'):t('Programme laden','Load programmes'),()=>{this.open=true;this.request()});
    for(const p of this.programs||[]){
      const b=button(nav,label(p,0)||p.name,()=>{
        this.draft=null;
        if(this.outcome!=='uncertain') this.outcome=null;
        if(this.cache.has(p.index)){this.selected=p;this.raw=false;this.draw()}
        else this.request(p);
      });
      b.setAttribute('aria-pressed',String(this.selected===p));
    }
    const note=add(panel,'p');
    note.setAttribute('role','status');
    if(this.job?.write) note.textContent=t('Schreibe und prüfe die Woche …','Saving and checking the week …');
    else if(this.error) note.textContent=t('Abruf fehlgeschlagen oder Regler belegt. Bitte erneut versuchen.','Read failed or controller busy. Please try again.');
    else if(this.job) note.textContent=this.job.sent?t('Regler wird gelesen …','Reading controller …'):t('Warte auf das Ende der Abfrage …','Waiting for polling to finish …');
    else if(this.programs?.length===0) note.textContent=t('Keine Programme gemeldet.','No programmes reported.');
    if(this.outcome==='uncertain') add(panel,'p',t('ZP Zirk. Pu. ungeklärt. Anzeige eventuell veraltet. Nicht erneut schreiben. Am Regler prüfen und Woche neu lesen.',
      'Circulation unresolved. Display may be stale. Do not retry. Check the controller and refresh the week.'),'provisional');
    if(this.outcome==='confirmed') note.textContent=t('Die gesamte Woche wurde zurückgelesen und bestätigt. Für weitere Änderungen Woche neu lesen.',
      'Full week verified. Refresh the week before another edit.');
    if(this.outcome==='refused') note.textContent=t('Keine Änderung. Woche neu lesen und Schaltuhr (SP51) prüfen.',
      'No change. Refresh the week and check Timer (SP51).');
    const p=this.selected;
    if(!p) return;
    const {days,stamp}=this.cache.get(p.index);
    const state=v=>label(p,v+1)||t('Zustand ','State ')+v;
    add(panel,'h3',label(p,0)||p.name);
    add(panel,'p',t('Momentaufnahme · ','Snapshot · ')+new Date(stamp).toLocaleString(l?'en-GB':'de-DE')+' · '+p.step_minutes+' min');
    const actions=add(panel,'div',null,'zpnav');
    button(actions,t('Woche neu lesen','Refresh week'),()=>this.request(p));
    if(p.index===1 && p.name==='Zirkulationspumpe') this.editPanel(panel,add,button,t);
    button(actions,this.raw?t('Übersicht','Overview'):t('Alle Einträge','All entries'),()=>{this.raw=!this.raw;this.draw()});
    if(days.some(d=>d.overlap)) add(panel,'p',t('Überlappende Einträge. Die wirksame Schaltung ist unklar.','Overlapping entries. The effective schedule is uncertain.'),'provisional');
    for(const {day,slots,overlap} of days){
      const row=add(panel,'div',null,'zpday');
      add(row,'strong',zpDays[l][day]);
      const body=add(row,'div');
      if(!overlap){
        const bar=add(body,'div',null,'zpbar');
        bar.setAttribute('aria-hidden','true');
        for(const s of slots.filter(s=>s.b>s.a)){
          const part=add(bar,'span',null,'zp'+s.state);
          part.style.left=s.a/14.4+'%';
          part.style.width=(s.b-s.a)/14.4+'%';
          part.title=s.start+'–'+s.end+' · '+state(s.state);
        }
      }
      const lines=new Map();
      for(const s of slots){
        if(!this.raw && s.a===s.b) continue;
        const text=s.start+'–'+s.end+' · '+state(s.state);
        const line=this.raw?'#'+s.slot+'  '+text+' ('+s.state+')':text;
        lines.set(line,(lines.get(line)||0)+1);
      }
      for(const [text,n] of lines) add(body,'div',text+(n>1?' × '+n:''));
      if(!lines.size) add(body,'div',t('Keine Zeitspanne','No time interval'));
    }
  }
}
