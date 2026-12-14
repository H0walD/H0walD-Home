"""Einrichtung und Optionen über die Oberfläche."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback

from .const import CONF_SIDEBAR, DOMAIN, PANEL_TITLE


class H0waldHomeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Config Flow für H0walD Home."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title=PANEL_TITLE, data={}, options={CONF_SIDEBAR: user_input.get(CONF_SIDEBAR, True)})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Optional(CONF_SIDEBAR, default=True): bool}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return H0waldHomeOptionsFlow()


class H0waldHomeOptionsFlow(OptionsFlow):
    """Optionen: Editor in der Seitenleiste zeigen oder nicht."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        cur = self.config_entry.options.get(CONF_SIDEBAR, True)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({vol.Optional(CONF_SIDEBAR, default=cur): bool}),
        )
