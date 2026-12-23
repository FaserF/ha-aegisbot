<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=03a9f4&height=200&section=header&text=AegisBot&fontSize=44&fontColor=ffffff&fontAlignY=40&desc=Official%20AegisBot%20Homeassistant%20Integration&descAlignY=68&descSize=18" alt="AegisBot Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# AegisBot

<!-- ha-marketplace:exclude-start -->
[![CI](https://github.com/FaserF/ha-aegisbot/actions/workflows/ci.yml/badge.svg)](https://github.com/FaserF/ha-aegisbot/actions/workflows/ci.yml)
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-aegisbot/latest/aegisbot.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-aegisbot/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-aegisbot?style=flat-square)](https://github.com/FaserF/ha-aegisbot/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-aegisbot.svg?style=flat-square)](LICENSE)
[![Home Assistant Marketplace (fka HACS)](https://img.shields.io/badge/HA-Marketplace-blue.svg?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-aegisbot&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=aegisbot)
[![Documentation](https://img.shields.io/badge/docs-Astro_Starlight-blue.svg?style=flat-square)](https://faserf.github.io/ha-aegisbot/)
<!-- ha-marketplace:exclude-end -->

Official AegisBot Homeassistant Integration

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [📖 Docs](https://faserf.github.io/ha-aegisbot/) | [✨ Features](#-features) | [📦 Installation](#-installation) | [🐛 Issues](https://github.com/FaserF/ha-aegisbot/issues) |
| [🏠 All HA Projects](https://fabiseitz.de/ha) | [🤝 Contributing](#-contributing) | [❤️ Support](#-support-this-project) | [📄 License](#-license) |
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Documentation & Guides

> Browse the interactive documentation UI at **[https://faserf.github.io/ha-aegisbot/](https://faserf.github.io/ha-aegisbot/)** — featuring full-text search, dark/light mode, configuration guides, and FAQ.

[🛡️ Security](https://faserf.github.io/ha-aegisbot/security/)
<!-- readme:docs-end -->

## ✨ Features

- **Platinum Quality Scale:** Certified across lifecycle, diagnostics, error handling, and typing standards (`quality_scale.yaml`).
- **Zeroconf Auto-Discovery:** Automatic LAN/local discovery via `_ha-aegisbot._tcp.local.` with guided setup and Add-on Supervisor detection.
- **HMAC-SHA256 Signed Webhooks:** Generates cryptographic `webhook_id` and `webhook_secret` per entry, verifies `X-AegisBot-Signature: sha256=<hmac>` (or `X-AegisBot-Webhook-Secret`) in constant time, and strictly allowlists forwarded Home Assistant bus events (`aegisbot_command`, `aegisbot_text`, `aegisbot_callback`, `aegisbot_poll_answer`, `aegisbot_poll_update`, `aegisbot_poll_result`).
- **Reauth & Reconfigure Flows:** Handles `401`/`403` via `ConfigEntryAuthFailed` with full UI re-authentication and endpoint/token reconfiguration, honoring `scan_interval` and redacting `webhook_secret` in diagnostics.
- **20/20 Group Lock Switches:** Exposes all 20 AegisBot content locks per group (`media`, `links`, `rtl`, `stickers`, `gifs`, `documents`, `voice`, `video_notes`, `contacts`, `location`, `games`, `polls`, `inline`, `buttons`, `forwards`, `commands`, `emails`, `usernames`, `markdown`, and `invites`).
- **Native `NotifyEntity` & Ingress UI:** Replaced the legacy custom sidebar stub panel with native AegisBot Add-on Ingress and migrated notifications to `NotifyEntity`.

<!-- readme:auto-start -->

## 🏗️ Architecture Overview

Official AegisBot Homeassistant Integration (`v1.0.4-dev0`)

- **Type:** `ha-integration`
- **Repository:** `https://github.com/FaserF/ha-aegisbot`
- **HA Domain:** `aegisbot` (`local_polling`)
- **Detected CLI Flags:** 3 option(s)

## 📋 Prerequisites

- Home Assistant `2025.1.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace (fka HACS)** or copy `custom_components/aegisbot` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **AegisBot**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `url` | `config:user` | `string/auto` | Instance URL |
| `api_key` | `config:user, config:discovery_confirm` | `string/auto` | API Key |
| `allowed_chat_ids` | `config:user, config:discovery_confirm, options:init` | `string/auto` | Allowed Chat IDs (comma-separated, optional) |
| `manual_setup` | `config:hassio_confirm` | `string/auto` | Configure manual/standalone URL instead |
| `privacy_accepted` | `config:privacy` | `string/auto` | I understand and accept this data processing |
| `sentinel_issues_opt_in` | `config:privacy` | `string/auto` | Optional: Share redacted error & diagnostic reports via HA Sentinel |
| `sentinel_analytics_opt_in` | `config:privacy` | `string/auto` | Optional: Share anonymous usage counters via HA Sentinel |
| `scan_interval` | `options:init` | `option` | Scan Interval (seconds) |
| `enable_telegram_proxy` | `options:init` | `option` | Enable Telegram Bot & Notify Proxy Mode |
| `auto_sync_commands` | `options:init` | `option` | Auto-sync commands from HA automations to Telegram |
| `default_bot_id` | `options:init` | `option` | Default Bot ID or Username (optional) |
| `ignored_commands` | `options:init` | `option` | Ignored Commands (comma-separated, won't sync to Telegram menu) |

## 🔌 Services & Endpoints

**Home Assistant Services:** `aegisbot.adjust_reputation`, `aegisbot.answer_callback_query`, `aegisbot.apply_preset`, `aegisbot.ban_user`, `aegisbot.broadcast`, `aegisbot.close_forum_topic`, `aegisbot.copy_message`, `aegisbot.create_forum_topic`, `aegisbot.delete_forum_topic`, `aegisbot.delete_message`, `aegisbot.edit_caption`, `aegisbot.edit_forum_topic`, `aegisbot.edit_live_location`, `aegisbot.edit_message`, `aegisbot.edit_message_media`, `aegisbot.edit_replymarkup`, `aegisbot.forward_message`, `aegisbot.leave_chat`, `aegisbot.maintenance_cleanup`, `aegisbot.maintenance_live_test`, `aegisbot.maintenance_purge`, `aegisbot.maintenance_vacuum`, `aegisbot.mark_notifications_read`, `aegisbot.mute_user`, `aegisbot.pin_message`, `aegisbot.reopen_forum_topic`, `aegisbot.send_animation`, `aegisbot.send_audio`, `aegisbot.send_chat_action`, `aegisbot.send_contact`, `aegisbot.send_dice`, `aegisbot.send_document`, `aegisbot.send_location`, `aegisbot.send_message`, `aegisbot.send_photo`, `aegisbot.send_poll`, `aegisbot.send_sticker`, `aegisbot.send_venue`, `aegisbot.send_video`, `aegisbot.send_video_note`, `aegisbot.send_voice`, `aegisbot.set_chat_description`, `aegisbot.set_chat_title`, `aegisbot.set_message_reaction`, `aegisbot.stop_live_location`, `aegisbot.stop_poll`, `aegisbot.sync_filters`, `aegisbot.unban_user`, `aegisbot.unpin_all_messages`, `aegisbot.unpin_message`, `aegisbot.warn_user`, `aegisbot.whatsapp_action`

## 🔗 Automatic FaserF Ecosystem Connectors

| Connector | Protocol | Integration |
| :--- | :--- | :--- |
| **Home Assistant Supervisor / Core** | `native` | Standardized `faserf-ha-templates` / `faserf-addon-sdk` lifecycle & repairs |

## 🛠️ Troubleshooting

- `addon_install_error`: Failed to install the AegisBot Add-on via Supervisor.
- `cannot_connect`: Failed to connect to AegisBot. Check URL and connectivity.
- `invalid_auth`: Invalid API Key. Please verify your credentials.
- `invalid_url`: Invalid URL format.
- `no_results`: No matching results found. Please adjust your search.
- `privacy_required`: Please confirm the data processing notice to continue.
- `timeout`: Connection timed out. Please try again.
- `unknown`: An unexpected error occurred.

<!-- readme:auto-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-aegisbot** (or add `https://github.com/FaserF/ha-aegisbot` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`aegisbot`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://fabiseitz.de/ha](https://fabiseitz.de/ha)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://github.com/sponsors/FaserF](https://github.com/sponsors/FaserF)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤖 Autonomous Agent Commands

Interact with `faserf-hermes-agent[bot]` in issues and pull requests:

- `@faserf-hermes-agent review` — Request an on-demand automated code review.
- `@faserf-hermes-agent resolve` — Request autonomous investigation and bugfix PR generation.
- `@faserf-hermes-agent help` — Display supported commands and capabilities.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-aegisbot/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
