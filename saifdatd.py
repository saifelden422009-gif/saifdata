import asyncio
from telegram import Update, ChatPermissions, ChatMember
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from datetime import datetime, timedelta

TOKEN = "8902591711:AAHaBDzMmjLV8OXgvwuhMok5dlGPACYESOw"
BOT_ID = 7697431632  # معرف البوت (للتحقق)

# قائمة لتخزين المحظورين مؤقتًا (للموت)
muted_users = {}

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """التحقق إذا كان المستخدم أدمن في الجروب"""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    try:
        member = await context.bot.get_chat_member(chat_id, user_id)
        return member.status in [ChatMember.ADMINISTRATOR, ChatMember.OWNER]
    except:
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await is_admin(update, context):
        await update.message.reply_text("✅ بوت جاهز للأدمن. استخدم الأوامر:\n/ban @user\n/unban @user\n/kick @user\n/mute @user\n/unmute @user\n/warn @user\n/info @user\n/clear (عدد)")
    else:
        await update.message.reply_text("⚠️ هذا الأمر للأدمن فقط.")

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /ban @user")
        return
    target = context.args[0].replace('@', '')
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, target)
        await update.message.reply_text(f"✅ تم حظر {target}")
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /unban @user")
        return
    target = context.args[0].replace('@', '')
    try:
        await context.bot.unban_chat_member(update.effective_chat.id, target)
        await update.message.reply_text(f"✅ تم رفع الحظر عن {target}")
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def kick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /kick @user")
        return
    target = context.args[0].replace('@', '')
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, target)
        await context.bot.unban_chat_member(update.effective_chat.id, target)  # فك الحظر فورًا للطرد
        await update.message.reply_text(f"✅ تم طرد {target}")
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /mute @user")
        return
    target = context.args[0].replace('@', '')
    try:
        # منع إرسال الرسائل والميديا لمدة 24 ساعة
        until_date = datetime.now() + timedelta(hours=24)
        await context.bot.restrict_chat_member(
            update.effective_chat.id, 
            target,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=until_date
        )
        muted_users[target] = until_date
        await update.message.reply_text(f"🔇 تم كتم {target} لمدة 24 ساعة")
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /unmute @user")
        return
    target = context.args[0].replace('@', '')
    try:
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            target,
            permissions=ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True)
        )
        if target in muted_users: del muted_users[target]
        await update.message.reply_text(f"🔊 تم رفع الكتم عن {target}")
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /warn @user")
        return
    target = context.args[0].replace('@', '')
    # تخزين التحذيرات في context.user_data (مؤقت)
    if 'warnings' not in context.bot_data:
        context.bot_data['warnings'] = {}
    warnings = context.bot_data['warnings'].get(target, 0) + 1
    context.bot_data['warnings'][target] = warnings
    await update.message.reply_text(f"⚠️ تم تحذير {target} (التحذير {warnings}/3)")
    if warnings >= 3:
        try:
            await context.bot.ban_chat_member(update.effective_chat.id, target)
            await update.message.reply_text(f"🚫 تم حظر {target} تلقائيًا بعد 3 تحذيرات")
            context.bot_data['warnings'][target] = 0
        except Exception as e:
            await update.message.reply_text(f"❌ فشل الحظر: {str(e)}")

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args:
        await update.message.reply_text("استخدم: /info @user")
        return
    target = context.args[0].replace('@', '')
    try:
        member = await context.bot.get_chat_member(update.effective_chat.id, target)
        text = f"📋 معلومات {target}:\n"
        text += f"الحالة: {member.status}\n"
        text += f"الانضمام: {member.join_date}\n"
        if member.status == 'restricted':
            text += "⛔ مقيد (مكتوم أو محظور جزئيًا)"
        await update.message.reply_text(text)
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("استخدم: /clear عدد (مثال: /clear 10)")
        return
    count = int(context.args[0]) + 1
    try:
        message_id = update.message.message_id
        # حذف الرسائل المرسلة مؤخرًا
        for i in range(count):
            await context.bot.delete_message(update.effective_chat.id, message_id - i)
        await update.message.reply_text(f"✅ تم حذف {count-1} رسائل")
    except Exception as e:
        await update.message.reply_text(f"❌ فشل: {str(e)}")

async def handle_unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # تجاهل الرسائل العادية أو الرد بسيط
    pass

def main():
    app = Application.builder().token(TOKEN).build()
    
    # أوامر الأدمن
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("kick", kick))
    app.add_handler(CommandHandler("mute", mute))
    app.add_handler(CommandHandler("unmute", unmute))
    app.add_handler(CommandHandler("warn", warn))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(CommandHandler("clear", clear))
    
    # معالج الرسائل العادي (لتجنب الأخطاء)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_unknown))
    
    print("✅ البوت يعمل. الأدمن فقط يمكنه التحكم.")
    app.run_polling()

if __name__ == "__main__":
    main()