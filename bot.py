import asyncio
import aiohttp
import logging
import json
from telegram import Bot

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8784770209:AAHrmh5DZzZW99-Wl2aGmGJ_FRvMsVqQyP8"
CHANNEL_ID = -1002586492508

URLS = [
    "https://www.oref.org.il/WarningMessages/alert/alerts.json",
    "https://api.tzevaadom.co.il/alerts",
]

HEADERS = {
    "Referer": "https://www.oref.org.il/",
    "X-Requested-With": "XMLHttpRequest",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

last_alert_id = None

async def check_oref(session):
    global last_alert_id
    try:
        async with session.get(URLS[0], headers=HEADERS, timeout=aiohttp.ClientTimeout(total=5)) as resp:
            if resp.status != 200:
                return
            text = await resp.text(encoding="utf-8-sig")
            if not text.strip():
                return
            data = json.loads(text)
            alert_id = str(data.get("id", ""))
            if not alert_id or alert_id == last_alert_id:
                return
            last_alert_id = alert_id
            return data.get("data", [])
    except Exception as e:
        logger.error(f"oref error: {e}")
        return None

async def check_tzevaadom(session):
    global last_alert_id
    try:
        async with session.get(URLS[1], timeout=aiohttp.ClientTimeout(total=5)) as resp:
            if resp.status != 200:
                return None
            data = await resp.json()
            alerts = data.get("alerts", [])
            if not alerts:
                return None
            alert_id = str(data.get("lastUpdate", ""))
            if alert_id == last_alert_id:
                return None
            last_alert_id = alert_id
            areas = []
            for alert in alerts:
                areas.extend(alert.get("cities", []))
            return areas if areas else None
    except Exception as e:
        logger.error(f"tzevaadom error: {e}")
        return None

async def main():
    bot = Bot(token=BOT_TOKEN)
    logger.info("בוט צבע אדום פועל!")

    async with aiohttp.ClientSession() as session:
        while True:
            try:
                areas = await check_oref(session)
                if areas is None:
                    areas = await check_tzevaadom(session)

                if areas:
                    areas_text = "\n".join([f"• {area}" for area in areas])
                    message = (
                        "🚨 *צבע אדום!* 🚨\n\n"
                        f"*אזורים:*\n{areas_text}\n\n"
                        "⚠️ היכנסו למרחב מוגן מיד!"
                    )
                    await bot.send_message(CHANNEL_ID, message, parse_mode="Markdown")
                    logger.info(f"Alert sent! Areas: {len(areas)}")

            except Exception as e:
                logger.error(f"Main error: {e}")

            await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())
