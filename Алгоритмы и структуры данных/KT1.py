import heapq
import time
import random

class TrieNode:
    def __init__(self):
        self.children={}
        self.is_end = False
        self.frequ = 0
        self.word = None

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self,word,freq=1):
        node=self.root
        for c in word.lower():
            if c not in node.children:
                node.children[c]=TrieNode()
            node = node.children[c]
        node.is_end = True
        node.frequ = freq

    def delete(self, word):
        node = self.root
        for c in word.lower():
            if c not in node.children:
                return False
            node = node.children[c]
        if node and node.is_end:
            node.is_end = False
            node.frequ = 0
            print(f"{word} удалён")
            return True
        return False

    def search(self,word):
        node=self.root
        for c in word.lower():
            if c not in node.children:
                return False
            node = node.children[c]
        return node.is_end
    
    def collect(self,node,pref,res):
        if node.is_end:
            res.append((pref, node.frequ))
        for c, child in node.children.items():
            self.collect(child,pref + c, res)

    def auto_completions(self, pref, n=5):
        node=self.root
        for c in pref.lower():
            if c not in node.children:
                return []
            node=node.children[c]
        res=[]
        self.collect(node, pref, res)
        if not res:
            return []
        heap=[]
        for word, freq in res:
            heapq.heappush(heap,(-freq,word))
        result=[]
        for _ in range(min(n,len(heap))):
            result.append(heapq.heappop(heap)[1])
        return result
    
class PriorityQueue:
    def __init__(self):
        self.queue=[]
        self.num = 0
    
    def enqueue(self, query, priority):
        heapq.heappush(self.queue, (-priority, self.num, query))
        self.num += 1

    def dequeue(self):
        if not self.queue:
            return None
        return heapq.heappop(self.queue)[2]
    
def load_words_to_trie(trie):
    words_with_freq = {
        "apple": 10, "application": 5, "banana": 3, 
        "book": 8, "binary": 1, "bee": 7, 
        "bat": 4, "ball": 2
    }
    for word, freq in words_with_freq.items():
        trie.insert(word, freq)

def main():
    trie = Trie()
    load_words_to_trie(trie)
    pq = PriorityQueue()
    pq.enqueue({"prefix": "b"}, 0) 
    pq.enqueue({"prefix": "app"}, 1)
    while True:
        request = pq.dequeue()
        if request is None:
            break
        prefix = request["prefix"]
        suggestions = trie.auto_completions(prefix)
        print(f"'{prefix}' - {suggestions}")
    
    print("Замер скорости 10000 запросов:")
    test_trie = Trie()
    words = ["test" + str(i) for i in range(1000)]
    for w in words:
        for _ in range(random.randint(1, 10)):
            test_trie.insert(w)
    start_time = time.time()
    for i in range(10000):
        prefix = random.choice(["a", "app", "b", "be"])
        test_trie.auto_completions(prefix)
    end_time = time.time()
    print(f"Время обработки 10000 запросов: {end_time - start_time:.3f} секунд")
    print("\nDelete:")
    trie.delete("apple")
    print(f"'apple' в Trie: {trie.search('apple')}")

if __name__ == "__main__":
    main()