import os
from typing import Dict
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class OpenAIClassifier:
    """Wrapper для OpenAI API"""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("PROXIAPI_BASE_URL")

        if not api_key:
            raise ValueError("OPENAI_API_KEY не найден в .env файле")
        
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = "gpt-4o-mini"
    
    def classify_text(self, text: str) -> Dict[str, str]:
        """
        Классифицирует текст сайта
        
        Args:
            text: Текст с сайта
            
        Returns:
            {"type": "тип", "reason": "объяснение"}
        """
        system_prompt = """
            Ты эксперт по классификации сайтов. 
            Определи тип сайта из списка:
            - landing page (лендинг)
            - blog (блог)
            - marketplace (маркетплейс)
            - e-commerce (интернет-магазин)
            - news portal (новостной портал)
            - corporate site (корпоративный сайт)
            - social network (социальная сеть)
            - portfolio (портфолио)
            - forum (форум)
            - documentation (документация)
            - other (другое)

            Верни ТОЛЬКО JSON объект с ключами "type" и "reason".
            Объяснение (reason) должно быть на русском, 1-2 предложения.
        """

        user_prompt = f"Контент сайта:\n\n{text[:4000]}"  # Ограничение текста
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=200,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            raise Exception(f"Ошибка OpenAI API: {str(e)}")
