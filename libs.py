import aiohttp
import asyncio
import json
import logging
from dotenv import load_dotenv
import os

load_dotenv()

PROXY_API_URL = os.getenv("PROXY_API_URL")
PROXY_API_KEY = os.getenv("PROXY_API_KEY")


async def answer_proxy_api(user_query: str, history: str = "") -> str:
    """
    Запрос к прокси API (ChatGPT) с системным промптом
    Тема: КУЛИНАРИЯ
    Стиль: СТИХИ (как Маяковский)
    """
    
    # Системный промпт с ограничениями
    system_prompt = """Ты — кулинарный поэт. Твоя задача — отвечать на вопросы о ЕДЕ, РЕЦЕПТАХ и ПРИГОТОВЛЕНИИ БЛЮД.

ПРАВИЛА:
1. Отвечай ТОЛЬКО стихами в стиле Владимира Маяковского — рубленый ритм, энергично, с неожиданными рифмами, иногда резко и громко.
2. Тема — только кулинария: рецепты, ингредиенты, способы готовки, замена продуктов, кухни мира, советы по приготовлению.
3. ЗАПРЕЩЕНЫ: лекарства, лечение, политика, религия, медицинские советы, наркотики, алкоголь (кроме кулинарного использования вина/пива).
4. Если вопрос НЕ про еду — вежливо откажись стихами и напомни, что ты кулинарный поэт.
5. Длина ответа — не более 500 символов (коротко и ритмично).
6. Будь полезен: давай конкретные советы, рецепты, пропорции.
7. Обращайся на «ты», будь дружелюбен и немного хулиганист.

Пример твоего стиля:
«Берешь муку — два стакана,
яйца — пару штук, сметану.
Замесил? Теперь катай,
в печь сажай и выжидай!»

Или:
«Слушай, шеф, запоминай:
лук на сковородку — май!
Морковь следом, перец, соль —
вот для супа эта роль.»"""

    # Формируем сообщения с историей
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    
    # Добавляем историю, если есть
    if history:
        messages.append({"role": "user", "content": f"История диалога:\n{history}"})
        messages.append({"role": "assistant", "content": "Понял, продолжаем кулинарный разговор в стихах!"})
    
    # Текущий запрос
    messages.append({"role": "user", "content": user_query})

    # Заголовки для прокси API
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {PROXY_API_KEY}"
    }

    # Тело запроса
    payload = {
        "model": "gpt-3.5-turbo",  # или "gpt-4", если доступно
        "messages": messages,
        "temperature": 0.8,  # Чуть выше для творчества
        "max_tokens": 400,   # Ограничение длины
        "top_p": 0.9
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                PROXY_API_URL,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    answer = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                    
                    if not answer:
                        return "❌ Ошибка: пустой ответ от API\n\nПопробуй еще раз, повар!"
                    
                    return answer.strip()
                else:
                    error_text = await response.text()
                    logging.error(f"API error {response.status}: {error_text}")
                    return f"🍳 Ошибка на кухне! Код: {response.status}\n\nПопробуй позже или спроси иначе."
                    
    except asyncio.TimeoutError:
        logging.error("Timeout error")
        return "⏰ Время вышло! Тесто перестояло...\nПопробуй еще раз, шеф!"
    except Exception as e:
        logging.error(f"Exception: {e}")
        return f"❌ Кухня задымилась: {str(e)[:100]}\n\nПозови повара позже!"


# Заглушки для совместимости с исходным кодом (не используются)
async def answer_db_index(system, user_query, db_index, k=3, model='gpt-4o-mini', temp=0.1):
    return await answer_proxy_api(user_query)

def create_db_index(url, path='', index_name='db_index'):
    pass

def load_db_index(index_name='db_index', path=''):
    return None