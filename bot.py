"""Simple Telegram echo bot.

This bot responds to /start, /help, and /ping commands, echoes text messages,
and politely handles unknown commands. Configure the bot token with the
TELEGRAM_BOT_TOKEN environment variable or by passing ``--token`` on the
command line.
"""

import argparse
import logging
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Greet the user when the /start command is issued."""
    user_first = update.effective_user.first_name if update.effective_user else "there"
    await update.message.reply_text(
        f"Hello, {user_first}! I am your friendly Telegram bot. Send /help to see what I can do."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a help message describing available commands."""
    await update.message.reply_text(
        "I can respond to the following commands:\n"
        " /start - Welcome message\n"
        " /help - Show this help text\n"
        " /ping - Check that the bot is alive\n"
        "Send any other text to have it echoed back to you."
    )


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Respond with a simple heartbeat message."""
    await update.message.reply_text("Pong!")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Echo any received text message."""
    if update.message and update.message.text:
        await update.message.reply_text(update.message.text)


async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Politely inform the user that the command is not supported."""
    if update.message and update.message.text:
        await update.message.reply_text(
            "Sorry, I don't recognize that command. Send /help to see what I can do."
        )


def build_application(token: str) -> Application:
    """Construct the Telegram application with all handlers registered."""
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("ping", ping))
    application.add_handler(MessageHandler(filters.COMMAND, unknown_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    return application


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for runtime configuration."""
    parser = argparse.ArgumentParser(description="Run the Telegram bot.")
    parser.add_argument(
        "--token",
        help=(
            "Telegram bot token. If omitted, TELEGRAM_BOT_TOKEN environment variable will be used."
        ),
    )
    return parser.parse_args()


def resolve_token(args: argparse.Namespace) -> str:
    """Resolve the bot token from CLI argument or environment variable."""
    if args.token:
        return args.token

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if token:
        return token

    raise RuntimeError(
        "Provide a token via --token or set the TELEGRAM_BOT_TOKEN environment variable."
    )


def main() -> None:
    args = parse_args()
    token = resolve_token(args)

    logger.info("Starting bot...")
    application = build_application(token)
    application.run_polling()


if __name__ == "__main__":
    main()
