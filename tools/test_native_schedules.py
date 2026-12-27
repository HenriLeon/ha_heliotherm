"""Synthetic schedule exchanges. No controller access."""
import unittest
from contextlib import nullcontext
from unittest.mock import Mock
from test_native_hub import FakeHass
from _heliotherm_polling_test.native_schedules import read_schedule, snapshot

PROGRAM = "PRI0,NAME=Warmwasser,EAD=7,NOS=2,STE=15,NOD=7,ACS=0,US=1"


class ScheduleTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = Mock()
        self.engine.settings.timeout = 4
        self.engine.exclusive_session.return_value = nullcontext(True)
        self.hp = self.engine._factory.return_value
        self.hp.read_response.side_effect = ["SUM=1", PROGRAM] + [
            f"PRE,PR=0,DAY={day},EV={slot},ST=1,BEG=03:30,END=24:00"
            for day in range(7) for slot in range(7)]

    def test_inventory(self):
        result = read_schedule(self.engine, None)
        self.assertEqual(result["programs"][0]["name"], "Warmwasser")
        self.hp.send_request.assert_called_once_with("PRL")
        self.hp.logout.assert_called_once()
        self.hp.close_connection.assert_called_once()

    def test_week(self):
        result = read_schedule(self.engine, 0)
        self.assertEqual(result["week"][6]["entries"][6]["end"], "24:00")
        self.assertEqual([c.args[0] for c in self.hp.send_request.call_args_list],
                         ["PRL"] + [f"PRE,PR=0,DAY={d},EV={n}" for d in range(7) for n in range(7)])

    def test_bad_reply(self):
        for frame in ("PRE,PR=0,DAY=1,EV=0,ST=1,BEG=00:00,END=24:00",
                      "PRE,PR=0,DAY=0,EV=0,ST=1,BEG=00:00,END=24:01",
                      "PRE,PR=0,DAY=0,EV=0,ST=1,ST=0,BEG=00:00,END=24:00",
                      "ERR,INVALID IDX"):
            self.hp.read_response.side_effect = ["SUM=1", PROGRAM, frame]
            with self.assertRaises(ValueError):
                read_schedule(self.engine, 0)
        self.hp.logout.assert_not_called()
        self.assertEqual(self.hp.close_connection.call_count, 4)

    def test_bounds(self):
        for frames in (["SUM=99"], ["SUM=0"], ["SUM=1", PROGRAM.replace("EAD=7", "EAD=8")]):
            self.hp.read_response.side_effect = frames
            with self.assertRaises(ValueError):
                read_schedule(self.engine, 0)
        self.assertEqual(self.hp.send_request.call_count, 3)

    def test_busy(self):
        self.engine.exclusive_session.return_value = nullcontext(False)
        with self.assertRaises(RuntimeError):
            read_schedule(self.engine, None)
        self.engine._factory.assert_not_called()

    async def test_hub(self):
        hub = Mock(_closed=False, available=True, diagnostics={"poll_status":"success"},
                   _active_task=None, _schedule_task=None, _engine=self.engine, _hass=FakeHass())
        result = await snapshot(hub, None)
        self.assertEqual(len(result["programs"]), 1)
        hub._closed = True
        with self.assertRaises(RuntimeError):
            await snapshot(hub, None)


if __name__ == "__main__":
    unittest.main()
