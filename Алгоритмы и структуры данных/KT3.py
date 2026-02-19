import sys
from collections import defaultdict
import heapq
from typing import Dict, List, Tuple, Optional, Set
import math

class TransportGraph:
    def __init__(self):
        self.stations = []
        self.station_indices = {}
        self.graph = defaultdict(list)
        self.edges = []
        self.adjacency_matrix = None
        
    def add_station(self, name: str):
        if name not in self.station_indices:
            self.station_indices[name] = len(self.stations)
            self.stations.append(name)
            
    def add_route(self, from_station: str, to_station: str, weight: float):
        if from_station not in self.station_indices:
            self.add_station(from_station)
        if to_station not in self.station_indices:
            self.add_station(to_station)
        from_idx = self.station_indices[from_station]
        to_idx = self.station_indices[to_station]
        self.graph[from_station].append((to_station, weight))
        self.edges.append((from_station, to_station, weight))
        
    def _initialize_adjacency_matrix(self):
        n = len(self.stations)
        self.adjacency_matrix = [[float('inf')] * n for _ in range(n)]
        for i in range(n):
            self.adjacency_matrix[i][i] = 0
        for from_station, to_station, weight in self.edges:
            i = self.station_indices[from_station]
            j = self.station_indices[to_station]
            self.adjacency_matrix[i][j] = weight
            
    def shortest_path_dijkstra(self, start: str) -> Dict[str, float]:
        if start not in self.station_indices:
            raise ValueError(f"Станция {start} не найдена")
        distances = {station: float('inf') for station in self.stations}
        distances[start] = 0
        pq = [(0, start)]
        visited = set()
        while pq:
            current_dist, current_station = heapq.heappop(pq)
            if current_station in visited:
                continue 
            visited.add(current_station)
            for neighbor, weight in self.graph.get(current_station, []):
                if neighbor in visited:
                    continue
                new_dist = current_dist + weight
                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    heapq.heappush(pq, (new_dist, neighbor))
        return distances
    
    def shortest_path_bellman_ford(self, start: str) -> Tuple[Dict[str, float], bool]:
        if start not in self.station_indices:
            raise ValueError(f"Станция {start} не найдена")
        distances = {station: float('inf') for station in self.stations}
        distances[start] = 0
        n = len(self.stations)
        for i in range(n - 1):
            relaxed = False
            for from_station, to_station, weight in self.edges:
                if distances[from_station] != float('inf') and \
                   distances[from_station] + weight < distances[to_station]:
                    distances[to_station] = distances[from_station] + weight
                    relaxed = True
            if not relaxed:
                break
        has_negative_cycle = False
        for from_station, to_station, weight in self.edges:
            if distances[from_station] != float('inf') and \
               distances[from_station] + weight < distances[to_station]:
                has_negative_cycle = True
                break
        return distances, has_negative_cycle
    
    def all_pairs_shortest_paths_floyd_warshall(self) -> List[List[float]]:
        if not self.adjacency_matrix:
            self._initialize_adjacency_matrix()
        n = len(self.stations)
        dist = [row[:] for row in self.adjacency_matrix]
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]   
        return dist
    
    def print_distance_matrix(self, matrix: List[List[float]]):
        print("\n" + "-"*80)
        print("Матрица Флойд-Уоршелл")
        print("-"*80)
        print(f"{'':20}", end="")
        for station in self.stations:
            print(f"{station:20}", end="")
        print()
        for i, station in enumerate(self.stations):
            print(f"{station:20}", end="")
            for j in range(len(self.stations)):
                if matrix[i][j] == float('inf'):
                    print(f"{'∞':20}", end="")
                else:
                    print(f"{matrix[i][j]:<20.2f}", end="")
            print()


class NetworkOptimizer:
    def __init__(self, graph: TransportGraph):
        self.graph = graph
        
    def minimum_spanning_tree_kruskal(self) -> Tuple[List[Tuple[str, str, float]], float]:
        sorted_edges = sorted(self.graph.edges, key=lambda x: x[2])
        parent = {station: station for station in self.graph.stations}
        rank = {station: 0 for station in self.graph.stations}
        
        def find(station):
            if parent[station] != station:
                parent[station] = find(parent[station])
            return parent[station]
            
        def union(station1, station2):
            root1 = find(station1)
            root2 = find(station2)
            if root1 != root2:
                if rank[root1] < rank[root2]:
                    parent[root1] = root2
                elif rank[root1] > rank[root2]:
                    parent[root2] = root1
                else:
                    parent[root2] = root1
                    rank[root1] += 1
                return True
            return False
        mst_edges = []
        total_weight = 0
        for from_station, to_station, weight in sorted_edges:
            if union(from_station, to_station):
                mst_edges.append((from_station, to_station, weight))
                total_weight += weight
        return mst_edges, total_weight
    
    def minimum_spanning_tree_prim(self, start: Optional[str] = None) -> Tuple[List[Tuple[str, str, float]], float]:
        if not self.graph.stations:
            return [], 0
        if start is None:
            start = self.graph.stations[0]
        visited = {start}
        mst_edges = []
        total_weight = 0
        edge_heap = []
        for to_station, weight in self.graph.graph.get(start, []):
            heapq.heappush(edge_heap, (weight, start, to_station))
        while edge_heap and len(visited) < len(self.graph.stations):
            weight, from_station, to_station = heapq.heappop(edge_heap)
            if to_station in visited:
                continue
            visited.add(to_station)
            mst_edges.append((from_station, to_station, weight))
            total_weight += weight
            for next_station, next_weight in self.graph.graph.get(to_station, []):
                if next_station not in visited:
                    heapq.heappush(edge_heap, (next_weight, to_station, next_station))
                    
        return mst_edges, total_weight

def main():
    tg = TransportGraph()
    stations = [
        "Центр. вокзал (ж/д)",
        "Пл. Ленина (метро)",
        "Автостанция-1 (авт.)",
        "Университет (метро)",
        "Вокзал-Северный (ж/д)",
        "Автостанция-2 (авт.)",
        "Парковая (метро)",
        "Портовая (авт.)"
    ]
    for station in stations:
        tg.add_station(station)
    routes = [
        ("Центр. вокзал (ж/д)", "Пл. Ленина (метро)", 1.2),
        ("Центр. вокзал (ж/д)", "Автостанция-1 (авт.)", 3.5),
        ("Центр. вокзал (ж/д)", "Вокзал-Северный (ж/д)", 4.0),
        
        ("Пл. Ленина (метро)", "Центр. вокзал (ж/д)", 1.2),
        ("Пл. Ленина (метро)", "Автостанция-1 (авт.)", 2.1),
        ("Пл. Ленина (метро)", "Университет (метро)", 0.8),
        ("Пл. Ленина (метро)", "Автостанция-2 (авт.)", 3.0),
        ("Пл. Ленина (метро)", "Парковая (метро)", 1.5),
        
        ("Автостанция-1 (авт.)", "Центр. вокзал (ж/д)", 3.5),
        ("Автостанция-1 (авт.)", "Пл. Ленина (метро)", 2.1),
        ("Автостанция-1 (авт.)", "Автостанция-2 (авт.)", 5.4),
        ("Автостанция-1 (авт.)", "Портовая (авт.)", 4.2),
        
        ("Университет (метро)", "Пл. Ленина (метро)", 0.8),
        ("Университет (метро)", "Вокзал-Северный (ж/д)", 2.7),
        ("Университет (метро)", "Автостанция-2 (авт.)", 1.9),
        
        ("Вокзал-Северный (ж/д)", "Центр. вокзал (ж/д)", 4.0),
        ("Вокзал-Северный (ж/д)", "Университет (метро)", 2.7),
        ("Вокзал-Северный (ж/д)", "Парковая (метро)", 3.3),
        ("Вокзал-Северный (ж/д)", "Портовая (авт.)", 6.0),
        
        ("Автостанция-2 (авт.)", "Пл. Ленина (метро)", 3.0),
        ("Автостанция-2 (авт.)", "Автостанция-1 (авт.)", 5.4),
        ("Автостанция-2 (авт.)", "Университет (метро)", 1.9),
        ("Автостанция-2 (авт.)", "Парковая (метро)", 2.5),
        
        ("Парковая (метро)", "Пл. Ленина (метро)", 1.5),
        ("Парковая (метро)", "Вокзал-Северный (ж/д)", 3.3),
        ("Парковая (метро)", "Автостанция-2 (авт.)", 2.5),
        
        ("Портовая (авт.)", "Автостанция-1 (авт.)", 4.2),
        ("Портовая (авт.)", "Вокзал-Северный (ж/д)", 6.0)
    ]
    for from_station, to_station, weight in routes:
        tg.add_route(from_station, to_station, weight)
    print("\n" + "-"*80)
    print("Алгоритм ДЕЙКСТРЫ")
    print("Кратчайшие пути от Центрального вокзала")
    print("-"*80)
    dijkstra_result = tg.shortest_path_dijkstra("Центр. вокзал (ж/д)")
    for station, dist in sorted(dijkstra_result.items(), key=lambda x: x[1]):
        if dist != float('inf'):
            print(f"{station}: {dist:.2f} км")
    print("\n" + "-"*80)
    print("Алгоритм БЕЛЛМАНА-ФОРДА")
    print("Проверка маршрутов с отрицательными весами")
    print("-"*80)
    tg.add_route("Пл. Ленина (метро)", "Университет (метро)", -0.3)
    bf_result, has_negative = tg.shortest_path_bellman_ford("Центр. вокзал (ж/д)")
    print(f"Обнаружен отрицательный цикл: {has_negative}")
    print("\nКратчайшие расстояния:")
    for station, dist in sorted(bf_result.items(), key=lambda x: x[1]):
        if dist != float('inf'):
            print(f"{station}: {dist:.2f} км")
    floyd_matrix = tg.all_pairs_shortest_paths_floyd_warshall()
    tg.print_distance_matrix(floyd_matrix)
    print("\n" + "-"*80)
    print("Мин. транспортная сеть")
    print("-"*80)
    optimizer = NetworkOptimizer(tg)
    print("\nАлгоритм КРУСКАЛА")
    mst_kruskal, total_kruskal = optimizer.minimum_spanning_tree_kruskal()
    for from_st, to_st, weight in sorted(mst_kruskal, key=lambda x: x[2]):
        print(f"{from_st} --({weight:.1f} км)--> {to_st}")
    print(f"Суммарная длина сети: {total_kruskal:.2f} км")
    print("\nАлгоритм ПРИМА (от Центрального вокзала)")
    mst_prim, total_prim = optimizer.minimum_spanning_tree_prim("Центр. вокзал (ж/д)")
    for from_st, to_st, weight in sorted(mst_prim, key=lambda x: x[2]):
        print(f"{from_st} --({weight:.1f} км)--> {to_st}")
    print(f"Суммарная длина сети: {total_prim:.2f} км")
    print("АНАЛИЗ ТРАНСПОРТНОЙ ДОСТУПНОСТИ")
    central_to_port = dijkstra_result.get("Портовая (авт.)", float('inf'))
    if central_to_port == float('inf'):
        print("Прямого пути от Центрального вокзала до Портовой нет")
    else:
        print(f"Путь от Центрального вокзала до Портовой: {central_to_port:.2f} км")
    print("\nВозможные маршруты до Портовой (через алгоритм Флойда-Уоршелла):")
    central_idx = tg.station_indices["Центр. вокзал (ж/д)"]
    port_idx = tg.station_indices["Портовая (авт.)"]
    
    if floyd_matrix[central_idx][port_idx] != float('inf'):
        path_length = floyd_matrix[central_idx][port_idx]
        print(f"Кратчайший путь: {path_length:.2f} км")
        for i, station in enumerate(tg.stations):
            if floyd_matrix[central_idx][i] + floyd_matrix[i][port_idx] == path_length \
               and i != central_idx and i != port_idx:
                if floyd_matrix[central_idx][i] != float('inf') and floyd_matrix[i][port_idx] != float('inf'):
                    print(f"  через {station}: {floyd_matrix[central_idx][i]:.1f} + {floyd_matrix[i][port_idx]:.1f} км")

if __name__ == "__main__":
    main()