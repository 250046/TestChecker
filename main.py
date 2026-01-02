import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN
from handlers import router
import database as db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    # Initialize database
    logger.info("Initializing database...")
    await db.init_db()
    logger.info("Database initialized successfully")
    
    # Initialize bot
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    dp = Dispatcher()
    dp.include_router(router)
    
    logger.info("Starting bot...")
    
    try:
        await dp.start_polling(bot)
    finally:
        await db.close_db()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
