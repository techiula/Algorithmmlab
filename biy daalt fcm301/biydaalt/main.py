import geopandas as gpd
import os

# Эхлээд файл байгаа эсэхийг шалгая
# Файлын замыг өөрийн олсон замаар солино уу
shapefile_path = r'C:\Users\batkhuu\Downloads\mongolia-251010-free.shp\gis_osm_roads_free_1.shp'

print(f"Файлын зам: {shapefile_path}")
print(f"Файл байгаа эсэх: {os.path.exists(shapefile_path)}")

# Хэрэв файл байхгүй бол, Downloads хавтас дахь бүх .shp файлуудыг харуулах
if not os.path.exists(shapefile_path):
    print("\n⚠️ Файл олдсонгүй! Downloads хавтас дахь .shp файлууд:")
    downloads_path = r'C:\Users\batkhuu\Downloads'
    
    for root, dirs, files in os.walk(downloads_path):
        for file in files:
            if file.endswith('.shp'):
                full_path = os.path.join(root, file)
                print(f"  📁 {full_path}")
    
    print("\n☝️ Дээрх жагсаалтаас 'gis_osm_roads_free_1.shp' файлаа олоод замыг код дээр солино уу!")
else:
    try:
        # GeoDataFrame-д уншиж авах
        gdf_roads = gpd.read_file(shapefile_path)

        # Эхний 5 мөрийг хэвлэх
        print("\nGeoDataFrame-ийн эхний 5 мөр:")
        print(gdf_roads.head())

        # Нийт хэчнээн зам байгааг хэвлэх
        print(f"\nНийт замын тоо: {len(gdf_roads)}")

        # Багануудын нэрсийг хэвлэх
        print("\nБоломжит баганууд:")
        print(gdf_roads.columns)

    except Exception as e:
        print(f"Файл уншихад алдаа гарлаа: {e}")