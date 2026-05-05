# Dashboard Khai Phá Luật Kết Hợp (Association Rule Mining)

Dự án này là một ứng dụng web chuyên nghiệp hỗ trợ khai phá dữ liệu bằng hai thuật toán phổ biến: **Apriori** và **FP-Growth**. Ứng dụng cung cấp giao diện tương tác trực quan, cho phép so sánh kết quả giữa các thuật toán tự cài đặt (Custom Implementation) và các thư viện chuẩn công nghiệp (mlxtend).

## 🚀 Tính năng chính

*   **So sánh đa thuật toán**: Triển khai cả Apriori và FP-Growth trên cùng một bộ dữ liệu.
*   **Đối soát thư viện chuẩn**: So khớp kết quả của thuật toán tự viết với thư viện `mlxtend` để đảm bảo tính đúng đắn.
*   **Hệ thống xác thực 3 lớp**:
    *   Xác thực nội dung (Support/Confidence) với sai số $10^{-5}$.
    *   Xác thực chéo giữa Apriori và FP-Growth tự viết.
    *   Hiển thị trạng thái xác thực trực quan (Verified Badge) cho từng dòng kết quả.
*   **Giao diện Web tương tác**: Xây dựng trên nền tảng Flask, hỗ trợ thay đổi tham số `min_support` và `min_confidence` động.
*   **Xử lý dữ liệu lớn**: Hỗ trợ bộ dữ liệu Online Retail thực tế với hơn 18,000 giao dịch.

## 🛠 Công nghệ sử dụng

*   **Ngôn ngữ**: Python 3.x
*   **Backend**: Flask
*   **Xử lý dữ liệu**: Pandas, Numpy, Openpyxl
*   **Khai phá dữ liệu**: mlxtend (để đối soát)
*   **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (ES6+), FontAwesome

## 📂 Cấu trúc dự án

```text
├── app.py                # Server Flask chính
├── main.py               # File chạy console demo
├── verify.py             # Script kiểm tra độ chính xác độc lập
├── requirements.txt      # Danh sách thư viện cần thiết
├── src/                  # Mã nguồn thuật toán
│   ├── apriori.py        # Cài đặt Apriori (OOP)
│   ├── fp_growth.py      # Cài đặt FP-Growth (OOP)
│   └── data_processor.py # Xử lý và tiền xử lý dữ liệu
├── data/                 # Thư mục chứa dữ liệu (Online_Retail.xlsx)
├── templates/            # Giao diện Web (index.html)
└── README.md             # Tài liệu hướng dẫn
```

## 💻 Hướng dẫn cài đặt

1. **Cài đặt thư viện**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Khởi động ứng dụng Web**:
   ```bash
   python app.py
   ```
   Sau đó truy cập địa chỉ: `http://127.0.0.1:5000`

3. **Chạy script kiểm tra độc lập (Nếu cần)**:
   ```bash
   python verify.py
   ```

## 📊 Dữ liệu sử dụng
Dự án sử dụng bộ dữ liệu **Online Retail** bao gồm các giao dịch thực tế của một doanh nghiệp bán lẻ trực tuyến tại Anh, bao gồm 38 quốc gia khác nhau. Dữ liệu đã được tiền xử lý để chuyển đổi thành định dạng giao dịch (basket data) phù hợp cho việc khai phá luật kết hợp.

---
*Dự án được phát triển cho mục đích học tập và nghiên cứu về Khai phá dữ liệu.*
