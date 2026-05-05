class HashNode:
    def __init__(self, depth, max_leaf_size=20, num_buckets=10):
        self.depth = depth
        self.max_leaf_size = max_leaf_size
        self.num_buckets = num_buckets
        self.children = {}  # {hash_value: child_node}
        self.candidates = []  # Danh sách candidates (nếu là leaf)
        self.is_leaf = True
    
            
    def insert_candidate(self, candidate):
        """Insert a candidate (frozenset) into the hash tree."""
        # Pre-sort once here, pass the sorted tuple down
        sorted_items = tuple(sorted(candidate))
        self._insert(candidate, sorted_items, 0, self)
        
    def get_candidates(self, transaction):
        """Find all candidates that are subsets of the given transaction."""
        result = set()
        # Pre-sort once, convert to tuple for reuse
        sorted_trans = tuple(sorted(transaction))
        trans_set = frozenset(transaction)
        self._find_candidates(sorted_trans, trans_set, 0, self, result)
        return result
    
    # ------------------ PRIVATE METHODS ------------------
    def _insert(self, candidate_fs, sorted_items, item_index, node):
        """
        candidate_fs: the original frozenset
        sorted_items: pre-sorted tuple of items (computed once)
        """
        # Nếu đã duyệt hết items → đây là leaf, thêm vào
        if item_index >= len(sorted_items):
            node.candidates.append(candidate_fs)
            return
        
        # nếu lá đã đầy -> tạo lá con
        if node.is_leaf and len(node.candidates) >= self.max_leaf_size:
            #chuyển tập ứng viên vào lá con
            old_candidates = node.candidates
            node.candidates = []
            node.is_leaf = False
            
            for old_cand in old_candidates:
                old_sorted = tuple(sorted(old_cand))
                self._insert(old_cand, old_sorted, item_index, node)
        
        # nếu chưa phải leaf (internal node)
        if not node.is_leaf:
            item = sorted_items[item_index]
            hash_value = hash(item) % self.num_buckets
            
            #tạo child nếu chưa có
            if hash_value not in node.children:
                node.children[hash_value] = HashNode(
                    node.depth + 1, 
                    self.max_leaf_size,
                    self.num_buckets
                    )
            #đệ quy xuống child
            self._insert(candidate_fs, sorted_items, item_index + 1, node.children[hash_value])
        else:
            # nếu là lá và chưa đầy
            node.candidates.append(candidate_fs)
    
    
    def _find_candidates(self, sorted_trans, trans_set, item_index, node, result):
        """
        sorted_trans: pre-sorted tuple of transaction items (computed once)
        trans_set: frozenset of transaction (for fast subset check)
        """
        # Nếu là lá -> kiểm tra candidates
        if node.is_leaf or not node.children:
            for candidate in node.candidates:
               # Kiểm tra nếu candidate là tập con của transaction
               if candidate.issubset(trans_set):
                   result.add(candidate)
                   
            return
        
        # Nếu internal node - quét items trong transaction từ item_index
        for i in range(item_index, len(sorted_trans)):
            item = sorted_trans[i]
            hash_value = hash(item) % self.num_buckets
            
            if hash_value in node.children:
                self._find_candidates(
                    sorted_trans,
                    trans_set,
                    i + 1, 
                    node.children[hash_value], 
                    result)
        
        return result