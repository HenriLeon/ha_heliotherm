"""Read-only address-based native protocol reader (experimental dev.3)."""

import logging
import time

_LOGGER = logging.getLogger(__name__)


def parse_response(response, kind, number, expected_name=None):
    """Return original fields without guessing units or applying scaling."""
    if response.startswith("ERR,INVALID IDX"):
        return None
    parts = response.split(",")
    if parts[0] != kind:
        raise ValueError(f"Unexpected response type for {kind} {number}")
    fields = {}
    for part in parts[1:]:
        key, sep, value = part.partition("=")
        if sep:
            if key in fields:
                raise ValueError(f"Duplicate response field for {kind} {number}")
            fields[key] = value
    if fields.get("NR") != str(number) or not all(
        key in fields for key in ("ID", "NAME", "VAL")
    ):
        raise ValueError(f"Incomplete or mismatched response for {kind} {number}")
    if expected_name is not None and fields["NAME"] != expected_name:
        raise ValueError(f"Unexpected parameter name for {kind} {number}")
    return fields


def read_addresses(hp, requests, delay=0.2):
    """Read (type, number, expected name) tuples in one native session.

    Invalid addresses are skipped. Unexpected failures abort the session
    rather than risk interpreting a desynchronised response.
    """
    requests = list(requests)
    for kind, number, name in requests:
        if kind not in ("MP", "SP") or type(number) is not int or not 0 <= number <= 999:
            raise ValueError("Invalid parameter address")
        if (kind, number) == ("SP", 415):
            raise ValueError("Sensitive parameter excluded")
    if delay < 0:
        raise ValueError("Invalid query delay")
    results = {}
    connected = logged_in = completed = False
    try:
        hp.open_connection()
        connected = True
        hp.login()
        logged_in = True
        for kind, number, name in requests:
            hp.send_request(f"{kind},NR={number}")
            fields = parse_response(hp.read_response(), kind, number, name)
            results[(kind, number)] = fields
            if delay:
                time.sleep(delay)
        completed = True
        return results
    finally:
        # Do not transmit another command into a possibly desynchronised stream.
        try:
            if logged_in and completed:
                try:
                    hp.logout()
                except Exception:
                    _LOGGER.warning("Native logout failed")
                    raise
        finally:
            if connected:
                try:
                    hp.close_connection()
                except Exception:
                    _LOGGER.warning("Native connection cleanup failed")
                    if completed:
                        raise
