# Initial imports
from datetime import datetime, timezone
import pandas as pd
import time
import json
import re
from datetime import datetime, timedelta
import asyncio
import nest_asyncio

# Telegram imports
from telethon.sync import TelegramClient

from openai import OpenAI
import yagmail



# Function to remove invalid XML characters from text
def remove_unsupported_characters(text):
    valid_xml_chars = (
        "[^\u0009\u000A\u000D\u0020-\uD7FF\uE000-\uFFFD"
        "\U00010000-\U0010FFFF]"
    )
    cleaned_text = re.sub(valid_xml_chars, '', text)
    return cleaned_text

# Function to format time in days, hours, minutes, and seconds
def format_time(seconds):
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    return f'{int(days):02}:{int(hours):02}:{int(minutes):02}:{int(seconds):02}'

# Function to print progress of the scraping process
def print_progress(t_index, message_id, start_time, max_t_index):
    elapsed_time = time.time() - start_time
    current_progress = t_index / (t_index + message_id) if (t_index + message_id) <= max_t_index else t_index / max_t_index
    percentage = current_progress * 100
    estimated_total_time = elapsed_time / current_progress
    remaining_time = estimated_total_time - elapsed_time

    elapsed_time_str = format_time(elapsed_time)
    remaining_time_str = format_time(remaining_time)

    print(f'Progress: {percentage:.2f}% | Elapsed Time: {elapsed_time_str} | Remaining Time: {remaining_time_str}')


async def get_telegram_news(channel_name = "@kontext_channel"):
    # Setup / change only the first time you use it
    username = 'TELEGRAM USERNAME'  # Your Telegram account username (just 'abc123', not '@')
    phone = '+7......'  # Your Telegram account phone number (ex: '+5511999999999')
    api_id = '______'  # Your API ID, it can be only generated from https://my.telegram.org/apps
    api_hash = '______'  # Your API hash, also from https://my.telegram.org/apps
    
    # Setup / change every time to define scraping parameters
    channels = [channel_name]
    # Here you put the name of the channel or group that you want to scrape
    # As an example, play: '@LulanoTelegram' or 'https://t.me/LulanoTelegram'
    # Do not use: 'https://web.telegram.org/a/#-1001249230829' or '-1001249230829'
    
    
    date_today = datetime.today() + timedelta(days=1)
    date_previous = date_today - timedelta(days=1)
    
    d_min = date_previous.day  # Start day (inclusive)
    m_min = date_previous.month  # Start month
    y_min = date_previous.year  # Start year
    d_max = date_today.day  # End day (exclusive)
    m_max = date_today.month  # End month
    y_max = date_today.year  # End year
    
    key_search = ''  # Keyword to search, leave empty if not needed
    max_t_index = 1000000  # Maximum number of messages to scrape
    time_limit = 6 * 60 * 60  # Timeout in hours (*seconds)
    
    data = []  # List to store scraped data
    t_index = 0  # Tracker for the number of messages processed
    start_time = time.time()  # Record the start time for the scraping session
    # Scraping process
    for channel in channels:
        if t_index >= max_t_index:
            break
    
        if time.time() - start_time > time_limit:
            break
    
        loop_start_time = time.time()
    
        try:
            c_index = 0
            async with TelegramClient(username, api_id, api_hash) as client:
                async for message in client.iter_messages(channel, search=key_search):
                    
                    try:
                        if datetime(y_min, m_min, d_min, tzinfo=timezone.utc) < message.date <= datetime(y_max, m_max, d_max, tzinfo=timezone.utc):
    
                            # Process comments of the message
                            comments_list = []
                            
                            # Process the main message
                            media = 'True' if message.media else 'False'
    
                            emoji_string = ''
                            
                            date_time = message.date.strftime('%Y-%m-%d %H:%M:%S')
                            cleaned_content = remove_unsupported_characters(message.text)
                            cleaned_comments_list = remove_unsupported_characters(json.dumps(comments_list))
    
                            data.append({
                                'Type': 'text',
                                'Group': channel,
                                'Author ID': message.sender_id,
                                'Content': cleaned_content,
                                'Date': date_time,
                                'Message ID': message.id,
                                'Author': message.post_author,
                                'Views': message.views,
                                'Reactions': emoji_string,
                                'Shares': message.forwards,
                                'Media': media,
                                'Url': f'https://t.me/{channel}/{message.id}'.replace('@', ''),
                                'Comments List': cleaned_comments_list,
                            })
    
                            c_index += 1
                            t_index += 1
    
                            # Print progress
                            print(f'{"-" * 80}')
                            print_progress(t_index, message.id, start_time, max_t_index)
                            current_max_id = min(c_index + message.id, max_t_index)
    
    
                            if t_index >= max_t_index:
                                break
    
                            if time.time() - start_time > time_limit:
                                break
    
                        elif message.date < datetime(y_min, m_min, d_min, tzinfo=timezone.utc):
                            break
    
                    except Exception as e:
                        print(f'Error processing message: {e}')
    
            print(f'\n\n##### {channel} was ok with {c_index:05} posts #####\n\n')
    
            df = pd.DataFrame(data)
    
    
        except Exception as e:
            print(f'{channel} error: {e}')
    
        loop_end_time = time.time()
        loop_duration = loop_end_time - loop_start_time
    
        if loop_duration < 60:
            time.sleep(60 - loop_duration)
    
    print(f'\n{"-" * 50}\n#News Obtained! #{t_index:05} posts were scraped!\n{"-" * 50}\n\n\n\n')
    df = pd.DataFrame(data)
    
    df_texts = df.loc[(df["Type"]=="text") & (df["Content"]!="")]
    texts = df_texts["Content"].to_list()    
    return texts 





def call_gpt_digester(texts):
    gpt_key = "YOUR OPEN AI KEY"
    client = OpenAI(api_key=gpt_key) 
    
    date_today = str(datetime.today())[:10]
    prompt = f"""Привет! Ниже приведен список новостных публикаций из российского СМИ 'КОНТЕКСТ' за {date_today}. 
    Я хочу, чтобы ты сделал информативную выдержку (дайджест) этих новостей и презентовал их в кратком и организованном виде. 
    
    Разбей новости по категориям. Также подготовь ответ в таком формате, чтобы в чистом виде его можно сразу скопировать-вставить в электронном письме в надлежащем формате (с заголовками, шрифтамиб точечными или нумерными списками, если потребуется). Если новость носит рекламный характер, не учитывай ее в дайджесте!
    Письмо будет отправлено на ящик gmail. Соответственно, верни ответ в формате HTML. При этом не начинай сообщение с ```html, просто верни текст с нужными headers. 
    
    Тексты приведены в списке ниже:
        {texts}
    """
    
    response = client.chat.completions.create(
        model="gpt-4o",  
        messages=[{
            "role": "user",
            "content": prompt
        }]
    )
    digest = response.choices[0].message.content
    return digest

def send_news_digest(digest, emails):
    
    date_today = str(datetime.today())[:10]
    yag = yagmail.SMTP("your_email", "your SMTP password")
    
    for n in emails:
        yag.send(
            to=n,
            subject=f"YOUR SUBJECT.",
            contents= digest
        )
        print(f"Email to {n} sent!")
        
    
def main():
    
    emails = ["sample@email.com"]
    nest_asyncio.apply()
    texts = asyncio.run(get_telegram_news(channel_name = "@kontext_channel")) # Or any other channel 
    digest = call_gpt_digester(texts)
    send_news_digest(digest, emails)
    


main()

    
    