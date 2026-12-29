Playwright Python Automation Framework (POM & CI/CD)




Dự án mẫu xây dựng khung kiểm thử tự động End-to-End (E2E) theo mô hình Page Object Model (POM) sử dụng Playwright + Python (Pytest), tích hợp quy trình CI/CD hoàn chỉnh trên GitHub Actions và tự động xuất đa định dạng báo cáo (HTML, PDF, Excel).

1. Kiến trúc thư mục hiện tại

Show Code
Download diagram SVG

2. Tính năng cốt lõi đã triển khai

• Mô hình Page Object Model (POM): Tách biệt hoàn toàn logic tìm phần tử/thao tác giao diện (pages/) với logic kiểm tra kết quả (tests/), giúp dễ bảo trì khi UI thay đổi.
• Tối ưu phiên đăng nhập (storage_state): Tự động đăng nhập 1 lần duy nhất ở đầu phiên chạy (scope="session"), lưu Cookies/LocalStorage vào auth.json và tái sử dụng cho toàn bộ test case phía sau.
• Báo cáo đa định dạng tự động:
	• report.html: Báo cáo trực quan tích hợp sẵn ảnh chụp màn hình Base64 khi có lỗi (--self-contained-html).
	• report.pdf: Tự động kết xuất từ giao diện HTML sang chuẩn A4 bằng Chromium.
	• report.xlsx: Tổng hợp danh sách test case, trạng thái Pass/Fail, thời gian chạy và chi tiết lỗi bằng openpyxl.
• Ghi nhận bằng chứng lỗi (Evidence & Debugging): Tự động chụp ảnh (screenshot), quay video (webm) và lưu trace.zip khi test thất bại (retain-on-failure) để phân tích qua Playwright Trace Viewer.
• Tự động hóa CI/CD (GitHub Actions): Tự động kích hoạt khi push, pull_request hoặc chạy thủ công (workflow_dispatch), cài đặt môi trường ảo, chạy test headless và đóng gói toàn bộ báo cáo vào Artifacts (lưu trữ 7 ngày).

3. Hướng dẫn cài đặt và chạy trên máy cá nhân (Local)


Bước 1: Khởi tạo môi trường ảo & cài thư viện

bash
python3 -m venv .venv
source .venv/bin/activate        # Trên Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
Use code with caution.

Bước 2: Các lệnh chạy kiểm thử phổ biến

bash
# Chạy mặc định ở chế độ chạy ngầm (Headless - giống hệt môi trường CI)
pytest

# Chạy có giao diện trình duyệt và làm chậm thao tác để quan sát
pytest --headed --slowmo 500

# Chạy và xuất đầy đủ bộ báo cáo HTML + Excel
pytest --html=report.html --self-contained-html

# Mở Trace Viewer để xem chi tiết từng bước của một test case bị lỗi
playwright show-trace test-results/<ten-thu-muc-test>/trace.zip
Use code with caution.

4. Lộ trình nâng cấp lên chuẩn Dự án Thực tế (Production Checklist)

Khi áp dụng bộ khung này sang dự án thật có quy mô lớn và nghiệp vụ phức tạp, cần bổ sung các thành phần sau:

A. Kiến trúc Framework & Code

• [ ] Xây dựng lớp BasePage: Tạo pages/base_page.py để đóng gói các hành động dùng chung (click an toàn, điền text, đợi element, xử lý alert/iframe, logging) thay vì gọi trực tiếp từ page ở mọi nơi.
• [ ] Tách biệt dữ liệu kiểm thử (Data-Driven Testing): Đưa dữ liệu đầu vào ra các file data/*.json hoặc data/*.yaml và dùng @pytest.mark.parametrize để chạy một kịch bản với nhiều bộ dữ liệu khác nhau.
• [ ] Tích hợp API Pre-condition & Teardown: Sử dụng APIRequestContext của Playwright trong conftest.py để tạo tài khoản/dữ liệu mẫu qua API trước khi test và tự động xóa dữ liệu đó sau khi test xong (yield), đảm bảo dữ liệu luôn sạch.
• [ ] Phân loại bộ test bằng Markers: Đánh dấu @pytest.mark.smoke, @pytest.mark.regression, @pytest.mark.critical trong pytest.ini để chạy tách biệt theo từng giai đoạn (Smoke test chạy trên mọi PR; Regression chạy ban đêm).

B. Hạ tầng CI/CD & Vận hành

• [ ] Chạy định kỳ (Scheduled Cron Jobs): Thêm lịch schedule: - cron: '0 1 * * *' trong playwright.yml để tự động chạy bộ Regression vào mỗi sáng sớm.
• [ ] Hỗ trợ đa môi trường (Multi-Environment): Cấu hình inputs trong workflow_dispatch và GitHub Environments (staging, uat, prod) để linh hoạt chọn môi trường chạy mà không cần sửa code.
• [ ] Thông báo chủ động (Notifications): Thêm bước gửi thông báo tóm tắt kết quả (kèm link trực tiếp tới Artifacts) vào nhóm Telegram, Slack hoặc Microsoft Teams ngay sau khi pipeline hoàn tất.
• [ ] Chạy song song & Phân mảnh (Sharding): Sử dụng pytest-xdist (-n auto) hoặc chia nhỏ test suite thành nhiều job chạy song song (strategy.matrix) trên GitHub Actions khi số lượng test case vượt quá 100 kịch bản.
• [ ] Bảo vệ nhánh chính (Branch Protection Rules): Bật quy tắc bắt buộc e2e-tests phải đạt trạng thái Passed mới cho phép Merge Pull Request vào nhánh main.
• [ ] Tích hợp AI Self-Healing (Tùy chọn): Kết nối AI Agent (GitHub Copilot / Claude Code / Gemini API) để tự động phân tích log lỗi, đề xuất sửa Locator bị thay đổi và tạo Pull Request mới để QA review.