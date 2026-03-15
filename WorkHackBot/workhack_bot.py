import json
from datetime import datetime, time
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler

TOKEN = "8209127213:AAGa9mtOnR2_Su3gS4U1nFNIZI2wuMN1Pic"
ADMIN_USERNAME = "Grey_2sum"
DATA_FILE = "data.json"

BOT_ACTIVE = False


def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)


def today():
    return datetime.now().strftime("%Y-%m-%d")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.message.chat.type == "private":

        text = """
🤖 BotWork Guide

Commands:

start work
off work

Admin:

bot start your work
bot your work is end
report
report link
"""

        await update.message.reply_text(text)


# welcome
async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):

    for member in update.message.new_chat_members:

        name = member.first_name

        msg = f"""
🎉 Welcome {name}

start work → when you begin
off work → when you finish

Stay productive 🚀
"""

        await update.message.reply_text(msg)


# member left
async def goodbye(update: Update, context: ContextTypes.DEFAULT_TYPE):

    member = update.message.left_chat_member
    name = member.first_name

    msg = f"""
{name} left the group

Oh my no 😢
"""

    await update.message.reply_text(msg)


# morning message
async def morning_message(context: ContextTypes.DEFAULT_TYPE):

    if "groups" not in context.bot_data:
        return

    for chat_id in context.bot_data["groups"]:

        msg = """
🌅 Good Morning Team

Time to start work

Mine work start
"""

        await context.bot.send_message(chat_id=chat_id, text=msg)


# report reminder
async def reminder(context: ContextTypes.DEFAULT_TYPE):

    message = """📢 Daily Work Reminder

Send me your report for today:

How many posts you made
How many clients you talked to
How many people you followed
"""

    if "groups" in context.bot_data:

        for chat_id in context.bot_data["groups"]:

            await context.bot.send_message(chat_id=chat_id, text=message)


# start work reminder
async def start_work_reminder(context: ContextTypes.DEFAULT_TYPE):

    if "groups" not in context.bot_data:
        return

    for chat_id in context.bot_data["groups"]:

        msg = """
📢 Work Reminder

Please send "start work"
Your work session has not started yet.
"""

        await context.bot.send_message(chat_id=chat_id, text=msg)


# active session check
async def check_active_sessions(context: ContextTypes.DEFAULT_TYPE):

    data = load_data()
    date = today()

    if date not in data:
        return

    for user_id, user in data[date].items():

        if "off" not in user:

            name = user["name"]
            chat_id = user["chat"]

            msg = f"""
⚠️ Work Session Still Active

{name} you started work but did not send "off work".
Please end your session.
"""

            await context.bot.send_message(chat_id=chat_id, text=msg)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    global BOT_ACTIVE

    chat_id = update.message.chat_id
    text = update.message.text.lower()

    user = update.message.from_user
    name = user.first_name
    username = user.username
    user_id = str(user.id)

    # save group id
    if "groups" not in context.bot_data:
        context.bot_data["groups"] = []

    if chat_id not in context.bot_data["groups"]:
        context.bot_data["groups"].append(chat_id)

    # admin start
    if text == "bot start your work" and username == ADMIN_USERNAME:

        BOT_ACTIVE = True

        await update.message.reply_text(
            "✅ BotWork started\nTeam can begin work."
        )

        return

    # admin stop
    if text == "bot your work is end" and username == ADMIN_USERNAME:

        BOT_ACTIVE = False

        await update.message.reply_text(
            "✅ Thank you everyone\nWork session closed."
        )

        return

    # report link
    if text == "report link" and username == ADMIN_USERNAME:

        await update.message.reply_text("📁 Report file: data.json")

        return

    # hello bot reply
    if text == "hello bot":

        if username == ADMIN_USERNAME:

            reply = """
🤖 Hello Boss
Stay productive today 🚀
"""

        else:

            reply = f"""
🤖 Hello {name}
Stay productive today 🚀
"""

        await update.message.reply_text(reply)

        return

    # block if bot off
    if BOT_ACTIVE == False and username != ADMIN_USERNAME:
        return

    data = load_data()
    date = today()

    if date not in data:
        data[date] = {}

    # ADMIN special reply
    if text == "start work" and username == ADMIN_USERNAME:

        await update.message.reply_text(
            "🫡 Are Commander!\nApka start work kaise laga sakta hu!"
        )

        return

    # start work
    if text == "start work":

        start_time = datetime.now()

        data[date][user_id] = {
            "name": name,
            "start": start_time.strftime("%H:%M:%S"),
            "chat": chat_id
        }

        save_data(data)

        await update.message.reply_text(
            f"✅ {name} started work at {start_time.strftime('%H:%M:%S')}"
        )

        # early bird
        if start_time.time() < time(7, 59):

            await update.message.reply_text(
                f"🌅 Early Bird!\n{name} started work early."
            )

        # late start
        if start_time.time() > time(9, 0):

            await update.message.reply_text(
                f"⚠️ Late Start\n{name} please try to start earlier tomorrow."
            )

    # off work
    elif text == "off work":

        if user_id not in data[date]:

            await update.message.reply_text(
                "You did not start work today."
            )

            return

        start = datetime.strptime(
            data[date][user_id]["start"], "%H:%M:%S"
        )

        end = datetime.now()

        total = datetime.combine(
            datetime.today(), end.time()
        ) - datetime.combine(
            datetime.today(), start.time()
        )

        data[date][user_id]["off"] = end.strftime("%H:%M:%S")
        data[date][user_id]["total"] = str(total)

        save_data(data)

        await update.message.reply_text(
            f"{name}\nStart: {data[date][user_id]['start']}\nOff: {data[date][user_id]['off']}\nTotal: {data[date][user_id]['total']}"
        )

    # report
    elif text == "report" and username == ADMIN_USERNAME:

        report = f"📊 Work Report ({date})\n\n"

        for user in data[date].values():

            if user.get("chat") != chat_id:
                continue

            if "off" in user:

                report += (
                    f"{user['name']}\n"
                    f"Start: {user['start']}\n"
                    f"Off: {user['off']}\n"
                    f"Total: {user['total']}\n\n"
                )

        if report == f"📊 Work Report ({date})\n\n":
            report += "No data available."

        await update.message.reply_text(report)


def main():

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))

    app.add_handler(MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, goodbye))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    job_queue = app.job_queue

    job_queue.run_daily(morning_message, time=time(7, 50))

    job_queue.run_daily(reminder, time=time(11, 0))
    job_queue.run_daily(reminder, time=time(14, 0))
    job_queue.run_daily(reminder, time=time(17, 0))
    job_queue.run_daily(reminder, time=time(20, 0))

    job_queue.run_daily(start_work_reminder, time=time(8, 30))

    job_queue.run_daily(check_active_sessions, time=time(20, 0))

    print("BotWork Running...")

    app.run_polling()


if __name__ == "__main__":
    main()
