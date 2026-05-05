import pandas as pd
import numpy as np
import os
import time
from src.data_processor import DataProcessor
from src.fp_growth import FPGrowth
from src.apriori import Apriori

def main():
    # 1. Thiết lập đường dẫn dữ liệu
    data_path = 'data/Online_Retail.xlsx'
    basket_path = 'data/transaction_basket.csv'
    product_path = 'data/products.csv'

    # 2. Xử lý dữ liệu
    print("===== GIAI ĐOẠN 1: TIỀN XỬ LÝ DỮ LIỆU =====")
    processor = DataProcessor(data_path)
    
    # Tải dữ liệu giỏ hàng (từ CSV nếu có, hoặc từ Excel nếu chưa có)
    basket_data = processor.create_basket_data(output_path=basket_path)
    transactions = basket_data['StockCode'].tolist()
    
    # Tải dữ liệu danh mục sản phẩm (để hiển thị Description thay vì StockCode)
    if os.path.exists(product_path):
        print(f"Đã tìm thấy file {product_path}, đang tải danh mục sản phẩm...")
        product_data = pd.read_csv(product_path)
    else:
        if processor.data is None:
            processor.clean_data()
        product_data = processor.data[['StockCode', 'Description']].drop_duplicates()
    
    # Đảm bảo StockCode là chuỗi để tra cứu chính xác
    product_data['StockCode'] = product_data['StockCode'].astype(str)
    product_map = dict(zip(product_data['StockCode'], product_data['Description']))

    print(f"Số lượng giao dịch tổng cộng: {len(transactions)}")

    # 3. Thiết lập tham số và lấy dữ liệu mẫu để thử nghiệm
    sample_size = 10000
    sampled_transactions = transactions[:sample_size]
    
    min_sup = 0.02
    min_conf = 0.6
    
    print(f"\n===== GIAI ĐOẠN 2: KHAI PHÁ LUẬT KẾT HỢP (Mẫu {sample_size} giao dịch) =====")
    print(f"Tham số: min_support={min_sup}, min_confidence={min_conf}")

    from mlxtend.preprocessing import TransactionEncoder
    from mlxtend.frequent_patterns import apriori as mlx_apriori, fpgrowth as mlx_fpgrowth, association_rules

    # --- Chuẩn bị dữ liệu cho thư viện mlxtend ---
    print(f"\n[Chuẩn bị] Đang mã hóa dữ liệu cho thư viện mlxtend...")
    transactions_str = [[str(item) for item in transaction] for transaction in sampled_transactions]
    te = TransactionEncoder()
    te_ary = te.fit(transactions_str).transform(transactions_str)
    encoded_df = pd.DataFrame(te_ary, columns=te.columns_)

    # --- A. Triển khai FP-Growth (Tự viết theo báo cáo) ---
    print(f"\n[1/4] Đang chạy FP-Growth (Tự viết)...")
    start_fp_custom = time.time()
    fp_custom_model = FPGrowth(min_support=min_sup, min_confidence=min_conf)
    fp_custom_model.fit(sampled_transactions)
    end_fp_custom = time.time()
    fp_custom_frequent = fp_custom_model.get_frequent_itemsets()
    fp_custom_rules = fp_custom_model.get_rules()

    # --- B. Triển khai Apriori (Tự viết) ---
    print(f"[2/4] Đang chạy Apriori (Tự viết)...")
    start_ap_custom = time.time()
    ap_custom_model = Apriori(min_support=min_sup, min_confidence=min_conf)
    ap_custom_model.fit(sampled_transactions)
    end_ap_custom = time.time()
    ap_custom_frequent = ap_custom_model.get_frequent_itemsets()
    ap_custom_rules = ap_custom_model.get_rules()

    # --- C. Triển khai FP-Growth (Thư viện) ---
    print(f"[3/4] Đang chạy FP-Growth (Thư viện mlxtend)...")
    start_fp_lib = time.time()
    fp_lib_frequent = mlx_fpgrowth(encoded_df, min_support=min_sup, use_colnames=True)
    fp_lib_rules = association_rules(fp_lib_frequent, metric="confidence", min_threshold=min_conf) if len(fp_lib_frequent) > 0 else []
    end_fp_lib = time.time()

    # --- D. Triển khai Apriori (Thư viện) ---
    print(f"[4/4] Đang chạy Apriori (Thư viện mlxtend)...")
    start_ap_lib = time.time()
    ap_lib_frequent = mlx_apriori(encoded_df, min_support=min_sup, use_colnames=True)
    ap_lib_rules = association_rules(ap_lib_frequent, metric="confidence", min_threshold=min_conf) if len(ap_lib_frequent) > 0 else []
    end_ap_lib = time.time()

    # 4. Hiển thị kết quả so sánh
    print("\n" + "="*110)
    print("BẢNG SO SÁNH HIỆU NĂNG THUẬT TOÁN (TỰ CODE VS THƯ VIỆN)".center(110))
    print("="*110)
    print(f"{'Tiêu chí':<22} | {'Apriori (Tự viết)':<20} | {'FP-Growth (Tự viết)':<20} | {'Apriori (Thư viện)':<20} | {'FP-Growth (Thư viện)':<20}")
    print("-" * 110)
    print(f"{'Số itemsets phổ biến':<22} | {len(ap_custom_frequent):<20} | {len(fp_custom_frequent):<20} | {len(fp_lib_frequent):<20} | {len(fp_lib_frequent):<20}")
    print(f"{'Số luật kết hợp':<22} | {len(ap_custom_rules):<20} | {len(fp_custom_rules):<20} | {len(ap_lib_rules):<20} | {len(fp_lib_rules):<20}")
    print(f"{'Thời gian thực thi':<22} | {end_ap_custom-start_ap_custom:<19.4f}s | {end_fp_custom-start_fp_custom:<19.4f}s | {end_ap_lib-start_ap_lib:<19.4f}s | {end_fp_lib-start_fp_lib:<19.4f}s")
    print("="*110)

    # 5. Hiển thị kết quả chi tiết với Tên sản phẩm (Description)
    print("\n===== TOP 10 LUẬT KẾT HỢP CÓ ĐỘ TIN CẬY CAO NHẤT (Từ thư viện FP-Growth) =====")
    if len(fp_lib_rules) > 0:
        top_rules = fp_lib_rules.sort_values('confidence', ascending=False).head(10)
        for i, row in top_rules.iterrows():
            ant_names = [product_map.get(str(item), str(item)) for item in list(row['antecedents'])]
            con_names = [product_map.get(str(item), str(item)) for item in list(row['consequents'])]
            print(f"Luật: {', '.join(ant_names)}")
            print(f"  ==> {', '.join(con_names)}")
            print(f"   (Support: {row['support']:.4f}, Confidence: {row['confidence']:.4f})")
            print("-" * 50)

    print("\n===== KẾT LUẬN =====")
    print("1. Hệ thống sử dụng file CSV trung gian (basket & products) để tăng tốc độ demo.")
    print("2. Tên sản phẩm (Description) được hiển thị đầy đủ thay vì mã StockCode.")

if __name__ == "__main__":
    main()
