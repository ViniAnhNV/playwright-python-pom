from playwright.sync_api import Page, Route, expect

def test_mock_block_all_images(page: Page, base_url: str):
    """Ví dụ 1: Chặn toàn bộ ảnh tải về để tăng tốc độ test hoặc test giao diện khi mất ảnh."""
    # Chặn mọi request có đuôi ảnh và trả về lỗi 404 giả lập
    page.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())

    page.goto(f"{base_url}/inventory.html")
    # Trang web vẫn hoạt động bình thường nhưng toàn bộ ảnh sản phẩm sẽ biến mất
    expect(page.locator(".title")).to_have_text("Products")

def test_mock_api_error_response(page: Page):
    """Ví dụ 2: Giả lập API trả về dữ liệu tùy chỉnh (Mock JSON)."""
    def handle_mock(route: Route):
        # Trả về dữ liệu giả thay vì gọi lên server thật
        route.fulfill(
            status=200,
            content_type="application/json",
            body='{"status": "VIP_USER", "discount": "90%"}'
        )

    # Đăng ký chặn đường dẫn API giả định
    page.route("**/api/user-profile", handle_mock)
    
    # Mở trang bất kỳ và gọi thử API bằng JavaScript để kiểm chứng dữ liệu trả về
    page.goto("https://saucedemo.com")
    response_text = page.evaluate("async () => (await fetch('/api/user-profile')).text()")
    assert "VIP_USER" in response_text
