"""Constants for the AegisBot integration."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "aegisbot"

CONF_URL = "url"
CONF_API_KEY = "api_key"
CONF_ALLOWED_CHAT_IDS = "allowed_chat_ids"
CONF_WEBHOOK_ID = "webhook_id"
CONF_WEBHOOK_SECRET = "webhook_secret"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_CHAT_ID = "chat_id"
CONF_ENABLE_TELEGRAM_PROXY = "enable_telegram_proxy"
CONF_DEFAULT_BOT_ID = "default_bot_id"
CONF_AUTO_SYNC_COMMANDS = "auto_sync_commands"
CONF_IGNORED_COMMANDS = "ignored_commands"
CONF_FEEDBACK_FORMAT = "feedback_format"
DEFAULT_FEEDBACK_FORMAT = "v2"
CONF_BOT = "bot"
CONF_BOT_ID = "bot_id"

WEBHOOK_SIGNATURE_HEADER = "X-AegisBot-Signature"
WEBHOOK_SECRET_HEADER = "X-AegisBot-Webhook-Secret"

DEFAULT_UPDATE_INTERVAL = 30

# Events
EVENT_AEGISBOT_COMMAND = "aegisbot_command"
EVENT_AEGISBOT_TEXT = "aegisbot_text"
EVENT_AEGISBOT_CALLBACK = "aegisbot_callback"
EVENT_AEGISBOT_TELEGRAM_COMMAND = "aegisbot_telegram_command"
EVENT_AEGISBOT_TELEGRAM_CALLBACK = "aegisbot_telegram_callback"
EVENT_HERMES_TELEGRAM_COMMAND_ALIAS = "hermes_telegram_command"
EVENT_HERMES_TELEGRAM_CALLBACK_ALIAS = "hermes_telegram_callback"
EVENT_AEGISBOT_POLL_ANSWER = "aegisbot_poll_answer"
EVENT_AEGISBOT_POLL_UPDATE = "aegisbot_poll_update"
EVENT_AEGISBOT_POLL_RESULT = "aegisbot_poll_result"

HERMES_CONNECTOR_MODES: tuple[str, ...] = (
    "bridge",
    "bridge_learning",
    "bridge_optimizer",
    "full_intelligence",
    "autonomous_triage",
    "guardian",
)

HERMES_PERSONAS: tuple[str, ...] = (
    "hermes",
    "code",
    "research",
    "smarthome",
    "teamwork",
    "devops",
)

ALLOWED_WEBHOOK_EVENTS: frozenset[str] = frozenset(
    {
        EVENT_AEGISBOT_COMMAND,
        EVENT_AEGISBOT_TEXT,
        EVENT_AEGISBOT_CALLBACK,
        EVENT_AEGISBOT_TELEGRAM_COMMAND,
        EVENT_AEGISBOT_TELEGRAM_CALLBACK,
        EVENT_HERMES_TELEGRAM_COMMAND_ALIAS,
        EVENT_HERMES_TELEGRAM_CALLBACK_ALIAS,
        EVENT_AEGISBOT_POLL_ANSWER,
        EVENT_AEGISBOT_POLL_UPDATE,
        EVENT_AEGISBOT_POLL_RESULT,
    }
)
