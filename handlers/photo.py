import asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message

from database.db import get_user_language
from keyboards.main_kb import result_keyboard
from services.vision import analyze_food_photo
from services.recipe import get_recipe
from services.nutrition import get_nutrition
from locales import t

router = Router()

user_last_result = {}


@router.message(F.photo)
async def handle_photo(message: Message, bot: Bot):
    user_id = message.from_user.id
    lang = await get_user_language(user_id)

    status_msg = await message.answer(t(lang, "analyzing"))

    photo = message.photo[-1]
    file = await bot.get_file(photo.file_id)
    photo_bytes = await bot.download_file(file.file_path)
    photo_bytes = photo_bytes.read()

    try:
        vision_result = await analyze_food_photo(photo_bytes, lang)
    except Exception:
        await status_msg.delete()
        await message.answer(t(lang, "error"))
        return

    if not vision_result.get("is_food", True):
        await status_msg.delete()
        await message.answer(t(lang, "not_food"), reply_markup=result_keyboard(lang))
        return

    dish_name = vision_result.get("dish_name", "Unknown")
    dish_name_en = vision_result.get("dish_name_en", dish_name)
    portion = vision_result.get("portion_grams", 200)

    try:
        nutrition, recipe = await asyncio.gather(
            get_nutrition(dish_name_en, portion),
            get_recipe(dish_name_en, lang),
        )
    except Exception:
        await status_msg.delete()
        await message.answer(t(lang, "error"))
        return

    user_last_result[user_id] = {
        "dish_name": dish_name,
        "dish_name_en": dish_name_en,
        "nutrition": nutrition,
        "recipe": recipe,
    }

    nutrition_text = (
        f"🍽 *{dish_name}*\n\n"
        f"*{t(lang, 'nutrition_title')}*\n"
        f"🔥 {t(lang, 'calories')}: {nutrition.get('calories', '—')} ккал\n"
        f"🥩 {t(lang, 'protein')}: {nutrition.get('protein', '—')} г\n"
        f"🧈 {t(lang, 'fat')}: {nutrition.get('fat', '—')} г\n"
        f"🌾 {t(lang, 'carbs')}: {nutrition.get('carbs', '—')} г\n"
        f"⚖️ {t(lang, 'portion')}: {portion} г"
    )

    await status_msg.delete()
    await message.answer(nutrition_text, parse_mode="Markdown", reply_markup=result_keyboard(lang))