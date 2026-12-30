from playwright.sync_api import Page, expect
from pages.inventory_page import InventoryPage
import allure

def test_view_inventory_title(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    inventory = InventoryPage(page)
    expect(inventory.page_title).to_have_text("Products")

def test_add_single_item_to_cart(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    inventory = InventoryPage(page)
    inventory.add_product_to_cart("Sauce Labs Backpack")
    expect(inventory.cart_badge).to_have_text("1")

def test_add_multiple_items_to_cart(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    inventory = InventoryPage(page)
    inventory.add_product_to_cart("Sauce Labs Backpack")
    inventory.add_product_to_cart("Sauce Labs Bike Light")
    expect(inventory.cart_badge).to_have_text("2")

@allure.feature("Quản lý Giỏ hàng")
@allure.story("Thêm 1 sản phẩm vào giỏ")
def test_add_single_item_to_cart(page: Page, base_url: str):
    page.goto(f"{base_url}/inventory.html")
    inventory = InventoryPage(page)
    with allure.step("Bấm thêm Sauce Labs Backpack vào giỏ"):
        inventory.add_product_to_cart("Sauce Labs Backpack")
    with allure.step("Kiểm tra số lượng trên biểu tượng giỏ hàng là 1"):
        expect(inventory.cart_badge).to_have_text("1")


