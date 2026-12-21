import osmium, sys
KEEP = {'place','amenity','shop','tourism','leisure','healthcare','office','aeroway','railway','historic','building'}
class H(osmium.SimpleHandler):
    def __init__(s, out): super().__init__(); s.o = out; s.n = 0
    GEN = {'fuel':'محطة وقود','place_of_worship':'مسجد','hospital':'مستشفى','clinic':'مستوصف','pharmacy':'صيدلية','atm':'صراف آلي','bank':'بنك','restaurant':'مطعم','cafe':'مقهى','fast_food':'مطعم وجبات سريعة','parking':'مواقف','supermarket':'سوبرماركت','car_repair':'ورشة سيارات','car_wash':'مغسلة سيارات'}
    def emit(s, tags, lat, lon):
        ar = tags.get('name:ar') or tags.get('name'); en = tags.get('name:en') or ''
        if not ar:
            v = tags.get('amenity') or tags.get('shop')
            if v not in s.GEN: return
            if v == 'place_of_worship' and tags.get('religion') not in (None, 'muslim'): return
            ar = s.GEN[v]
        kind = ''
        for k in ('place','amenity','shop','tourism','leisure','healthcare','office','aeroway','historic','railway','highway','building'):
            if k in tags: kind = k + '=' + tags[k]; break
        if kind.startswith('building=') and not tags.get('name'): return
        s.o.write('%s\t%s\t%.5f\t%.5f\t%s\n' % (ar.replace('\t',' ').replace('\n',' '), en.replace('\t',' ').replace('\n',' '), lat, lon, kind)); s.n += 1
    def node(s, n):
        t = n.tags
        if 'name' not in t and 'name:ar' not in t and (t.get('amenity') or t.get('shop')) not in s.GEN: return
        if any(k in t for k in KEEP): s.emit(t, n.location.lat, n.location.lon)
    def way(s, w):
        t = w.tags
        if 'name' not in t and 'name:ar' not in t and (t.get('amenity') or t.get('shop')) not in s.GEN: return
        hw = t.get('highway')
        if not (any(k in t for k in KEEP) or hw in ('motorway','trunk','primary','secondary','tertiary','residential','unclassified')): return
        try:
            nodes = w.nodes; m = nodes[len(nodes)//2]
            if m.location.valid(): s.emit(t, m.location.lat, m.location.lon)
        except Exception: pass
out = open(sys.argv[2], 'w', encoding='utf-8')
h = H(out); h.apply_file(sys.argv[1], locations=True, idx='flex_mem')
out.close(); print('rows', h.n)
