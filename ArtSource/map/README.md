# 지도 만들기

유럽 지도 파일 세 개(`Resources/Voyage/Map/height, coast, biome.bytes`)와 항구 목록을 만드는 파이썬 코드다. 게임을 실행하는 데는 필요 없다.

1. [Natural Earth](https://www.naturalearthdata.com) 1:10m의 land, minor_islands, lakes, rivers_lake_centerlines, rivers_europe와 [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) terrarium z7 조각을 받아 환경 변수 `VSCRATCH`가 가리키는 폴더의 `dl/ne`, `dl/terrarium`에 푼다.
2. `pip install --target %VSCRATCH%/pylib numpy scipy shapely pyshp pillow matplotlib`
3. 차례로 실행한다: `p1_ports` → `m1_elev` → `m2_land` → `m3_sdf` → `m4_channels` → `m5_ports` → `m6_sites` → `m7_height` → `p2_data`

지도는 메르카토르 도법이고 한 변이 87.9km다. 북위 45도에서 실제의 약 70분의 1이다. 항구와 해협 자리는 `ports_table.py`와 `m4_channels.py`에서 고친다.
