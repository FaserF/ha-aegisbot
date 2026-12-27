<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://opengraph.githubassets.com/1/FaserF/ha-aegisbot" alt="AegisBot Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# AegisBot

<!-- ha-marketplace:exclude-start -->
[![CI](https://img.shields.io/github/actions/workflow/status/FaserF/ha-aegisbot/ci.yml?label=CI&style=flat-square)](https://github.com/FaserF/ha-aegisbot/actions/workflows/ci.yml)
[![Downloads](https://img.shields.io/github/downloads/FaserF/ha-aegisbot/latest/aegisbot.zip?label=Downloads&style=flat-square)](https://github.com/FaserF/ha-aegisbot/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-aegisbot?style=flat-square)](https://github.com/FaserF/ha-aegisbot/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-aegisbot?style=flat-square)](LICENSE)
[![Home Assistant Marketplace](https://img.shields.io/badge/HA-Marketplace-blue?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-aegisbot&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=aegisbot)
[![Documentation](https://img.shields.io/badge/docs-Documentation-blue?style=flat-square)](https://faserf.github.io/ha-aegisbot/)
<!-- ha-marketplace:exclude-end -->

Official AegisBot Homeassistant Integration

## 🧭 Quick Links

[📖 Docs](https://faserf.github.io/ha-aegisbot/) · [🚀 Quickstart](#-quickstart) · [📦 Installation](#-installation) · [🐛 Issues](https://github.com/FaserF/ha-aegisbot/issues) · [🏠 All HA Projects](https://faserf.github.io/hassio-addons/store/) · [🤝 Contributing](#-contributing) · [❤️ Support](#-support-this-project) · [📄 License](#-license)
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Website, Live Demo & Documentation

> Explore the documentation at **[https://faserf.github.io/ha-aegisbot/](https://faserf.github.io/ha-aegisbot/)** — configuration guides, usage examples, and troubleshooting.

[🛡️ Security](https://faserf.github.io/ha-aegisbot/security/)
<!-- readme:docs-end -->

<!-- readme:auto-start -->

## 🏗️ Overview

Official AegisBot Homeassistant Integration

- **Home Assistant Domain:** `aegisbot` (`local_polling`)

## 📋 Prerequisites

- Home Assistant `2025.1.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace** or copy `custom_components/aegisbot` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **AegisBot**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `url` | `config:user, config:reconfigure` | `string/auto` | Instance URL |
| `api_key` | `config:user, config:discovery_confirm, config:reauth_confirm, config:reconfigure` | `string/auto` | API Key |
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

**Home Assistant Services:** `aegisbot.adjust_reputation`, `aegisbot.answer_callback_query`, `aegisbot.apply_preset`, `aegisbot.ban_user`, `aegisbot.broadcast`, `aegisbot.ci_webhook`, `aegisbot.close_forum_topic`, `aegisbot.copy_message`, `aegisbot.create_forum_topic`, `aegisbot.delete_forum_topic`, `aegisbot.delete_message`, `aegisbot.edit_caption`, `aegisbot.edit_forum_topic`, `aegisbot.edit_live_location`, `aegisbot.edit_message`, `aegisbot.edit_message_media`, `aegisbot.edit_replymarkup`, `aegisbot.forward_message`, `aegisbot.leave_chat`, `aegisbot.maintenance_cleanup`, `aegisbot.maintenance_live_test`, `aegisbot.maintenance_purge`, `aegisbot.maintenance_vacuum`, `aegisbot.mark_notifications_read`, `aegisbot.mute_user`, `aegisbot.pin_message`, `aegisbot.reopen_forum_topic`, `aegisbot.send_animation`, `aegisbot.send_audio`, `aegisbot.send_chat_action`, `aegisbot.send_checklist`, `aegisbot.send_contact`, `aegisbot.send_dice`, `aegisbot.send_document`, `aegisbot.send_location`, `aegisbot.send_message`, `aegisbot.send_photo`, `aegisbot.send_poll`, `aegisbot.send_sticker`, `aegisbot.send_venue`, `aegisbot.send_video`, `aegisbot.send_video_note`, `aegisbot.send_voice`, `aegisbot.set_chat_description`, `aegisbot.set_chat_title`, `aegisbot.set_message_reaction`, `aegisbot.smart_notify`, `aegisbot.stop_live_location`, `aegisbot.stop_poll`, `aegisbot.sync_filters`, `aegisbot.unban_user`, `aegisbot.unpin_all_messages`, `aegisbot.unpin_message`, `aegisbot.upsert_live_card`, `aegisbot.warn_user`, `aegisbot.whatsapp_action`

## 🔌 Integrations & Protocols

| Integration | Protocol | Description |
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

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://faserf.github.io/hassio-addons/store/](https://faserf.github.io/hassio-addons/store/)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:ecosystem-start -->
## 🌐 FaserF Ecosystem

This integration works together with these FaserF Home Assistant companions (browse all in the **[Unified HA Store](https://faserf.github.io/hassio-addons/store/)**):

| Companion | Type | Links |
| :--- | :--- | :--- |
| **AegisBot** — AegisBot Telegram Defender app | HA App (Add-on) | [Store Page](https://faserf.github.io/hassio-addons/store/aegisbot/) · [YAML Configurator](https://faserf.github.io/hassio-addons/demo/?addon=AegisBot) · [Open in HA](https://my.home-assistant.io/redirect/supervisor_addon/?addon=605cee21_aegisbot) |

[Store Listing](https://faserf.github.io/hassio-addons/store/ha-aegisbot/) · [Browse All HA Apps & Integrations](https://faserf.github.io/hassio-addons/store/) · [Optional: HA Sentinel Docs](https://faserf.github.io/ha-sentinel/)
<!-- readme:ecosystem-end -->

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
## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-aegisbot/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
