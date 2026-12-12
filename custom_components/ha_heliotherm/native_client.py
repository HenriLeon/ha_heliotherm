
"""Native Heliotherm TCP communication client."""

import logging

import serial

from htheatpump import HtHeatpump

_LOGGER = logging.getLogger(__name__)


class NativeTcpHeatpump(HtHeatpump):
    """Native Heliotherm protocol over TCP."""

    def open_connection(self):

        if self._ser:
            raise IOError("Connection already open")

        self._ser = serial.serial_for_url(
            self._ser_settings["port"],
            timeout=self._ser_settings["timeout"],
        )

        _LOGGER.debug("TCP connection established")


class NativeClient:
    """Read-only native Heliotherm communication client."""

    def __init__(self, host, port=502, timeout=5):

        self.host = host
        self.port = port
        self.timeout = timeout

    def read_parameters(self, parameters):
        """Read multiple parameters in one session."""

        hp = NativeTcpHeatpump(
            f"socket://{self.host}:{self.port}",
            timeout=self.timeout,
        )

        connected = False
        logged_in = False
        consecutive_errors = 0

        values = {}

        try:

            hp.open_connection()
            connected = True

            hp.login()
            logged_in = True

            for parameter in parameters:

                try:

                    value = hp.get_param(parameter)

                    if value is None:
                        raise ValueError("No parameter value")

                    values[parameter] = value
                    consecutive_errors = 0

                except Exception as exc:

                    consecutive_errors += 1

                    _LOGGER.warning(
                        "Cannot read parameter %s: %s",
                        parameter,
                        exc,
                    )

                    if consecutive_errors >= 3:

                        _LOGGER.warning(
                            "Stopping current polling cycle "
                            "after three consecutive errors"
                        )

                        break

            return values

        finally:

            if logged_in:
                try:
                    hp.logout()
                except Exception as exc:
                    _LOGGER.debug(
                        "Heat pump logout failed: %s", exc
                    )

            if connected:
                try:
                    hp.close_connection()
                except Exception as exc:
                    _LOGGER.warning(
                        "Connection cleanup failed: %s", exc
                    )
