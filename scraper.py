import json
import os
import time
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

CHATGPT_URL = "https://chat.openai.com"
SESSION_FILE = os.getenv("SESSION_FILE_PATH", "./session_data.json")
CHROME_BINARY = os.getenv("CHROME_BINARY_PATH", "")
SELENIUM_REMOTE_URL = os.getenv("SELENIUM_REMOTE_URL", "")

MAX_RETRIES = 3
RETRY_DELAY = 5


def _chrome_options():
    from selenium.webdriver.chrome.options import Options

    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--lang=en-US")
    if not SELENIUM_REMOTE_URL:
        options.add_argument("--headless=new")
    if CHROME_BINARY:
        options.binary_location = CHROME_BINARY
    return options


def _get_chrome_major_version():
    """Detect installed Chrome major version."""
    import subprocess
    for binary in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]:
        try:
            out = subprocess.check_output([binary, "--version"], stderr=subprocess.DEVNULL).decode()
            version_str = out.strip().split()[-1]
            return int(version_str.split(".")[0])
        except Exception:
            continue
    return None


def _create_driver():
    if SELENIUM_REMOTE_URL:
        from selenium.webdriver import Remote

        logger.info("Using remote WebDriver at %s", SELENIUM_REMOTE_URL)
        return Remote(command_executor=SELENIUM_REMOTE_URL, options=_chrome_options())
    else:
        import undetected_chromedriver as uc

        version = _get_chrome_major_version()
        logger.info("Detected Chrome major version: %s", version)
        local_options = uc.ChromeOptions()
        for arg in _chrome_options().arguments:
            local_options.add_argument(arg)
        if CHROME_BINARY:
            local_options.binary_location = CHROME_BINARY
        return uc.Chrome(options=local_options, version_main=version)


def save_cookies(driver):
    cookies = driver.get_cookies()
    os.makedirs(os.path.dirname(SESSION_FILE) or ".", exist_ok=True)
    with open(SESSION_FILE, "w") as f:
        json.dump(cookies, f)
    logger.info("Cookies saved to %s", SESSION_FILE)


def load_cookies(driver):
    if not os.path.exists(SESSION_FILE):
        return False
    try:
        with open(SESSION_FILE, "r") as f:
            cookies = json.load(f)
        driver.get(CHATGPT_URL)
        time.sleep(2)
        for cookie in cookies:
            cookie.pop("sameSite", None)
            cookie.pop("expiry", None)
            try:
                driver.add_cookie(cookie)
            except Exception:
                pass
        logger.info("Cookies loaded from %s", SESSION_FILE)
        return True
    except (json.JSONDecodeError, IOError) as e:
        logger.warning("Failed to load cookies: %s", e)
        return False


def is_logged_in():
    if not os.path.exists(SESSION_FILE):
        return False
    try:
        with open(SESSION_FILE, "r") as f:
            cookies = json.load(f)
        return isinstance(cookies, list) and len(cookies) > 0
    except (json.JSONDecodeError, IOError):
        return False


def login():
    """Trigger the ChatGPT login flow via Selenium.

    Opens the ChatGPT login page, waits for the user to complete
    authentication (up to 120 seconds), then saves session cookies.
    Returns a status dict.
    """
    driver = None
    try:
        driver = _create_driver()
        driver.get(f"{CHATGPT_URL}/auth/login")
        time.sleep(3)

        # Click the "Log in" button if present
        try:
            login_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(),'Log in')]")
                )
            )
            login_btn.click()
            time.sleep(2)
        except Exception:
            logger.info("No explicit login button found, proceeding.")

        # Wait up to 120s for authentication to complete (redirect back to chat)
        logger.info("Waiting for user to complete login...")
        WebDriverWait(driver, 120).until(
            lambda d: "chat.openai.com" in d.current_url
            and "/auth" not in d.current_url
        )
        time.sleep(3)
        save_cookies(driver)
        return {"status": "success", "message": "Login completed and session saved."}
    except Exception as e:
        logger.error("Login failed: %s", e)
        return {"status": "error", "message": f"Login failed: {e}"}
    finally:
        if driver:
            driver.quit()


def send_message(message: str) -> str:
    """Send a message to ChatGPT and return the response text.

    Uses saved session cookies. Injects the message via JavaScript
    to properly handle all unicode/emoji/special characters.
    Retries up to MAX_RETRIES times on failure.
    """
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        driver = None
        try:
            driver = _create_driver()
            loaded = load_cookies(driver)
            if not loaded:
                raise RuntimeError("No saved session. Please /login first.")

            driver.get(CHATGPT_URL)
            time.sleep(5)

            # Check if we're actually logged in (not redirected to login)
            if "/auth" in driver.current_url:
                raise RuntimeError("Session expired. Please /login again.")

            # Wait for the message textarea
            textarea = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "textarea[id='prompt-textarea'], div[id='prompt-textarea']")
                )
            )

            # Use JS to set the message value — handles all unicode/emoji/special chars
            escaped = json.dumps(message)
            driver.execute_script(
                f"""
                var el = arguments[0];
                var nativeInputValueSetter = Object.getOwnPropertyDescriptor(
                    window.HTMLTextAreaElement.prototype, 'value'
                )?.set || Object.getOwnPropertyDescriptor(
                    window.HTMLElement.prototype, 'textContent'
                )?.set;
                if (el.tagName === 'TEXTAREA') {{
                    nativeInputValueSetter.call(el, {escaped});
                    el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }} else {{
                    el.textContent = {escaped};
                    el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }}
                """,
                textarea,
            )
            time.sleep(1)

            # Click the send button
            send_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button[data-testid='send-button'], button[aria-label='Send prompt']")
                )
            )
            send_btn.click()

            # Wait for the response to finish generating
            # Look for the assistant message container to stop showing the "typing" indicator
            time.sleep(5)
            WebDriverWait(driver, 90).until_not(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "div.result-streaming")
                )
            )
            time.sleep(2)

            # Extract the last assistant response
            messages = driver.find_elements(
                By.CSS_SELECTOR,
                "div[data-message-author-role='assistant']",
            )
            if not messages:
                raise RuntimeError("No response found from ChatGPT.")

            response_text = messages[-1].text.strip()
            save_cookies(driver)
            return response_text

        except Exception as e:
            last_error = e
            logger.warning("Attempt %d/%d failed: %s", attempt, MAX_RETRIES, e)
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
        finally:
            if driver:
                driver.quit()

    raise RuntimeError(f"All {MAX_RETRIES} attempts failed. Last error: {last_error}")
