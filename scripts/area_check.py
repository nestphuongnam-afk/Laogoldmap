import json,sys,statistics
from shapely.geometry import shape
from pyproj import Geod
g=Geod(ellps='WGS84')
d=json.load(open(sys.argv[1]))
rows=[]
for f in d['features']:
    p=f['properties']
    if not f.get('geometry'): continue
    a=abs(g.geometry_area_perimeter(shape(f['geometry']))[0])/1e6
    rows.append((p['OBJECTID'],a,p.get('Area_ha'),p.get('Km2'),p.get('HA')))
r=[x[2]/x[1] for x in rows if x[2]]
print('n',len(rows),'median Area_ha/km2geo',statistics.median(r),'min',min(r),'max',max(r))
print('sum geo km2',sum(x[1] for x in rows),'sum Area_ha',sum(x[2] or 0 for x in rows))
bad=[x for x in rows if x[2] and abs(x[2]/x[1]-1)>0.1]; print('lech>10%',len(bad),bad[:5])
