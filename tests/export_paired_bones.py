"""Validate the ready-made OBJ exports, metadata and separate limb meshes."""
import csv
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((root / 'export/obj-groups.tsv').open(), delimiter='\t'))
for sex in ('male', 'female'):
    base = root / 'export' / f'standard_blue_{sex}'
    meta = json.loads(base.with_suffix('.json').read_text())
    objects = {}
    vertices = []
    current = None
    faces = 0
    for line in base.with_suffix('.obj').open():
        words = line.split()
        if not words: continue
        if words[0] == 'o':
            assert words[1] not in objects
            current = objects[words[1]] = {'start': len(vertices), 'vertices': 0, 'faces': 0}
        elif words[0] == 'g':
            assert words[1] in objects and objects[words[1]] is current
        elif words[0] == 'v':
            p = tuple(map(float, words[1:4])); assert all(map(math.isfinite, p))
            vertices.append(p); current['vertices'] += 1
        elif words[0] == 'f':
            ids = [int(x.split('/')[0]) for x in words[1:]]
            assert len(ids) == 3 and all(current['start'] < i <= len(vertices) for i in ids)
            current['faces'] += 1; faces += 1
    assert (len(objects), len(vertices), faces) == (meta['objects'], meta['vertices'], meta['triangles'])
    for axis in range(3):
        assert abs(min(p[axis] for p in vertices) - meta['mesh_bounds_m']['min'][axis]) < 1e-10
        assert abs(max(p[axis] for p in vertices) - meta['mesh_bounds_m']['max'][axis]) < 1e-10
    expected = {row['OBJ_o_object']: row for row in rows if row['sex'] == sex}
    assert set(expected) == set(objects)
    for side in ('L', 'R'):
        for name in ('Radius', 'Ulna', 'Tibia', 'Fibula'):
            key = f'{name}_{side}'
            assert objects[key]['vertices'] > 100 and objects[key]['faces'] > 100
            assert expected[key]['geometry_represented'] == key
print('Exported paired bones, OBJ indices, metadata and group manifest: PASS')
