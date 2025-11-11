from flask import Flask, request, jsonify
from flask_cors import CORS
from graph_builder import build_graph_from_shapefile
from algorithms import PathfindingAlgorithms
import traceback

app = Flask(__name__)
CORS(app)  # Frontend-тэй холбогдохын тулд

# Global болгон граф болон алгоритм объектуудыг хадгална
graph = None
pathfinder = None

def initialize_system():
    """
    Систем эхлүүлэх - граф үүсгэх
    """
    global graph, pathfinder
    
    try:
        shapefile_path = r'C:\Users\batkhuu\Downloads\mongolia-251010-free.shp\gis_osm_roads_free_1.shp'
        print("🔄 Систем эхлүүлж байна...")
        
        graph = build_graph_from_shapefile(shapefile_path)
        pathfinder = PathfindingAlgorithms(graph)
        
        print("✅ Систем бэлэн боллоо!")
        return True
        
    except Exception as e:
        print(f"❌ Систем эхлүүлэхэд алдаа: {e}")
        return False

@app.route('/api/health', methods=['GET'])
def health_check():
    """
    API эрүүл мэнд шалгах
    """
    return jsonify({
        'status': 'healthy',
        'nodes': graph.get_node_count() if graph else 0,
        'edges': graph.get_edge_count() if graph else 0
    })

@app.route('/api/find-path', methods=['POST'])
def find_path():
    """
    Зам олох API endpoint
    """
    try:
        if not graph or not pathfinder:
            return jsonify({'error': 'Систем эхлээгүй байна'}), 500
        
        data = request.get_json()
        
        # Шаардлагатай параметрүүдийг шалгах
        required_fields = ['start_lat', 'start_lon', 'end_lat', 'end_lon', 'algorithm']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} параметр дутуу'}), 400
        
        start_lat = float(data['start_lat'])
        start_lon = float(data['start_lon'])
        end_lat = float(data['end_lat'])
        end_lon = float(data['end_lon'])
        algorithm = data['algorithm'].upper()
        
        # Хамгийн ойр оройнуудыг олох
        start_node = pathfinder.find_nearest_node(start_lat, start_lon)
        end_node = pathfinder.find_nearest_node(end_lat, end_lon)
        
        if not start_node or not end_node:
            return jsonify({'error': 'Эхлэх эсвэл төгсөх цэг олдсонгүй'}), 404
        
        # Алгоритмын дагуу зам олох
        result = None
        if algorithm == 'BFS':
            result = pathfinder.bfs(start_node, end_node)
        elif algorithm == 'DFS':
            result = pathfinder.dfs_optimized(start_node, end_node)
        elif algorithm == 'DIJKSTRA':
            result = pathfinder.dijkstra(start_node, end_node)
        else:
            return jsonify({'error': 'Буруу алгоритм: BFS, DFS, DIJKSTRA аль нэгийг сонгоно уу'}), 400
        
        if not result:
            return jsonify({'error': 'Зам олдсонгүй'}), 404
        
        # Замын координатуудыг авах
        path_coordinates = []
        for node_id in result['path']:
            lat, lon = graph.nodes[node_id]
            path_coordinates.append([lat, lon])
        
        return jsonify({
            'success': True,
            'algorithm': algorithm,
            'path': path_coordinates,
            'distance': round(result['distance'], 2),
            'steps': result['steps'],
            'time': round(result['time'], 4),
            'visited_nodes': result['visited_nodes'],
            'start_node': start_node,
            'end_node': end_node
        })
        
    except Exception as e:
        print(f"API алдаа: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Серверийн алдаа: {str(e)}'}), 500

@app.route('/api/compare-algorithms', methods=['POST'])
def compare_algorithms():
    """
    Алгоритмуудыг харьцуулах API
    """
    try:
        if not graph or not pathfinder:
            return jsonify({'error': 'Систем эхлээгүй байна'}), 500
        
        data = request.get_json()
        
        required_fields = ['start_lat', 'start_lon', 'end_lat', 'end_lon']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} параметр дутуу'}), 400
        
        start_lat = float(data['start_lat'])
        start_lon = float(data['start_lon'])
        end_lat = float(data['end_lat'])
        end_lon = float(data['end_lon'])
        
        # Алгоритмуудыг харьцуулах
        results = pathfinder.compare_algorithms(start_lat, start_lon, end_lat, end_lon)
        
        if not results:
            return jsonify({'error': 'Ямар ч алгоритм зам олж чадсангүй'}), 404
        
        # Үр дүнг боловсруулах
        comparison_data = {}
        for alg_name, result in results.items():
            # Замын координатуудыг авах
            path_coordinates = []
            for node_id in result['path']:
                lat, lon = graph.nodes[node_id]
                path_coordinates.append([lat, lon])
            
            comparison_data[alg_name] = {
                'path': path_coordinates,
                'distance': round(result['distance'], 2),
                'steps': result['steps'],
                'time': round(result['time'], 4),
                'visited_nodes': result['visited_nodes']
            }
        
        return jsonify({
            'success': True,
            'results': comparison_data
        })
        
    except Exception as e:
        print(f"Харьцуулах API алдаа: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Серверийн алдаа: {str(e)}'}), 500

if __name__ == '__main__':
    if initialize_system():
        print("🚀 Flask server эхэлж байна...")
        print("📡 API endpoints:")
        print("   GET  /api/health - Систем шалгах")
        print("   POST /api/find-path - Зам олох") 
        print("   POST /api/compare-algorithms - Алгоритм харьцуулах")
        print("🌐 Холбоос: http://localhost:5000")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("❌ Систем эхлүүлж чадсангүй!")