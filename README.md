Playwright Python Automation Framework (POM & CI/CD)





Dự án mẫu xây dựng khung kiểm thử tự động End-to-End (E2E) theo mô hình Page Object Model (POM) sử dụng Playwright + Python (Pytest), tích hợp Network Mocking, quy trình CI/CD hoàn chỉnh trên GitHub Actions và tự động xuất bản báo cáo trực tuyến Allure Report (GitHub Pages) kèm đa định dạng báo cáo (HTML, PDF, Excel).
• Live Allure Report: Xem báo cáo kiểm thử trực tuyến tại đây

1. Kiến trúc thư mục hiện tại

Show Code
Download diagram SVG

2. Tính năng cốt lõi đã triển khai

• Mô hình Page Object Model (POM): Tách biệt hoàn toàn logic tìm phần tử/thao tác giao diện (pages/) với logic kiểm tra kết quả (tests/), giúp dễ bảo trì khi UI thay đổi.
• Tối ưu phiên đăng nhập (storage_state): Tận dụng fixture browser_context_args để tự động đăng nhập 1 lần duy nhất ở đầu phiên chạy (scope="session"), lưu Cookies/LocalStorage vào auth.json và tái sử dụng cho toàn bộ test case phía sau.
• Network Interception & Mocking (page.route): Chặn và giả lập phản hồi mạng/API (chặn tải tài nguyên ảnh nặng, giả lập mã lỗi server 500, trả về dữ liệu JSON tùy chỉnh) để kiểm thử Frontend độc lập với Backend.
• Hệ thống Báo cáo Trực tuyến & Đa định dạng:
	• Allure Report (GitHub Pages): Tự động tạo web báo cáo biểu đồ trực quan, phân tầng kịch bản theo @allure.feature, @allure.story, @allure.step và xuất bản tự động lên nhánh gh-pages.
	• Báo cáo lưu trữ ngoại tuyến (Artifacts): Hỗ trợ xuất report.html (nhúng ảnh Base64), report.pdf (kết xuất chuẩn A4 bằng Chromium) và report.xlsx (tổng hợp trạng thái qua openpyxl).
• Ghi nhận bằng chứng lỗi (Evidence & Debugging): Tự động chụp ảnh (PNG), quay video (WEBM) đính kèm thẳng vào từng test case trên Allure Report và lưu trace.zip khi test thất bại (retain-on-failure) để phân tích qua Playwright Trace Viewer.
• Tự động hóa CI/CD (GitHub Actions): Tự động kích hoạt khi push, pull_request hoặc chạy thủ công (workflow_dispatch), cài đặt môi trường ảo, chạy test headless và xuất bản báo cáo ngay cả khi có test case thất bại (if: ${{ !cancelled() }}).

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

# Chạy kiểm thử và xuất dữ liệu báo cáo Allure
pytest --alluredir=allure-results

# Mở giao diện xem báo cáo Allure trực tiếp trên máy cá nhân
allure serve allure-results

# Chạy và xuất đầy đủ bộ báo cáo HTML + Excel
pytest --html=report.html --self-contained-html

# Mở Trace Viewer để xem chi tiết từng bước của một test case bị lỗi
playwright show-trace test-results/<ten-thu-muc-test>/trace.zip
Use code with caution.

4. Kinh nghiệm thực chiến & Xử lý sự cố (Troubleshooting Notes)

Tổng hợp các bài học kỹ thuật thực tế trong quá trình xây dựng và vận hành CI/CD:
• Đảm bảo bước báo cáo luôn chạy khi có test Fail: Mặc định GitHub Actions sẽ bỏ qua (Skip) các bước phía sau nếu bước chạy pytest trả về lỗi (exit code 1). Luôn gắn điều kiện if: ${{ !cancelled() }} cho các bước tạo báo cáo, upload artifact và xuất bản GitHub Pages.
• Quản lý vòng đời Context chuẩn của pytest-playwright: Không tự khởi tạo thủ công browser.new_context() bên trong từng test case nếu muốn dùng tính năng quay video/chụp ảnh tự động của framework. Thay vào đó, ghi đè fixture browser_context_args để nạp storage_state.
• Đồng bộ môi trường Local vs. CI: Không ghi cứng --browser-channel chrome trong pytest.ini khi đẩy lên CI vì máy ảo Ubuntu sử dụng Chromium mặc định của Playwright. Cài trực tiếp Allure CLI qua npm install -g allure-commandline trên CI để tránh lỗi xung đột Docker từ các Action bên thứ 3.
• Bảo mật trên Public Repository: Toàn bộ mật khẩu/API Key phải lưu trong GitHub Secrets (${{ secrets.TEST_PASSWORD }}), tuyệt đối không hardcode trong mã nguồn. Loại trừ auth.json và các thư mục kết quả tạm bằng .gitignore. Với dự án doanh nghiệp thật, sử dụng allure.dynamic.parameter(..., mode=allure.parameter_mode.MASKED) để che mật khẩu và lưu báo cáo nội bộ thay vì Public Pages.

5. Lộ trình nâng cấp lên chuẩn Dự án Thực tế (Production Checklist)

Khi áp dụng bộ khung này sang dự án thật có quy mô lớn và nghiệp vụ phức tạp, cần bổ sung các thành phần sau:

A. Kiến trúc Framework & Code

• [ ] Xây dựng lớp BasePage: Tạo pages/base_page.py để đóng gói các hành động dùng chung (click an toàn, điền text, đợi element, xử lý alert/iframe, logging) thay vì gọi trực tiếp từ page ở mọi nơi.
• [ ] Tách biệt dữ liệu kiểm thử (Data-Driven Testing): Đưa dữ liệu đầu vào ra các file data/*.json hoặc data/*.yaml và dùng @pytest.mark.parametrize để chạy một kịch bản với nhiều bộ dữ liệu khác nhau.
• [ ] Tích hợp API Pre-condition & Teardown: Sử dụng APIRequestContext của Playwright trong conftest.py để tạo tài khoản/dữ liệu mẫu qua API trước khi test và tự động xóa dữ liệu đó sau khi test xong (yield), đảm bảo dữ liệu luôn sạch.
• [ ] Cô lập dữ liệu & tài khoản đa luồng: Cấp phát tài khoản và file auth_worker_{id}.json riêng cho từng worker khi chạy song song (pytest-xdist), kết hợp kết nối Database (psycopg2/pymysql) để xác minh dữ liệu ngầm và dọn dẹp bản ghi sau mỗi phiên chạy.
• [ ] Phân loại bộ test bằng Markers: Đánh dấu @pytest.mark.smoke, @pytest.mark.regression, @pytest.mark.critical trong pytest.ini để chạy tách biệt theo từng giai đoạn (Smoke test chạy trên mọi PR; Regression chạy ban đêm).
• [ ] Kiểm thử Phi chức năng tích hợp: Bổ sung Visual Regression Testing (expect(page).to_have_screenshot()) để phát hiện lệch giao diện và Accessibility Testing (axe-core) để kiểm tra chuẩn truy cập WCAG.

B. Hạ tầng CI/CD & Vận hành

• [ ] Đóng gói Container với Docker: Viết Dockerfile (dựa trên mcr.microsoft.com/playwright/python) để đồng nhất 100% môi trường chạy giữa máy cá nhân và CI/CD.
• [ ] Cơ chế chống Flaky Test: Tích hợp pytest-rerunfailures (--reruns 2) để tự động chạy lại các test case gặp sự cố mạng chập chờn trước khi kết luận lỗi thật.
• [ ] Chạy định kỳ (Scheduled Cron Jobs): Thêm lịch schedule: - cron: '0 1 * * *' trong playwright.yml để tự động chạy bộ Regression vào mỗi sáng sớm.
• [ ] Hỗ trợ đa môi trường (Multi-Environment): Cấu hình inputs trong workflow_dispatch và GitHub Environments (staging, uat, prod) để linh hoạt chọn môi trường chạy mà không cần sửa code.
• [ ] Thông báo chủ động (Notifications): Thêm bước gửi thông báo tóm tắt kết quả (kèm link trực tiếp tới Allure Report) vào nhóm Telegram, Slack hoặc Microsoft Teams ngay sau khi pipeline hoàn tất.
• [ ] Chạy song song & Phân mảnh (Sharding): Sử dụng pytest-xdist (-n auto) hoặc chia nhỏ test suite thành nhiều job chạy song song (strategy.matrix + pytest-shard) trên GitHub Actions khi số lượng test case vượt quá 100 kịch bản.
• [ ] Bảo vệ nhánh chính (Branch Protection Rules): Bật quy tắc bắt buộc e2e-tests phải đạt trạng thái Passed mới cho phép Merge Pull Request vào nhánh main.
• [ ] Tích hợp AI Self-Healing (Tùy chọn): Kết nối AI Agent (GitHub Copilot / Claude Code / Gemini API) để tự động phân tích log lỗi, đề xuất sửa Locator bị thay đổi và tạo Pull Request mới để QA review.