import telebot
import os
from scraper import BookScraper  # Импортируем наш готовый парсер из первого файла

# ВСТАВЬ СЮДА СВОЙ ТОКЕН ОТ BOTFATHER МЕЖДУ КАВЫЧКАМИ
BOT_TOKEN = "8951664778:AAEz-cmkAyCzMNt1eF8lcdF5_xZPMl3hsbg"

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Привет! Я коммерческий ИИ-ассистент по сбору данных.\n\n"
        "Нажми команду /run, и я соберу актуальные цены на книги "
        "и отправлю тебе готовый Excel-отчет прямо сюда."
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['run'])
def run_parsing(message):
    bot.reply_to(message, "🤖 Запуск парсера... Проверяю страницы сайта. Подождите около 5-10 секунд.")
    
    try:
        # Вызываем наш парсер, который мы написали на прошлом шаге
        scraper = BookScraper()
        scraper.run(max_pages=3)  # Парсим 3 страницы
        
        filename = "parsed_books.xlsx"
        
        # Проверяем, создался ли файл, и отправляем его пользователю в чат
        if os.path.exists(filename):
            with open(filename, 'rb') as file:
                bot.send_document(
                    message.chat.id, 
                    file, 
                    caption="✅ Сбор данных успешно завершен! Вот твой Excel-отчет."
                )
        else:
            bot.reply_to(message, "❌ Ошибка: файл отчета не был сгенерирован.")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Произошла ошибка во время работы скрипта: {e}")

if __name__ == "__main__":
    print("🚀 Бот успешно запущен и слушает команды в Telegram...")
    bot.infinity_polling()