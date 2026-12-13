"""Consolidated offline service, deliberately not imported by HA runtime."""
from time import monotonic
from simulate_native_worker import OfflineWorker, BusyError
from simulate_native_journal import Journal, JournalBlocked, JournaledSimulation
from simulate_native_diagnostics import snapshot
from simulate_native_protocol import FixtureWire, ProtocolSimulation


class OfflineNativeService(OfflineWorker):
    """One fixture generation per service; restart with a fresh fixture if needed.

    Inherit shielded completion and shutdown, and hold the engine session across
    durable reservation, the simulated exchange and durable completion.
    """
    def __init__(self, engine, journal, simulation):
        if type(journal) is not Journal:
            raise TypeError('Offline journal required')
        super().__init__(engine, simulation)
        if type(simulation.wire) is not FixtureWire or simulation.wire._bounded is None or simulation.wire.events:
            raise TypeError('Unused bounded fixture required')
        self.journal = journal
        self._used = False

    def _execute(self, number, value, expires):
        with self.engine.exclusive_session() as acquired:
            if not acquired:
                raise BusyError('Communication occupied')
            if monotonic() >= expires:
                raise TimeoutError('Expired before transaction start')
            if self._used:
                raise BusyError('Fixture generation already consumed')
            self._used = True
            return JournaledSimulation(self.journal, self.simulation).execute(number, value)

    def diagnostics(self):
        return snapshot(self.journal)

    def reconcile_fixture(self, token, wire, *, acknowledged=False, expected_observed=None):
        """Synchronous offline review only; never clear a live transaction."""
        if self.active is not None or self.closed:
            raise BusyError('Worker closed or busy')
        if type(wire) is not FixtureWire or wire._bounded is None or wire.events:
            raise TypeError('Unused bounded fixture required')
        with self.engine.exclusive_session() as acquired:
            if not acquired:
                raise BusyError('Communication occupied')
            return self.journal.reconcile_fixture(token, wire, acknowledged=acknowledged, expected_observed=expected_observed)
