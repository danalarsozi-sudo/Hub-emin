import logging
import random
import requests
from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# --- WEB SUNUCUSU (7/24 uyanık tutmak için) ---
app = Flask('')

@app.route('/')
def home():
    return "Bot 7/24 Kesintisiz Calisiyor!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- BOT AYARLARI ---
# Senin verdiğin Token:
TOKEN = "8307279219:AAGd8nIY9jmttygRobKimbP0r7QwUdMScDo"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def get_real_video():
    """RedTube API kullanarak gerçek video verisi çeker."""
    try:
        # RedTube API'den en çok izlenen videoları getirir (API Key gerekmez)
        url = "https://api.redtube.com/?data=redtube.Videos.searchVideos&output=json&search=porn&ordering=mostviewed"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        data = response.json()
        
        if "videos" in data and len(data["videos"]) > 0:
            # Rastgele bir video seçiyoruz
            video_data = random.choice(data["videos"])
            video_info = video_data["video"]
            
            video_url = video_info["url"]
            video_title = video_info["title"]
            
            return video_url, video_title
        return None, None
    except Exception as e:
        logging.error(f"API Hatasi: {e}")
        return None, None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start komutu mesajı"""
    await update.message.reply_text(
        "🔞 Video Botu Aktif!\n\n"
        "Gerçek sitelerden rastgele video almak için sadece 'gonder' yazman yeterli.\n"
        "İşlem tamamen otomatiktir."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mesajları dinler ve 'gonder' yazınca video atar"""
    text = update.message.text.lower().strip()
    
    if text == "gonder":
        # Telegram'da "video gönderiliyor" durumunu göster
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="upload_video")
        
        video_url, title = get_real_video()
        
        if video_url:
            message = (
                f"🎬 **{title}**\n\n"
                f"🔗 İzlemek için tıkla: {video_url}\n\n"
                f"🔥 Yeni video için tekrar 'gonder' yaz!"
            )
            await update.message.reply_text(message, parse_mode="Markdown")
        else:
            await update.message.reply_text("Siteden içerik şu an çekilemedi, lütfen 1 dakika sonra tekrar dene.")

if __name__ == '__main__':
    # 7/24 çalışma servisini başlat
    keep_alive()
    
    # Bot uygulamasını oluştur
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Komut ve Mesaj dinleyicileri
    application.add_handler(CommandHandler('start', start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    print("Video botu başarıyla başlatıldı ve sunucuda dinlemede...")
    application.run_polling()
