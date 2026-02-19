import networkx as nx # type: ignore
import matplotlib.pyplot as plt # type: ignore
from collections import deque
from typing import List, Set, Dict, Optional, Tuple

class DependencyGraph:
    def __init__(self):
        self.graph = {}
        self.weights = {}
        
    def add_component(self, name: str):
        if name not in self.graph:
            self.graph[name] = []
    
    def add_dependency(self, from_comp: str, to_comp: str, weight: float = 1.0):
        self.add_component(from_comp)
        self.add_component(to_comp)
        if to_comp not in self.graph[from_comp]:
            self.graph[from_comp].append(to_comp)
            self.weights[(from_comp, to_comp)] = weight
    
    def is_acyclic(self) -> bool:
        return self.get_topological_order() is not None
    
    def get_topological_order(self) -> Optional[List[str]]:
        in_degree = {node: 0 for node in self.graph}
        for node in self.graph:
            for dep in self.graph[node]:
                in_degree[dep] += 1
        queue = deque([node for node in in_degree if in_degree[node] == 0])
        result = []
        while queue:
            node = queue.popleft()
            result.append(node)
            for dep in self.graph[node]:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)
        if len(result) != len(self.graph):
            return None
        return result
    
    def visualize(self, title="Граф зависимостей"):
        G = nx.DiGraph()
        for node in self.graph:
            G.add_node(node)
            for dep in self.graph[node]:
                G.add_edge(node, dep, weight=self.weights.get((node, dep), 1.0))
        pos = nx.spring_layout(G, seed=25)
        plt.figure(figsize=(10, 8))
        nx.draw_networkx_nodes(G, pos, node_color='lightblue', 
                              node_size=500, alpha=0.8)
        nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')
        edges = G.edges()
        weights = [G[u][v]['weight'] for u, v in edges]
        nx.draw_networkx_edges(G, pos, edgelist=edges, width=weights,
                              edge_color='gray', arrows=True, arrowsize=20)
        edge_labels = {(u, v): f"{G[u][v]['weight']}" for u, v in edges}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)
        plt.title(title)
        plt.axis('off')
        plt.tight_layout()
        plt.show()
        return G

class DependencyAnalyzer:
    def __init__(self, graph: DependencyGraph):
        self.graph = graph
        self.cache = {}
    
    def find_dependencies_bfs(self, start: str) -> List[List[str]]:
        if start not in self.graph.graph:
            return []
        result = []
        visited = {start}
        queue = deque([(start, 0)])
        levels_dict = {}
        while queue:
            node, level = queue.popleft()
            for dep in self.graph.graph[node]:
                if dep not in visited:
                    visited.add(dep)
                    if level + 1 not in levels_dict:
                        levels_dict[level + 1] = []
                    levels_dict[level + 1].append(dep)
                    queue.append((dep, level + 1))
                else:
                    if level + 1 not in levels_dict:
                        levels_dict[level + 1] = []
                    if dep not in levels_dict[level + 1]:
                        levels_dict[level + 1].append(dep)
        for level in sorted(levels_dict.keys()):
            result.append(levels_dict[level])
        return result
    
    def find_dependencies_dfs(self, start: str) -> Set[str]:
        if start in self.cache:
            return self.cache[start]
        if start not in self.graph.graph:
            return set()
        result = set()
        
        def dfs(node):
            for dep in self.graph.graph[node]:
                if dep not in result:
                    result.add(dep)
                    dfs(dep)
        dfs(start)
        self.cache[start] = result
        return result
    
    def find_critical_path(self, start: str, end: str) -> Tuple[List[str], float]:
        if start not in self.graph.graph or end not in self.graph.graph:
            return [], 0.0
        paths = []

        def dfs_path(current, path, weight):
            if current == end:
                paths.append((path.copy(), weight))
                return
            for dep in self.graph.graph[current]:
                if dep not in path:
                    path.append(dep)
                    edge_weight = self.graph.weights.get((current, dep), 1.0)
                    dfs_path(dep, path, weight + edge_weight)
                    path.pop()
        dfs_path(start, [start], 0.0)
        if not paths:
            return [], 0.0
        critical_path = max(paths, key=lambda x: x[1])
        return critical_path

def main():
    graph = DependencyGraph()
    graph.add_dependency("A", "B", weight=5)
    graph.add_dependency("A", "C", weight=3)
    graph.add_dependency("B", "D", weight=8)
    graph.add_dependency("C", "D", weight=5)
    graph.add_dependency("C", "E", weight=2)
    graph.add_dependency("E", "B", weight=4)
    order = graph.get_topological_order()
    if order:
        print(f"Циклов нет. Топологический порядок: {order}")
    else:
        print("Обнаружен цикл в зависимостях!")

    analyzer = DependencyAnalyzer(graph)
    bfs_result = analyzer.find_dependencies_bfs("A")
    print(f"\nBFS для A (по уровням): {bfs_result}")
    dfs_result = analyzer.find_dependencies_dfs("A")
    print(f"DFS для A (все зависимости): {dfs_result}")
    critical_path, total_weight = analyzer.find_critical_path("A", "D")
    if critical_path:
        print(f"\nКритический путь от A до D: {' -> '.join(critical_path)}")
        print(f"Общее время сборки: {total_weight}")

    print("\nВизуализация графа")
    graph.visualize("Граф зависимостей с весами")

if __name__ == "__main__":
    main()