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

QUESTIONS = [
    {"q": "Which country won the first FIFA World Cup in 1930?", "options": ["Brazil", "Uruguay", "Italy", "Argentina"], "answer": "Uruguay", "note": "Uruguay hosted the first tournament and defeated Argentina in the final."},
    {"q": "Which country has won the most men's FIFA World Cups?", "options": ["Germany", "Italy", "Argentina", "Brazil"], "answer": "Brazil", "note": "Brazil has won the men's World Cup five times."},
    {"q": "Who scored the famous 'Hand of God' goal at the 1986 World Cup?", "options": ["Pelé", "Diego Maradona", "Jorge Valdano", "Gary Lineker"], "answer": "Diego Maradona", "note": "Maradona scored the goal for Argentina against England in the 1986 quarter-final."},
    {"q": "Which club won the first edition of the European Cup in 1956?", "options": ["AC Milan", "Barcelona", "Real Madrid", "Benfica"], "answer": "Real Madrid", "note": "Real Madrid defeated Reims in the 1956 final."},
    {"q": "Which country hosted the 2010 FIFA World Cup?", "options": ["Germany", "South Africa", "Brazil", "France"], "answer": "South Africa", "note": "It was the first men's FIFA World Cup held on the African continent."},
    {"q": "Who captained Argentina when they won the 2022 FIFA World Cup?", "options": ["Ángel Di María", "Javier Mascherano", "Lionel Messi", "Nicolás Otamendi"], "answer": "Lionel Messi", "note": "Messi captained Argentina to the title in Qatar."},
    {"q": "Which nation won UEFA EURO 1992?", "options": ["Germany", "Denmark", "Netherlands", "Sweden"], "answer": "Denmark", "note": "Denmark entered the tournament late and went on to win the title."},
    {"q": "Which English club is known as the first winner of the Premier League era in 1992–93?", "options": ["Arsenal", "Blackburn Rovers", "Manchester United", "Liverpool"], "answer": "Manchester United", "note": "Manchester United won the inaugural Premier League season."},
    {"q": "Which player won the men's Ballon d'Or in 2005?", "options": ["Ronaldinho", "Kaká", "Zinedine Zidane", "Thierry Henry"], "answer": "Ronaldinho", "note": "Ronaldinho received the award after a standout period with Barcelona."},
    {"q": "Which country won the 1998 FIFA World Cup?", "options": ["Brazil", "France", "Croatia", "Italy"], "answer": "France", "note": "France won its first men's World Cup on home soil in 1998."},
    {"q": "Which club did Johan Cruyff famously lead as a player during the early 1970s?", "options": ["Ajax", "Chelsea", "Bayern Munich", "Juventus"], "answer": "Ajax", "note": "Cruyff was central to Ajax's European Cup-winning team from 1971 to 1973."},
    {"q": "What is the nickname of the Brazil men's national football team?", "options": ["La Albiceleste", "Les Bleus", "A Seleção", "Die Mannschaft"], "answer": "A Seleção", "note": "A Seleção is Portuguese for 'the selection'."},
    {"q": "Which African country first reached the men's World Cup quarter-finals, in 1990?", "options": ["Ghana", "Cameroon", "Nigeria", "Senegal"], "answer": "Cameroon", "note": "Cameroon reached the quarter-finals at Italia '90."},
    {"q": "Which club won the UEFA Champions League in 2005 after the famous Istanbul final?", "options": ["AC Milan", "Liverpool", "Chelsea", "Porto"], "answer": "Liverpool", "note": "Liverpool came back from three goals down to win the final on penalties."},
    {"q": "Who scored the winning goal in the 2014 FIFA World Cup final?", "options": ["Thomas Müller", "Miroslav Klose", "Mario Götze", "André Schürrle"], "answer": "Mario Götze", "note": "Götze scored in extra time to give Germany the title."},
    {"q": "Which country won the first UEFA European Championship in 1960?", "options": ["Spain", "Soviet Union", "Yugoslavia", "France"], "answer": "Soviet Union", "note": "The Soviet Union won the inaugural European Nations' Cup in 1960."},
    {"q": "Which goalkeeper captained Italy to the 2006 FIFA World Cup title?", "options": ["Dino Zoff", "Gianluigi Buffon", "Francesco Toldo", "Angelo Peruzzi"], "answer": "Gianluigi Buffon", "note": "Buffon was Italy's first-choice goalkeeper during the 2006 tournament."},
    {"q": "Which club is associated with the 'Invincibles' Premier League season of 2003–04?", "options": ["Chelsea", "Arsenal", "Manchester United", "Liverpool"], "answer": "Arsenal", "note": "Arsenal completed the 2003–04 league season unbeaten."},
    {"q": "Who won the Golden Boot at the 2018 FIFA World Cup?", "options": ["Antoine Griezmann", "Kylian Mbappé", "Harry Kane", "Romelu Lukaku"], "answer": "Harry Kane", "note": "Kane scored six goals in the 2018 tournament."},
    {"q": "Which country hosted and won the 1966 FIFA World Cup?", "options": ["England", "Brazil", "West Germany", "Mexico"], "answer": "England", "note": "England defeated West Germany in the final at Wembley."},
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "⚽ Welcome to SABON Football History Quiz!\n\n"
        "Test your knowledge of historic teams, players, tournaments and unforgettable moments.\n\n"
        "Send /quiz to get a question. Use /score to check your points and /help for commands."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "⚽ SABON COMMANDS\n\n"
        "/quiz — Get a football history question\n"
        "/score — Check your score\n"
        "/start — Start the bot\n"
        "/help — Show this guide\n\n"
        "Choose an answer using the buttons below each question."
    )

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    question_index = random.randrange(len(QUESTIONS))
    question = QUESTIONS[question_index]
    context.user_data["current_question"] = question_index
    buttons = [
        [InlineKeyboardButton(option, callback_data=f"answer:{question_index}:{i}")]
        for i, option in enumerate(question["options"])
    ]
    await update.message.reply_text(
        f"🏆 FOOTBALL HISTORY QUIZ\n\n{question['q']}",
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
        await query.edit_message_text("This question is no longer available. Send /quiz for another one.")
        return

    if context.user_data.get("current_question") != question_index:
        await query.edit_message_text("This question has expired. Send /quiz to play the next one.")
        return

    context.user_data.pop("current_question", None)
    if selected == question["answer"]:
        context.user_data["correct"] = context.user_data.get("correct", 0) + 1
        context.user_data["played"] = context.user_data.get("played", 0) + 1
        result = "✅ Correct!"
    else:
        context.user_data["played"] = context.user_data.get("played", 0) + 1
        result = f"❌ Not quite. The correct answer is {question['answer']}."

    await query.edit_message_text(
        f"{result}\n\n📚 {question['note']}\n\n"
        f"🏅 Score: {context.user_data.get('correct', 0)} correct out of "
        f"{context.user_data.get('played', 0)} answered.\n\nSend /quiz for another question."
    )

async def score(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    correct = context.user_data.get("correct", 0)
    played = context.user_data.get("played", 0)
    await update.message.reply_text(
        f"🏅 Your SABON score\n\nCorrect answers: {correct}\nQuestions answered: {played}\n\n"
        "Keep learning football history. Send /quiz to continue!"
    )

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
