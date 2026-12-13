import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from simulate_native_journal import Journal, JournaledSimulation
from simulate_native_protocol import FixtureWire, ProtocolSimulation
from test_native_protocol import frame

class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'journal.sqlite'
        self.j = Journal.initialize(self.path)

    def execute(self, replies, value=20.5, **kwargs):
        sim = ProtocolSimulation(FixtureWire(replies, **kwargs), approved={('SP',69)}, limits={('SP',69):(18,22)})
        return JournaledSimulation(self.j, sim).execute(69, value)

    def test_confirmed_fields(self):
        self.execute([frame(),frame('20.5'),frame('20.5')])
        a,b = self.j.history()
        self.assertEqual((a['event'],b['event'],b['outcome']),('reserved','completed','confirmed'))
        self.assertEqual((b['number'],b['previous'],b['requested'],b['observed']),(69,'20.0','20.5','20.5'))
        self.assertEqual(a['token'],b['token'])
        self.assertIsNotNone(datetime.fromisoformat(b['timestamp']).tzinfo)

    def test_multiple_transactions_persist(self):
        self.execute([frame()],20)
        self.execute([],23)
        rows = Journal(self.path).history()
        self.assertEqual([r['outcome'] for r in rows],['pending','unchanged','pending','rejected'])
        self.assertNotEqual(rows[0]['token'],rows[2]['token'])

    def test_uncertain_and_reconciliation(self):
        self.execute([frame()],short_at=2)
        a,b = self.j.history()
        self.assertEqual(b['outcome'],'uncertain')
        self.assertIsNone(b['observed'])
        self.assertTrue(b['reason'])
        self.j.reconcile_fixture(a['token'],FixtureWire([frame('20.5')]),acknowledged=True,expected_observed=20.5)
        c = self.j.history()[-1]
        self.assertEqual((c['event'],c['observed'],c['token']),('reconciled','20.5',a['token']))

    def test_mismatch(self):
        self.execute([frame(),frame(),frame()])
        self.assertEqual(self.j.history()[-1]['outcome'],'mismatch')
        self.assertEqual(self.j.state()[3],'mismatch')

    def test_reservation_audit_failure(self):
        with patch.object(self.j,'_append',side_effect=sqlite3.OperationalError('fixture')):
            with self.assertRaises(sqlite3.OperationalError): self.j.reserve(69,20.5)
        self.assertEqual(self.j.state()[3],'clear')
        self.assertEqual(self.j.history(),())

    def test_completion_audit_failure(self):
        append = self.j._append
        def fail(db,*args,**kwargs):
            if args[3]=='completed': raise sqlite3.OperationalError('fixture')
            return append(db,*args,**kwargs)
        with patch.object(self.j,'_append',side_effect=fail):
            with self.assertRaises(sqlite3.OperationalError): self.execute([frame(),frame('20.5'),frame('20.5')])
        self.assertEqual(self.j.state()[3],'pending')
        self.assertEqual(len(self.j.history()),1)

    def test_reconciliation_audit_failure(self):
        token=self.j.reserve(69,20.5)
        with patch.object(self.j,'_append',side_effect=sqlite3.OperationalError('fixture')):
            with self.assertRaises(sqlite3.OperationalError): self.j.reconcile_fixture(token,FixtureWire([frame()]),acknowledged=True,expected_observed=20)
        self.assertEqual(self.j.state()[3],'pending')

    def test_append_only(self):
        self.j.reserve(69,20.5)
        for sql in ('DELETE FROM audit','UPDATE audit SET outcome=\'clear\''):
            with self.assertRaises(sqlite3.IntegrityError):
                with self.j._transaction() as db: db.execute(sql)
        self.assertEqual(len(self.j.history()),1)

    def test_pagination(self):
        self.execute([frame()],20)
        first=self.j.history(limit=1)[0]
        self.assertEqual(self.j.history(after=first['sequence'])[0]['event'],'completed')
        for kwargs in ({'limit':0},{'limit':1001},{'after':-1},{'limit':True}):
            with self.assertRaises(ValueError): self.j.history(**kwargs)

    def test_missing_audit_fails_closed(self):
        with self.j._transaction() as db: db.execute('DROP TABLE audit')
        with self.assertRaises(sqlite3.OperationalError): self.j.reserve(69,20.5)

if __name__=='__main__': unittest.main(verbosity=2)
