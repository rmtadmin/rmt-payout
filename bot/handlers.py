from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo

from backend.config import settings

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Open Dashboard",
                    web_app=WebAppInfo(url=settings.mini_app_url),
                )
            ]
        ]
    )

    await message.answer(
        "Welcome to <b>RMT Payout</b>!\n\n"
        "Here you can:\n"
        "- Connect your TON wallet\n"
        "- View your earnings and payouts\n"
        "- Track payment history\n\n"
        "Tap the button below to open your dashboard.",
        reply_markup=keyboard,
    )


async def notify_payout(bot, tg_id: int, amount_usd: float, tx_hash: str):
    """Send payout notification to worker."""
    tonviewer_url = f"https://tonviewer.com/transaction/{tx_hash}"

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="View Transaction", url=tonviewer_url)],
            [
                InlineKeyboardButton(
                    text="Open Dashboard",
                    web_app=WebAppInfo(url=settings.mini_app_url),
                )
            ],
        ]
    )

    await bot.send_message(
        chat_id=tg_id,
        text=(
            f"<b>Payout sent!</b>\n\n"
            f"Amount: <b>${amount_usd:.2f} USDT</b>\n"
            f"Tx: <code>{tx_hash[:16]}...</code>\n\n"
            f"Funds will arrive in ~5 seconds."
        ),
        reply_markup=keyboard,
    )
