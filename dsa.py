"""Core DSA implementations used by Campus360. No third-party DSA libraries."""
import heapq

class Stack:
    def __init__(self): self.items = []
    def push(self, item): self.items.append(item)
    def pop(self): return self.items.pop() if self.items else None
    def peek(self): return self.items[-1] if self.items else None
    def is_empty(self): return not self.items
    def size(self): return len(self.items)

class Queue:
    def __init__(self): self.items = []
    def enqueue(self, item): self.items.append(item)
    def dequeue(self): return self.items.pop(0) if self.items else None
    def is_empty(self): return not self.items
    def size(self): return len(self.items)

class PriorityQueue:
    """Min-priority queue; smaller numeric priority is served first."""
    def __init__(self): self.heap, self.counter = [], 0
    def push(self, item, priority):
        heapq.heappush(self.heap, (priority, self.counter, item)); self.counter += 1
    def pop(self):
        return heapq.heappop(self.heap)[2] if self.heap else None
    def size(self): return len(self.heap)

class CampusGraph:
    def __init__(self): self.adj = {}
    def add_edge(self, a, b, weight):
        self.adj.setdefault(a, []).append((b, weight))
        self.adj.setdefault(b, []).append((a, weight))
    def bfs(self, start):
        if start not in self.adj: return []
        visited, order, q = {start}, [], [start]
        while q:
            node = q.pop(0); order.append(node)
            for nxt, _ in self.adj[node]:
                if nxt not in visited: visited.add(nxt); q.append(nxt)
        return order
    def dfs(self, start):
        if start not in self.adj: return []
        visited, order, stack = set(), [], [start]
        while stack:
            node = stack.pop()
            if node in visited: continue
            visited.add(node); order.append(node)
            for nxt, _ in reversed(self.adj[node]):
                if nxt not in visited: stack.append(nxt)
        return order
    def dijkstra(self, start, end):
        if start not in self.adj or end not in self.adj: return None
        distances, previous = {start:0}, {}
        heap = [(0,start)]
        while heap:
            dist,node = heapq.heappop(heap)
            if dist != distances.get(node): continue
            if node == end: break
            for nxt, weight in self.adj[node]:
                new = dist + weight
                if new < distances.get(nxt, float("inf")):
                    distances[nxt], previous[nxt] = new, node
                    heapq.heappush(heap,(new,nxt))
        if end not in distances: return None
        path, cur = [end], end
        while cur != start: cur = previous[cur]; path.append(cur)
        return list(reversed(path)), distances[end]
    def has_directed_cycle(self, graph):
        visiting, visited = set(), set()
        def visit(node):
            if node in visiting: return True
            if node in visited: return False
            visiting.add(node)
            for nxt in graph.get(node, []):
                if visit(nxt): return True
            visiting.remove(node); visited.add(node); return False
        return any(visit(n) for n in graph)

class BinarySearchTree:
    def __init__(self): self.root = None
    class Node:
        def __init__(self, key): self.key, self.left, self.right = key, None, None
    def insert(self, key):
        def add(node):
            if node is None: return self.Node(key)
            if key < node.key: node.left = add(node.left)
            elif key > node.key: node.right = add(node.right)
            return node
        self.root = add(self.root)
    def inorder(self):
        out = []
        def walk(n):
            if n: walk(n.left); out.append(n.key); walk(n.right)
        walk(self.root); return out
    def is_bst(self):
        def valid(n, low, high):
            if not n: return True
            return low < n.key < high and valid(n.left, low, n.key) and valid(n.right, n.key, high)
        return valid(self.root, float("-inf"), float("inf"))

class DepartmentTree:
    def __init__(self, name): self.name, self.children = name, []
    def add(self, name): self.children.append(DepartmentTree(name))
    def to_dict(self): return {"name":self.name, "children":[c.to_dict() for c in self.children]}
