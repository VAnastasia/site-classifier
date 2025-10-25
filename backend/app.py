from flask import Flask, request, jsonify
from flask_cors import CORS
from agent import SiteClassifierAgent

app = Flask(__name__)
CORS(app)  # Разрешаем запросы с фронтенда

agent = SiteClassifierAgent()


@app.route('/classify', methods=['POST'])
def classify():
    """Эндпоинт для классификации сайта"""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({
                "success": False,
                "error": "URL не указан"
            }), 400
        
        url = data['url'].strip()
        
        if not url:
            return jsonify({
                "success": False,
                "error": "URL пустой"
            }), 400
        
        # Классифицируем
        result = agent.classify_site(url)
        
        status_code = 200 if result['success'] else 400
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Внутренняя ошибка сервера: {str(e)}"
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Проверка работоспособности"""
    return jsonify({"status": "ok"}), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
