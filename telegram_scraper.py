import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime
import time
import schedule

# URL канала
CHANNEL_URL = "https://t.me/s/malaibalalai"
DATA_FILE = "channel_messages.json"

def load_existing_messages():
    """Загружает уже сохраненные сообщения"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_messages(messages):
    """Сохраняет сообщения в файл"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

def scrape_channel():
    """Парсит канал и получает новые сообщения"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(CHANNEL_URL, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Ищем сообщения в странице
        messages = []
        
        # Находим все блоки с сообщениями
        for item in soup.find_all('div', class_='tgme_widget_message'):
            try:
                # Текст сообщения
                text_elem = item.find('div', class_='tgme_widget_message_text')
                text = text_elem.get_text(strip=True) if text_elem else "No text"
                
                # Время
                time_elem = item.find('a', class_='tgme_widget_message_date')
                timestamp = time_elem.get_text(strip=True) if time_elem else "Unknown"
                
                message = {
                    'text': text,
                    'timestamp': timestamp,
                    'scraped_at': datetime.now().isoformat()
                }
                messages.append(message)
            except:
                continue
        
        return messages
    
    except Exception as e:
        print(f"❌ Ошибка при скрейпинге: {e}")
        return []

def check_updates():
    """Проверяет обновления канала"""
    print(f"\n🔄 Проверка обновлений: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Получаем текущие сообщения
    current_messages = scrape_channel()
    
    if not current_messages:
        print("⚠️ Не удалось получить сообщения")
        return
    
    # Загружаем старые сообщения
    old_messages = load_existing_messages()
    
    # Ищем новые сообщения
    old_texts = {msg['text'] for msg in old_messages}
    new_messages = [msg for msg in current_messages if msg['text'] not in old_texts]
    
    if new_messages:
        print(f"✅ Найдено {len(new_messages)} новых сообщений!")
        for msg in new_messages:
            print(f"  📝 {msg['text'][:100]}...")
    else:
        print("ℹ️ Новых сообщений нет")
    
    # Сохраняем все сообщения
    all_messages = new_messages + old_messages
    save_messages(all_messages[:100])  # Сохраняем последние 100 сообщений
    
    print(f"💾 Всего сохранено: {len(all_messages)} сообщений")

def main():
    """Главная функция"""
    print("🚀 Telegram канал монитор запущен!")
    print(f"📺 Канал: {CHANNEL_URL}")
    print("⏰ Проверка каждый день в 09:00")
    
    # Первая проверка сразу
    check_updates()
    
    # Расписание: каждый день в 09:00
    schedule.every().day.at("09:00").do(check_updates)
    
    # Бесконечный цикл
    while True:
        schedule.run_pending()
        time.sleep(60)  # Проверяем каждую минуту, нужно ли запустить задачу

if __name__ == "__main__":
    main()
