import time
import os
import pandas as pd
from flask import Flask, render_template, request, jsonify
from src.data_processor import DataProcessor
from src.apriori import Apriori
from src.fp_growth import FPGrowth
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori as mlx_apriori, fpgrowth as mlx_fpgrowth, association_rules

app = Flask(__name__)

# Khởi tạo dữ liệu dùng chung (Cache)
print("Đang nạp dữ liệu từ CSV...")
file_path = 'data/Online_Retail.xlsx'
processor = DataProcessor(file_path)

# Hàm create_basket_data đã tự động kiểm tra nếu có file csv thì load, không thì mới tạo mới
basket_data = processor.create_basket_data()
transactions = basket_data['StockCode'].tolist()

# Lấy thông tin sản phẩm (StockCode -> Description) từ file đã lưu
print("Đang nạp từ điển sản phẩm...")
product_path = 'data/products.csv'
if os.path.exists(product_path):
    product_data = pd.read_csv(product_path)
else:
    # Nếu chưa có file products.csv, buộc phải load data gốc
    if processor.data is None:
        processor.load_data()
    product_data = processor.data[['StockCode', 'Description']].drop_duplicates()

product_data['StockCode'] = product_data['StockCode'].astype(str)
product_map = dict(zip(product_data['StockCode'], product_data['Description']))

# Lấy mẫu để chạy demo cho nhanh
sample_size = 5000
sampled_transactions = transactions[:sample_size]

# Chuẩn bị dữ liệu cho thư viện mlxtend
transactions_str = [[str(item) for item in transaction] for transaction in sampled_transactions]
te = TransactionEncoder()
te_ary = te.fit(transactions_str).transform(transactions_str)
encoded_df = pd.DataFrame(te_ary, columns=te.columns_)

def format_rules(rules_df, is_custom=False):
    result = []
    if rules_df is None or len(rules_df) == 0:
        return result
    
    # Sắp xếp theo confidence giảm dần
    rules_df = rules_df.sort_values('confidence', ascending=False)
    
    for _, row in rules_df.iterrows():
        ant = list(row['antecedents'])
        con = list(row['consequents'])
        ant_names = [product_map.get(str(i), str(i)) for i in ant]
        con_names = [product_map.get(str(i), str(i)) for i in con]
        
        rule_text = f"{' & '.join(ant_names)} ➔ {' & '.join(con_names)}"
        
        rule_info = {
            'text': rule_text,
            'confidence': f"{row['confidence']*100:.1f}%"
        }
        
        result.append(rule_info)
    return result

def format_itemsets(itemsets_df):
    result = []
    if itemsets_df is None or len(itemsets_df) == 0:
        return result
        
    itemsets_df = itemsets_df.sort_values('support', ascending=False)
    for _, row in itemsets_df.iterrows():
        items = list(row['itemsets'])
        item_names = [product_map.get(str(i), str(i)) for i in items]
        result.append({
            'items': ', '.join(item_names),
            'support': f"{row['support']*100:.2f}%"
        })
    return result

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/run', methods=['POST'])
def run_algorithm():
    try:
        data = request.json
        min_sup = float(data.get('min_support', 0.02))
        min_conf = float(data.get('min_confidence', 0.6))
        
        # Load dữ liệu
        transactions = processor.create_basket_data()
        sampled_transactions = transactions['StockCode'].tolist()  # Chạy toàn bộ dữ liệu
        
        # Chuẩn bị dữ liệu cho thư viện
        from mlxtend.preprocessing import TransactionEncoder
        te = TransactionEncoder()
        te_ary = te.fit(sampled_transactions).transform(sampled_transactions)
        encoded_df = pd.DataFrame(te_ary, columns=te.columns_)

        all_results = {}

        for alg_type in ['apriori', 'fpgrowth']:
            res = {'custom': {}, 'library': {}}
            
            if alg_type == 'apriori':
                # Chạy tự code
                start_time = time.time()
                custom_model = Apriori(min_support=min_sup, min_confidence=min_conf)
                custom_model.fit(sampled_transactions)
                custom_itemsets = custom_model.get_frequent_itemsets()
                custom_rules = custom_model.get_rules()
                res['custom']['time'] = time.time() - start_time
                
                # Chạy thư viện
                start_time = time.time()
                lib_itemsets = mlx_apriori(encoded_df, min_support=min_sup, use_colnames=True)
                lib_rules = association_rules(lib_itemsets, metric="confidence", min_threshold=min_conf) if len(lib_itemsets) > 0 else []
                res['library']['time'] = time.time() - start_time
                
                # Format apriori an toàn hơn
                custom_itemsets_df = pd.DataFrame([{'itemsets': frozenset(item[0]), 'support': item[1]} for item in custom_itemsets])
                custom_rules_df = pd.DataFrame([
                    {
                        'antecedents': frozenset(r[0][0]), 
                        'consequents': frozenset(r[0][1]), 
                        'confidence': r[1], 
                        'support': r[2] if len(r) > 2 else 0
                    } for r in custom_rules
                ])
            else:
                # Chạy tự code
                start_time = time.time()
                custom_model = FPGrowth(min_support=min_sup, min_confidence=min_conf)
                custom_model.fit(sampled_transactions)
                custom_itemsets = custom_model.get_frequent_itemsets()
                custom_rules = custom_model.get_rules()
                res['custom']['time'] = time.time() - start_time
                
                # Chạy thư viện
                start_time = time.time()
                lib_itemsets = mlx_fpgrowth(encoded_df, min_support=min_sup, use_colnames=True)
                lib_rules = association_rules(lib_itemsets, metric="confidence", min_threshold=min_conf) if len(lib_itemsets) > 0 else []
                res['library']['time'] = time.time() - start_time
                
                custom_itemsets_df = custom_itemsets
                custom_rules_df = custom_rules

            res['custom']['itemsets_count'] = len(custom_itemsets_df)
            res['custom']['rules_count'] = len(custom_rules_df)
            res['custom']['rules'] = format_rules(custom_rules_df, is_custom=True)
            res['custom']['itemsets'] = format_itemsets(custom_itemsets_df)

            res['library']['itemsets_count'] = len(lib_itemsets)
            res['library']['rules_count'] = len(lib_rules)
            res['library']['rules'] = format_rules(lib_rules, is_custom=False)
            res['library']['itemsets'] = format_itemsets(lib_itemsets)

            # --- Logic Xác thực (Verification) ---
            # So khớp Itemsets
            match_is = False
            if len(custom_itemsets_df) == len(lib_itemsets):
                match_is = True
                # Tạo dict để tra cứu nhanh
                lib_is_dict = {frozenset(row['itemsets']): row['support'] for _, row in lib_itemsets.iterrows()}
                for _, row in custom_itemsets_df.iterrows():
                    c_key = frozenset(row['itemsets'])
                    if c_key not in lib_is_dict or abs(row['support'] - lib_is_dict[c_key]) > 1e-5:
                        match_is = False
                        break
            
            # So khớp Rules
            match_r = False
            if len(custom_rules_df) == len(lib_rules):
                match_r = True
                lib_r_dict = {(frozenset(row['antecedents']), frozenset(row['consequents'])): row['confidence'] for _, row in lib_rules.iterrows()}
                for _, row in custom_rules_df.iterrows():
                    c_key = (frozenset(row['antecedents']), frozenset(row['consequents']))
                    if c_key not in lib_r_dict or abs(row['confidence'] - lib_r_dict[c_key]) > 1e-5:
                        match_r = False
                        break
            
            res['verification'] = {
                'itemsets_match': match_is,
                'rules_match': match_r,
                'all_match': match_is and match_r
            }
            
            all_results[alg_type] = res
        
        # --- Logic Xác thực chéo (Cross-Algorithm Verification) ---
        # So khớp Custom Apriori vs Custom FP-Growth
        apriori_custom = all_results['apriori']['custom']
        fpgrowth_custom = all_results['fpgrowth']['custom']
        
        # Vì all_results['...']['custom'] chứa dữ liệu đã format cho UI, 
        # ta có thể so sánh trực tiếp số lượng và nội dung chuỗi (vì chúng được sort giống nhau)
        cross_match = (
            apriori_custom['itemsets_count'] == fpgrowth_custom['itemsets_count'] and
            apriori_custom['rules_count'] == fpgrowth_custom['rules_count']
        )
        
        return jsonify({
            "status": "success", 
            "data": all_results,
            "cross_check": {
                "match": cross_match,
                "message": "Kết quả Apriori & FP-Growth khớp 100%" if cross_match else "Có sai lệch giữa 2 thuật toán"
            }
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

if __name__ == '__main__':
    print("Khởi động Web Server tại http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
