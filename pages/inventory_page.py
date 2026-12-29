from playwright.sync_api import Page

class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.page_title = page.locator(".title")
        self.cart_badge = page.locator(".shopping_cart_badge")

    def add_product_to_cart(self, product_name: str):
        # Tìm đúng khối sản phẩm theo tên và bấm nút Add to cart bên trong khối đó
        product_card = self.page.locator(".inventory_item").filter(has_text=product_name)
        product_card.get_by_role("button", name="Add to cart").click()
