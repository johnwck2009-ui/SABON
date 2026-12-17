import logging
import os
import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("sabon")

# សំណួរចំណេះដឹងអំពីប្រវត្តិសាស្ត្របាល់ទាត់។ ឈ្មោះកីឡាករ និងក្លឹបរក្សាជាឈ្មោះដើម។
QUESTIONS = [
    {"q": "តើប្រទេសណាជាម្ចាស់ជើងឯក FIFA World Cup លើកដំបូងក្នុងឆ្នាំ 1930?", "options": ["ប្រេស៊ីល", "អ៊ុយរូហ្គាយ", "អ៊ីតាលី", "អាហ្សង់ទីន"], "answer": "អ៊ុយរូហ្គាយ", "note": "អ៊ុយរូហ្គាយធ្វើជាម្ចាស់ផ្ទះការប្រកួតលើកដំបូង ហើយបានយកឈ្នះអាហ្សង់ទីនក្នុងវគ្គផ្តាច់ព្រ័ត្រ។"},
    {"q": "តើប្រទេសណាឈ្នះពាន FIFA World Cup ផ្នែកបុរសច្រើនជាងគេ?", "options": ["អាល្លឺម៉ង់", "អ៊ីតាលី", "អាហ្សង់ទីន", "ប្រេស៊ីល"], "answer": "ប្រេស៊ីល", "note": "ប្រេស៊ីលធ្លាប់ឈ្នះពាន World Cup ផ្នែកបុរសចំនួន 5 លើក។"},
    {"q": "តើកីឡាករណាជាអ្នកស៊ុតបាល់ចូលទីដ៏ល្បីដែលគេហៅថា «ដៃព្រះ» នៅ World Cup ឆ្នាំ 1986?", "options": ["Pelé", "Diego Maradona", "Jorge Valdano", "Gary Lineker"], "answer": "Diego Maradona", "note": "Maradona បានស៊ុតគ្រាប់បាល់នេះឱ្យអាហ្សង់ទីន ក្នុងការប្រកួតវគ្គ 8 ក្រុមចុងក្រោយទល់នឹងអង់គ្លេសនៅឆ្នាំ 1986។"},
    {"q": "តើក្លឹបណាឈ្នះពាន European Cup ជាលើកដំបូងក្នុងឆ្នាំ 1956?", "options": ["AC Milan", "Barcelona", "Real Madrid", "Benfica"], "answer": "Real Madrid", "note": "Real Madrid បានយកឈ្នះ Reims ក្នុងវគ្គផ្តាច់ព្រ័ត្រឆ្នាំ 1956។"},
    {"q": "តើប្រទេសណាធ្វើជាម្ចាស់ផ្ទះ FIFA World Cup ឆ្នាំ 2010?", "options": ["អាល្លឺម៉ង់", "អាហ្វ្រិកខាងត្បូង", "ប្រេស៊ីល", "បារាំង"], "answer": "អាហ្វ្រិកខាងត្បូង", "note": "នេះជាការប្រកួត FIFA World Cup ផ្នែកបុរសលើកដំបូងដែលធ្វើឡើងនៅទ្វីបអាហ្វ្រិក។"},
    {"q": "តើនរណាជាប្រធានក្រុមអាហ្សង់ទីន ពេលឈ្នះ FIFA World Cup ឆ្នាំ 2022?", "options": ["Ángel Di María", "Javier Mascherano", "Lionel Messi", "Nicolás Otamendi"], "answer": "Lionel Messi", "note": "Messi បានដឹកនាំអាហ្សង់ទីនក្នុងនាមជាប្រធានក្រុម ឱ្យឈ្នះពាននៅប្រទេសកាតា។"},
    {"q": "តើប្រទេសណាឈ្នះពាន UEFA EURO ឆ្នាំ 1992?", "options": ["អាល្លឺម៉ង់", "ដាណឺម៉ាក", "ហូឡង់", "ស៊ុយអែត"], "answer": "ដាណឺម៉ាក", "note": "ដាណឺម៉ាកបានចូលរួមការប្រកួតនៅពេលក្រោយ ប៉ុន្តែទីបំផុតបានឈ្នះជើងឯក។"},
    {"q": "តើក្លឹបអង់គ្លេសណាជាម្ចាស់ជើងឯក Premier League រដូវកាលដំបូង 1992–93?", "options": ["Arsenal", "Blackburn Rovers", "Manchester United", "Liverpool"], "answer": "Manchester United", "note": "Manchester United បានឈ្នះរដូវកាលដំបូងនៃ Premier League។"},
    {"q": "តើកីឡាករណាឈ្នះពាន Ballon d'Or ផ្នែកបុរសក្នុងឆ្នាំ 2005?", "options": ["Ronaldinho", "Kaká", "Zinedine Zidane", "Thierry Henry"], "answer": "Ronaldinho", "note": "Ronaldinho ទទួលបានពាននេះ បន្ទាប់ពីបង្ហាញសមត្ថភាពលេចធ្លោជាមួយ Barcelona។"},
    {"q": "តើប្រទេសណាឈ្នះ FIFA World Cup ឆ្នាំ 1998?", "options": ["ប្រេស៊ីល", "បារាំង", "ក្រូអាត", "អ៊ីតាលី"], "answer": "បារាំង", "note": "បារាំងបានឈ្នះពាន World Cup ផ្នែកបុរសជាលើកដំបូង នៅលើទឹកដីខ្លួនក្នុងឆ្នាំ 1998។"},
    {"q": "តើក្លឹបណាដែល Johan Cruyff លេងឱ្យ និងដឹកនាំក្នុងនាមជាកីឡាករនៅដើមទសវត្សរ៍ 1970?", "options": ["Ajax", "Chelsea", "Bayern Munich", "Juventus"], "answer": "Ajax", "note": "Cruyff ជាកីឡាករសំខាន់ម្នាក់ក្នុងក្រុម Ajax ដែលឈ្នះ European Cup បីរដូវកាលជាប់គ្នា ចាប់ពីឆ្នាំ 1971 ដល់ 1973។"},
    {"q": "តើក្រុមបាល់ទាត់ជម្រើសជាតិប្រេស៊ីលមានរហស្សនាមអ្វី?", "options": ["La Albiceleste", "Les Bleus", "A Seleção", "Die Mannschaft"], "answer": "A Seleção", "note": "A Seleção ជាភាសាព័រទុយហ្គាល់ មានន័យថា «ក្រុមដែលត្រូវបានជ្រើសរើស»។"},
    {"q": "តើប្រទេសអាហ្វ្រិកណាជាប្រទេសដំបូងដែលឡើងដល់វគ្គ 8 ក្រុមចុងក្រោយនៃ World Cup ផ្នែកបុរសក្នុងឆ្នាំ 1990?", "options": ["ហ្គាណា", "កាមេរូន", "នីហ្សេរីយ៉ា", "សេណេហ្គាល់"], "answer": "កាមេរូន", "note": "កាមេរូនបានឡើងដល់វគ្គ 8 ក្រុមចុងក្រោយក្នុងការប្រកួត Italia '90។"},
    {"q": "តើក្លឹបណាឈ្នះ UEFA Champions League ឆ្នាំ 2005 បន្ទាប់ពីវគ្គផ្តាច់ព្រ័ត្រដ៏ល្បីនៅទីក្រុង Istanbul?", "options": ["AC Milan", "Liverpool", "Chelsea", "Porto"], "answer": "Liverpool", "note": "Liverpool បានតាមស្មើពីការចាញ់ 3 គ្រាប់ មុនឈ្នះដោយការទាត់បាល់ប៉េណាល់ទី។"},
    {"q": "តើនរណាស៊ុតគ្រាប់បាល់ជ័យជម្នះក្នុងវគ្គផ្តាច់ព្រ័ត្រ FIFA World Cup ឆ្នាំ 2014?", "options": ["Thomas Müller", "Miroslav Klose", "Mario Götze", "André Schürrle"], "answer": "Mario Götze", "note": "Götze បានស៊ុតបាល់បញ្ចូលទីក្នុងម៉ោងបន្ថែម ដើម្បីជួយអាល្លឺម៉ង់ឈ្នះពាន។"},
    {"q": "តើប្រទេសណាឈ្នះពាន UEFA European Championship លើកដំបូងក្នុងឆ្នាំ 1960?", "options": ["អេស្ប៉ាញ", "សហភាពសូវៀត", "យូហ្គោស្លាវី", "បារាំង"], "answer": "សហភាពសូវៀត", "note": "សហភាពសូវៀតបានឈ្នះពាន European Nations' Cup លើកដំបូងក្នុងឆ្នាំ 1960។"},
    {"q": "តើអ្នកចាំទីណាជាប្រធានក្រុមអ៊ីតាលី ពេលឈ្នះ FIFA World Cup ឆ្នាំ 2006?", "options": ["Dino Zoff", "Gianluigi Buffon", "Francesco Toldo", "Angelo Peruzzi"], "answer": "Gianluigi Buffon", "note": "Buffon ជាអ្នកចាំទីជម្រើសដំបូងរបស់អ៊ីតាលី ក្នុងអំឡុងការប្រកួតឆ្នាំ 2006។"},
    {"q": "តើក្លឹបណាត្រូវបានគេស្គាល់ថាជាក្រុម «Invincibles» ក្នុង Premier League រដូវកាល 2003–04?", "options": ["Chelsea", "Arsenal", "Manchester United", "Liverpool"], "answer": "Arsenal", "note": "Arsenal បានបញ្ចប់រដូវកាលលីគ 2003–04 ដោយមិនចាញ់សោះ។"},
    {"q": "តើនរណាឈ្នះពានស្បែកជើងមាសនៅ FIFA World Cup ឆ្នាំ 2018?", "options": ["Antoine Griezmann", "Kylian Mbappé", "Harry Kane", "Romelu Lukaku"], "answer": "Harry Kane", "note": "Kane បានស៊ុតបាល់បញ្ចូលទីចំនួន 6 គ្រាប់ក្នុងការប្រកួតឆ្នាំ 2018។"},
    {"q": "តើប្រទេសណាធ្វើជាម្ចាស់ផ្ទះ និងឈ្នះ FIFA World Cup ឆ្នាំ 1966?", "options": ["អង់គ្លេស", "ប្រេស៊ីល", "អាល្លឺម៉ង់ខាងលិច", "ម៉ិកស៊ិក"], "answer": "អង់គ្លេស", "note": "អង់គ្លេសបានយកឈ្នះអាល្លឺម៉ង់ខាងលិចក្នុងវគ្គផ្តាច់ព្រ័ត្រនៅកីឡដ្ឋាន Wembley។"},
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = """⚽ សូមស្វាគមន៍មកកាន់ SABON Football History Quiz!

សាកល្បងចំណេះដឹងរបស់អ្នកអំពីប្រវត្តិក្រុមបាល់ទាត់ កីឡាករល្បីៗ ការប្រកួតធំៗ និងព្រឹត្តិការណ៍ដែលមិនអាចបំភ្លេចបាន។

ផ្ញើ /quiz ដើម្បីទទួលបានសំណួរ។ ប្រើ /score ដើម្បីពិនិត្យពិន្ទុ និង /help ដើម្បីមើលពាក្យបញ្ជា។"""
    await update.message.reply_text(message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = """⚽ ពាក្យបញ្ជា SABON

/quiz — ទទួលបានសំណួរអំពីប្រវត្តិបាល់ទាត់
/score — ពិនិត្យពិន្ទុរបស់អ្នក
/start — ចាប់ផ្តើមប្រើបូត
/help — មើលការណែនាំនេះ

ជ្រើសរើសចម្លើយដោយចុចប៊ូតុងនៅខាងក្រោមសំណួរ។"""
    await update.message.reply_text(message)


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    question_index = random.randrange(len(QUESTIONS))
    question = QUESTIONS[question_index]
    context.user_data["current_question"] = question_index
    buttons = [
        [InlineKeyboardButton(option, callback_data=f"answer:{question_index}:{i}")]
        for i, option in enumerate(question["options"])
    ]
    await update.message.reply_text(
        f"🏆 សំណួរចំណេះដឹងប្រវត្តិបាល់ទាត់\n\n{question['q']}",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def answer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    try:
        _, question_text, option_text = query.data.split(":")
        question_index = int(question_text)
        option_index = int(option_text)
        question = QUESTIONS[question_index]
        selected = question["options"][option_index]
    except (ValueError, IndexError, KeyError):
        await query.edit_message_text(
            "សំណួរនេះមិនអាចប្រើបានទៀតទេ។ សូមផ្ញើ /quiz ដើម្បីទទួលបានសំណួរថ្មី។"
        )
        return

    if context.user_data.get("current_question") != question_index:
        await query.edit_message_text(
            "សំណួរនេះផុតកំណត់ហើយ។ សូមផ្ញើ /quiz ដើម្បីលេងសំណួរបន្ទាប់។"
        )
        return

    context.user_data.pop("current_question", None)
    if selected == question["answer"]:
        context.user_data["correct"] = context.user_data.get("correct", 0) + 1
        context.user_data["played"] = context.user_data.get("played", 0) + 1
        result = "✅ ត្រឹមត្រូវ!"
    else:
        context.user_data["played"] = context.user_data.get("played", 0) + 1
        result = f"❌ មិនទាន់ត្រឹមត្រូវទេ។ ចម្លើយត្រឹមត្រូវគឺ {question['answer']}។"

    correct = context.user_data.get("correct", 0)
    played = context.user_data.get("played", 0)
    message = (
        f"{result}\n\n📚 {question['note']}\n\n"
        f"🏅 ពិន្ទុ៖ ឆ្លើយត្រូវ {correct} ក្នុងចំណោម {played} សំណួរ។\n\n"
        "ផ្ញើ /quiz ដើម្បីទទួលបានសំណួរបន្ទាប់។"
    )
    await query.edit_message_text(message)


async def score(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    correct = context.user_data.get("correct", 0)
    played = context.user_data.get("played", 0)
    message = (
        f"🏅 ពិន្ទុ SABON របស់អ្នក\n\n"
        f"ចម្លើយត្រឹមត្រូវ៖ {correct}\n"
        f"ចំនួនសំណួរដែលបានឆ្លើយ៖ {played}\n\n"
        "បន្តស្វែងយល់អំពីប្រវត្តិបាល់ទាត់។ ផ្ញើ /quiz ដើម្បីលេងបន្ត!"
    )
    await update.message.reply_text(message)


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Set the TELEGRAM_BOT_TOKEN environment variable.")

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("quiz", quiz))
    application.add_handler(CommandHandler("score", score))
    application.add_handler(CallbackQueryHandler(answer_callback, pattern=r"^answer:"))
    logger.info("SABON Football History Quiz is starting.")
    application.run_polling()

if __name__ == "__main__":
    main()
