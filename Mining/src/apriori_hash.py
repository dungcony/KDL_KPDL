from itertools import chain, combinations
from collections import defaultdict
import time

from src.HashNode import HashNode

class HashApriori:
    def __init__(self, min_support=0.02, min_confidence=0.6):
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.frequent_itemsets_result = {}
        self.frequency_counter = defaultdict(int)
        self.transactions = []
        self.hash_tree = None

    
    # Chạy thuật toán
    def fit(self, data):
        t0 = time.perf_counter()
        print("[HashApriori] fit: đang process_raw_data...", flush=True)
        single_item, self.transactions = self._process_raw_data(data)
        print(
            f"[HashApriori] fit: {len(self.transactions)} giao dịch, "
            f"{len(single_item)} item đơn ({time.perf_counter() - t0:.2f}s)",
            flush=True,
        )

        self.frequency_counter = defaultdict(int)
        self.frequent_itemsets_result = {}

        # Tìm các 1-itemsets
        print("[HashApriori] fit: L1 (fil_freequen)...", flush=True)
        current_free_itemsets = self.fil_freequen(
            single_item,
            self.transactions,
            self.min_support,
            self.frequency_counter,
            log_prefix="[L1]",
        )
        print(
            f"[HashApriori] fit: L1 xong → {len(current_free_itemsets)} frequent "
            f"(tổng {time.perf_counter() - t0:.2f}s)",
            flush=True,
        )

        self.frequent_itemsets_result[1] = current_free_itemsets
        # Vòng lặp k >= 2 đến hết
        k = 2
        while len(current_free_itemsets) > 0:
            t_gen = time.perf_counter()
            print(
                f"[HashApriori] fit: k={k}, sinh ứng viên từ {len(current_free_itemsets)} tập (L{k-1})...",
                flush=True,
            )
            
            if k == 2:
                # === FAST PATH: đếm trực tiếp cho k=2 ===
                print(
                    f"[HashApriori] fit: k=2 → dùng fast path (đếm trực tiếp)",
                    flush=True,
                )
                current_free_itemsets = self._count_pairs_direct(
                    current_free_itemsets,
                    self.transactions,
                    self.min_support,
                    self.frequency_counter,
                    log_prefix="[L2]",
                )
                print(
                    f"[HashApriori] fit: k=2 → {len(current_free_itemsets)} frequent "
                    f"(sinh + lọc {time.perf_counter() - t_gen:.2f}s, tổng {time.perf_counter() - t0:.2f}s)",
                    flush=True,
                )
            else:
                # === NORMAL PATH: sinh candidates rồi dùng hash tree ===
                new_candidates = self._generated_itemsets(current_free_itemsets, k)
                print(
                    f"[HashApriori] fit: k={k} → {len(new_candidates)} candidates "
                    f"(sinh {time.perf_counter() - t_gen:.2f}s, tổng {time.perf_counter() - t0:.2f}s)",
                    flush=True,
                )
                if new_candidates:
                    current_free_itemsets = self.fil_freequen(
                        new_candidates,
                        self.transactions,
                        self.min_support,
                        self.frequency_counter,
                        log_prefix=f"[L{k}]",
                    )
                    print(
                        f"[HashApriori] fit: k={k} → {len(current_free_itemsets)} frequent "
                        f"(tổng {time.perf_counter() - t0:.2f}s)",
                        flush=True,
                    )
                else:
                    current_free_itemsets = set()

            if current_free_itemsets:
                self.frequent_itemsets_result[k] = current_free_itemsets
            else:
                current_free_itemsets = set()

            k += 1

        print(f"[HashApriori] fit: hoàn tất ({time.perf_counter() - t0:.2f}s)", flush=True)
        return self
    
    def _process_raw_data(self, raw_data):
        transactions = []
        single_items = set()
        
        for record in raw_data:
            current_transaction = frozenset(record)
            transactions.append(current_transaction)
            
            for item in current_transaction:
                single_items.add(frozenset([item]))
                
        return single_items, transactions
    
    def get_rules(self):
    # Sinh ra và trả về danh sách luật
        return self._generate_association_rules(
            self.frequent_itemsets_result, self.frequency_counter, self.transactions, self.min_confidence
        )

    def get_frequent_itemsets(self):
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
    
    # ------------------------------ PRIVATE -------------------------
    # Xây Hash Tree từ candidates
    def _build_hash(self, candidates):
        self.hash_tree = HashNode(0, max_leaf_size=20, num_buckets=10)
        
        for candidate in candidates:
            self.hash_tree.insert_candidate(candidate)
    
    #lọc các freequen
    def fil_freequen(self, candidates, transaction_list,
                     min_sup, global_counter, log_prefix=""):
        
        # xây hash trê
        t_build = time.perf_counter()
        self._build_hash(candidates)
        qualifying_itemsets = set()

        local_counter = defaultdict(int)  # đếm riêng cho vòng này
        n_tx = len(transaction_list)
        print(
            f"{log_prefix}  fil_freequen: build hash ({len(candidates)} candidates) "
            f"{time.perf_counter() - t_build:.2f}s → quét {n_tx} giao dịch",
            flush=True,
        )

        t_scan = time.perf_counter()
        for ti, transaction in enumerate(transaction_list):
            if ti and ti % 5000 == 0:
                print(
                    f"{log_prefix}    ... {ti}/{n_tx} giao dịch ({time.perf_counter() - t_scan:.1f}s)",
                    flush=True,
                )
            result = self.hash_tree.get_candidates(transaction)
            
            for candidate in result:
                local_counter[candidate] += 1
        print(
            f"{log_prefix}  fil_freequen: xong quét ({time.perf_counter() - t_scan:.2f}s)",
            flush=True,
        )
        
        #lọc
        for candidate, count in local_counter.items():
            global_counter[candidate] += count  # ghi vào global để dùng sau
            if count / len(transaction_list) >= min_sup:
                qualifying_itemsets.add(candidate)

        return qualifying_itemsets

    # tạo các candidates — tối ưu join bằng prefix
    def _generated_itemsets(self, current_itemsets, k):
        """
        Sinh candidates kích thước k từ frequent (k-1)-itemsets.
        Dùng prefix-based join (chuẩn Apriori) thay vì brute-force union.
        """
        freq_set = set(current_itemsets)  # để lookup O(1)
        
        if k == 2:
            # k=2: mỗi itemset có 1 phần tử, join mọi cặp → đều hợp lệ
            # Không cần pruning vì mọi 1-subset đều frequent
            items = sorted([list(fs)[0] for fs in current_itemsets])
            new_itemsets = set()
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    new_itemsets.add(frozenset((items[i], items[j])))
            return new_itemsets
        
        # k >= 3: prefix-based join
        # Sắp xếp mỗi itemset thành tuple, nhóm theo prefix (k-2 phần tử đầu)
        sorted_itemsets = [tuple(sorted(fs)) for fs in current_itemsets]
        sorted_itemsets.sort()
        
        # Nhóm theo prefix (k-2 phần tử đầu)
        # Ví dụ: (A,B) -> {A}, B
        # (A,C) -> {A}, C
        # (A,D) -> {A}, D
        # (B,C) -> {B}, C
        # => Prefix (A):
        #    suffix = [B, C, D]
        # Prefix (B):
        #    suffix = [C]
        prefix_groups = defaultdict(list)
        for t in sorted_itemsets:
            prefix = t[:-1]
            prefix_groups[prefix].append(t[-1])
        
        new_itemsets = set()
        for prefix, suffixes in prefix_groups.items():
            suffixes.sort()
            for i in range(len(suffixes)):
                for j in range(i + 1, len(suffixes)):
                    # Tạo candidate mới
                    candidate = frozenset(prefix + (suffixes[i], suffixes[j]))
                    
                    # Apriori pruning: mọi (k-1)-subset phải frequent
                    # ví dụ: candidates = {a,b,c} => combinations = [{a,b},{a,c},{b,c}]
                    # nếu chỉ cần 1 phần tử(item) trong combinations ko phải freq thì candidates đó kh phải freq

                    subsets_ok = all(
                        frozenset(sub) in freq_set
                        for sub in combinations(candidate, k - 1)
                    )
                    if subsets_ok:
                        new_itemsets.add(candidate)
        
        return new_itemsets
    
    
    def _generate_all_subsets(self, element_list):
        # Tạo tất cả các tập con không rỗng từ danh sách phần tử đầu vào
        return chain.from_iterable(combinations(element_list, length) for length in range(1, len(element_list)+1))

    def _generate_association_rules(self, frequent_itemsets_result, frequency_counter, transactions, confidence_threshold):
        association_rules_list = []
        unique_rules = set()
        # Chỉ xem xét các itemsets có ít nhất 2 phần tử
        for size, itemsets in list(frequent_itemsets_result.items())[1:]:
            for original_itemset in itemsets:
                # Tạo tất cả các tập con không rỗng
                all_subsets = map(frozenset, [x for x in self._generate_all_subsets(original_itemset)])
                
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

    # ===== FAST PATH cho k=2: đếm trực tiếp, không cần hash tree =====
    def _count_pairs_direct(self, freq_items_list, transaction_list,
                            min_sup, global_counter, log_prefix=""):
        """
        Đếm support của tất cả 2-itemset bằng cách quét transaction trực tiếp.
        Nhanh hơn nhiều so với hash tree khi số candidates lớn.
        """
        # Tạo set các item frequent để filter transaction
        freq_item_set = set()
        for fs in freq_items_list:
            for item in fs:
                freq_item_set.add(item)
        
        t_scan = time.perf_counter()
        n_tx = len(transaction_list)
        pair_count = defaultdict(int)
        
        print(
            f"{log_prefix}  _count_pairs_direct: quét {n_tx} giao dịch, "
            f"{len(freq_item_set)} frequent items",
            flush=True,
        )
        
        for ti, transaction in enumerate(transaction_list):
            if ti and ti % 10000 == 0:
                print(
                    f"{log_prefix}    ... {ti}/{n_tx} giao dịch ({time.perf_counter() - t_scan:.1f}s)",
                    flush=True,
                )
            # Chỉ giữ lại items frequent trong transaction
            filtered = sorted(freq_item_set & transaction)
            n = len(filtered)
            # Đếm tất cả cặp
            for i in range(n):
                for j in range(i + 1, n):
                    pair = frozenset((filtered[i], filtered[j]))
                    pair_count[pair] += 1
        
        print(
            f"{log_prefix}  _count_pairs_direct: xong quét ({time.perf_counter() - t_scan:.2f}s), "
            f"{len(pair_count)} cặp được đếm",
            flush=True,
        )
        
        qualifying = set()
        for pair, count in pair_count.items():
            global_counter[pair] += count
            if count / n_tx >= min_sup:
                qualifying.add(pair)
        
        return qualifying