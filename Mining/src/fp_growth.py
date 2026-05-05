import pandas as pd
from collections import defaultdict
from itertools import chain, combinations

class Node:
    def __init__(self, itemName, frequency, parentNode):
        self.itemName = itemName          # tên item
        self.count = frequency            # tần suất xuất hiện
        self.parent = parentNode          # Nút cha
        self.children = {}                # Danh sách các nút con
        self.next = None                  # Liên kết đến nút cùng item khác

    def increment(self, frequency):
        self.count += frequency

from tqdm import tqdm

def updateHeader(nodeToTest, targetNode):
    while (nodeToTest.next != None):
        nodeToTest = nodeToTest.next
    nodeToTest.next = targetNode

def updateTree(item, inTree, headerTable, count):
    if item in inTree.children:
        inTree.children[item].increment(count)
    else:
        inTree.children[item] = Node(item, count, inTree)
        if headerTable[item][1] == None:
            headerTable[item][1] = inTree.children[item]
        else:
            updateHeader(headerTable[item][1], inTree.children[item])
    return inTree.children[item]

def constructTree(itemSetList, frequency, minSup):
    headerTable = defaultdict(int)
    # Đếm tuần suất xuất hiện và tạo bảng header
    for idx, itemSet in enumerate(tqdm(itemSetList, desc="Building Header Table", leave=False)):
        for item in itemSet:
            headerTable[item] += frequency[idx]
            
    # Bỏ những item nhỏ hơn minSup
    headerTable = dict((item, sup) for item, sup in headerTable.items() if sup >= minSup)
    if(len(headerTable) == 0):
        return None, None
        
    for item in headerTable:
        headerTable[item] = [headerTable[item], None]
        
    fpTree = Node('Null', 1, None)
    # Cập nhật cây FP cho các mục
    for idx, itemSet in enumerate(tqdm(itemSetList, desc="Constructing Tree", leave=False)):
        itemSet = [item for item in itemSet if item in headerTable]
        itemSet.sort(key=lambda item: (-headerTable[item][0], item))
        # Duyệt từ gốc đến lá, cập nhật cây với các item vừa lấy được
        currentNode = fpTree
        for item in itemSet:
            # updateTree là hàm thực hiện cập nhật node mới
            currentNode = updateTree(item, currentNode, headerTable, frequency[idx])
            
    return fpTree, headerTable

def ascendTree(leafNode, prefixPath):
    if leafNode.parent != None:
        prefixPath.append(leafNode.itemName)
        ascendTree(leafNode.parent, prefixPath)

def findPrefixPath(basePat, headerTable):
    treeNode = headerTable[basePat][1]
    condPats = []
    frequency = []
    while treeNode != None:
        prefixPath = []
        ascendTree(treeNode, prefixPath)
        if len(prefixPath) > 1:
            condPats.append(prefixPath[1:])
            frequency.append(treeNode.count)
        treeNode = treeNode.next
    return condPats, frequency

def mineTree(headerTable, minSup, preFix, freqItemList):
    stack = [(headerTable, minSup, preFix)]
    while stack:
        headerTable, minSup, preFix = stack.pop()
        
        # Sắp xếp các mục trong headerTable theo tần suất giảm dần
        sortedItemList = [item[0] for item in sorted(list(headerTable.items()), key=lambda p: p[1][0], reverse=True)]
        for item in sortedItemList:
            newFreqSet = preFix.copy()
            newFreqSet.add(item)
            freqItemList.append(newFreqSet)
            # findPrefixPath là hàm lấy ra tất cả đường đi tới node đưa vào
            conditionalPattBase, frequency = findPrefixPath(item, headerTable)
            conditionalTree, newHeaderTable = constructTree(conditionalPattBase, frequency, minSup)
            if newHeaderTable:
                stack.append((newHeaderTable, minSup, newFreqSet))

def powerset(s):
    return chain.from_iterable(combinations(s, r) for r in range(1, len(s)))

# Biến toàn cục để cache (tăng tốc độ chạy)
SUPPORT_CACHE = {}

def getSupport(itemSet, itemSetList):
    frozen = frozenset(itemSet)
    if frozen in SUPPORT_CACHE:
        return SUPPORT_CACHE[frozen]
    count = 0
    for item in itemSetList:
        if frozen.issubset(item):
            count += 1
    SUPPORT_CACHE[frozen] = count
    return count

def associationRule(freqItemSet, itemSetList, minConf):
    rules = []
    for itemSet in tqdm(freqItemSet, desc="Generating Rules", leave=False):
        if len(itemSet) < 2: 
            continue
        # Lấy tất cả các tập con không rỗng của tập itemSet
        subsets = powerset(itemSet)
        # Tính độ support của itemset đó
        itemSetSup = getSupport(itemSet, itemSetList)
        # Kiểm tra nếu chính itemSet đó nhỏ hơn minConf thì bỏ qua
        if itemSetSup <= minConf: 
            continue
            
        for s in subsets:
            s_sup = getSupport(s, itemSetList)
            if s_sup > 0:
                # Dựa trên công thức tính confidence
                confidence = float(itemSetSup / s_sup)
                if confidence >= minConf:
                    rules.append([set(s), set(itemSet).difference(s), confidence, itemSetSup])
    return rules

def getFrequencyFromList(itemSetList):
    return [1] * len(itemSetList)

class FPGrowth:
    """
    Lớp bao bọc FP-Growth (Tự code) để tương thích chuẩn với main.py
    """
    def __init__(self, min_support=0.02, min_confidence=0.6):
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.frequent_itemsets = None
        self.rules = None

    def fit(self, transactions):
        global SUPPORT_CACHE
        SUPPORT_CACHE = {} # Reset cache
        
        itemSetList = [set(t) for t in transactions]
        minSup_count = len(itemSetList) * self.min_support
        
        frequency = getFrequencyFromList(itemSetList)
        fpTree, headerTable = constructTree(itemSetList, frequency, minSup_count)
        
        freqItems = []
        rulesRaw = []
        if fpTree is None:
            print('No frequent item set')
        else:
            mineTree(headerTable, minSup_count, set(), freqItems)
            rulesRaw = associationRule(freqItems, itemSetList, self.min_confidence)

        # Trả về kết quả dưới dạng pandas DataFrame để đồng bộ hệ thống in ở main.py
        freq_list = []
        for fi in freqItems:
            sup_count = getSupport(fi, itemSetList)
            freq_list.append({'support': sup_count / len(itemSetList), 'itemsets': frozenset(fi)})
        self.frequent_itemsets = pd.DataFrame(freq_list) if freq_list else pd.DataFrame(columns=['support', 'itemsets'])
        
        rule_list = []
        for r in rulesRaw:
            ant = frozenset(r[0])
            con = frozenset(r[1])
            conf = r[2]
            sup = r[3] / len(itemSetList)
            rule_list.append({'antecedents': ant, 'consequents': con, 'support': sup, 'confidence': conf})
        self.rules = pd.DataFrame(rule_list) if rule_list else pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence'])
        
        return self

    def get_frequent_itemsets(self):
        return self.frequent_itemsets

    def get_rules(self):
        return self.rules

