from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove

from database.db import get_user_language, save_food_log, get_today_log
from keyboards.main_kb import main_menu, language_keyboard
from locales import t
from handlers.photo import user_last_result

router = Router()


@router.message(F.text.in_({"🚪 Выйти", "🚪 Exit", "🚪 Ելք"}))
async def btn_end(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    await message.answer(t(lang, "end"), reply_markup=ReplyKeyboardRemove())


@router.message(F.text.in_({"🔄 Заново", "🔄 Restart", "🔄 Նորից"}))
async def btn_restart(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    await message.answer(t(lang, "restart"), reply_markup=main_menu(lang))
    await message.answer(t(lang, "send_photo"))


@router.message(F.text.in_({"📸 Анализировать фото", "📸 Analyse photo", "📸 Վերлուծել լուসանкары"}))
async def btn_analyze(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    await message.answer(t(lang, "send_photo"))


@router.message(F.text.in_({"📖 Рецепт", "📖 Recipe", "📖 Բաղадраtoms"}))
async def btn_recipe(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    result = user_last_result.get(user_id)

    if not result:
        await message.answer(t(lang, "send_photo"))
        return

    await message.answer(result["recipe"], parse_mode="Markdown")


@router.message(F.text.in_({"💾 Сохранить", "💾 Save", "💾 Պահпанел"}))
async def btn_save(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    result = user_last_result.get(user_id)

    if not result:
        await message.answer(t(lang, "send_photo"))
        return

    n = result["nutrition"]
    await save_food_log(
        user_id,
        result["dish_name"],
        n.get("calories", 0),
        n.get("protein", 0),
        n.get("fat", 0),
        n.get("carbs", 0),
    )
    await message.answer(t(lang, "saved"))


@router.message(F.text.in_({"📊 Дневник питания", "📊 Food diary", "📊 Սննдի օрагир"}))
async def btn_diary(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    rows = await get_today_log(user_id)

    if not rows:
        await message.answer(t(lang, "diary_empty"))
        return

    total_cal = sum(r[1] for r in rows)
    total_p = sum(r[2] for r in rows)
    total_f = sum(r[3] for r in rows)
    total_c = sum(r[4] for r in rows)

    lines = [f"*{t(lang, 'diary_title')}*\n"]
    for row in rows:
        lines.append(f"• {row[0]} — {row[1]:.0f} ккал")

    lines.append(f"\n*{t(lang, 'diary_total')}*")
    lines.append(f"🔥 {total_cal:.0f} ккал | 🥩 {total_p:.1f}г | 🧈 {total_f:.1f}г | 🌾 {total_c:.1f}г")

    await message.answer("\n".join(lines), parse_mode="Markdown")


@router.message(F.text.in_({"⚙️ Настройки", "⚙️ Settings", "⚙️ Կаргавorumner"}))
async def btn_settings(message: Message):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)
    await message.answer(t(lang, "choose_language"), reply_markup=language_keyboard())