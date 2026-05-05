from itertools import chain, combinations
from collections import defaultdict

class Apriori:
    def __init__(self, min_support=0.02, min_confidence=0.6):
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.frequent_itemsets_result = {}
        self.frequency_counter = defaultdict(int)
        self.transactions = []

    def process_raw_data(self, raw_data):
        # Chuyển đổi dữ liệu thô thành danh sách giao dịch và các mục đơn lẻ
        transactions = []
        single_items = set()
        
        for record in raw_data:
            current_transaction = frozenset(record)
            transactions.append(current_transaction)
            
            # Tạo các mục đơn lẻ (1-itemsets)
            for item in current_transaction:
                single_items.add(frozenset([item]))
                
        return single_items, transactions

    def combine_itemsets(self, current_itemsets, target_size):
        # Kết hợp các itemsets hiện tại để tạo ra itemsets có kích thước mục tiêu
        new_itemsets = []
        itemset_list = list(current_itemsets)
        
        for i in range(len(itemset_list)):
            for j in range(i+1, len(itemset_list)):
                union_set = itemset_list[i].union(itemset_list[j])
                if len(union_set) == target_size:
                    new_itemsets.append(union_set)
                    
        # Loại bỏ các bản sao một cách chính xác
        unique_itemsets = set()
        for itemset in new_itemsets:
            unique_itemsets.add(itemset)
        new_itemsets = list(unique_itemsets)
        
        return set(new_itemsets)

    def filter_frequent_itemsets(self, candidates, transaction_list, min_support_threshold, global_counter):
        # Lọc các tập mục ứng cử viên dựa trên ngưỡng support tối thiểu
        qualifying_itemsets = set()
        # Đếm số lần xuất hiện của mỗi candidate trong các giao dịch
        for candidate in candidates:
            count = 0
            for transaction in transaction_list:
                if candidate.issubset(transaction):
                    count += 1
            
            support_ratio = count / len(transaction_list)
            global_counter[candidate] = count
            
            if support_ratio >= min_support_threshold:
                qualifying_itemsets.add(candidate)
        return qualifying_itemsets

    def generate_all_subsets(self, element_list):
        # Tạo tất cả các tập con không rỗng từ danh sách phần tử đầu vào
        return chain.from_iterable(combinations(element_list, length) for length in range(1, len(element_list)+1))

    def generate_association_rules(self, frequent_itemsets_result, frequency_counter, transactions, confidence_threshold):
        association_rules_list = []
        unique_rules = set()
        # Chỉ xem xét các itemsets có ít nhất 2 phần tử
        for size, itemsets in list(frequent_itemsets_result.items())[1:]:
            for original_itemset in itemsets:
                # Tạo tất cả các tập con không rỗng
                all_subsets = map(frozenset, [x for x in self.generate_all_subsets(original_itemset)])
                
                for subset in all_subsets:
                    remaining_set = original_itemset.difference(subset)
                    
                    if len(remaining_set) > 0:
                        confidence = frequency_counter[original_itemset] / frequency_counter[subset]
                        
                        antecedent = tuple(sorted(subset))
                        consequent = tuple(sorted(remaining_set))
                        
                        if confidence >= confidence_threshold:
                            rule_key = (antecedent, consequent)
                            if rule_key not in unique_rules:
                                unique_rules.add(rule_key)
                                rule_support = frequency_counter[original_itemset] / len(transactions)
                                new_rule = ((antecedent, consequent), confidence, rule_support)
                                association_rules_list.append(new_rule)
                                
        return association_rules_list

    def fit(self, data):
        # Bước 1: Chuẩn bị dữ liệu
        single_items, self.transactions = self.process_raw_data(data)
        
        # Khởi tạo các biến lưu trữ
        self.frequency_counter = defaultdict(int)
        self.frequent_itemsets_result = {}
        
        # Bước 2: Tìm frequent 1-itemsets
        current_frequent_itemsets = self.filter_frequent_itemsets(
            single_items, self.transactions, self.min_support, self.frequency_counter
        )
        
        # Bước 3: Lặp để tìm frequent k-itemsets
        size_index = 2
        while len(current_frequent_itemsets) > 0:
            # Lưu trữ kết quả của (k-1)-itemsets
            self.frequent_itemsets_result[size_index - 1] = current_frequent_itemsets
            
            # Tạo các ứng cử viên k-itemset mới
            new_candidates = self.combine_itemsets(current_frequent_itemsets, size_index)
            if new_candidates:
                # Lọc các ứng cử viên đáp ứng ngưỡng support
                current_frequent_itemsets = self.filter_frequent_itemsets(
                    new_candidates, self.transactions, self.min_support, self.frequency_counter
                )
            else:
                current_frequent_itemsets = set()
            size_index += 1

        return self

    def get_frequent_itemsets(self):
        # Trả về kết quả itemset cuối cùng theo format tương thích
        final_itemset_list = []
        seen_itemsets = set()
        
        for size, itemsets in self.frequent_itemsets_result.items():
            for itemset in itemsets:
                itemset_tuple = tuple(sorted(itemset))
                if itemset_tuple not in seen_itemsets:
                    seen_itemsets.add(itemset_tuple)
                    itemset_support = self.frequency_counter[itemset] / len(self.transactions)
                    final_itemset_list.append((itemset_tuple, itemset_support))
        return final_itemset_list

    def get_rules(self):
        # Sinh ra và trả về danh sách luật
        return self.generate_association_rules(
            self.frequent_itemsets_result, self.frequency_counter, self.transactions, self.min_confidence
        )



