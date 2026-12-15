```markdown
# # Дипломный проект: Тестирование чата «Общий чат компании» в блоке «Сообщения чатов» модуля «Мессенджер» системы YouGile (API + UI)

## Тест-план в Yonote
[Ссылка на тест-план](https://arkadevna.yonote.ru/share/299feaa7-3b57-45e0-9db0-0cead1ccc047/doc/test-plan-diplomnaya-rabota-WofKRxKy06)

## Описание проекта
Проект содержит API- и UI-автотесты для проверки функционала «Сообщения чатов» в системе управления проектами YouGile.
Используется: Python, Pytest, Requests (API), Selenium (UI), Allure (отчеты).

## Структура проекта
- `api_tests/` — API-тесты (test_chats_api.py).
- `ui_tests/` — UI-тесты (test_chats_ui.py) и Page Object (pages/chat_page.py).
- `config.py` — настройки (URL, токен, ID чата, логин/пароль).
- `conftest.py` — общие фикстуры (драйвер браузера).
- `requirements.txt` — зависимости.

## Установка зависимостей
Перед запуском тестов установите все библиотеки:
```bash
pip install -r requirements.txt
```
## Запуск всех тестов (API + UI)
```bash
pytest diploma_yougile/ --alluredir=diploma_yougile/allure-results
```
## Запуск API-тестов
```bash
pytest diploma_yougile/api_tests/ --alluredir=diploma_yougile/allure-results
```
## Запуск UI-тестов
```bash
pytest diploma_yougile/ui_tests/ --alluredir=diploma_yougile/allure-results
```
## Запуск по маркерам
```bash
pytest -m "api" --alluredir=diploma_yougile/allure-results  
pytest -m "ui" --alluredir=diploma_yougile/allure-results
```
## Просмотр отчета Allure
```bash
allure serve diploma_yougile/allure-results
```
## Переменные окружения 
```bash
YOUGILE_URL=https://yougile.com/api-v2/
YOUGILE_TOKEN=ваш_api_токен
YOUGILE_CHAT_ID=ваш_id_чата
YOUGILE_EMAIL=ваш_email
YOUGILE_PASSWORD=ваш_пароль
```
