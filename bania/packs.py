"""Модели, текстуры и гости для 3D. Общие для макета и сайта: build.py и site.py берут их отсюда."""
import base64, gzip, json, pathlib
import numpy as np
D = pathlib.Path(__file__).resolve().parent / '3d'
b64 = lambda b: base64.b64encode(b).decode()
gz = lambda b: b64(gzip.compress(b, 9, mtime=0))


def squeeze(b, nv):
    """Без потерь: разница соседних вершин, байты по столбцам. После gzip модель вдвое легче, обратно собирает flat() в view3d.js."""
    out, w = b'', 4 if nv > 65535 else 2
    for part in (np.frombuffer(b[:nv * 20], '<u2').reshape(nv, 10), np.frombuffer(b[nv * 20:], f'<u{w}').reshape(-1, 1)):
        d = part.copy(); d[1:] -= part[:-1]
        out += d.view(np.uint8).reshape(len(part), -1).T.tobytes()
    return out


def models():
    pack = lambda j, b: {'j': {**j, 'z': 1}, 'bin': gz(squeeze(b, j['nv']))}
    o = {'tex': {p.stem: b64(p.read_bytes()) for p in sorted((D / 't').glob('*.webp'))},
         'people': {'list': [pack(i['j'], base64.b64decode(i['bin'])) for i in json.loads((D / 'people.json').read_text())['list']]}}
    for p in sorted(D.glob('*_*.bin')):
        o[p.stem] = {**pack(json.loads((D / f'{p.stem}.json').read_text()), p.read_bytes()), 'lm': b64((D / f'{p.stem}_lm.webp').read_bytes()), 'env': b64((D / f'{p.stem}_env.webp').read_bytes())}
    return o
