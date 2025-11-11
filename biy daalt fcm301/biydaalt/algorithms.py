import heapq
from collections import deque
import time

class PathfindingAlgorithms:
    """
    BFS, DFS, Dijkstra алгоритмуудыг агуулсан класс
    """
    
    def __init__(self, graph):
        self.graph = graph
    
    def find_nearest_node(self, target_lat, target_lon):
        """
        Өгөгдсөн координатад хамгийн ойр байгаа оройг олох
        """
        min_distance = float('inf')
        nearest_node = None
        
        for node_id, (lat, lon) in self.graph.nodes.items():
            # Энгийн Евклидийн зай (ойролцоогоор)
            distance = ((target_lat - lat) ** 2 + (target_lon - lon) ** 2) ** 0.5
            
            if distance < min_distance:
                min_distance = distance
                nearest_node = node_id
        
        return nearest_node
    
    def bfs(self, start_node, end_node):
        """
        Breadth-First Search - Хамгийн цөөн алхам
        """
        start_time = time.time()
        
        if start_node == end_node:
            return {
                'path': [start_node], 
                'distance': 0, 
                'steps': 1,
                'time': time.time() - start_time,
                'visited_nodes': 1
            }
        
        queue = deque([(start_node, [start_node], 0)])  # (node, path, distance)
        visited = {start_node}
        visited_count = 0
        
        while queue:
            current_node, path, total_distance = queue.popleft()
            visited_count += 1
            
            # Хөрш оройнуудыг шалгах
            for neighbor, weight, _ in self.graph.get_neighbors(current_node):
                if neighbor not in visited:
                    new_path = path + [neighbor]
                    new_distance = total_distance + weight
                    
                    if neighbor == end_node:
                        return {
                            'path': new_path,
                            'distance': new_distance,
                            'steps': len(new_path),
                            'time': time.time() - start_time,
                            'visited_nodes': visited_count
                        }
                    
                    visited.add(neighbor)
                    queue.append((neighbor, new_path, new_distance))
        
        return None  # Зам олдсонгүй

    def dfs_optimized(self, start_node, end_node, max_paths=5, time_limit=10):
        """
        Сайжруулсан DFS - хязгаартай хугацаа болон зам
        """
        start_time = time.time()
        
        if start_node == end_node:
            return {
                'path': [start_node], 
                'distance': 0, 
                'steps': 1,
                'time': time.time() - start_time,
                'visited_nodes': 1,
                'paths_found': 1
            }
        
        found_paths = []
        visited_count = 0
        
        def dfs_recursive(current, path, distance, visited_in_path, depth):
            nonlocal visited_count, found_paths
            
            # Хугацаа болон зам тооны хязгаар
            if (time.time() - start_time > time_limit or 
                len(found_paths) >= max_paths or 
                depth > 50):  # Гүн хязгаар багасгасан
                return
            
            visited_count += 1
            
            if current == end_node:
                found_paths.append({
                    'path': path.copy(),
                    'distance': distance,
                    'steps': len(path)
                })
                return
            
            # Хөршүүдийг шалгах
            for neighbor, weight, _ in self.graph.get_neighbors(current):
                if neighbor not in visited_in_path:
                    path.append(neighbor)
                    visited_in_path.add(neighbor)
                    
                    dfs_recursive(neighbor, path, distance + weight, 
                                visited_in_path, depth + 1)
                    
                    # Буцааж авах (backtrack)
                    path.pop()
                    visited_in_path.remove(neighbor)
        
        # DFS эхлүүлэх
        initial_visited = {start_node}
        dfs_recursive(start_node, [start_node], 0, initial_visited, 0)
        
        if found_paths:
            # Хамгийн богино замыг сонгох
            best_path = min(found_paths, key=lambda x: x['distance'])
            return {
                'path': best_path['path'],
                'distance': best_path['distance'],
                'steps': best_path['steps'],
                'time': time.time() - start_time,
                'visited_nodes': visited_count,
                'paths_found': len(found_paths)
            }
        
        return None  # Зам олдсонгүй

    def dijkstra(self, start_node, end_node):
        """
        Dijkstra's Algorithm - Хамгийн богино зам
        """
        start_time = time.time()
        
        if start_node == end_node:
            return {
                'path': [start_node], 
                'distance': 0, 
                'steps': 1,
                'time': time.time() - start_time,
                'visited_nodes': 1
            }
        
        # Зай болон өмнөх орой хадгалах
        distances = {start_node: 0}
        previous = {}
        visited = set()
        visited_count = 0
        
        # Дэс (Priority Queue)
        pq = [(0, start_node)]  # (distance, node)
        
        while pq:
            current_distance, current_node = heapq.heappop(pq)
            
            if current_node in visited:
                continue
            
            visited.add(current_node)
            visited_count += 1
            
            # Зорилтот орой олдсон
            if current_node == end_node:
                break
            
            # Хөрш оройнуудыг шалгах
            for neighbor, weight, _ in self.graph.get_neighbors(current_node):
                if neighbor not in visited:
                    new_distance = current_distance + weight
                    
                    if neighbor not in distances or new_distance < distances[neighbor]:
                        distances[neighbor] = new_distance
                        previous[neighbor] = current_node
                        heapq.heappush(pq, (new_distance, neighbor))
        
        # Зам сэргээх
        if end_node not in distances:
            return None  # Зам олдсонгүй
        
        path = []
        current = end_node
        while current is not None:
            path.append(current)
            current = previous.get(current)
        path.reverse()
        
        return {
            'path': path,
            'distance': distances[end_node],
            'steps': len(path),
            'time': time.time() - start_time,
            'visited_nodes': visited_count
        }
    
    def compare_algorithms(self, start_lat, start_lon, end_lat, end_lon):
        """
        Гурван алгоритмыг харьцуулах
        """
        print(f"\n🎯 Зам хайж байна: ({start_lat}, {start_lon}) → ({end_lat}, {end_lon})")
        
        # Хамгийн ойр оройнуудыг олох
        start_node = self.find_nearest_node(start_lat, start_lon)
        end_node = self.find_nearest_node(end_lat, end_lon)
        
        if not start_node or not end_node:
            print("❌ Эхлэх эсвэл төгсөх цэг олдсонгүй!")
            return None
        
        print(f"   📍 Эхлэх орой: {start_node} {self.graph.nodes[start_node]}")
        print(f"   🏁 Төгсөх орой: {end_node} {self.graph.nodes[end_node]}")
        
        results = {}
        
        # BFS
        print("\n🔵 BFS (Breadth-First Search) ажиллуулж байна...")
        bfs_result = self.bfs(start_node, end_node)
        if bfs_result:
            results['BFS'] = bfs_result
            print(f"   ✅ Алхам: {bfs_result['steps']}, Зай: {bfs_result['distance']:.0f}м, Хугацаа: {bfs_result['time']:.4f}с")
        else:
            print("   ❌ Зам олдсонгүй")
        
        # DFS (сайжруулсан)
        print("\n🟡 DFS (Depth-First Search) ажиллуулж байна...")
        dfs_result = self.dfs_optimized(start_node, end_node)
        if dfs_result:
            results['DFS'] = dfs_result
            paths_info = f", {dfs_result.get('paths_found', 1)} зам олдсон" if 'paths_found' in dfs_result else ""
            print(f"   ✅ Алхам: {dfs_result['steps']}, Зай: {dfs_result['distance']:.0f}м, Хугацаа: {dfs_result['time']:.4f}с{paths_info}")
        else:
            print("   ❌ Зам олдсонгүй (10 секундын хугацаанд)")
        
        # Dijkstra
        print("\n🟢 Dijkstra ажиллуулж байна...")
        dijkstra_result = self.dijkstra(start_node, end_node)
        if dijkstra_result:
            results['Dijkstra'] = dijkstra_result
            print(f"   ✅ Алхам: {dijkstra_result['steps']}, Зай: {dijkstra_result['distance']:.0f}м, Хугацаа: {dijkstra_result['time']:.4f}с")
        else:
            print("   ❌ Зам олдсонгүй")
        
        return results


# Жишээ ашиглалт
if __name__ == "__main__":
    from graph_builder import build_graph_from_shapefile
    
    # Shapefile файлын зам - өөрийнхөө тохируулна уу
    shapefile_path = r'C:\Users\batkhuu\Downloads\mongolia-251010-free.shp\gis_osm_roads_free_1.shp'
    
    try:
        # Граф үүсгэх
        print("📊 Граф үүсгэж байна...")
        graph = build_graph_from_shapefile(shapefile_path)
        
        # Алгоритм объект үүсгэх
        pathfinder = PathfindingAlgorithms(graph)
        
        # Жишээ координатууд (Улаанбаатарын хотын төв хэсэг)
        test_cases = [
            {
                'name': 'Сүхбаатарын талбай → Зайсангийн толгой',
                'start': (47.9191, 106.9174),  # Сүхбаатарын талбай
                'end': (47.9054, 106.8883)     # Зайсангийн толгой
            },
            {
                'name': 'Их сургууль → Нарантуул зах',
                'start': (47.9167, 106.9050),  # МУИС
                'end': (47.9300, 106.9500)     # Нарантуул зах ойролцоо
            },
            {
                'name': 'Богино зай тест',
                'start': (47.9200, 106.9100),  # Төвийн ойролцоо
                'end': (47.9220, 106.9120)     # Ойролцоо байгаа цэг
            }
        ]
        
        # Тест кейснүүдийг ажиллуулах
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n" + "="*80)
            print(f"ТЕСТ {i}: {test_case['name']}")
            print("="*80)
            
            start_lat, start_lon = test_case['start']
            end_lat, end_lon = test_case['end']
            
            # Алгоритмуудыг харьцуулах
            results = pathfinder.compare_algorithms(start_lat, start_lon, end_lat, end_lon)
            
            if results:
                print("\n📊 ХАРЬЦУУЛАЛТ:")
                print("Алгоритм    | Алхам | Зай(м)   | Хугацаа(с) | Үзсэн орой")
                print("-" * 60)
                for alg_name, result in results.items():
                    print(f"{alg_name:11} | {result['steps']:5} | {result['distance']:8.0f} | {result['time']:10.4f} | {result['visited_nodes']:10}")
                
                # Шилдэг алгоритмыг тодорхойлох
                print(f"\n🏆 ДҮГНЭЛТ:")
                
                # Хамгийн богино зам
                shortest = min(results.items(), key=lambda x: x[1]['distance'])
                print(f"   🥇 Хамгийн богино зам: {shortest[0]} ({shortest[1]['distance']:.0f}м)")
                
                # Хамгийн цөөн алхам
                fewest_steps = min(results.items(), key=lambda x: x[1]['steps'])
                print(f"   👣 Хамгийн цөөн алхам: {fewest_steps[0]} ({fewest_steps[1]['steps']} алхам)")
                
                # Хамгийн хурдан
                fastest = min(results.items(), key=lambda x: x[1]['time'])
                print(f"   ⚡ Хамгийн хурдан: {fastest[0]} ({fastest[1]['time']:.4f}с)")
        
        print(f"\n" + "="*80)
        print("ЕРӨНХИЙ ДҮГНЭЛТ")
        print("="*80)
        print("🎯 Хэрэглээний зөвлөмж:")
        print("   • BFS: Хамгийн цөөн алхамтай зам хэрэгтэй үед")
        print("   • DFS: Боломжит замуудыг судлахад (хязгаартай)")  
        print("   • Dijkstra: Хамгийн богино зам хэрэгтэй үед (ХАМГИЙН ЗӨВ)")
        
    except FileNotFoundError:
        print("❌ Shapefile файл олдсонгүй!")
        print("Файлын замыг шалгана уу:")
        print(f"   {shapefile_path}")
    except Exception as e:
        print(f"❌ Алдаа гарлаа: {e}")
        import traceback
        traceback.print_exc()