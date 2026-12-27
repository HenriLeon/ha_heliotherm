"""Actual preview entity classes with HA stubs; no real controller or HA runtime."""
import unittest
import types
import test_native_hub as hub_tests
from _heliotherm_polling_test.native_control_preview import control_sections, PREVIEW
from test_native_hub import stub
from _heliotherm_polling_test.native_control_preview import (defaults, staged_configuration, preview_bounds, observed_value, deny_change, customer_sp69_limits)


class FakeEntity:
    def async_write_ha_state(self):
        pass


class HAError(Exception):
    pass


stub('homeassistant.components.number', NumberEntity=FakeEntity, NumberMode=types.SimpleNamespace(BOX='box'))
stub('homeassistant.components.sensor', SensorEntity=FakeEntity)
stub('homeassistant.const', EntityCategory=types.SimpleNamespace(DIAGNOSTIC='diagnostic'))
stub('homeassistant.exceptions', HomeAssistantError=HAError)
from _heliotherm_polling_test.native_preview_entities import build_previews, build_status


def configured(n=69, low='18', high='22'):
    return {'native_control_preview': True, f'native_stage_{n}': True,
            f'native_min_{n}': low, f'native_max_{n}': high}


class ConfigurationTests(unittest.TestCase):
    def test_default_deny(self):
        self.assertEqual(staged_configuration({}), (False, {}))
        self.assertEqual(staged_configuration(defaults()), (False, {}))

    def test_stage_explicit_limits(self):
        preview, selected = staged_configuration(configured())
        self.assertTrue(preview)
        self.assertEqual(preview_bounds(69, selected), (18, 22, .5))
        self.assertEqual(preview_bounds(71, selected), (1, 10, 1))

    def test_customer_opt_in_separate_from_staging(self):
        self.assertIsNone(customer_sp69_limits(configured()))
        data={**configured(),'native_enable_customer_sp69':True}
        self.assertEqual(customer_sp69_limits(data),(18,22))
        for bad in ({'native_enable_customer_sp69':'true'},
                    {'native_control_preview':False},{'native_stage_69':False}):
            with self.assertRaises(ValueError):
                customer_sp69_limits({**data,**bad})

    def test_new_controls_require_local_verification(self):
        from _heliotherm_polling_test.native_control_preview import customer_limits, NUMBERS
        self.assertEqual(len(set(NUMBERS)),24)
        data={**configured(200,'20','20.5'),'native_enable_customer_sp200':True}
        with self.assertRaises(ValueError):
            customer_limits(data,200)
        data['native_verify_customer_sp200']=True
        self.assertEqual(customer_limits(data,200),(20,20.5))
        self.assertIsNone(customer_limits(configured(85,'40','41'),85))

    def test_negative_bounds(self):
        _, selected = staged_configuration(configured(72, '-5', '-2'))
        self.assertEqual(preview_bounds(72, selected), (-5, -2, 1))

    def test_invalid_bounds(self):
        for low, high in [('',''), ('18',''), ('22','18'), ('9','22'), ('18','26'), ('18.01','22'), ('18.1','22'), ('NaN','22'), ('18','Infinity'), (18,'22'), ('1'*25,'22')]:
            with self.subTest(low=low, high=high), self.assertRaises(ValueError):
                staged_configuration(configured(69, low, high))

    def test_boolean_strict(self):
        for key in ('native_control_preview','native_stage_69'):
            with self.assertRaises(ValueError):
                staged_configuration({**configured(), key:'true'})

    def test_unselected_partial_bounds_rejected(self):
        with self.assertRaises(ValueError):
            staged_configuration({'native_min_69':'18'})

    def test_unselected_complete_bounds_not_approved(self):
        self.assertEqual(staged_configuration({'native_min_69':'18','native_max_69':'22'}), (False, {}))

    def test_denial_even_staged(self):
        for n,v in [(69,20),(71,3),(72,-3),(415,0)]:
            with self.assertRaises(PermissionError):
                deny_change(n,v)

    def test_invalid_observed_values(self):
        for v in (None,True,'20',float('nan'),26,20.01,20.1):
            self.assertIsNone(observed_value(69,v))
        self.assertEqual(observed_value(69,20),20)


class PreviewTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.hub,self.hp=hub_tests.HubTests().make_hub()
        self.addAsyncCleanup(self.hub.async_shutdown)
        self.device={'identifiers':{('ha_heliotherm','test')}}

    def previews(self, data=None):
        return build_previews('test',self.hub,self.device,configured() if data is None else data)

    async def test_names_and_option_labels(self):
        import json
        import re
        from pathlib import Path
        from _heliotherm_polling_test.native_terms import display, language, LANGUAGE
        self.assertEqual(language({}), 'en')
        self.assertEqual(language({LANGUAGE:'en'}), 'en')
        self.assertEqual(language({LANGUAGE:'de'}), 'de')
        root = Path(__file__).resolve().parents[1] / 'custom_components/ha_heliotherm'
        for lang in ('de', 'en'):
            self.hub.parameter_language = lang
            forms = [json.loads(path.read_text(encoding='utf8'))['options']['step']['terms_'+lang]['sections']
                     for path in (root / 'strings.json', *(root / 'translations').glob('*.json'))]
            for p in self.hub.parameter_index.values():
                title = display(p,self.hub)
                self.assertTrue(title.endswith(f' ({p.kind}{p.number})'))
                self.assertTrue(title.split(' (')[0].strip())
            for key in defaults():
                if match := re.search(r'(\d+)$',key):
                    n = int(match.group())
                    p = next(p for p in self.hub.parameter_index.values() if p.address == ('SP',n))
                    for fields in forms:
                        group = fields[f'sp_{n}']
                        self.assertEqual(group['name'], display(p,self.hub))
                        self.assertTrue(group['data'][key])
            data = {**configured(),'native_enable_customer_sp69':True}
            control = next(e for e in self.previews(data) if e._parameter.number == 69)
            self.assertEqual(control._attr_name, 'test '+display(control._parameter,self.hub))
        self.assertEqual(self.hp.requests,[])

    async def test_customer_entity_only_sp69_with_separate_id(self):
        data={**configured(),'native_enable_customer_sp69':True}
        entities=self.previews(data)
        room=next(e for e in entities if e._parameter.number==69)
        self.assertTrue(room._attr_entity_registry_enabled_default)
        self.assertTrue(room._attr_unique_id.endswith('_customer_control'))
        self.assertFalse(room.available)
        for e in entities:
            if e is not room:
                self.assertFalse(e._attr_available)
                with self.assertRaises(HAError):
                    await e.async_set_native_value(20)
        with self.assertRaises(HAError):
            await room.async_set_native_value(20)
        self.assertEqual(self.hp.requests,[])

    async def test_customer_entity_uses_context_and_refresh(self):
        from _heliotherm_polling_test.native_write_journal import Result, Outcome
        from decimal import Decimal
        from unittest.mock import AsyncMock
        room=next(e for e in self.previews({**configured(),'native_enable_customer_sp69':True}) if e._parameter.number==69)
        await room.async_added_to_hass()
        self.hp.overrides[('SP',69)]='20.0'
        await self.hub.async_refresh_modbus_data()
        self.hub.write_runtime=types.SimpleNamespace(async_request_change=AsyncMock(return_value=Result(Outcome.CONFIRMED,Decimal('20'),Decimal('20.5'),Decimal('20.5'))))
        room._context=types.SimpleNamespace(user_id='admin')
        self.assertTrue(room.available)
        self.hp.overrides[('SP',69)]='20.5'
        await room.async_set_native_value(20.5)
        self.hub.write_runtime.async_request_change.assert_awaited_once_with(69,20.5,context=room._context)
        self.assertEqual(room.native_value,20.5)
        self.hub.write_runtime=None

    async def test_grouped_customer_controls(self):
        data = {}
        for n, low, high in ((69,'18','22'), (71,'3','4'), (72,'-4','-3')):
            data.update(configured(n,low,high))
            data[f'native_enable_customer_sp{n}'] = True
        entities = self.previews(data)
        self.assertEqual(len(entities), 3)
        self.assertEqual({e._parameter.number for e in entities}, {69,71,72})
        self.assertTrue(all(e._attr_unique_id.endswith('_customer_control') for e in entities))
        status = build_status('test',self.hub,self.device,data)[0]
        self.assertEqual(status._attr_extra_state_attributes['approved_parameters'], [69,71,72])
        data['native_enable_customer_sp72'] = False
        entities = self.previews(data)
        self.assertTrue(next(e for e in entities if e._parameter.number==72)._attr_unique_id.endswith('_control_preview'))

    async def test_extended_opt_in_only_with_narrow_limits(self):
        from _heliotherm_polling_test.native_control_preview import customer_limits
        data = configured(76,'17','18')
        data['native_enable_customer_sp76'] = True
        self.assertEqual(customer_limits(data,76),(17,18))
        self.assertIsNone(customer_limits(data,80))
        self.assertTrue(any(e._parameter.number == 76 and
                            e._attr_unique_id.endswith('_customer_control')
                            for e in self.previews(data)))
        for bad in ('19','17','17.5'):
            with self.assertRaises(ValueError):
                staged_configuration({**data,'native_max_76':bad})

    async def test_no_default_entities(self):
        self.assertEqual(self.previews({}),[])
        self.assertEqual(build_status('test',self.hub,self.device,{}),[])

    async def test_metadata_and_unique_ids(self):
        entities=self.previews()
        self.assertEqual(len(entities),3)
        self.assertEqual(len({e._attr_unique_id for e in entities}),3)
        for e in entities:
            self.assertFalse(e._attr_available)
            self.assertFalse(e._attr_entity_registry_enabled_default)
            self.assertFalse(e.extra_state_attributes['write_authorized'])
        room=next(e for e in entities if e._parameter.number==69)
        self.assertEqual((room._attr_native_min_value,room._attr_native_max_value,room._attr_native_step),(18,22,.5))
        self.assertEqual(room._attr_native_unit_of_measurement,'°C')

    async def test_setters_fail_without_io(self):
        for e in self.previews():
            with self.assertRaises(HAError):
                await e.async_set_native_value(20)
        self.assertEqual(self.hp.requests,[])

    async def test_subscription_and_no_optimistic_state(self):
        room=next(e for e in self.previews() if e._parameter.number==69)
        await room.async_added_to_hass()
        self.hp.overrides[('SP',69)]='20.5'
        self.assertTrue(await self.hub.async_refresh_modbus_data())
        self.assertEqual(room.native_value,20.5)
        self.assertFalse(room._attr_available)
        with self.assertRaises(HAError):
            await room.async_set_native_value(21)
        self.assertEqual(room.native_value,20.5)
        await room.async_will_remove_from_hass()
        self.assertNotIn(room._updated,self.hub._extra_subscriptions)

    async def test_status_not_authorization(self):
        status=build_status('test',self.hub,self.device,configured())[0]
        self.assertEqual(status._attr_native_value,'disabled')
        attrs=status._attr_extra_state_attributes
        self.assertEqual(attrs['staged_parameters'],[69])
        self.assertEqual(attrs['approved_parameters'],[])
        self.assertIsNone(attrs['confirmed'])
        self.assertEqual(attrs['journal_health'],'not_connected')

    async def test_invalid_config_fails_closed(self):
        data=configured(69,'9','22')
        self.assertEqual(self.previews(data),[])
        status=build_status('test',self.hub,self.device,data)[0]
        self.assertFalse(status._attr_extra_state_attributes['configuration_valid'])

    async def test_modbus_isolation(self):
        hub=types.SimpleNamespace(is_native=False)
        self.assertEqual(build_previews('test',hub,self.device,configured()),[])
        self.assertEqual(build_status('test',hub,self.device,configured()),[])


class OptionsFlowTests(unittest.IsolatedAsyncioTestCase):
    """Execute the actual options method with explicit HA/voluptuous stubs.

    This checks orchestration, not the real HA schema or frontend rendering.
    """
    def make_flow(self, protocol='native_tcp'):
        import ast
        from pathlib import Path
        path = Path(__file__).resolve().parents[1] / 'custom_components/ha_heliotherm/config_flow.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        klass = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'OptionsFlowHandler')
        method = next(n for n in klass.body if getattr(n, 'name', None) == 'async_step_init')
        module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0),method],type_ignores=[])
        optional = {}
        def optional_field(key, *, description):
            optional[key] = description
            return key
        from _heliotherm_polling_test.native_terms import LANGUAGE, LANGUAGES, language
        vol = types.SimpleNamespace(Required=lambda key,default=None: key, Optional=optional_field, In=dict,
            Schema=lambda x:x, All=lambda *a:a, Coerce=lambda x:x, Range=lambda **kw:kw)
        ns = dict(vol=vol, LANGUAGE=LANGUAGE, LANGUAGES=LANGUAGES, language=language,
            control_sections=control_sections, PREVIEW=PREVIEW, section=lambda schema,opts:schema,
            cv=types.SimpleNamespace(string=str,port=int),
            CONF_PROTOCOL='protocol', DEFAULT_PROTOCOL='modbus', PROTOCOL_NATIVE='native_tcp',
            CONF_HOST='host', CONF_PORT='port', CONF_SCAN_INTERVAL='scan_interval',
            CONF_NATIVE_DELAY_MS='native_delay_ms', CONF_NATIVE_TIMEOUT='native_timeout',
            staged_configuration=staged_configuration, preview_defaults=defaults)
        exec(compile(ast.fix_missing_locations(module),str(path),'exec'),ns)
        events=[]
        async def reload(entry_id):
            events.append(('reload',entry_id))
        entry=types.SimpleNamespace(data={'host':'offline','port':502,'protocol':protocol}, options={},entry_id='offline')
        def update(entry, **kwargs):
            events.append(('update',kwargs['data']))
        flow=types.SimpleNamespace(config_entry=entry, optional=optional,
            hass=types.SimpleNamespace(config=types.SimpleNamespace(language='en'),
                config_entries=types.SimpleNamespace(async_update_entry=update,async_reload=reload)),
            async_show_form=lambda **kw:kw,async_create_entry=lambda **kw:kw)
        async def submit(flow, data=None):
            if data is not None and protocol=='native_tcp':
                data = dict(data)
                data['polling'] = {'scan_interval':90,'native_delay_ms':50,'native_timeout':5}
                for group, keys in control_sections():
                    data[group] = {key:data.pop(key) for key in keys if key in data}
            return await ns['async_step_init'](flow,data)
        return flow,submit,events

    async def test_installation_protocol_paths(self):
        import ast
        from pathlib import Path
        from _heliotherm_polling_test.native_terms import LANGUAGE, LANGUAGES, language
        path = Path(__file__).resolve().parents[1] / 'custom_components/ha_heliotherm/config_flow.py'
        tree = ast.parse(path.read_text(encoding='utf8'))
        cls = next(node for node in tree.body if getattr(node,'name',None)=='ConfigFlow')
        methods = [node for node in cls.body if isinstance(node,ast.AsyncFunctionDef)]
        ns = dict(CONF_HOST='host', CONF_NAME='name', CONF_PROTOCOL='protocol',
                  PROTOCOL_NATIVE='native_tcp', LANGUAGE=LANGUAGE, LANGUAGES=LANGUAGES,
                  language=language, host_valid=lambda host:bool(host), DATA_SCHEMA={},
                  vol=types.SimpleNamespace(Required=lambda key,default:(key,default),
                                            Schema=dict, In=dict))
        exec(compile(ast.Module(body=methods,type_ignores=[]),str(path),'exec'),ns)
        async def set_id(host):
            self.assertEqual(host,'offline')
        flow=types.SimpleNamespace(_host_in_configuration_exists=lambda host:False,
            async_set_unique_id=set_id,_abort_if_unique_id_configured=lambda:None,
            async_create_entry=lambda **kw:kw,async_show_form=lambda **kw:kw,
            add_suggested_values_to_schema=lambda schema,data:data)
        flow.async_step_native=lambda:ns['async_step_native'](flow)
        data=dict(name='Example',host='offline',port=502,protocol='modbus')
        self.assertEqual((await ns['async_step_user'](flow,data))['data'],data)
        invalid=await ns['async_step_user'](flow,dict(data,host=''))
        self.assertEqual(invalid['errors'],{'host':'invalid_host'})
        data['protocol']='native_tcp'
        result=await ns['async_step_user'](flow,data)
        self.assertEqual(result['step_id'],'native')
        self.assertEqual(dict(result['data_schema'].keys()),{LANGUAGE:'en','native_full_catalogue':False})
        choices={LANGUAGE:'de','native_full_catalogue':True}
        entry=await ns['async_step_native'](flow,choices)
        self.assertEqual(entry['data'],{**data,**choices})

    async def test_native_form_has_staging_fields(self):
        flow,step,events=self.make_flow()
        result=await step(flow)
        self.assertEqual(result['data_schema']['native_parameter_language'], {'de':'Deutsch','en':'English'})
        schema = result['data_schema']
        covered = {PREVIEW}
        for group,keys in control_sections():
            self.assertEqual(list(schema[group]),keys)
            covered.update(keys)
        self.assertEqual(covered,set(defaults()))
        self.assertEqual(len(list(control_sections())),24)
        self.assertEqual(set(schema['polling']),{'scan_interval','native_delay_ms','native_timeout'})
        self.assertFalse(events)

    async def test_independent_terminology(self):
        for profile, terms in [('en','de'),('de','en')]:
            flow,step,events=self.make_flow()
            flow.hass.config.language=profile
            flow.config_entry.data['native_parameter_language']=terms
            result=await step(flow)
            self.assertEqual(result['step_id'],'terms_'+terms)
            self.assertFalse(events)

    async def test_language_change_preserves_limits(self):
        flow,step,events=self.make_flow()
        data={**configured(), 'native_parameter_language':'de'}
        await step(flow,data)
        self.assertEqual(events[0][1]['native_parameter_language'],'de')
        self.assertEqual(staged_configuration(events[0][1]),staged_configuration(data))
        self.assertEqual(events[1],('reload','offline'))

    async def test_limits_are_optional_without_schema_defaults(self):
        flow,step,events=self.make_flow()
        flow.config_entry.data.update(native_min_69='18', native_max_69='22')
        await step(flow)
        self.assertEqual(set(flow.optional), {f'native_{bound}_{n}' for n in __import__('_heliotherm_polling_test.native_control_preview',fromlist=['NUMBERS']).NUMBERS for bound in ('min','max')})
        self.assertEqual(flow.optional['native_min_69'], {'suggested_value':'18'})
        self.assertFalse(events)

    async def test_omitted_unstaged_limits_clear_previous_values(self):
        flow,step,events=self.make_flow()
        flow.config_entry.data.update(configured())
        await step(flow,{'native_control_preview':True,'native_stage_69':False})
        data=events[0][1]
        self.assertEqual(data['native_min_69'],'')
        self.assertEqual(data['native_max_69'],'')
        self.assertEqual(staged_configuration(data),(True,{}))

    async def test_omitted_staged_limits_do_not_reuse_previous_values(self):
        flow,step,events=self.make_flow()
        flow.config_entry.data.update(configured())
        result=await step(flow,{'native_control_preview':True,'native_stage_69':True})
        self.assertEqual(result['errors'],{'base':'invalid_native_limits'})
        self.assertFalse(events)

    async def test_blank_unstaged_form_submits(self):
        flow,step,events=self.make_flow()
        await step(flow,{**defaults(),'native_control_preview':True})
        self.assertEqual(staged_configuration(events[0][1]),(True,{}))

    async def test_invalid_input_does_not_update_or_reload(self):
        flow,step,events=self.make_flow()
        result=await step(flow,configured(69,'','22'))
        self.assertEqual(result['errors'],{'base':'invalid_native_limits'})
        self.assertFalse(events)

    async def test_valid_input_staged_then_reload(self):
        flow,step,events=self.make_flow()
        await step(flow,configured())
        self.assertEqual(events[0][0],'update')
        self.assertTrue(events[0][1]['native_stage_69'])
        self.assertEqual(events[0][1]['scan_interval'],90)
        self.assertNotIn('polling', events[0][1])
        self.assertNotIn('sp_69', events[0][1])
        self.assertNotIn('approved_writes',events[0][1])
        self.assertEqual(events[1],('reload','offline'))

    async def test_modbus_form_unchanged(self):
        flow,step,events=self.make_flow('modbus')
        result=await step(flow)
        self.assertEqual(set(result['data_schema']),{'host','port'})
        self.assertFalse(events)


if __name__=='__main__':
    unittest.main(verbosity=2)
