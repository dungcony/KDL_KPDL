# Tài liệu Apriori & Apriori Hash

---

## Phần 1: Apriori cơ bản

### **Lý do sử dụng**

1. Giảm không gian tìm kiếm bằng cách cắt tỉa ***(pruning)*** cho các tập ứng viên
2. Tránh tính toán các tập không cần thiết

### **Nguyên tắc (Apriori Principle)**

- *Nếu 1 tập các mặt hàng mà là thường xuyên (frequent) thì tất cả các tập con đều là thường xuyên*

$$
\forall X,Y: (X \subseteq Y) \Rightarrow s(X) \geq s(Y)
$$

- *Nếu 1 tập là không thường xuyên (infrequent) thì tập cha cũng là không thường xuyên*

### **Các biến**

- **Candidate**: tập ứng viên
- **Min_sup**: độ hỗ trợ tối thiểu
- **k** : số phần tử trong item_set
- **frequent_itemset**: tập phổ biến có k phần tử

### **Hoạt động**

#### *Khởi tạo*

    - k = 1
    - Tạo C1: tất cả item đơn lẻ
    - Quét database → tính support
    - Sinh L1 = các item có support ≥ min_sup

#### *Vòng lặp*

    - sinh ra các candidate có length = k+1 
        + VD: C1 = {A,B,C} => C2={AB,AC,BC}
    - kiểm tra các candidate (so sánh với min_sup)
    - Quét db để tính support cho các tập candidate mới
    - loại bỏ các infrequent (< min_sup)
    - giữ lại các frequent (≥ min_sup)

#### *Điều kiện dừng*

    - Không còn tập phổ biến (frequent = 0)

#### *Trường hợp ngoại lệ*

    - min_sup quá cao
    - dữ liệu thưa hoặc quá dày

#### *Mã Giả*

    L1 = frequent 1-itemsets
    k = 1

    while (Lk ≠ ∅):
        C(k+1) = generate từ Lk
        prune C(k+1)
        tính support
        L(k+1) = candidate ≥ min_sup
        k = k + 1

---

## Phần 2: Apriori Hash (Chi tiết)

### **Tại sao cần Hash Tree?**

Apriori cơ bản có **nhược điểm lớn**: khi đếm support cho candidates, phải so sánh **từng candidate** với **từng transaction** → độ phức tạp `O(C × T)` (C = số candidates, T = số transactions).

**Hash Tree** giải quyết vấn đề này bằng cách **tổ chức candidates thành cây băm**, giúp khi quét 1 transaction chỉ cần duyệt qua **một nhánh nhỏ** của cây thay vì toàn bộ danh sách candidates.

```
Apriori cơ bản:      Transaction × ALL candidates    → chậm
Apriori Hash Tree:   Transaction × MỘT SỐ candidates → nhanh hơn
```

---

### **Cấu trúc HashNode (Cây băm)**

#### Các thuộc tính

| Thuộc tính       | Kiểu                        | Mô tả                                               |
|------------------|------------------------------|------------------------------------------------------|
| `depth`          | `int`                        | Độ sâu của node trong cây (root = 0)                 |
| `max_leaf_size`  | `int` (mặc định: 20)        | Số candidates tối đa 1 lá chứa được trước khi tách  |
| `num_buckets`    | `int` (mặc định: 10)        | Số bucket cho hàm hash (hash(item) % num_buckets)    |
| `children`       | `dict {int: HashNode}`       | Ánh xạ `hash_value → child_node` (nếu internal node) |
| `candidates`     | `list[frozenset]`            | Danh sách candidates lưu tại lá                      |
| `is_leaf`        | `bool`                       | True nếu node là lá, False nếu là internal node      |

#### Hàm hash

```python
hash_value = hash(item) % num_buckets
```

- Lấy **1 item** trong candidate (theo thứ tự sorted)
- Tính `hash(item) % num_buckets` → ra số từ 0 đến `num_buckets - 1`
- Dùng kết quả này để quyết định candidate đi vào nhánh con nào

#### Nguyên lý hoạt động cây băm

```
                    [Root: depth=0]
                   /       |        \
          hash=0       hash=3       hash=7
           /               |              \
     [Node d=1]      [Node d=1]       [Node d=1]
      /     \            |               (leaf)
  hash=1  hash=5     (leaf)           [cand3, cand4]
    |       |        [cand2]
 (leaf)  (leaf)
[cand1]  [cand5]
```

**Ý tưởng cốt lõi:**
- Mỗi **tầng (depth)** của cây hash dùng **1 item khác nhau** trong candidate để phân nhánh
- Depth 0 → dùng item thứ 0 (sorted) để hash
- Depth 1 → dùng item thứ 1 (sorted) để hash  
- Depth 2 → dùng item thứ 2 (sorted) để hash  
- ...

---

### **Chi tiết các hàm trong HashNode**

#### 1. `insert_candidate(candidate)` — Chèn candidate vào cây

```python
def insert_candidate(self, candidate):
    sorted_items = tuple(sorted(candidate))  # Sắp xếp 1 lần
    self._insert(candidate, sorted_items, 0, self)
```

**Bước 1**: Sort candidate thành tuple cố định (chỉ sort 1 lần, truyền xuống)

**Bước 2**: Gọi `_insert` đệ quy

#### 2. `_insert(candidate_fs, sorted_items, item_index, node)` — Đệ quy chèn

**Luồng xử lý:**

```
Bắt đầu tại node
    │
    ├── item_index >= len(sorted_items)?
    │   └── CÓ → thêm candidate vào node.candidates (đã hết item để hash)
    │
    ├── node là LÁ và ĐÃ ĐẦY (len >= max_leaf_size)?
    │   └── CÓ → TÁCH LÁ:
    │       1. Lưu candidates cũ
    │       2. Đánh dấu node.is_leaf = False
    │       3. Re-insert tất cả candidates cũ (phân phối vào children)
    │
    ├── node là INTERNAL NODE (is_leaf = False)?
    │   └── CÓ →
    │       1. Lấy item = sorted_items[item_index]
    │       2. hash_value = hash(item) % num_buckets
    │       3. Tạo child node mới nếu chưa có
    │       4. Đệ quy: _insert(..., item_index + 1, child)
    │
    └── node là LÁ và CHƯA ĐẦY?
        └── Thêm candidate vào node.candidates
```

**Ví dụ minh họa** (num_buckets = 3, max_leaf_size = 2):

```
Chèn {A, B, C} (sorted: (A, B, C))

Bước 1: Root (depth=0), dùng item A
         hash(A) % 3 = 1 → đi vào children[1]
         
Bước 2: children[1] (depth=1), dùng item B  
         hash(B) % 3 = 2 → đi vào children[2]
         
Bước 3: children[2] (depth=2), dùng item C
         hash(C) % 3 = 0 → đi vào children[0]
         
Bước 4: children[0] là lá → thêm {A,B,C} vào candidates
```

**Khi lá đầy (quá max_leaf_size):**

```
Trước khi tách:
    [Leaf] candidates = [cand1, cand2, cand3]  (max_leaf_size=2, đã > 2)

Sau khi tách:
    [Internal Node]
       ├── hash=0 → [Leaf] [cand1]
       ├── hash=1 → [Leaf] [cand2, cand3]
       └── hash=2 → (trống)
```

#### 3. `get_candidates(transaction)` — Tìm candidates trong transaction

```python
def get_candidates(self, transaction):
    result = set()
    sorted_trans = tuple(sorted(transaction))
    trans_set = frozenset(transaction)
    self._find_candidates(sorted_trans, trans_set, 0, self, result)
    return result
```

**Bước 1**: Sort transaction 1 lần, tạo frozenset để check subset nhanh

**Bước 2**: Gọi `_find_candidates` đệ quy

#### 4. `_find_candidates(sorted_trans, trans_set, item_index, node, result)` — Đệ quy tìm

**Luồng xử lý:**

```
Tại node hiện tại:
    │
    ├── node là LÁ (hoặc không có children)?
    │   └── Duyệt từng candidate trong node.candidates:
    │       nếu candidate ⊆ transaction → thêm vào result
    │
    └── node là INTERNAL NODE?
        └── Với mỗi item trong transaction (từ item_index trở đi):
            1. hash_value = hash(item) % num_buckets
            2. Nếu children[hash_value] tồn tại:
               → đệ quy vào children[hash_value] với item_index = i + 1
```

**Tại sao duyệt từ `item_index` trở đi?**
- Vì items đã sorted, nên chỉ cần duyệt **từ vị trí hiện tại trở đi** → tránh trùng lặp
- Ví dụ: transaction = (A, B, C, D), tại depth=0:
  - Thử hash(A), hash(B), hash(C), hash(D)
  - Nếu vào nhánh hash(B), tại depth=1 chỉ thử hash(C), hash(D) (không quay lại A)

**Ví dụ minh họa:**

```
Transaction = {A, B, C, D} → sorted: (A, B, C, D)
Cây chứa candidates: {A,B,C}, {A,C,D}, {B,C,D}

Depth 0 - Root (internal):
  ├── hash(A)=1 → vào children[1]
  │   Depth 1:
  │     ├── hash(B)=2 → vào children[2]
  │     │   Depth 2 (leaf): kiểm tra {A,B,C} ⊆ {A,B,C,D}? ✓ → thêm
  │     └── hash(C)=0 → vào children[0]
  │         Depth 2 (leaf): kiểm tra {A,C,D} ⊆ {A,B,C,D}? ✓ → thêm
  │         
  ├── hash(B)=2 → vào children[2]
  │   Depth 1:
  │     └── hash(C)=0 → ...
  │         Depth 2 (leaf): kiểm tra {B,C,D} ⊆ {A,B,C,D}? ✓ → thêm
  ...
  
Kết quả: {  {A,B,C}, {A,C,D}, {B,C,D}  }
```

---

### **Chi tiết class HashApriori**

> File: `Mining/src/apriori_hash.py`

#### Các thuộc tính

| Thuộc tính                  | Kiểu                    | Mô tả                                     |
|-----------------------------|-------------------------|--------------------------------------------|
| `min_support`               | `float` (mặc định: 0.02)| Ngưỡng support tối thiểu                  |
| `min_confidence`            | `float` (mặc định: 0.6) | Ngưỡng confidence tối thiểu               |
| `frequent_itemsets_result`  | `dict {k: set}`         | Kết quả: `{kích_thước: set(frequent)}`     |
| `frequency_counter`         | `defaultdict(int)`      | Đếm số lần xuất hiện: `{frozenset: count}` |
| `transactions`              | `list[frozenset]`       | Danh sách giao dịch                        |
| `hash_tree`                 | `HashNode`              | Root của cây băm                           |

---

### **Luồng chạy chính: `fit(data)`**

```
fit(data)
  │
  ├── 1. _process_raw_data(data)
  │      → Trả về: single_items (set of frozenset), transactions (list of frozenset)
  │
  ├── 2. Tìm L1: fil_freequen(single_items, ...)
  │      → Xây hash tree từ tất cả 1-itemsets
  │      → Quét transactions, đếm support
  │      → Lọc: giữ lại items có support ≥ min_sup
  │      → Lưu vào frequent_itemsets_result[1]
  │
  └── 3. Vòng lặp k = 2, 3, 4, ...
         │
         ├── k == 2? → FAST PATH: _count_pairs_direct()
         │   (Đếm trực tiếp tất cả cặp, không dùng hash tree)
         │
         └── k >= 3? → NORMAL PATH:
             ├── _generated_itemsets() → sinh candidates
             └── fil_freequen() → xây hash tree + đếm + lọc
         
         Lưu kết quả vào frequent_itemsets_result[k]
         Dừng khi không còn frequent itemsets
```

---

### **Chi tiết từng hàm**

#### 1. `_process_raw_data(data)` — Xử lý dữ liệu thô

```python
def _process_raw_data(self, raw_data):
    transactions = []
    single_items = set()
    
    for record in raw_data:
        current_transaction = frozenset(record)
        transactions.append(current_transaction)
        for item in current_transaction:
            single_items.add(frozenset([item]))
            
    return single_items, transactions
```

**Input**: `raw_data` — danh sách các record (mỗi record là list/set items)

**Output**:
- `single_items`: tập tất cả 1-itemsets, mỗi item bọc trong `frozenset` → `{frozenset({A}), frozenset({B}), ...}`
- `transactions`: danh sách giao dịch dạng frozenset → `[frozenset({A,B,C}), frozenset({B,D}), ...]`

**Ví dụ:**

```
Input:  [["Sữa", "Bánh"], ["Sữa", "Trứng"]]
Output: single_items = {frozenset({"Sữa"}), frozenset({"Bánh"}), frozenset({"Trứng"})}
        transactions = [frozenset({"Sữa","Bánh"}), frozenset({"Sữa","Trứng"})]
```

---

#### 2. `_build_hash(candidates)` — Xây cây băm

```python
def _build_hash(self, candidates):
    self.hash_tree = HashNode(0, max_leaf_size=20, num_buckets=10)
    for candidate in candidates:
        self.hash_tree.insert_candidate(candidate)
```

- Tạo root HashNode mới (depth=0, max_leaf_size=20, num_buckets=10)
- Chèn từng candidate vào cây bằng `insert_candidate`

---

#### 3. `fil_freequen(candidates, ...)` — Xây cây + Đếm + Lọc

Đây là **hàm cốt lõi**, kết hợp 3 bước:

```
fil_freequen(candidates, transactions, min_sup, global_counter)
  │
  ├── Bước 1: _build_hash(candidates) → xây cây hash từ candidates
  │
  ├── Bước 2: Quét từng transaction:
  │     for transaction in transactions:
  │         result = hash_tree.get_candidates(transaction)
  │         → Trả về tất cả candidates là tập con của transaction
  │         for candidate in result:
  │             local_counter[candidate] += 1
  │
  └── Bước 3: Lọc:
        for candidate, count in local_counter:
            global_counter[candidate] += count
            if count / len(transactions) >= min_sup:
                → thêm vào qualifying_itemsets (frequent)
```

**So sánh với Apriori cơ bản:**

| Bước           | Apriori cơ bản                      | Apriori Hash                            |
|----------------|--------------------------------------|-----------------------------------------|
| Đếm support   | Duyệt từng candidate × transaction  | Hash tree lọc candidates phù hợp nhanh |
| Độ phức tạp    | O(C × T)                            | O(T × nhánh_liên_quan) << O(C × T)     |

---

#### 4. `_generated_itemsets(current_itemsets, k)` — Sinh candidates bằng Prefix-based Join

**Đây là cải tiến quan trọng so với Apriori cơ bản** (brute-force union).

**Cho k == 2:**
- Mỗi itemset có 1 phần tử → join mọi cặp
- Không cần pruning (mọi 1-subset đều frequent)

```python
# k=2: items = [A, B, C, D]
# → candidates = {AB, AC, AD, BC, BD, CD}
```

**Cho k >= 3: Prefix-based Join + Apriori Pruning**

```
Bước 1: Sort mỗi itemset thành tuple, rồi sort tất cả

    L2 = {(A,B), (A,C), (A,D), (B,C), (B,D), (C,D)}

Bước 2: Nhóm theo prefix (k-2 phần tử đầu)

    Prefix (A): suffixes = [B, C, D]
    Prefix (B): suffixes = [C, D]  
    Prefix (C): suffixes = [D]

Bước 3: Với mỗi prefix, join từng cặp suffix

    Prefix (A): B+C → {A,B,C}
                 B+D → {A,B,D}
                 C+D → {A,C,D}
    Prefix (B): C+D → {B,C,D}

Bước 4: Apriori Pruning — kiểm tra MỌI (k-1)-subset phải frequent

    {A,B,C} → subsets: {A,B}✓, {A,C}✓, {B,C}✓ → GIỮ
    {A,B,D} → subsets: {A,B}✓, {A,D}✓, {B,D}✓ → GIỮ
    {A,C,D} → subsets: {A,C}✓, {A,D}✓, {C,D}✓ → GIỮ  
    {B,C,D} → subsets: {B,C}✓, {B,D}✓, {C,D}✓ → GIỮ
```

**Tại sao Prefix-based Join nhanh hơn brute-force?**
- Brute-force: thử union **mọi cặp** trong L(k-1), kiểm tra size = k → O(n²)
- Prefix join: chỉ join **các itemset cùng prefix** → giảm đáng kể số cặp cần thử

---

#### 5. `_count_pairs_direct(...)` — Fast Path cho k=2

**Tại sao cần Fast Path?**
- Với k=2, số candidates có thể **rất lớn** (n items → n×(n-1)/2 cặp)
- Ví dụ: 1600 items → ~1.3 triệu candidates → hash tree quá chậm
- Fast path đếm trực tiếp khi quét transaction, **không cần xây hash tree**

```
_count_pairs_direct(freq_items, transactions, min_sup, global_counter)
  │
  ├── Bước 1: Tạo set freq_item_set chứa tất cả item frequent
  │
  ├── Bước 2: Với mỗi transaction:
  │     filtered = sorted(freq_item_set ∩ transaction)
  │     → Chỉ giữ items frequent trong transaction
  │     
  │     Đếm tất cả cặp trong filtered:
  │     for i in range(n):
  │         for j in range(i+1, n):
  │             pair_count[frozenset(filtered[i], filtered[j])] += 1
  │
  └── Bước 3: Lọc: giữ cặp có support ≥ min_sup
```

**Ví dụ:**

```
freq_items = {A, B, C, D}
transaction = {A, B, C, X, Y}

filtered = [A, B, C]  (X, Y không frequent → bỏ)

Các cặp đếm: {A,B}, {A,C}, {B,C}  ← chỉ 3 cặp thay vì kiểm tra 1.3 triệu
```

---

#### 6. `_generate_association_rules(...)` — Sinh luật kết hợp

```
Với mỗi frequent itemset (size ≥ 2):
  │
  ├── Tạo tất cả tập con không rỗng (dùng _generate_all_subsets)
  │
  └── Với mỗi tập con (subset):
        remaining = itemset - subset
        
        Nếu remaining ≠ ∅:
            confidence = count(itemset) / count(subset)
            
            Nếu confidence ≥ min_confidence:
                Tạo luật: subset → remaining
                support = count(itemset) / tổng_transactions
```

**Ví dụ:**

```
frequent itemset = {A, B, C}, count = 100
min_confidence = 0.6, total transactions = 1000

Subset {A}:    remaining = {B,C}
  confidence = count({A,B,C}) / count({A}) = 100/300 = 0.33 < 0.6 → BỎ

Subset {A,B}:  remaining = {C}
  confidence = count({A,B,C}) / count({A,B}) = 100/150 = 0.67 ≥ 0.6 → GIỮ
  Luật: {A,B} → {C}, confidence=0.67, support=100/1000=0.1
```

---

### **So sánh tổng quan: Apriori vs Apriori Hash**

| Tiêu chí              | Apriori cơ bản                | Apriori Hash                          |
|------------------------|-------------------------------|---------------------------------------|
| Đếm support           | Duyệt tuần tự O(C × T)       | Hash tree giảm candidates cần kiểm tra |
| Sinh candidates       | Brute-force union             | Prefix-based join + pruning           |
| k=2 optimization      | Không                         | Fast path đếm trực tiếp              |
| Cấu trúc dữ liệu     | List/Set đơn giản             | Hash Tree (HashNode)                  |
| Tốc độ (dữ liệu lớn) | Chậm                          | Nhanh hơn đáng kể                    |
| Độ phức tạp code      | Đơn giản                      | Phức tạp hơn                         |

---

### **Sơ đồ tổng quan luồng chạy**

```
   Dữ liệu thô
        │
        ▼
  _process_raw_data()
        │
        ▼
  ┌─ single_items ──┐
  │  {A},{B},{C},... │
  └──────────────────┘
        │
        ▼
  fil_freequen() ─────→ L1 (frequent 1-itemsets)
        │
        ▼
  ┌─── k = 2 ───────────────────────────┐
  │  _count_pairs_direct() [FAST PATH]  │
  │  → đếm trực tiếp tất cả cặp        │
  │  → lọc theo min_sup                 │
  └─────────────────────────────────────┘
        │
        ▼
  L2 (frequent 2-itemsets)
        │
        ▼
  ┌─── k = 3, 4, ... ──────────────────┐
  │  _generated_itemsets() [Prefix Join]│
  │  → sinh candidates                 │
  │  fil_freequen() [Hash Tree]        │
  │  → xây hash tree                   │
  │  → quét transactions               │
  │  → lọc theo min_sup                │
  └─────────────────────────────────────┘
        │
        ▼
  Lk (frequent k-itemsets)
        │
        ▼ (khi Lk = ∅ → dừng)
        
  get_rules() → _generate_association_rules()
        │
        ▼
  Luật kết hợp: antecedent → consequent
  (confidence ≥ min_confidence)
```
