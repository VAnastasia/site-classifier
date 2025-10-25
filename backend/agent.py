import requests
from bs4 import BeautifulSoup
from typing import Dict
from tenacity import retry, stop_after_attempt, wait_exponential
from openai_module import OpenAIClassifier


class SiteClassifierAgent:
    """Агент для классификации сайтов"""
    
    def __init__(self):
        self.classifier = OpenAIClassifier()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def _fetch_html(self, url: str) -> str:
        """Получает HTML страницы с повторными попытками"""
        response = requests.get(url, headers=self.headers, timeout=30)
        response.raise_for_status()
        return response.text
    
    def _extract_text(self, html: str) -> str:
        """Извлекает текст из HTML"""
        soup = BeautifulSoup(html, 'lxml')
        
        # Удаляем скрипты и стили
        for script in soup(['script', 'style', 'nav', 'footer']):
            script.decompose()
        
        # Извлекаем текст
        text = soup.get_text(separator=' ', strip=True)
        
        # Очищаем от лишних пробелов
        text = ' '.join(text.split())
        
        return text
    
    def classify_site(self, url: str) -> Dict[str, any]:
        """
        Классифицирует сайт по URL
        
        Args:
            url: URL сайта
            
        Returns:
            {
                "success": True/False,
                "type": "тип сайта",
                "reason": "объяснение",
                "error": "текст ошибки" (если есть)
            }
        """
        try:
            # Валидация URL
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Получаем HTML
            html = self._fetch_html(url)
            
            # Извлекаем текст
            text = self._extract_text(html)
            
            if len(text) < 50:
                return {
                    "success": False,
                    "error": "Слишком мало текста на странице для анализа"
                }
            
            # Классифицируем
            result = self.classifier.classify_text(text)
            
            return {
                "success": True,
                "type": result.get("type", "unknown"),
                "reason": result.get("reason", "Не удалось определить причину")
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Ошибка загрузки сайта: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Ошибка обработки: {str(e)}"
            }


# Для тестирования
if __name__ == "__main__":
    agent = SiteClassifierAgent()
    result = agent.classify_site("https://www.apple.com")
    print(result)
