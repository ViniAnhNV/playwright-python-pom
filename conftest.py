import os
import allure
import pytest
from playwright.sync_api import Browser
from pages.login_page import LoginPage

AUTH_FILE = "auth.json"

@pytest.fixture(scope="session")
def base_url():
    return os.getenv("BASE_URL", "https://saucedemo.com")

@pytest.fixture(scope="session")
def setup_auth_state(browser: Browser, base_url: str):
    """Chạy 1 lần đầu tiên để đăng nhập và lưu cookie/localStorage vào file."""
    context = browser.new_context()
    page = context.new_page()

    login_page = LoginPage(page)
    login_page.navigate(base_url)

    password = os.getenv("TEST_PASSWORD", "secret_sauce")
    login_page.login("standard_user", password)

    page.wait_for_url("**/inventory.html")
    context.storage_state(path=AUTH_FILE)
    context.close()
    return AUTH_FILE

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, setup_auth_state):
    """Đảm bảo setup_auth_state chạy xong rồi mới nạp auth.json vào context."""
    return {
        **browser_context_args,
        "storage_state": setup_auth_state,
    }

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Tự động chụp ảnh và đính kèm video vào Allure Report khi test Fail."""
    outcome = yield
    report = outcome.get_result()

    # Chỉ xử lý ở giai đoạn thực thi chính ("call") và khi test bị lỗi ("failed")
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            # 1. Chụp ảnh màn hình ngay tại khoảnh khắc lỗi và đính kèm vào Allure
            screenshot_bytes = page.screenshot()
            allure.attach(
                screenshot_bytes,
                name="Screenshot on Failure",
                attachment_type=allure.attachment_type.PNG
            )

            # 2. Lấy đường dẫn file video (nếu có bật --video retain-on-failure) và đính kèm
            if page.video:
                video_path = page.video.path()
                # Đóng page trước để Playwright ghi hoàn tất dữ liệu ra file video .webm
                page.close()
                if os.path.exists(video_path):
                    with open(video_path, "rb") as video_file:
                        allure.attach(
                            video_file.read(),
                            name="Video Recording",
                            attachment_type=allure.attachment_type.WEBM
                        )
