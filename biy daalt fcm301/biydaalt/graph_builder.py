import geopandas as gpd
from shapely.geometry import Point, LineString
import math
from collections import defaultdict
import time

class Graph:
    """
    Граф бүтэц - NetworkX ашиглахгүйгээр өөрсдөө хийнэ
    """
    def __init__(self):
        self.nodes = {}  # {node_id: (lat, lon)}
        self.edges = defaultdict(list)  # {from_node: [(to_node, weight, edge_data)]}
        self.node_counter = 0
        
    def add_node(self, coord):
        """
        Орой нэмэх. Хэрэв аль хэдийн байвал ID-г буцаана
        """
        coord_tuple = (round(coord[0], 6), round(coord[1], 6))
        
        # Аль хэдийн байгаа эсэхийг шалгах
        for node_id, node_coord in self.nodes.items():
            if node_coord == coord_tuple:
                return node_id
        
        # Шинэ орой нэмэх
        node_id = self.node_counter
        self.nodes[node_id] = coord_tuple
        self.node_counter += 1
        return node_id
    
    def add_edge(self, from_node, to_node, weight, edge_data=None):
        """
        Ирмэг нэмэх
        """
        self.edges[from_node].append((to_node, weight, edge_data))
    
    def get_neighbors(self, node_id):
        """
        Тухайн оройтой холбогдсон бусад оройнуудыг авах
        """
        return self.edges.get(node_id, [])
    
    def get_node_count(self):
        return len(self.nodes)
    
    def get_edge_count(self):
        return sum(len(neighbors) for neighbors in self.edges.values())


def haversine_distance(coord1, coord2):
    """
    Дэлхийн бөмбөрцөг дээр 2 цэгийн хоорондох зайг тооцоолох (метрээр)
    Haversine томъёо ашиглана
    """
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    
    # Радиан руу хөрвүүлэх
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine томъёо
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Дэлхийн радиус (метрээр)
    r = 6371000
    
    return c * r


def build_graph_from_shapefile(shapefile_path, filter_ulaanbaatar=True):
    """
    Shapefile-аас граф үүсгэх
    """
    print("📊 Shapefile уншиж байна...")
    start_time = time.time()
    
    gdf = gpd.read_file(shapefile_path)
    
    # Улаанбаатарын хил (ойролцоогоор)
    if filter_ulaanbaatar:
        ulaanbaatar_bounds = {
            'lat_min': 47.8,
            'lat_max': 48.0,
            'lon_min': 106.7,
            'lon_max': 107.2
        }
        
        print(f"🏙️ Улаанбаатар хотын замуудыг шүүж байна...")
        gdf = gdf.cx[
            ulaanbaatar_bounds['lon_min']:ulaanbaatar_bounds['lon_max'],
            ulaanbaatar_bounds['lat_min']:ulaanbaatar_bounds['lat_max']
        ]
    
    print(f"✅ {len(gdf)} зам олдлоо")
    
    graph = Graph()
    
    print("🔨 Граф үүсгэж байна...")
    processed_roads = 0
    
    for idx, row in gdf.iterrows():
        geometry = row['geometry']
        
        # LineString эсэхийг шалгах
        if not isinstance(geometry, LineString):
            continue
        
        # Замын мэдээлэл
        road_data = {
            'fclass': row.get('fclass', 'unknown'),
            'name': row.get('name', ''),
            'oneway': row.get('oneway', 'no')
        }
        
        # Автомашинд тохирох замуудыг сонгох
        allowed_road_types = [
            'motorway', 'trunk', 'primary', 'secondary', 
            'tertiary', 'residential', 'living_street', 'unclassified'
        ]
        
        if road_data['fclass'] not in allowed_road_types:
            continue
        
        # Замын координатууд
        coords = list(geometry.coords)
        
        if len(coords) < 2:
            continue
        
        # Замын бүх цэгүүдийг оройнууд болгон нэмэх
        node_ids = []
        for coord in coords:
            # Shapefile дээр (lon, lat) байдлаар хадгалагдсан байна
            node_id = graph.add_node((coord[1], coord[0]))  # (lat, lon) болгох
            node_ids.append(node_id)
        
        # Ирмэгүүдийг нэмэх
        for i in range(len(node_ids) - 1):
            from_node = node_ids[i]
            to_node = node_ids[i + 1]
            
            # Замын уртыг тооцоолох
            coord1 = graph.nodes[from_node]
            coord2 = graph.nodes[to_node]
            distance = haversine_distance(coord1, coord2)
            
            # Урагш чиглэл
            graph.add_edge(from_node, to_node, distance, road_data)
            
            # Хэрэв нэг чиглэлийн зам биш бол урвуу чиглэл нэмэх
            if road_data['oneway'] != 'yes':
                graph.add_edge(to_node, from_node, distance, road_data)
        
        processed_roads += 1
        
        if processed_roads % 1000 == 0:
            print(f"  ⏳ {processed_roads} зам боловсруулсан...")
    
    end_time = time.time()
    
    print(f"\n✅ Граф амжилттай үүслээ!")
    print(f"   📍 Оройнууд: {graph.get_node_count()}")
    print(f"   🛣️  Ирмэгүүд: {graph.get_edge_count()}")
    print(f"   ⏱️  Хугацаа: {end_time - start_time:.2f} секунд")
    
    return graph


# Жишээ ашиглалт
if __name__ == "__main__":
    shapefile_path = r'C:\Users\batkhuu\Downloads\mongolia-251010-free.shp\gis_osm_roads_free_1.shp'
    
    try:
        graph = build_graph_from_shapefile(shapefile_path)
        
        # Жишээ: Эхний 5 оройг харуулах
        print("\n📋 Эхний 5 орой:")
        for node_id in list(graph.nodes.keys())[:5]:
            coord = graph.nodes[node_id]
            neighbors = graph.get_neighbors(node_id)
            print(f"  Орой {node_id}: {coord}, Хөршүүд: {len(neighbors)}")
            
    except Exception as e:
        print(f"❌ Алдаа гарлаа: {e}")