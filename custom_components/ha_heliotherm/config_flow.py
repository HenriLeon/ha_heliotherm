"""Config flow for HaHeliotherm integration."""
from __future__ import annotations

import ipaddress
import re

import logging
from typing import Any

import homeassistant.helpers.config_validation as cv

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT, CONF_SCAN_INTERVAL

from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult

from .const import (
    DOMAIN,
    DEFAULT_NAME,
    DEFAULT_PORT,
    CONF_PROTOCOL,
    PROTOCOL_MODBUS,
    PROTOCOL_NATIVE,
    DEFAULT_PROTOCOL,
    CONF_NATIVE_DELAY_MS,
    CONF_NATIVE_TIMEOUT,
)

from .native_terms import LANGUAGE, LANGUAGES, language
from .native_control_preview import defaults as preview_defaults, staged_configuration

_LOGGER = logging.getLogger(__name__)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(
            CONF_NAME, default=DEFAULT_NAME
        ): cv.string,

        vol.Required(
            CONF_HOST
        ): cv.string,

        vol.Required(
            CONF_PORT, default=DEFAULT_PORT
        ): cv.port,

        vol.Required(
            CONF_PROTOCOL, default=DEFAULT_PROTOCOL
        ): vol.In({
            PROTOCOL_MODBUS: "Modbus TCP",
            PROTOCOL_NATIVE: "Native Heliotherm TCP",
        }),
    }
)

def host_valid(host):
    """Return True if hostname or IP address is valid."""

    try:
        ipaddress.ip_address(host)
        return True

    except ValueError:
        disallowed = re.compile(r"[^a-zA-Z\d\-]")

        return all(
            x and not disallowed.search(x)
            for x in host.split(".")
        )


@callback
def ha_heliotherm_modbus_entries(hass: HomeAssistant):
    """Return the hosts already configured."""
    return set(
        entry.data[CONF_HOST] for entry in hass.config_entries.async_entries(DOMAIN)
    )


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for HaHeliotherm."""

    VERSION = 1

    def _host_in_configuration_exists(self, host) -> bool:
        """Return True if host exists in configuration."""
        if host in ha_heliotherm_modbus_entries(self.hass):
            return True
        return False

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            host = user_input[CONF_HOST]

            if self._host_in_configuration_exists(host):
                errors[CONF_HOST] = "already_configured"
            elif not host_valid(user_input[CONF_HOST]):
                errors[CONF_HOST] = "invalid host IP"
            else:
                await self.async_set_unique_id(user_input[CONF_HOST])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input[CONF_NAME], data=user_input
                )

        return self.async_show_form(
            step_id="user", data_schema=DATA_SCHEMA, errors=errors
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        return OptionsFlowHandler()


class OptionsFlowHandler(config_entries.OptionsFlow):

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:

        errors = {}
        native = self.config_entry.data.get(CONF_PROTOCOL, DEFAULT_PROTOCOL) == PROTOCOL_NATIVE
        if user_input is not None:
            if native:
                # Optional text fields can be omitted by the HA frontend when cleared.
                # Never silently retain an old limit in that case.
                user_input = {
                    **{key: default for key, default in preview_defaults().items()
                       if isinstance(default, str)},
                    **user_input,
                }
                try:
                    staged_configuration({**self.config_entry.data, **user_input})
                except ValueError:
                    errors["base"] = "invalid_native_limits"

        if user_input is not None and not errors:
            new_data = {
                **self.config_entry.data,
                **user_input,
            }

            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data=new_data,
                options=self.config_entry.options,
            )

            await self.hass.config_entries.async_reload(
                self.config_entry.entry_id
            )

            return self.async_create_entry(
                title="", data={}
            )

        fields = {
            vol.Required(CONF_HOST, default=self.config_entry.data[CONF_HOST]): cv.string,
            vol.Required(CONF_PORT, default=self.config_entry.data[CONF_PORT]): cv.port,
        }
        if self.config_entry.data.get(CONF_PROTOCOL, DEFAULT_PROTOCOL) == PROTOCOL_NATIVE:
            fields[vol.Required(
                LANGUAGE, default=language(user_input or self.config_entry.data)
            )] = vol.In(LANGUAGES)
            fields[vol.Required("native_full_catalogue", default=self.config_entry.data.get(
                "native_full_catalogue", False))] = bool
            for key, default, low, high in (
                (CONF_SCAN_INTERVAL, 60, 30, 600),
                (CONF_NATIVE_DELAY_MS, 50, 0, 500),
                (CONF_NATIVE_TIMEOUT, 5, 2, 15),
            ):
                fields[vol.Required(key, default=self.config_entry.data.get(key, default))] = vol.All(vol.Coerce(int), vol.Range(min=low, max=high))
            for key, default in preview_defaults().items():
                value = (user_input or {}).get(key, self.config_entry.data.get(key, default))
                if type(default) is bool:
                    fields[vol.Required(key, default=value)] = bool
                else:
                    # Suggested values are UI hints, not schema defaults.
                    fields[vol.Optional(key, description={"suggested_value": value})] = cv.string
        # HA chooses the translation file using the profile. Select the step
        # separately so parameter names follow the native entry in either UI.
        step_id = "init"
        if native:
            step_id = "terms_" + language(user_input or self.config_entry.data)
        return self.async_show_form(step_id=step_id, data_schema=vol.Schema(fields), errors=errors)

    async def async_step_terms_de(self, user_input=None):
        return await self.async_step_init(user_input)

    async def async_step_terms_en(self, user_input=None):
        return await self.async_step_init(user_input)
