import io
import logging
import os
import re

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("sabon")

MAX_IMAGE_BYTES = 10 * 1024 * 1024

FOOTBALL_KEYWORDS = {
    "football",
    "soccer",
    "fixture",
    "fixtures",
    "match",
    "matches",
    "score",
    "scores",
    "halftime",
    "half-time",
    "fulltime",
    "full-time",
    "league",
    "premier",
    "champions",
    "cup",
    "fc",
    "united",
    "city",
    "real madrid",
    "barcelona",
    "liverpool",
    "chelsea",
    "arsenal",
    "tottenham",
    "manchester",
    "juventus",
    "inter",
    "milan",
    "bayern",
    "psg",
    "dortmund",
    "napoli",
    "roma",
    "ajax",
    "porto",
    "benfica",
}

SCORE_PATTERN = re.compile(r"(?<!\d)(\d{1,2})\s*[-:]\s*(\d{1,2})(?!\d)")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "⚽ សូមស្វាគមន៍មកកាន់ SABON!\n\n"
        "ផ្ញើរូបថតអេក្រង់បាល់ទាត់មកខ្ញុំ ហើយខ្ញុំនឹងបម្លែងព័ត៌មានដែលអាចមើលឃើញ "
        "ដូចជា ការប្រកួត លទ្ធផល ពិន្ទុ ឬតារាង ទៅជាអត្ថបទដែលអាចចម្លងបាន។\n\n"
        "ពាក្យបញ្ជា៖\n"
        "/start — ចាប់ផ្តើមបូត\n"
        "/help — របៀបប្រើ SABON"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "⚽ ឧបករណ៍បម្លែងរូបថតអេក្រង់បាល់ទាត់ជាអត្ថបទ\n\n"
        "1. ផ្ញើរូបថតអេក្រង់ច្បាស់ៗនៃការប្រកួត កាលវិភាគ លទ្ធផល ឬតារាងបាល់ទាត់។\n"
        "2. ខ្ញុំនឹងអានអត្ថបទពីក្នុងរូបភាព។\n"
        "3. ខ្ញុំនឹងបញ្ជូនអត្ថបទដែលស្អាត និងអាចចម្លងបាន ហើយបង្ហាញលំនាំពិន្ទុ "
        "នៅពេលរកឃើញ។\n\n"
        "គន្លឹះ៖ កាត់រូបភាពឱ្យផ្តោតលើព័ត៌មានបាល់ទាត់ និងប្រើរូបភាពច្បាស់ "
        "ដើម្បីទទួលបានលទ្ធផលល្អជាងមុន។"
    )


def preprocess_image(image: Image.Image) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("L")

    if image.width < 1800:
        scale = 1800 / image.width
        image = image.resize(
            (int(image.width * scale), int(image.height * scale))
        )

    image = ImageEnhance.Contrast(image).enhance(1.5)
    image = image.filter(ImageFilter.SHARPEN)
    return image


def looks_like_football_text(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in FOOTBALL_KEYWORDS)


def format_football_result(text: str) -> str:
    cleaned_lines = [line.strip() for line in text.splitlines() if line.strip()]
    cleaned = "\n".join(cleaned_lines)

    scores = SCORE_PATTERN.findall(cleaned)
    result = "⚽ រកឃើញព័ត៌មានបាល់ទាត់៖\n\n" + cleaned

    if scores:
        unique_scores = []
        for home, away in scores:
            score = f"{home}-{away}"
            if score not in unique_scores:
                unique_scores.append(score)
        result += "📊 លំនាំពិន្ទុ៖ " + ", ".join(unique_scores)

    return result


async def image_to_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    if not message:
        return

    photo = message.photo[-1] if message.photo else None
    document = (
        message.document
        if message.document
        and message.document.mime_type
        and message.document.mime_type.startswith("image/")
        else None
    )

    if not photo and not document:
        return

    file_size = (photo.file_size if photo else document.file_size) or 0
    if file_size > MAX_IMAGE_BYTES:
        await message.reply_text(
            "❌ រូបភាពធំពេក។ សូមផ្ញើរូបភាពដែលមានទំហំក្រោម 10 MB។"
        )
        return

    await message.chat.send_action(ChatAction.TYPING)

    try:
        telegram_file = await context.bot.get_file(
            photo.file_id if photo else document.file_id
        )
        image_bytes = io.BytesIO()
        await telegram_file.download_to_memory(out=image_bytes)
        image_bytes.seek(0)

        image = Image.open(image_bytes)
        image = preprocess_image(image)

        text = pytesseract.image_to_string(
            image,
            config="--psm 6",
        ).strip()

        if not text:
            await message.reply_text(
                "❌ ខ្ញុំមិនអាចអានរូបថតអេក្រង់នេះបានទេ។ "
                "សូមសាកល្បងផ្ញើរូបថតអេក្រង់បាល់ទាត់ដែលច្បាស់ជាងនេះ និងមានអក្សរធំជាងមុន។"
            )
            return

        if looks_like_football_text(text):
            output = format_football_result(text)
        else:
            output = (
                "⚽ ខ្ញុំមិនអាចបញ្ជាក់បានច្បាស់ថារូបភាពនេះមានព័ត៌មានបាល់ទាត់ទេ។\n\n"
                "នេះជាអត្ថបទដែលខ្ញុំអាចអានបាន៖\n\n"
                + text
                + "\n\n"
                "ដើម្បីទទួលបានលទ្ធផលល្អ សូមផ្ញើរូបថតអេក្រង់នៃលទ្ធផល "
                "កាលវិភាគ ការប្រកួត ឬតារាងលីគបាល់ទាត់។"
            )

        chunks = [output[i : i + 3900] for i in range(0, len(output), 3900)]
        for chunk in chunks:
            await message.reply_text(chunk)

    except Exception:
        logger.exception("Football screenshot processing failed")
        await message.reply_text(
            "⚠️ ខ្ញុំមិនអាចដំណើរការរូបថតអេក្រង់បាល់ទាត់នេះបានទេនៅពេលនេះ។ "
            "សូមសាកល្បងជាមួយរូបភាពច្បាស់ផ្សេងទៀត។"
        )


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "⚽ សូមផ្ញើរូបថតអេក្រង់បាល់ទាត់ — លទ្ធផល កាលវិភាគ ពិន្ទុ ឬតារាង — "
            "ហើយខ្ញុំនឹងបម្លែងព័ត៌មានដែលអាចមើលឃើញទៅជាអត្ថបទដែលអាចចម្លងបាន។"
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable is required.")

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.PHOTO | filters.Document.IMAGE, image_to_text)
    )
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_message)
    )

    logger.info("SABON football screenshot utility is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
