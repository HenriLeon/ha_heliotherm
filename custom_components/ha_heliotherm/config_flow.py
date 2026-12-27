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
from homeassistant.data_entry_flow import FlowResult, section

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
from .native_control_preview import PREVIEW, control_sections, defaults as preview_defaults, staged_configuration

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
            PROTOCOL_MODBUS: "Modbus TCP (RCG)",
            PROTOCOL_NATIVE: "Native Heliotherm TCP (RS232)",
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
                errors[CONF_HOST] = "invalid_host"
            else:
                await self.async_set_unique_id(user_input[CONF_HOST])
                self._abort_if_unique_id_configured()
                if user_input[CONF_PROTOCOL] == PROTOCOL_NATIVE:
                    self._connection = user_input
                    return await self.async_step_native()
                return self.async_create_entry(
                    title=user_input[CONF_NAME], data=user_input
                )

        return self.async_show_form(
            step_id="user", data_schema=self.add_suggested_values_to_schema(
                DATA_SCHEMA, user_input or {}
            ), errors=errors
        )

    async def async_step_native(self, user_input=None):
        """Select terminology and catalogue coverage before the first poll."""
        if user_input is not None:
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=self._connection[CONF_NAME], data={**self._connection, **user_input}
            )
        return self.async_show_form(step_id="native", data_schema=vol.Schema({
            vol.Required(LANGUAGE, default=language({})): vol.In(LANGUAGES),
            vol.Required("native_full_catalogue", default=False): bool,
        }))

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
                # HA validates the nested schema. Persist only the existing flat keys.
                submitted = user_input
                user_input = {k: submitted[k] for k in (
                    CONF_HOST, CONF_PORT, LANGUAGE, "native_full_catalogue", PREVIEW
                ) if k in submitted}
                user_input.update(submitted["polling"])
                defaults = preview_defaults()
                for group, keys in control_sections():
                    # A cleared optional text field is omitted. Never reuse an old limit.
                    for key in keys:
                        user_input[key] = submitted[group].get(key, defaults[key])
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

        current = {**self.config_entry.data, **(user_input or {})}
        fields = {
            vol.Required(CONF_HOST, default=current[CONF_HOST]): cv.string,
            vol.Required(CONF_PORT, default=current[CONF_PORT]): cv.port,
        }
        if native:
            fields[vol.Required(
                LANGUAGE, default=language(current)
            )] = vol.In(LANGUAGES)
            fields[vol.Required("native_full_catalogue", default=current.get(
                "native_full_catalogue", False))] = bool
            fields[vol.Required(PREVIEW, default=current.get(PREVIEW, False))] = bool
            polling = {}
            for key, default, low, high in (
                (CONF_SCAN_INTERVAL, 60, 30, 600),
                (CONF_NATIVE_DELAY_MS, 50, 0, 500),
                (CONF_NATIVE_TIMEOUT, 5, 2, 15),
            ):
                polling[vol.Required(key, default=current.get(key, default))] = vol.All(
                    vol.Coerce(int), vol.Range(min=low, max=high)
                )
            fields[vol.Required("polling")] = section(vol.Schema(polling), {"collapsed": True})
            defaults = preview_defaults()
            for group, keys in control_sections():
                controls = {}
                for key in keys:
                    value = current.get(key, defaults[key])
                    if type(defaults[key]) is bool:
                        controls[vol.Required(key, default=value)] = bool
                    else:
                        controls[vol.Optional(key, description={"suggested_value": value})] = cv.string
                fields[vol.Required(group)] = section(vol.Schema(controls), {"collapsed": True})
        # HA chooses the translation file using the profile. Select the step
        # separately so parameter names follow the native entry in either UI.
        step_id = "init"
        if native:
            step_id = "terms_" + language(current)
        return self.async_show_form(step_id=step_id, data_schema=vol.Schema(fields), errors=errors)

    async def async_step_terms_de(self, user_input=None):
        return await self.async_step_init(user_input)

    async def async_step_terms_en(self, user_input=None):
        return await self.async_step_init(user_input)
