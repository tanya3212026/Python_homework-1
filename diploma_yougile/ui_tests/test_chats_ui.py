import pytest
import allure
import uuid
from ui_tests.pages.chat_page import ChatPage
from config import Config


# --- ТЕСТ 1: Отправка сообщения ---
@pytest.mark.ui
@allure.feature("UI. Чаты")
@allure.story("Отправка сообщения")
@allure.title("Проверка отправки сообщения через интерфейс")
def test_send_message_ui(driver):
    page = ChatPage(driver)
    page.login(Config.EMAIL, Config.PASSWORD)
    page.go_to_messenger()
    page.open_company_chat()

    unique_text = f"Автотест {uuid.uuid4().hex[:6]}"

    with allure.step(f"Отправить сообщение: {unique_text}"):
        page.send_message(unique_text)

    with allure.step("Проверить, что сообщение появилось в чате"):
        assert page.check_message_visible(unique_text)


# --- ТЕСТ 2: Редактирование сообщения ---
@pytest.mark.ui
@allure.feature("UI. Чаты")
@allure.story("Редактирование сообщения")
@allure.title("Проверка редактирования сообщения через интерфейс")
def test_edit_message_ui(driver):
    page = ChatPage(driver)
    page.login(Config.EMAIL, Config.PASSWORD)
    page.go_to_messenger()
    page.open_company_chat()

    old_text = f"Старое {uuid.uuid4().hex[:6]}"
    new_text = f"Новое {uuid.uuid4().hex[:6]}"

    # Отправляем сообщение
    with allure.step(f"Отправить сообщение: {old_text}"):
        page.send_message(old_text)

    # Редактируем его (вызов метода из ChatPage)
    with allure.step(f"Отредактировать сообщение на: {new_text}"):
        page.edit_message(old_text, new_text)

    # Проверяем, что появился новый текст
    with allure.step(f"Проверить, что появился новый текст: {new_text}"):
        assert page.check_message_visible(new_text)


# --- ТЕСТ 3: Удаление сообщения ---
@pytest.mark.ui
@allure.feature("UI. Чаты")
@allure.story("Удаление сообщения")
@allure.title("Проверка удаления сообщения через интерфейс")
def test_delete_message_ui(driver):
    page = ChatPage(driver)
    page.login(Config.EMAIL, Config.PASSWORD)
    page.go_to_messenger()
    page.open_company_chat()

    unique_text = f"Удалить {uuid.uuid4().hex[:6]}"

    with allure.step(f"Отправить сообщение: {unique_text}"):
        page.send_message(unique_text)

    with allure.step("Открыть меню и удалить сообщение"):
        page.open_message_menu(unique_text)
        page.delete_message()

    with allure.step(f"Проверить, что сообщение {unique_text} исчезло"):
        assert page.check_message_not_visible(unique_text)


# --- ТЕСТ 4: Отправка с переносом строки ---
@pytest.mark.ui
@allure.feature("UI. Чаты")
@allure.story("Отправка с переносом строки")
@allure.title("Проверка отправки сообщения с переносом строки")
def test_send_message_with_newline_ui(driver):
    page = ChatPage(driver)
    page.login(Config.EMAIL, Config.PASSWORD)
    page.go_to_messenger()
    page.open_company_chat()

    unique_id = uuid.uuid4().hex[:6]
    first_line = f"Первая строка {unique_id}"
    second_line = "Вторая строка"

    with allure.step(f"Отправить сообщение с переносом: {first_line}"):
        page.send_message(f"{first_line}\n{second_line}")

    with allure.step("Проверить, что первая строка появилась"):
        assert page.check_message_visible(first_line)

    with allure.step("Проверить, что вторая строка тоже есть"):
        assert page.check_message_visible(second_line)


# --- ТЕСТ 5: Отправка с эмодзи ---
@pytest.mark.ui
@allure.feature("UI. Чаты")
@allure.story("Отправка с эмодзи")
@allure.title("Проверка отправки сообщения с эмодзи")
def test_send_message_with_emoji_ui(driver):
    page = ChatPage(driver)
    page.login(Config.EMAIL, Config.PASSWORD)
    page.go_to_messenger()
    page.open_company_chat()

    unique_text = f"Автотест 😊 {uuid.uuid4().hex[:6]}"

    with allure.step(f"Отправить сообщение с эмодзи: {unique_text}"):
        page.send_message(unique_text)

    with allure.step("Проверить, что сообщение появилось"):
        assert page.check_message_visible(unique_text)
