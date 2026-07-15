import os
import telebot
import yt_dlp

# توكن البوت الخاص بك من BotFather
BOT_TOKEN = "8873637162:AAFjMSazN12AkjU_pcWVsEomooi5dWVcD10"

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "أهلاً بك في بوت تحميل الفيديوهات! 📥\n\nأرسل لي رابط أي فيديو (يوتيوب، فيسبوك، تيك توك، إنستغرام، إلخ) وسأقوم بتحميله وإرساله لك مباشرة.")

@bot.message_handler(func=lambda message: True)
def download_and_send_video(message):
    url = message.text
    
    # التحقق من أن المدخل عبارة عن رابط
    if not url.startswith(("http://", "https://")):
        bot.reply_to(message, "⚠️ رجاءً أرسل رابطاً صحيحاً يبدأ بـ http أو https.")
        return

    status_msg = bot.reply_to(message, "⏳ جاري معالجة الرابط وتحميل الفيديو، يرجى الانتظار...")

    # إعدادات مكتبة yt-dlp لتنزيل الفيديو بجودة مناسبة وصيغة متوافقة
    ydl_opts = {
        'format': 'best[ext=mp4]/best', # اختيار أفضل جودة بصيغة mp4 لتسهيل تشغيلها
        'outtmpl': 'downloaded_video.%(ext)s', # اسم الملف المؤقت للتحميل
        'max_filesize': 50 * 1024 * 1024, # حد أقصى 50 ميجابايت متوافق مع قيود تليجرام للبوتات العادية
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # استخراج معلومات الفيديو وبدء التنزيل
            info_dict = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info_dict)
            
        # تحديث حالة الرسالة لإعلام المستخدم بالرفع
        bot.edit_message_text("📤 جاري رفع الفيديو إلى تليجرام الآن...", chat_id=message.chat.id, message_id=status_msg.message_id)
        
        # إرسال ملف الفيديو للمستخدم
        with open(filename, 'rb') as video:
            bot.send_video(message.chat.id, video, caption="تم التحميل بنجاح! 🎉")
            
        # حذف الملف المحلي فوراً بعد الإرسال لتوفير المساحة
        if os.path.exists(filename):
            os.remove(filename)
            
        # حذف رسالة الحالة المؤقتة
        bot.delete_message(chat_id=message.chat.id, message_id=status_msg.message_id)

    except Exception as e:
        # إدارة الأخطاء وإعلام المستخدم بالخلل
        error_text = str(e)
        if "File is too large" in error_text:
            bot.edit_message_text("❌ عذراً، حجم الفيديو كبير جداً ويتجاوز الحد المسموح به للبوتات (50 ميجابايت).", chat_id=message.chat.id, message_id=status_msg.message_id)
        else:
            bot.edit_message_text(f"❌ عذراً، حدث خطأ أثناء التحميل: {error_text}", chat_id=message.chat.id, message_id=status_msg.message_id)
        
        # تنظيف الملف التالف إن وجد
        if 'filename' in locals() and os.path.exists(filename):
            os.remove(filename)

# بدء تشغيل واستقبال الرسائل بشكل مستمر
if __name__ == '__main__':
    print("🤖 البوت يعمل بنجاح...")
    bot.infinity_polling()
  
