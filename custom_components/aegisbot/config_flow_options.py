"""Options flow handler for AegisBot integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlowResult

from .config_flow_base import (
    BaseOptionsFlow,
    build_boolean_selector,
    build_number_selector,
    build_password_selector,
    build_text_selector,
)
from .const import (
    CONF_ALLOWED_CHAT_IDS,
    CONF_AUTO_SYNC_COMMANDS,
    CONF_DEFAULT_BOT_ID,
    CONF_ENABLE_TELEGRAM_PROXY,
    CONF_IGNORED_COMMANDS,
    CONF_SCAN_INTERVAL,
    DOMAIN,
)


class AegisBotOptionsFlowHandler(BaseOptionsFlow):
    """Handle options for AegisBot."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        section_keys = {"polling_proxy", "commands_access", "github_api"}
        if user_input is not None:
            flat = self.flatten_section_input(user_input, section_keys=section_keys)
            coordinator = self.hass.data.get(DOMAIN, {}).get(self._entry.entry_id)
            if coordinator and CONF_ALLOWED_CHAT_IDS in flat:
                raw_chats = flat[CONF_ALLOWED_CHAT_IDS]
                chat_list = (
                    [x.strip() for x in raw_chats.split(",") if x.strip()]
                    if isinstance(raw_chats, str)
                    else raw_chats
                )
                self.hass.async_create_task(
                    coordinator.api.async_telegram_set_allowed_chats(chat_list)
                )
            return self.async_save_options(flat)

        current_allowed = self.config_entry.options.get(
            CONF_ALLOWED_CHAT_IDS,
            self.config_entry.data.get(CONF_ALLOWED_CHAT_IDS, ""),
        )
        if isinstance(current_allowed, list):
            current_allowed = ", ".join(str(x) for x in current_allowed)

        current_proxy = self.config_entry.options.get(
            CONF_ENABLE_TELEGRAM_PROXY,
            self.config_entry.data.get(CONF_ENABLE_TELEGRAM_PROXY, True),
        )
        current_sync = self.config_entry.options.get(
            CONF_AUTO_SYNC_COMMANDS,
            self.config_entry.data.get(CONF_AUTO_SYNC_COMMANDS, True),
        )
        current_default_bot = self.config_entry.options.get(
            CONF_DEFAULT_BOT_ID,
            self.config_entry.data.get(CONF_DEFAULT_BOT_ID, ""),
        )
        current_ignored_cmds = self.config_entry.options.get(
            CONF_IGNORED_COMMANDS,
            self.config_entry.data.get(CONF_IGNORED_COMMANDS, ""),
        )

        current_github_token = self.get_option("github_token", "")

        sections = {
            "polling_proxy": (
                {
                    vol.Optional(
                        CONF_SCAN_INTERVAL,
                        default=int(self.get_option(CONF_SCAN_INTERVAL, 30)),
                    ): build_number_selector(5, 300, step=5, unit="s"),
                    vol.Optional(
                        CONF_ENABLE_TELEGRAM_PROXY, default=bool(current_proxy)
                    ): build_boolean_selector(),
                    vol.Optional(
                        CONF_AUTO_SYNC_COMMANDS, default=bool(current_sync)
                    ): build_boolean_selector(),
                },
                False,
            ),
            "commands_access": (
                {
                    vol.Optional(
                        CONF_DEFAULT_BOT_ID, default=current_default_bot
                    ): build_text_selector(),
                    vol.Optional(
                        CONF_IGNORED_COMMANDS, default=current_ignored_cmds
                    ): build_text_selector(),
                    vol.Optional(
                        CONF_ALLOWED_CHAT_IDS, default=current_allowed
                    ): build_text_selector(),
                },
                True,
            ),
            "github_api": (
                {
                    vol.Optional(
                        "github_token", default=current_github_token
                    ): build_password_selector(),
                },
                True,
            ),
        }
        return self.async_show_form(
            step_id="init",
            data_schema=self.build_section_schema(sections),
        )
