/* Offline rendering smoke test. Run after build_menu_preview.py. */
const assert = require('node:assert/strict');
class Element {
  set lang(value){throw Error('Do not mutate native language attributes during construction')}
  children = [];
  value = '';
  dataset = {};
  attachShadow(){return this}
  setAttribute(){}
  append(e){this.children.push(e)}
  replaceChildren(){this.children=[]}
  querySelectorAll(){return this.children.filter(c=>c.open)}
  querySelector(k){return this[k]??=new Element()}
}
global.HTMLElement=Element;
global.document={createElement:tag=>Object.assign(new Element(),{tag})};
global.customElements={define:(name,Card)=>{
  const card=new Card();
  const all=e=>e.tag==='article'?[e]:e.children.flatMap(all);
  const rows=()=>all(card.section);
  assert.equal(rows().length,575);
  const allCodes=()=>rows().map(r=>r.children[0].textContent.match(/\(([MS]P\d+)\)$/)[1]);
  const codes=allCodes();
  assert.equal(new Set(codes).size,575);
  card.setConfig({poll_status:'sensor.status'});
  for(const lang of ['en','de']){
    card.hass={language:lang==='de'?'en':'de',states:{
      'sensor.status':{attributes:{parameter_language:lang}}
    }};
    assert.deepEqual(allCodes().sort(),[...codes].sort());
    const row=code=>rows()[allCodes().indexOf(code)];
    assert.equal(row('SP13').children[0].textContent,lang==='de'?'Betriebsart (SP13)':'Operating mode (SP13)');
    for (const code of ['SP199','MP96','SP460']) {
      assert.equal(row(code).className,'expert');
      assert.match(row(code).children[0].children[0].textContent,lang==='de'?/nur Anzeige/:/read-only/);
    }
    assert.ok(rows().every(r=>!r.onclick && r.children[1].tag==='b'));
  }
  card.input.value='SP252';
  card.input.oninput();
  assert.equal(rows()[0].children[0].textContent,'Lebenszeichen – Intervall (SP252)');
  card.input.value='SP250';
  card.input.oninput();
  assert.equal(rows().length,1);
  assert.match(rows()[0].children[0].textContent,/VL_T min/);
  card.setConfig({poll_status:'sensor.status',entities:{SP250:'sensor.test'}});
  for(const lang of ['en','de']){
    card.hass={language:lang==='de'?'en':'de',states:{
      'sensor.status':{attributes:{parameter_language:lang}},
      'sensor.test':{attributes:{unit_of_measurement:'Â°C'},state:'30'}
    }};
    assert.match(rows()[0].children[0].textContent,lang==='de'?/VL_T min/:/Mixing circuit/);
    assert.equal(rows()[0].children[1].textContent,'30 Â°C');
  }
  card.hass={states:{}};
  assert.doesNotMatch(rows()[0].children[1].textContent,/30/);
  card.setConfig({poll_status:'sensor.status'});
  card.hass={entities:{'sensor.status':{config_entry_id:'a'},one:{config_entry_id:'a'},two:{config_entry_id:'b'}},
    states:{'sensor.status':{attributes:{parameter_language:'de'}},
      one:{state:'31',attributes:{heliotherm_address:'SP250'}},
      two:{state:'51',attributes:{heliotherm_address:'SP250'}}}};
  assert.equal(rows()[0].children[1].textContent.trim(),'31');
  console.log('575 rows, search, independent language and state removal passed');
}};
require('../dist/menu/menu-card.js');
