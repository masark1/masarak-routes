import sys, json, shapefile
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
r = shapefile.Reader('ne_10m_admin_0_countries.shp')
want = set(sys.argv[1].split())
gs = [shape(r.shape(i).__geo_interface__) for i, rec in enumerate(r.records()) if rec['ADM0_A3'] in want]
u = unary_union(gs).buffer(0.08).simplify(0.02)
json.dump({"type": "Feature", "properties": {}, "geometry": mapping(u)}, open('region.geojson', 'w'))
