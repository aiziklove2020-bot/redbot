import asyncio
import aiohttp
import logging
import json
from telegram import Bot

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8784770209:AAHrmh5DZzZW99-Wl2aGmGJ_FRvMsVqQyP8"
CHANNEL_ID = -1002586492508

ALERT_URL = "https://www.oref.org.il/WarningMessages/alert/alerts.json"
HEADERS = {
    "Referer": "https://www.oref.org.il/",
    "X-Requested-With": "XMLHttpRequest",
    "User-Agent": "Mozilla/5.0"
}

last_alert_id = None

async def check_alerts(bot: Bot):
    global last_alert_id
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(ALERT_URL, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status != 200:
                    return
                text = await resp.text(encoding="utf-8-sig")
                if not text.strip():
                    return
                data = json.loads(text)
                alert_id = data.get("id", "")
                if not alert_id or alert_id == last_alert_id:
                    return
                last_alert_id = alert_id
                areas = data.get("data", [])
                areas_text = "\n".join([f"• {area}" for area in areas])
                message = (
                    "🚨 *צבע אדום!* 🚨\n\n"
                    f"*אזורים:*\n{areas_text}\n\n"
                    "⚠️ היכנסו למרחב מוגן מיד!"
                )
                await bot.send_message(CHANNEL_ID, message, parse_mode="Markdown")
                logger.info(f"Alert sent: {areas}")
    except Exception as e:
        logger.error(f"Error: {e}")

async def main():
    bot = Bot(token=BOT_TOKEN)
    logger.info("בוט צבע אדום פועל!")
    while True:
        await check_alerts(bot)
        await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())
