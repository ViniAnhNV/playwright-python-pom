import os
import pytest
from playwright.sync_api import Browser
from pages.login_page import LoginPage
import base64
from pytest_html import extras
import openpyxl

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

# Danh sách lưu kết quả tạm thời của phiên chạy
test_results_data = []

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    
    # Chỉ ghi nhận kết quả ở giai đoạn thực thi chính ("call")
    if report.when == "call":
        status = "PASSED" if report.passed else "FAILED"
        error_msg = str(report.longreprtext) if report.failed else ""
        test_results_data.append([
            item.name,                  # Tên test case
            status,                     # Trạng thái
            round(report.duration, 2),  # Thời gian chạy (giây)
            error_msg[:500]             # Tóm tắt lỗi (nếu có)
        ])

def pytest_sessionfinish(session, exitstatus):
    """Tự động xuất file report.xlsx khi toàn bộ test chạy xong."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Test Execution Report"

    # Tạo dòng tiêu đề
    ws.append(["Test Case Name", "Status", "Duration (s)", "Error Details"])

    # Đổ dữ liệu từng test case vào các dòng tiếp theo
    for row in test_results_data:
        ws.append(row)

    wb.save("report.xlsx")