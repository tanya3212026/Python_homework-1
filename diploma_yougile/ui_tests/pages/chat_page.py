import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.keys import Keys


class ChatPage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Авторизоваться в YouGile")
    def login(self, email: str, password: str) -> None:
        self.driver.get("https://ru.yougile.com/")
        # 1. Нажимаем на кнопку "Войти" на главной странице
        login_btn_main = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "a.sign-in-button")))
        login_btn_main.click()

        # 2. Вводим email (обычный send_keys с очисткой)
        email_input = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[type='email']")))
        email_input.click()
        email_input.send_keys(Keys.CONTROL + "a")
        email_input.send_keys(Keys.DELETE)
        email_input.send_keys(email)

        # 3. Вводим пароль
        password_input = self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[type='password']")))
        password_input.click()
        password_input.send_keys(Keys.CONTROL + "a")
        password_input.send_keys(Keys.DELETE)
        password_input.send_keys(password)

        # 4. Нажимаем кнопку "Войти" в форме авторизации
        login_btn_form = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[@role='button']//div[text()='Войти']")))
        login_btn_form.click()

        # Ждем, пока загрузится главная страница (URL изменится на /team/...)
        self.wait.until(EC.url_contains("team"))

    @allure.step("Перейти в Мессенджер")
    def go_to_messenger(self) -> None:
        # Кликаем на "Мессенджер" в левом меню
        messenger_btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(text(), 'Мессенджер')]")))
        messenger_btn.click()

    @allure.step("Открыть 'Общий чат компании'")
    def open_company_chat(self) -> None:
        # Кликаем на "Общий чат компании" в списке чатов
        chat_item = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(text(), 'Общий чат компании')]")))
        chat_item.click()

    @allure.step("Открыть страницу чата")
    def open(self, url: str) -> None:
        self.driver.get(url)

    @allure.step("Отправить сообщение: {text}")
    def send_message(self, text: str) -> None:
        # Ждем контейнер
        self.wait.until(EC.presence_of_element_located(
            (By.ID, "chat-item-editor")))

        # Находим сам редактор
        input_field = self.driver.find_element(
            By.CSS_SELECTOR, "#chat-item-editor div[contenteditable='true']")

        # Клик через JS (чтобы получить фокус)
        self.driver.execute_script("arguments[0].click();", input_field)

        # Разбиваем текст на строки и вводим с Shift+Enter
        lines = text.split("\n")
        for i, line in enumerate(lines):
            input_field.send_keys(line)
            if i < len(lines) - 1:
                input_field.send_keys(Keys.SHIFT + Keys.ENTER)

        # Отправляем через кнопку "самолетик"
        send_btn = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "svg[data-icon='IconSend']")))
        self.driver.execute_script(
            "arguments[0].parentElement.click();", send_btn)

    @allure.step("Проверить, что сообщение появилось в чате")
    def check_message_visible(self, text: str) -> bool:
        return self.wait.until(EC.text_to_be_present_in_element(
            (By.TAG_NAME, "body"), text))

    @allure.step("Отредактировать сообщение: '{old_text}' -> '{new_text}'")
    def edit_message(self, old_text: str, new_text: str) -> None:
        # 1. Находим сообщение по тексту
        message = self.wait.until(EC.presence_of_element_located((
            By.XPATH,
            f"//div[contains(@class, 'message-item-new__text') "
            f"and contains(., '{old_text}')]"
        )))

        # 2. Наводим на него мышку (чтобы появились кнопки)
        ActionChains(self.driver).move_to_element(message).perform()

        # 3. Ищем карандаш ВНУТРИ родителя сообщения и кликаем по нему
        parent = message.find_element(
            By.XPATH, "./ancestor::div[contains(@class, 'message-item')]")
        edit_svg = parent.find_element(
            By.CSS_SELECTOR, "svg[data-icon='IconEdit']")
        self.driver.execute_script(
            "arguments[0].parentElement.click();", edit_svg)

        # 4. Ждем появления поля ввода и кликаем по нему через JS
        input_field = self.wait.until(EC.presence_of_element_located(
            (By.ID, "chat-item-editor")))
        # Находим вложенный редактор (как в send_message)
        editor_div = input_field.find_element(
            By.CSS_SELECTOR, "div[contenteditable='true']")
        self.driver.execute_script("arguments[0].click();", editor_div)

        # 5. Очищаем и вводим новый текст
        editor_div.send_keys(Keys.CONTROL + "a")
        editor_div.send_keys(Keys.DELETE)
        editor_div.send_keys(new_text)

        # 6. Отправляем через кнопку "самолетик"
        send_btn = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "svg[data-icon='IconSend']")))
        self.driver.execute_script(
            "arguments[0].parentElement.click();", send_btn)

    @allure.step("Открыть меню сообщения (три точки)")
    def open_message_menu(self, text: str) -> None:
        # Находим сообщение
        message = self.wait.until(EC.presence_of_element_located((
            By.XPATH,
            f"//div[contains(@class, 'message-item-new__text') "
            f"and contains(., '{text}')]"
        )))
        # Наводим на него
        ActionChains(self.driver).move_to_element(message).perform()

        # Ищем кнопку меню (три точки) и кликаем
        parent = message.find_element(
            By.XPATH, "./ancestor::div[contains(@class, 'message-item')]")
        menu_btn = parent.find_element(
            By.CSS_SELECTOR, "svg[data-icon='IconDotsVertical']")
        menu_btn.click()

    @allure.step("Удалить сообщение")
    def delete_message(self) -> None:
        # Нажимаем на кнопку удаления в меню
        delete_btn = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "[data-testid='menu-item-delete']")))
        delete_btn.click()

        # Подтверждаем (если есть диалог)
        try:
            confirm_btn = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//div[contains(@class, 'text-left') and contains("
                    "text(), 'Удалить')]")))
            self.driver.execute_script("arguments[0].click();", confirm_btn)
        except Exception:
            pass  # Если диалога нет, просто продолжаем

    @allure.step("Проверить, что сообщение исчезло из чата")
    def check_message_not_visible(self, text: str) -> bool:
        return self.wait.until(EC.invisibility_of_element_located(
            (By.XPATH, f"//div[contains(@class, 'chat-messages')]"
                       f"//div[contains(@class, 'message-item-new__text') "
                       f"and contains(text(), '{text}')]")))
