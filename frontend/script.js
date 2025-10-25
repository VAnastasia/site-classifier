const API_URL = window.location.origin + '/api';

const urlInput = document.getElementById('urlInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const result = document.getElementById('result');
const siteType = document.getElementById('siteType');
const siteReason = document.getElementById('siteReason');

// Валидация URL
function isValidUrl(string) {
    try {
        const url = string.startsWith('http') ? string : `https://${string}`;
        new URL(url);
        return true;
    } catch (_) {
        return false;
    }
}

// Показать/скрыть элементы
function showElement(element) {
    element.classList.remove('hidden');
}

function hideElement(element) {
    element.classList.add('hidden');
}

// Сброс состояния
function resetState() {
    hideElement(loading);
    hideElement(error);
    hideElement(result);
}

// Показать ошибку
function showError(message) {
    error.textContent = message;
    showElement(error);
}

// Показать результат
function showResult(data) {
    siteType.textContent = data.type;
    siteReason.textContent = data.reason;
    showElement(result);
}

// Анализ сайта
async function analyzeSite() {
    const url = urlInput.value.trim();

    // Валидация
    if (!url) {
        showError('Пожалуйста, введите URL');
        return;
    }

    if (!isValidUrl(url)) {
        showError('Неверный формат URL');
        return;
    }

    // Сброс и показ загрузки
    resetState();
    showElement(loading);
    analyzeBtn.disabled = true;

    try {
        const response = await fetch(`${API_URL}/classify`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url })
        });

        const data = await response.json();

        hideElement(loading);

        if (data.success) {
            showResult(data);
        } else {
            showError(data.error || 'Произошла ошибка');
        }

    } catch (err) {
        hideElement(loading);
        showError('Ошибка соединения с сервером. Проверьте, что backend запущен.');
    } finally {
        analyzeBtn.disabled = false;
    }
}

// События
analyzeBtn.addEventListener('click', analyzeSite);

urlInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        analyzeSite();
    }
});

// Очистка ошибок при вводе
urlInput.addEventListener('input', () => {
    hideElement(error);
});
