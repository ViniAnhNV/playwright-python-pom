import allure
import pytest
from playwright.sync_api import Page, Route, expect
from pages.inventory_page import InventoryPage

# =====================================================================
# NHÓM 1: 2 CASE LỖI THAO TÁC (UI INTERACTION / LOCATOR ERRORS)
# =====================================================================

@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("1. Lỗi Thao Tác (UI)")
@allure.title("UI Error 1: Click vào phần tử không tồn tại trên trang")
def test_ui_error_element_not_found(page: Page, base_url: str):
    with allure.step("Mở trang danh sách sản phẩm"):
        page.goto(f"{base_url}/inventory.html")
    with allure.step("Cố tình bấm vào nút 'Thanh toán siêu tốc' không tồn tại"):
        # Đặt timeout 3s để test báo lỗi nhanh thay vì đợi 30s
        page.get_by_role("button", name="Thanh toán siêu tốc").click(timeout=3000)


@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("1. Lỗi Thao Tác (UI)")
@allure.title("UI Error 2: Điền dữ liệu vào ô input đang bị ẩn/không thể tương tác")
def test_ui_error_interact_hidden_element(page: Page, base_url: str):
    with allure.step("Mở trang danh sách sản phẩm"):
        page.goto(f"{base_url}/inventory.html")
    with allure.step("Cố tình điền text vào menu ẩn khi chưa bấm mở Sidebar"):
        # Link 'All Items' nằm trong menu trượt đang bị ẩn (hidden)
        page.locator("#inventory_sidebar_link").fill("test_input", timeout=3000)


# =====================================================================
# NHÓM 2: 2 CASE LỖI LOGIC NGHIỆP VỤ (ASSERTION / BUSINESS LOGIC)
# =====================================================================

@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("2. Lỗi Logic Nghiệp Vụ")
@allure.title("Logic Error 1: Thêm 1 sản phẩm nhưng giỏ hàng bắt buộc phải hiện 5")
def test_logic_error_wrong_cart_count(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    inventory = InventoryPage(page)
    with allure.step("Thêm 1 sản phẩm Sauce Labs Backpack"):
        inventory.add_product_to_cart("Sauce Labs Backpack")
    with allure.step("Kiểm tra số lượng giỏ hàng (Cố tình sai logic: kỳ vọng 5 thay vì 1)"):
        expect(inventory.cart_badge).to_have_text("5", timeout=3000)


@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("2. Lỗi Logic Nghiệp Vụ")
@allure.title("Logic Error 2: Kiểm tra sai điều hướng URL sau khi bấm vào giỏ hàng")
def test_logic_error_wrong_navigation_url(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    with allure.step("Bấm vào biểu tượng giỏ hàng ở góc phải"):
        page.locator(".shopping_cart_link").click()
    with allure.step("Kỳ vọng chuyển sang trang thanh toán /checkout-step-one.html thay vì /cart.html"):
        expect(page).to_have_url(f"{base_url}/checkout-step-one.html", timeout=3000)


# =====================================================================
# NHÓM 3: 2 CASE LỖI API (MOCKING SERVER 500 & TIMEOUT)
# =====================================================================

@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("3. Lỗi API & Mạng")
@allure.title("API Error 1: Server trả về mã lỗi 500 Internal Server Error")
def test_api_error_500_internal_server(page: Page, base_url: str):
    with allure.step("Giả lập API /api/checkout luôn trả về lỗi 500"):
        page.route(
            "**/api/checkout",
            lambda route: route.fulfill(
                status=500,
                content_type="application/json",
                body='{"error": "Database connection timeout"}'
            )
        )
    page.goto(base_url)
    with allure.step("Gọi API và kiểm tra mã phản hồi phải là 200 OK"):
        status_code = page.evaluate("async () => (await fetch('/api/checkout')).status")
        assert status_code == 200, f"Lỗi API: Kỳ vọng status 200 nhưng nhận được {status_code}"


@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("3. Lỗi API & Mạng")
@allure.title("API Error 2: Gọi API thật tới đường dẫn không tồn tại (404 Not Found)")
def test_api_error_404_endpoint(page: Page):
    with allure.step("Gửi request GET tới endpoint không tồn tại"):
        response = page.request.get("https://typicode.com")
    with allure.step("Xác minh API phải trả về dữ liệu hợp lệ (Status 200)"):
        assert response.status == 200, f"Endpoint trả về lỗi {response.status}"


# =====================================================================
# NHÓM 4: 2 CASE LỖI DỮ LIỆU (DATA VALIDATION / SCHEMA ERRORS)
# =====================================================================

@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("4. Lỗi Dữ Liệu (Data)")
@allure.title("Data Error 1: Giá sản phẩm trên UI bị sai lệch so với dữ liệu chuẩn")
def test_data_error_price_mismatch(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    with allure.step("Lấy giá thực tế của sản phẩm đầu tiên trên giao diện"):
        actual_price = page.locator(".inventory_item_price").first.inner_text()
    with allure.step("So sánh với dữ liệu kỳ vọng ($19.99)"):
        expected_price = "$19.99"
        assert actual_price == expected_price, f"Sai lệch dữ liệu giá: Thực tế '{actual_price}' != Kỳ vọng '{expected_price}'"


@allure.feature("Demo Lỗi Báo Cáo")
@allure.story("4. Lỗi Dữ Liệu (Data)")
@allure.title("Data Error 2: Dữ liệu JSON trả về từ API bị thiếu trường bắt buộc (email)")
def test_data_error_missing_json_field(page: Page):
    with allure.step("Lấy dữ liệu user từ API công khai"):
        response = page.request.get("https://typicode.com")
        user_data = response.json()
    with allure.step("Kiểm tra dữ liệu trả về phải chứa trường 'credit_card_number'"):
        assert "credit_card_number" in user_data, f"Thiếu trường dữ liệu quan trọng! Các trường hiện có: {list(user_data.keys())}"
