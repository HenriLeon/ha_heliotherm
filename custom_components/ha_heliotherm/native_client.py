
import serial
import logging

from htheatpump import HtHeatpump

_LOGGER = logging.getLogger(__name__)


class NativeTcpHeatpump(HtHeatpump):
    """Native Heliotherm protocol over TCP."""

    def open_connection(self):

        if self._ser:
            raise IOError("Connection already open")

        self._ser = serial.serial_for_url(
            self._ser_settings["port"],
            timeout=self._ser_settings["timeout"]
        )

        _LOGGER.info("TCP connection established")


class NativeClient:
    """Native Heliotherm communication client."""

    def __init__(self, host, port=502, timeout=5):

        self.host = host
        self.port = port
        self.timeout = timeout

    def read_parameters(self, parameters):

        hp = NativeTcpHeatpump(
            f"socket://{self.host}:{self.port}",
            timeout=self.timeout
        )

        logged_in = False

        try:
            hp.open_connection()

            hp.login()
            logged_in = True

            _LOGGER.info("Heat pump login successful")

            values = {}

            for parameter in parameters:
                values[parameter] = hp.get_param(parameter)

            return values

        finally:

            try:
                if logged_in:
                    hp.logout()
                    _LOGGER.info("Heat pump logout successful")

            except Exception:
                _LOGGER.warning("Logout failed")

            finally:
                hp.close_connection()
                _LOGGER.info("Connection closed")
