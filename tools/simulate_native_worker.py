"""Offline lifecycle prototype; never connected to HA or a real transport."""
import asyncio
from time import monotonic
from simulate_native_protocol import ProtocolSimulation, FixtureWire


class BusyError(RuntimeError):
    pass


class OfflineWorker:
    def __init__(self, engine, simulation):
        if type(simulation) is not ProtocolSimulation or type(simulation.wire) is not FixtureWire:
            raise TypeError('Fixture simulation required')
        self.engine, self.simulation = engine, simulation
        self.active = None
        self.closed = False
        self.last_result = None

    def _execute(self, number, value, expires):
        with self.engine.exclusive_session() as acquired:
            if not acquired:
                raise BusyError('Communication occupied')
            if monotonic() >= expires:
                raise TimeoutError('Expired before transaction start')
            return self.simulation.execute(number, value)

    async def _publish(self, future):
        # Publish on the event loop before the public completion becomes visible.
        try:
            result = await future
            self.last_result = result
            return result
        finally:
            self.active = None

    @staticmethod
    def _consume_exception(task):
        # A detached caller must not leave an unobserved exception.
        if not task.cancelled():
            task.exception()

    async def execute(self, number, value, *, start_timeout=5):
        if self.closed or self.active is not None:
            raise BusyError('Worker closed or busy')
        if not 0 < start_timeout <= 60:
            raise ValueError('Invalid start timeout')
        self.last_result = None
        loop = asyncio.get_running_loop()
        future = loop.run_in_executor(None, self._execute, number, value, monotonic() + start_timeout)
        completion = loop.create_task(self._publish(future))
        self.active = completion
        completion.add_done_callback(self._consume_exception)
        # Caller cancellation must not cancel the underlying executor future.
        return await asyncio.shield(completion)

    async def shutdown(self):
        self.closed = True
        if self.active is not None:
            await asyncio.shield(self.active)
