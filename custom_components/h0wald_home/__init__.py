"""H0walD Home: Dashboard-Editor als Panel für Home Assistant (nur für Administratoren)."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import (
    CONF_SIDEBAR,
    DOMAIN,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL,
    STATIC_URL,
    VERSION,
)

ELEMENT = "h0wald-home-panel"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Panel, Dateien und Einstiegspunkt unter Geräte & Dienste registrieren."""
    data = hass.data.setdefault(DOMAIN, {})
    if not data.get("static"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        data["static"] = True

    sidebar = entry.options.get(CONF_SIDEBAR, True)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name=ELEMENT,
        sidebar_title=PANEL_TITLE if sidebar else None,
        sidebar_icon=PANEL_ICON if sidebar else None,
        module_url=f"{STATIC_URL}/{ELEMENT}.js?v={VERSION}",
        require_admin=True,
        config={},
    )
    # Lädt die Datei auch in Dashboards, damit die Karte custom:h0wald-home-card verfügbar ist
    frontend.add_extra_js_url(hass, f"{STATIC_URL}/{ELEMENT}.js?v={VERSION}")

    # Eintrag unter Einstellungen → Geräte & Dienste → H0walD Home mit Link zum Editor
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, "editor")},
        name=PANEL_TITLE,
        manufacturer="H0walD",
        model="Dashboard-Editor",
        sw_version=VERSION,
        entry_type=dr.DeviceEntryType.SERVICE,
        configuration_url=f"homeassistant://{PANEL_URL}",
    )

    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Nach dem Ändern der Optionen neu laden."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Panel entfernen."""
    frontend.async_remove_panel(hass, PANEL_URL)
    frontend.remove_extra_js_url(hass, f"{STATIC_URL}/{ELEMENT}.js?v={VERSION}")
    return True
