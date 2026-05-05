import pandas as pd
import numpy as np
from datetime import datetime


class DataProcessor:
    def __init__(self, file_path):
        """
        Khởi tạo bộ xử lý dữ liệu

        Parameters:
        -----------
        file_path : str
            Đường dẫn đến file dữ liệu
        """
        self.file_path = file_path
        self.data = None

    def load_data(self):
        """Tải dữ liệu từ file excel"""
        self.data = pd.read_excel(self.file_path)
        return self.data

    def clean_data(self):
        """Làm sạch dữ liệu"""
        if self.data is None:
            self.load_data()

        # Loại bỏ các dòng có giá trị null trong CustomerID
        self.data = self.data.dropna(subset=['CustomerID'])

        # Chuyển đổi CustomerID sang kiểu int
        self.data['CustomerID'] = self.data['CustomerID'].astype(int)

        # Loại bỏ các giao dịch hủy (InvoiceNo bắt đầu bằng 'C')
        self.data = self.data[~self.data['InvoiceNo'].astype(str).str.startswith('C')]

        # Loại bỏ các mặt hàng có số lượng âm hoặc đơn giá âm
        self.data = self.data[(self.data['Quantity'] > 0) & (self.data['UnitPrice'] > 0)]

        # Loại bỏ các mã không phải là sản phẩm thực tế (POST, M, D, C2...)
        non_product_codes = ['POST', 'M', 'D', 'C2', 'DOT', 'BANK CHARGES']
        self.data = self.data[~self.data['StockCode'].isin(non_product_codes)]

        return self.data

    def create_transaction_data(self):
        """Tạo dữ liệu giao dịch cho phân tích giỏ hàng"""
        if self.data is None:
            self.clean_data()

        # Tạo biến mới để xác định giao dịch riêng biệt
        self.data['Transaction'] = self.data['InvoiceNo'].astype(str) + '_' + self.data['CustomerID'].astype(str)

        # Tạo dữ liệu giao dịch (mỗi giao dịch là một danh sách các sản phẩm)
        transactions = self.data.groupby('Transaction')['StockCode'].apply(list).reset_index()

        return transactions

    def create_basket_data(self, output_path='data/transaction_basket.csv'):
        """Tạo dữ liệu giỏ hàng cho thuật toán FP-growth và Apriori"""
        import os
        
        # Nếu đã có file csv, ưu tiên đọc từ file để tiết kiệm thời gian
        if os.path.exists(output_path):
            print(f"Đã tìm thấy file {output_path}, đang tải dữ liệu...")
            basket = pd.read_csv(output_path)
            # Phục hồi dạng list từ chuỗi phân cách bởi dấu phẩy
            basket['StockCode'] = basket['StockCode'].apply(lambda x: str(x).split(',') if pd.notna(x) else [])
            return basket

        print("Đang tiến hành tiền xử lý và tạo dữ liệu giỏ hàng...")
        if self.data is None:
            self.clean_data()

        # Tạo dữ liệu giỏ hàng: Gom nhóm theo InvoiceNo và CustomerID để giữ thông tin khách hàng
        basket = (self.data.groupby(['InvoiceNo', 'CustomerID'])['StockCode']
                  .apply(lambda x: list(set([str(item) for item in x])))
                  .reset_index())

        # Lưu lại file CSV giỏ hàng
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        basket_to_save = basket.copy()
        basket_to_save['StockCode'] = basket_to_save['StockCode'].apply(lambda x: ','.join(x))
        basket_to_save.to_csv(output_path, index=False)
        print(f"Đã lưu file dữ liệu giỏ hàng vào: {output_path}")

        # Lưu thêm file từ điển sản phẩm (StockCode -> Description)
        product_path = os.path.join(os.path.dirname(output_path), 'products.csv')
        product_list = self.data[['StockCode', 'Description']].drop_duplicates()
        product_list.to_csv(product_path, index=False)
        print(f"Đã lưu file danh sách sản phẩm vào: {product_path}")

        return basket

    def create_customer_segmentation_data(self):
        """Tạo dữ liệu cho phân khúc khách hàng theo RFM"""
        if self.data is None:
            self.clean_data()

        # Tạo cột tổng giá trị
        self.data['TotalValue'] = self.data['Quantity'] * self.data['UnitPrice']

        # Lấy ngày cuối cùng trong dữ liệu
        max_date = self.data['InvoiceDate'].max()

        # Tính toán RFM
        rfm = self.data.groupby('CustomerID').agg({
            'InvoiceDate': lambda x: (max_date - x.max()).days,  # Recency
            'InvoiceNo': 'nunique',  # Frequency
            'TotalValue': 'sum'  # Monetary
        }).reset_index()

        # Đổi tên cột
        rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']

        return rfm
