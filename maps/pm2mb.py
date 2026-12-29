import sys, json, sqlite3, hashlib, os
from pmtiles.reader import Reader, MmapSource, all_tiles
src, dst, name = sys.argv[1], sys.argv[2], sys.argv[3]
r = Reader(MmapSource(open(src, 'rb'))); h = r.header(); meta = r.metadata()
db = sqlite3.connect(dst)
db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; CREATE TABLE metadata (name TEXT, value TEXT); CREATE TABLE map (zoom_level INTEGER, tile_column INTEGER, tile_row INTEGER, tile_id INTEGER); CREATE TABLE images (tile_id INTEGER PRIMARY KEY, tile_data BLOB);")
seen = {}; bm = []; bi = []
for (z, x, y), data in all_tiles(r.get_bytes):
    k = hashlib.md5(data).digest(); t = seen.get(k)
    if t is None:
        t = len(seen) + 1; seen[k] = t; bi.append((t, sqlite3.Binary(data)))
    bm.append((z, x, (1 << z) - 1 - y, t))
    if len(bm) >= 20000:
        db.executemany("INSERT INTO images VALUES (?,?)", bi); db.executemany("INSERT INTO map VALUES (?,?,?,?)", bm); bm, bi = [], []
db.executemany("INSERT INTO images VALUES (?,?)", bi); db.executemany("INSERT INTO map VALUES (?,?,?,?)", bm)
db.executescript("CREATE UNIQUE INDEX map_index ON map (zoom_level, tile_column, tile_row); CREATE VIEW tiles AS SELECT map.zoom_level AS zoom_level, map.tile_column AS tile_column, map.tile_row AS tile_row, images.tile_data AS tile_data FROM map JOIN images ON images.tile_id = map.tile_id;")
b = [h['min_lon_e7'] / 1e7, h['min_lat_e7'] / 1e7, h['max_lon_e7'] / 1e7, h['max_lat_e7'] / 1e7]
md = {'name': name, 'format': 'pbf', 'type': 'baselayer', 'version': '1', 'minzoom': str(h['min_zoom']), 'maxzoom': str(h['max_zoom']),
      'bounds': ','.join('%.6f' % v for v in b), 'center': '%.6f,%.6f,6' % ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2),
      'attribution': meta.get('attribution', ''), 'json': json.dumps({'vector_layers': meta.get('vector_layers', [])})}
db.executemany("INSERT INTO metadata VALUES (?,?)", list(md.items())); db.commit(); db.execute("VACUUM"); db.close()
print(dst, os.path.getsize(dst))
