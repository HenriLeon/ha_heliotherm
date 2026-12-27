const items = /*CATALOGUE*/[];
class Menu extends HTMLElement {
  constructor() {
    super();
    this.termIndex = 0;
    const root = this.attachShadow({mode:'open'});
    root.innerHTML = `
      <style>
      :host{display:block;color:#19354a;font:15px/1.5 system-ui}
      main{max-width:980px;margin:auto;background:#fff;border-radius:16px;overflow:hidden}
      header{background:#103852;color:white;padding:22px}
      small{letter-spacing:.14em;color:#8fddcc;font-weight:700}
      h2{margin:8px 0;font-weight:550}
      input,button{font:inherit;padding:9px;border:0;border-radius:8px}
      input{width:100%;box-sizing:border-box}button{float:right;cursor:pointer}
      section{padding:12px}summary{cursor:pointer;padding:12px;background:#edf5f8;font-weight:600}
      details{margin:5px 0}article{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px;border-bottom:1px solid #e0eaef}
      aside{font-size:13px;color:#526c7c}b{text-align:right;font-size:13px;color:#346383}
      details details{margin-left:12px;border-left:2px solid #d6e6ec}
      details details summary{background:#f6fafb;font-weight:500}
      .provisional{color:#855614}.expert,.expert b,.expert aside{color:#7137a5;font-weight:600}
      article.expert{background:#f8f3ff;border-left:3px solid #874fc5}p{font-size:14px;margin:10px 0}
      .weekly:not(:empty){padding:12px 12px 0}
      .weekly summary{background:#d9f2ee;color:#124e52}
      .zpedit{background:#edf5f8;padding:14px;margin:12px 0;border-radius:10px}
      .zpedit select{display:block;width:100%;margin:12px 0;padding:10px;font:inherit;color:#19354a;background:white}
      .zpedit button{float:none;background:white;color:#19354a;border:1px solid #a5c4db;margin:4px 4px 4px 0}
      .zpedit button:disabled{opacity:.65;cursor:wait}
      .zpedit>button:first-of-type:not(:disabled){background:#145969;color:white}
      .zpnav{display:flex;flex-wrap:wrap;gap:6px}
      .zpnav button{float:none;background:#edf5f8;color:#19354a;font-size:14px}
      .zpnav button[aria-pressed=true],.zpnav button:hover{background:#145969;color:white}
      .zpnav button:disabled{opacity:.65;cursor:wait}
      .zpday{display:grid;grid-template-columns:110px 1fr;padding:12px 0;border-bottom:1px solid #dfe9ec;font-size:14px;font-variant-numeric:tabular-nums}
      .zpbar{background:#edf1f3;border-radius:4px;height:13px;overflow:hidden;position:relative;margin:4px 0 7px}
      .zpbar span{position:absolute;height:100%;background:#c1882b}
      .zpbar .zp0{background:#a5c4db}.zpbar .zp1{background:#08786e}
      @media(max-width:550px){.zpday{display:block}}
      </style>
      <main><header><button>English</button><small>HAHELIOTHERM</small>
      <h2></h2><input type=search><p></p></header><div class="weekly"></div><section></section></main>`;
    this.el = s => root.querySelector(s);
    this.weekly = new WeeklyView(this.el('.weekly'));
    this.el('input').oninput = () => this.render();
    this.el('button').onclick = () => {this.termIndex = 1-this.termIndex; this.render()};
    this.render();
  }
  setConfig(config) {
    if (!config.poll_status) throw Error('poll_status required');
    this.config = config;
    this.el('button').hidden = true;
    this.render();
  }
  set hass(ha) {
    if (!this.config) return;
    const key = ha.states[this.config.poll_status]?.attributes.parameter_language;
    this.missing = !['de','en'].includes(key);
    if (!this.missing) this.termIndex = Number(key === 'en');
    this.states = ha.states;
    this.background = ha.states[this.config.poll_status]?.attributes.background;
    this.links = {};
    const ref=ha.entities?.[this.config.poll_status];
    this.weekly.update(ha,this.config.poll_status,this.termIndex);
    const field=ref?.config_entry_id?'config_entry_id':'device_id';
    const owner=ref?.[field];
    if(owner) for(const [id,entry] of Object.entries(ha.entities)){
      if(entry[field]!==owner) continue;
      const code=ha.states[id]?.attributes.heliotherm_address;
      if(code) this.links[code]=id;
    }
    this.render();
  }
  render() {
    const l=this.termIndex, t=(de,en)=>l?en:de, area=this.el('section');
    const input=this.el('input'), q=input.value.toLowerCase().trim();
    input.placeholder=t('Parameter, Menü oder Code suchen','Search by parameter, menu or code');
    input.setAttribute('aria-label',input.placeholder);
    this.el('button').textContent=t('English','Deutsch');
    const groups=new Map();
    let count=0;
    for(const a of items){
      const path=a.path[l];
      if(![...a.names,a.raw,a.code,...a.path].join(' ').toLowerCase().includes(q)) continue;
      const groupKey=a.path[0]+'|'+a.page;
      if(!groups.has(groupKey)) groups.set(groupKey,{path,rows:[],page:a.page});
      const state=this.states?.[this.config?.entities?.[a.code]??this.links?.[a.code]];
      let value=this.background?t('Noch ohne Messwert','Awaiting reading'):
        a.exposed?t('Ohne Zuordnung','Unlinked'):t('Keine HA-Entität','No HA entity');
      if(state) value=['unknown','unavailable'].includes(state.state)?t('Nicht verfügbar','Unavailable'):
        state.state+' '+(state.attributes.unit_of_measurement||'');
      groups.get(groupKey).rows.push([a,value]);
      count++;
    }
    this.el('h2').textContent=t('Parameterübersicht','Parameter index')+' · '+count+' / '+items.length;
    if(this.background){
      const b=this.background;
      this.el('h2').textContent+=t(' · Hintergrund ',' · Background ')+(b.fresh??0)+' / '+(b.target??'…');
    }
    this.el('p').textContent=(this.config?(this.missing?t('Sprachsignal fehlt · ','Language unavailable · '):''):
      t('Vorschau ohne Live-Daten · ','Preview without live data · '))+
      t('Brötje 7709620-05 · Seiten belegen Menüs, Adressen stammen aus dem Katalog. * Bezeichnung prüfen.',
        'Brötje 7709620-05 · Pages document menus. Addresses come from the catalogue. * Check wording.');
    const signature=JSON.stringify([l,q,[...groups]]);
    if(signature===this.last) return;
    this.last=signature;
    const open=new Set([...area.querySelectorAll('details[open]')].map(d=>d.dataset.key));
    area.replaceChildren();
    function add(parent,tag,text=''){
      const e=document.createElement(tag);e.textContent=text;parent.append(e);return e;
    }
    const nodes=new Map();
    for(const [key,g] of [...groups].sort((a,b)=>(a[1].page||999)-(b[1].page||999))){
      let d=area;
      const parts=g.path.split(' › ');
      const keys=key.split('|')[0].split(' › ');
      if(!g.page){parts.unshift(t('Technische Gruppen · Menü ungeklärt','Technical groups · menu unconfirmed'));keys.unshift('pending')}
      let branch='';
      for(const [i,part] of parts.entries()){
        branch+='/'+keys[i];
        if(!nodes.has(branch)){
          const child=add(d,'details');
          child.dataset.key=branch;child.open=!!q||open.has(branch);
          const summary=add(child,'summary',part);
          if(!g.page) summary.className='provisional';
          nodes.set(branch,{child,summary,n:0});
        }
        const node=nodes.get(branch);
        d=node.child;node.n+=g.rows.length;
        node.summary.textContent=part+' · '+node.n;
      }
      if(g.page) add(d,'aside',t('Seite ','Page ')+g.page);
      for(const [a,v] of g.rows){
        const row=add(d,'article'), name=add(row,'div',a.names[l]+' ('+a.code+')'+(a.review?' *':''));
        if(a.specialist||a.restricted) row.className='expert';
        if(a.specialist) add(name,'aside',t('Fachmannebene · nur Anzeige','Specialist level · read-only'));
        if(a.restricted) add(name,'aside',t('Eingeschränkt · Zuordnung vorläufig','Restricted · provisional classification'));
        if(a.raw!==a.names[l] && l===0) add(name,'aside',a.raw);
        add(row,'b',v);
      }
    }
  }
}
customElements.define('heliotherm-menu',Menu);
