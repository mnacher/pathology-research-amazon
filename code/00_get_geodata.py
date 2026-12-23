"""Download the Natural Earth layers used for the map (public domain) into data/geo/."""
import urllib.request
from config import GEO
GEO.mkdir(parents=True, exist_ok=True)
BASE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
for f in ['ne_10m_admin_1_states_provinces.geojson', 'ne_50m_admin_0_countries.geojson']:
    print('downloading', f); urllib.request.urlretrieve(BASE + f, GEO / f)
