from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from database.db import set_user_language, get_user_language
from keyboards.main_kb import language_keyboard, main_menu
from locales import t

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        t("ru", "welcome"),
        reply_markup=language_keyboard()
    )


@router.callback_query(F.data.startswith("lang_"))
async def set_language(callback: CallbackQuery):
    lang = callback.data.split("_")[1]
    user_id = callback.from_user.id

    await set_user_language(user_id, lang)

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        t(lang, "language_set"),
        reply_markup=main_menu(lang)
    )
    await callback.answer()