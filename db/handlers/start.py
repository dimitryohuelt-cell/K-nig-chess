import html

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from db.database import register_user

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user

    if user is None:
        return

    is_new = await register_user(
        user.id,
        user.username,
        user.first_name
    )

    name = html.escape(user.first_name or "игрок")

    if is_new:
        text = (
            f"♟ Добро пожаловать в <b>ChessKönig</b>, {name}!\n\n"
            "Вы зарегистрированы. Скоро здесь появятся шахматные "
            "карточки, обмен и ежедневные награды."
        )
    else:
        text = (
            f"♟ С возвращением, {name}! "
            "Вы уже зарегистрированы."
        )

    await message.answer(text)
