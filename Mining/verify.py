"""
verify.py - Kiểm tra tự động độ chính xác của thuật toán tự code (Apriori & FP-Growth)
so với thư viện mlxtend.

Cách chạy:
    python verify.py

Tham số có thể chỉnh:
    MIN_SUPPORT    : Ngưỡng hỗ trợ tối thiểu
    MIN_CONFIDENCE : Ngưỡng tin cậy tối thiểu
    ALG_TYPE       : 'apriori' hoặc 'fpgrowth'
"""

import os
import pandas as pd
from src.apriori_hash import HashApriori
from src.data_processor import DataProcessor
from src.apriori import Apriori
from src.fp_growth import FPGrowth
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori as mlx_apriori
from mlxtend.frequent_patterns import fpgrowth as mlx_fpgrowth
from mlxtend.frequent_patterns import association_rules

# ============================================================
# CẤU HÌNH
# ============================================================
MIN_SUPPORT    = 0.02
MIN_CONFIDENCE = 0.6
ALG_TYPE       = 'hashapriori'   # 'apriori' hoặc 'fpgrowth'
TOLERANCE      = 1e-4        # Sai số cho phép khi so sánh số thực
# ============================================================


def load_data():
    """Tải và chuẩn bị dữ liệu giao dịch."""
    print("Đang nạp dữ liệu...")
    processor = DataProcessor('data/Online_Retail.xlsx')
    basket_data = processor.create_basket_data()
    transactions = basket_data['StockCode'].tolist()

    te = TransactionEncoder()
    te_ary = te.fit(transactions).transform(transactions)
    encoded_df = pd.DataFrame(te_ary, columns=te.columns_)

    print(f"  → Tổng số giao dịch: {len(transactions)}")
    return transactions, encoded_df


def run_custom(transactions):
    """Chạy thuật toán tự viết."""
    if ALG_TYPE == 'apriori':
        model = Apriori(min_support=MIN_SUPPORT, min_confidence=MIN_CONFIDENCE)
    elif ALG_TYPE == 'fpgrowth':
        model = FPGrowth(min_support=MIN_SUPPORT, min_confidence=MIN_CONFIDENCE)
    else:
        model = HashApriori(min_support=MIN_SUPPORT, min_confidence=MIN_CONFIDENCE)
    model.fit(transactions)
    itemsets = model.get_frequent_itemsets()
    rules    = model.get_rules()
    return itemsets, rules


def run_library(encoded_df):
    """Chạy thuật toán thư viện mlxtend."""
    if ALG_TYPE == 'apriori':
        lib_itemsets = mlx_apriori(encoded_df, min_support=MIN_SUPPORT, use_colnames=True)
    else:
        lib_itemsets = mlx_fpgrowth(encoded_df, min_support=MIN_SUPPORT, use_colnames=True)

    if len(lib_itemsets) > 0:
        lib_rules = association_rules(lib_itemsets, metric="confidence", min_threshold=MIN_CONFIDENCE)
    else:
        lib_rules = pd.DataFrame()

    return lib_itemsets, lib_rules


def normalize_custom_itemsets(raw_itemsets):
    """Chuẩn hóa kết quả tập phổ biến tự code thành dict: frozenset -> support."""
    result = {}
    if isinstance(raw_itemsets, list):
        # Apriori: list of (tuple, support)
        for item in raw_itemsets:
            key = frozenset(item[0])
            result[key] = round(float(item[1]), 6)
    elif isinstance(raw_itemsets, pd.DataFrame):
        # FP-Growth: DataFrame với cột 'itemsets' và 'support'
        for _, row in raw_itemsets.iterrows():
            key = frozenset(row['itemsets'])
            result[key] = round(float(row['support']), 6)
    return result


def normalize_lib_itemsets(lib_itemsets_df):
    """Chuẩn hóa kết quả tập phổ biến thư viện thành dict: frozenset -> support."""
    result = {}
    for _, row in lib_itemsets_df.iterrows():
        key = frozenset(row['itemsets'])
        result[key] = round(float(row['support']), 6)
    return result


def normalize_custom_rules(raw_rules):
    """Chuẩn hóa kết quả luật tự code thành dict: (frozenset_ant, frozenset_con) -> confidence."""
    result = {}
    for r in raw_rules:
        # Apriori trả về: ((ant_tuple, con_tuple), confidence, support)
        # → r[0] là tuple 2 phần tử, r[0][0] là tuple các mã hàng
        # FP-Growth trả về: [ant_set, con_set, confidence, support_count]
        # → r[0] là set
        if isinstance(r[0], (list, tuple)) and not isinstance(r[0][0], str) and len(r[0]) == 2:
            # Đây là Apriori: r = ((ant, con), conf, sup)
            ant  = frozenset(r[0][0])
            con  = frozenset(r[0][1])
            conf = round(float(r[1]), 6)   # conf là r[1]
        else:
            # Đây là FP-Growth: r = [ant_set, con_set, conf, sup_count]
            ant  = frozenset(r[0])
            con  = frozenset(r[1])
            conf = round(float(r[2]), 6)   # conf là r[2]
        result[(ant, con)] = conf
    return result


def normalize_lib_rules(lib_rules_df):
    """Chuẩn hóa kết quả luật thư viện thành dict: (frozenset_ant, frozenset_con) -> confidence."""
    result = {}
    if isinstance(lib_rules_df, pd.DataFrame) and len(lib_rules_df) > 0:
        for _, row in lib_rules_df.iterrows():
            ant  = frozenset(row['antecedents'])
            con  = frozenset(row['consequents'])
            conf = round(float(row['confidence']), 6)
            result[(ant, con)] = conf
    return result


def compare_itemsets(custom_dict, lib_dict):
    """So sánh từng tập phổ biến giữa 2 phía."""
    print("\n" + "="*60)
    print("  KIỂM TRA TẬP PHỔ BIẾN (FREQUENT ITEMSETS)")
    print("="*60)
    print(f"  Tự code  : {len(custom_dict)} tập")
    print(f"  Thư viện : {len(lib_dict)} tập")

    only_custom = set(custom_dict.keys()) - set(lib_dict.keys())
    only_lib    = set(lib_dict.keys())    - set(custom_dict.keys())
    common      = set(custom_dict.keys()) & set(lib_dict.keys())

    support_mismatches = []
    for key in common:
        diff = abs(custom_dict[key] - lib_dict[key])
        if diff > TOLERANCE:
            support_mismatches.append((key, custom_dict[key], lib_dict[key], diff))

    # --- In kết quả ---
    ok = True

    if only_custom:
        print(f"\n  ⚠  Chỉ có ở TỰ CODE ({len(only_custom)} tập):")
        for k in sorted(only_custom, key=lambda x: str(x))[:10]:
            print(f"      {set(k)}  support={custom_dict[k]:.4f}")
        ok = False

    if only_lib:
        print(f"\n  ⚠  Chỉ có ở THƯ VIỆN ({len(only_lib)} tập):")
        for k in sorted(only_lib, key=lambda x: str(x))[:10]:
            print(f"      {set(k)}  support={lib_dict[k]:.4f}")
        ok = False

    if support_mismatches:
        print(f"\n  ⚠  Sai lệch Support ({len(support_mismatches)} tập):")
        for key, c_sup, l_sup, diff in sorted(support_mismatches, key=lambda x: -x[3])[:10]:
            print(f"      {set(key)}")
            print(f"        Tự code={c_sup:.6f}  |  Thư viện={l_sup:.6f}  |  Δ={diff:.2e}")
        ok = False

    if ok:
        print(f"\n  ✅ CHÍNH XÁC 100% — {len(common)} tập khớp hoàn toàn (sai số ≤ {TOLERANCE})")

    return ok


def compare_rules(custom_dict, lib_dict):
    """So sánh từng luật kết hợp giữa 2 phía."""
    print("\n" + "="*60)
    print("  KIỂM TRA LUẬT KẾT HỢP (ASSOCIATION RULES)")
    print("="*60)
    print(f"  Tự code  : {len(custom_dict)} luật")
    print(f"  Thư viện : {len(lib_dict)} luật")

    only_custom = set(custom_dict.keys()) - set(lib_dict.keys())
    only_lib    = set(lib_dict.keys())    - set(custom_dict.keys())
    common      = set(custom_dict.keys()) & set(lib_dict.keys())

    conf_mismatches = []
    for key in common:
        diff = abs(custom_dict[key] - lib_dict[key])
        if diff > TOLERANCE:
            conf_mismatches.append((key, custom_dict[key], lib_dict[key], diff))

    ok = True

    if only_custom:
        print(f"\n  ⚠  Chỉ có ở TỰ CODE ({len(only_custom)} luật):")
        for ant, con in sorted(only_custom, key=lambda x: str(x))[:10]:
            print(f"      {set(ant)} → {set(con)}  conf={custom_dict[(ant,con)]:.4f}")
        ok = False

    if only_lib:
        print(f"\n  ⚠  Chỉ có ở THƯ VIỆN ({len(only_lib)} luật):")
        for ant, con in sorted(only_lib, key=lambda x: str(x))[:10]:
            print(f"      {set(ant)} → {set(con)}  conf={lib_dict[(ant,con)]:.4f}")
        ok = False

    if conf_mismatches:
        print(f"\n  ⚠  Sai lệch Confidence ({len(conf_mismatches)} luật):")
        for (ant, con), c_cf, l_cf, diff in sorted(conf_mismatches, key=lambda x: -x[3])[:10]:
            print(f"      {set(ant)} → {set(con)}")
            print(f"        Tự code={c_cf:.6f}  |  Thư viện={l_cf:.6f}  |  Δ={diff:.2e}")
        ok = False

    if ok:
        print(f"\n  ✅ CHÍNH XÁC 100% — {len(common)} luật khớp hoàn toàn (sai số ≤ {TOLERANCE})")

    return ok


def verify_algorithm(alg_type):
    """Thực hiện quy trình kiểm tra cho một thuật toán cụ thể."""
    if alg_type == 'apriori':
        alg_name = "Apriori"
    elif alg_type == 'fpgrowth':
        alg_name = "FP-Growth"
    else:
        alg_name = "HashApriori"
    print("\n" + "#" * 60)
    print(f"  ĐANG KIỂM TRA THUẬT TOÁN: {alg_name.upper()}")
    print("#" * 60)

    # Tải dữ liệu (chỉ tải một lần cho mỗi thuật toán)
    transactions, encoded_df = load_data()

    print(f"\n1. Đang chạy {alg_name} tự code...")
    if alg_type == 'apriori':
        model = Apriori(min_support=MIN_SUPPORT, min_confidence=MIN_CONFIDENCE)
    elif alg_type == 'fpgrowth':
        model = FPGrowth(min_support=MIN_SUPPORT, min_confidence=MIN_CONFIDENCE)
    else:
        model = HashApriori(min_support=MIN_SUPPORT, min_confidence=MIN_CONFIDENCE)
    
    model.fit(transactions)
    custom_itemsets_raw = model.get_frequent_itemsets()
    custom_rules_raw    = model.get_rules()

    print(f"2. Đang chạy {alg_name} thư viện (mlxtend)...")
    if alg_type == 'fpgrowth':
        lib_itemsets_df = mlx_fpgrowth(encoded_df, min_support=MIN_SUPPORT, use_colnames=True)
    else:  # apriori hoặc hashapriori
        lib_itemsets_df = mlx_apriori(encoded_df, min_support=MIN_SUPPORT, use_colnames=True)

    if len(lib_itemsets_df) > 0:
        lib_rules_df = association_rules(lib_itemsets_df, metric="confidence", min_threshold=MIN_CONFIDENCE)
    else:
        lib_rules_df = pd.DataFrame()

    # Chuẩn hóa kết quả
    custom_is = normalize_custom_itemsets(custom_itemsets_raw)
    lib_is    = normalize_lib_itemsets(lib_itemsets_df)
    custom_r  = normalize_custom_rules(custom_rules_raw)
    lib_r     = normalize_lib_rules(lib_rules_df)

    # So sánh
    ok_itemsets = compare_itemsets(custom_is, lib_is)
    ok_rules    = compare_rules(custom_r, lib_r)

    print("\n" + "-" * 40)
    if ok_itemsets and ok_rules:
        print(f"  ✅ KẾT QUẢ {alg_name.upper()}: CHÍNH XÁC 100%")
        return True
    else:
        print(f"  ❌ KẾT QUẢ {alg_name.upper()}: CÓ SAI LỆCH")
        return False


def main():
    print("=" * 60)
    print(f"  VERIFY.PY — CÔNG CỤ KIỂM CHỨNG TỰ ĐỘNG")
    print(f"  Tham số: Support={MIN_SUPPORT} | Confidence={MIN_CONFIDENCE} | Algorithm={ALG_TYPE}")
    print("=" * 60)

    results = {}
    results[ALG_TYPE] = verify_algorithm(ALG_TYPE)

    print("\n" + "=" * 60)
    print("  TỔNG KẾT KIỂM TRA:")
    for alg, ok in results.items():
        status = "✅ PASSED" if ok else "❌ FAILED"
        if alg == 'apriori':
            name = "Apriori"
        elif alg == 'fpgrowth':
            name = "FP-Growth"
        else:
            name = "HashApriori"
        print(f"  - {name:10}: {status}")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()
