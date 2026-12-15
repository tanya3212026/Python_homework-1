import pytest
import requests
import allure
from config import Config


BASE_URL = Config.BASE_URL
TOKEN = Config.TOKEN
CHAT_ID = Config.CHAT_ID


# Заголовки для авторизованных запросов
headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "User-Agent": "PostmanRuntime/7.36.0",
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive"
}


@pytest.fixture
def created_message_id():
    """
    Фикстура создает сообщение, возвращает его ID и удаляет его после теста.
    Используется для тестов, которым нужен готовый messageId (GET, PUT).
    """
    url = f"{BASE_URL}chats/{CHAT_ID}/messages"
    response = requests.post(url, headers=headers, json={
        "text": "Test message"})
    message_id = response.json().get("id")
    yield message_id
    # Уборка: мягкое удаление
    requests.put(f"{url}/{message_id}", headers=headers, json={
        "deleted": True})


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Создание сообщения")
@allure.title("Отправка обычного текстового сообщения")
def test_create_message():
    url = f"{BASE_URL}chats/{CHAT_ID}/messages"
    message_id = None

    try:
        with allure.step("Отправить POST-запрос на создание сообщения"):
            response = requests.post(url, headers=headers, json={
                "text": "Тестовое сообщение"})

        with allure.step("Проверить статус-код 201 и наличие id в ответе"):
            assert response.status_code == 201
            assert "id" in response.json()
            # Сохраняем ID в переменную (можно для дальнейшего использования)
            message_id = response.json()["id"]
    finally:
        if message_id:
            requests.put(f"{url}/{message_id}", headers=headers, json={
                "deleted": True})


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Упоминание")
@allure.title("Отправка сообщения с упоминанием (mention)")
def test_create_message_with_mention():
    url = f"{BASE_URL}chats/{CHAT_ID}/messages"
    user_id = "71088d83-9579-4127-ac77-e1a094db1826"
    payload = {"text": f"[!mention:{user_id}!], проверь задачу"}
    message_id = None

    try:
        with allure.step("Отправить POST-запрос с упоминанием"):
            response = requests.post(url, headers=headers, json=payload)

        with allure.step("Проверить статус-код 201 и наличие id"):
            assert response.status_code == 201
            message_id = response.json()["id"]

        with allure.step(
                "Отправить GET-запрос и проверить наличие упоминания"):
            get_response = requests.get(f"{url}/{message_id}", headers=headers)
            assert get_response.status_code == 200
            data = get_response.json()
        # Проверяем, что шорткод заменен на @Имя
            assert "@" in data["text"]
        # Проверяем properties.chunks
            chunks = data["properties"]["params"]["chunks"]
            assert any(chunk["type"] == "user" for chunk in chunks)
        # Уборка
    finally:
        if message_id:
            requests.put(f"{url}/{message_id}", headers=headers, json={
                "deleted": True})


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("История сообщений")
@allure.title("Получение истории сообщений (с пагинацией)")
def test_get_history_with_pagination():
    url = f"{BASE_URL}chats/{CHAT_ID}/messages"
    params = {"limit": 10, "offset": 0}

    with allure.step("Отправить GET-запрос с параметрами limit и offset"):
        response = requests.get(url, headers=headers, params=params)

    with allure.step("Проверить статус-код 200 и структуру ответа"):
        assert response.status_code == 200
        data = response.json()
        assert "paging" in data
        assert "content" in data
        assert data["paging"]["limit"] == 10
        assert data["paging"]["count"] <= 10


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Получение сообщения")
@allure.title("Получение одного сообщения по ID")
def test_get_message_by_id(created_message_id):
    url = f"{BASE_URL}chats/{CHAT_ID}/messages/{created_message_id}"

    with allure.step("Отправить GET-запрос на получение сообщения по ID"):
        response = requests.get(url, headers=headers)

    with allure.step("Проверить статус-код 200 и наличие полей"):
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_message_id
        assert "text" in data
        assert "fromUserId" in data


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Реакции")
@allure.title("Добавление реакции на сообщение")
def test_add_reaction(created_message_id):
    url = f"{BASE_URL}chats/{CHAT_ID}/messages/{created_message_id}"
    payload = {"react": ["👍"]}

    with allure.step("Отправить PUT-запрос на добавление реакции"):
        response = requests.put(url, headers=headers, json=payload)

    with allure.step("Проверить статус-код 200 и наличие реакции в ответе"):
        assert response.status_code == 200

    with allure.step("Получить сообщение и проверить, что реакция добавилась"):
        get_response = requests.get(
            f"{BASE_URL}chats/{CHAT_ID}/messages/{created_message_id}",
            headers=headers
        )
        assert get_response.status_code == 200
        data = get_response.json()
        assert "reactions" in data


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Мягкое удаление")
@allure.title("Проверка мягкого удаления сообщения")
def test_soft_delete(created_message_id):
    url = f"{BASE_URL}chats/{CHAT_ID}/messages/{created_message_id}"

    with allure.step("Отправить PUT-запрос на мягкое удаление"):
        response = requests.put(url, headers=headers, json={"deleted": True})

    with allure.step("Проверить статус-код 200"):
        assert response.status_code == 200

    with allure.step("Проверить, что сообщение исчезло из обычной истории"):
        # Получаем историю без параметров (удаленные не должны отображаться)
        history_response = requests.get(f"{BASE_URL}chats/{CHAT_ID}/messages",
                                        headers=headers)
        data = history_response.json()
        ids = [msg["id"] for msg in data["content"]]
        assert created_message_id not in ids


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Негативные тесты")
@allure.title("Отправка пустого сообщения")
def test_create_empty_message():
    url = f"{BASE_URL}chats/{CHAT_ID}/messages"

    with allure.step("Отправить POST-запрос с пустым текстом"):
        response = requests.post(url, headers=headers, json={"text": ""})

    with allure.step("Проверить статус-код 400"):
        assert response.status_code == 400


@pytest.mark.api
@allure.feature("API. Чаты")
@allure.story("Негативные тесты")
@allure.title("Отправка сообщения с неверным токеном")
def test_create_message_invalid_token():
    url = f"{BASE_URL}chats/{CHAT_ID}/messages"
    bad_headers = {"Authorization": "Bearer invalid_token", "Content-Type":
                   "application/json"}

    with allure.step("Отправить POST-запрос с неверным токеном"):
        response = requests.post(url, headers=bad_headers, json={
            "text": "Test"})

    with allure.step("Проверить статус-код 401"):
        assert response.status_code == 401
