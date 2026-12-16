"""Gera o site leve e offline (PWA) a partir de src/ e data/.

Saída:
  index.html            casca do app com roteiro, textos e resumo dos trajetos embutidos (~200 KB)
  assets/               fotos em arquivos (miniatura + grande), trajetos completos, mapa
                        simplificado e bibliotecas do mapa, carregados só quando usados
  manifest.webmanifest  instalação na tela inicial
  sw.js                 service worker: funciona offline depois da primeira visita

Os nomes dos arquivos levam o hash do conteúdo, então o cache do celular nunca serve
uma versão velha. Pillow é opcional: sem ele, as fotos são copiadas sem redimensionar.
"""
from pathlib import Path
import base64
import hashlib
import io
import json
import shutil

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
read_json = lambda name: json.loads((ROOT / name).read_text('utf-8'))

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = None


def h8(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:8]


def put(name: str, data: bytes) -> str:
    """Grava assets/<nome>-<hash>.<ext> e devolve o caminho relativo."""
    stem, ext = name.rsplit('.', 1)
    rel = f'assets/{stem}-{h8(data)}.{ext}'
    (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / rel).write_bytes(data)
    return rel


def jpeg(raw: bytes, width: int, quality: int) -> bytes:
    if Image is None:
        return raw
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, 'JPEG', quality=quality, progressive=True)
    data = out.getvalue()
    return data if len(data) < len(raw) else raw


def decode(src: str) -> bytes:
    return base64.b64decode(src.split(',', 1)[1], validate=True)


def icons():
    if Image is None:
        return
    for size in (180, 192, 512):
        im = Image.new('RGB', (size, size), '#235c4f')
        d = ImageDraw.Draw(im)
        s = size / 512
        d.ellipse([196 * s, 120 * s, 316 * s, 240 * s], fill='#e9c784')
        d.polygon([(0, 340 * s), (150 * s, 290 * s), (300 * s, 330 * s), (512 * s, 270 * s), (512 * s, 512 * s), (0, 512 * s)], fill='#d9b97a')
        d.polygon([(0, 410 * s), (200 * s, 370 * s), (380 * s, 405 * s), (512 * s, 380 * s), (512 * s, 512 * s), (0, 512 * s)], fill='#b98f4c')
        out = io.BytesIO()
        im.save(out, 'PNG')
        (ASSETS / f'icon-{size}.png').write_bytes(out.getvalue())


def build():
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    ASSETS.mkdir()
    data = read_json('data/itinerary.json')
    routes = read_json('data/routes.json')
    extras = read_json('src/content/extras.json')

    photos = {}
    for key, p in read_json('data/photos.json').items():
        raw = decode(p['src'])
        meta = {k: v for k, v in p.items() if k not in ('src', 'url')}
        meta['thumb'] = put(f'p/{key}-t.jpg', jpeg(raw, 240, 72))
        meta['full'] = put(f'p/{key}.jpg', jpeg(raw, 1400, 80))
        photos[key] = meta
    media = {}
    for key, m in read_json('data/hero.json').items():
        meta = {k: v for k, v in m.items() if k != 'src'}
        meta['full'] = put(f'p/hero-{key}.jpg', jpeg(decode(m['src']), 1400, 78))
        media[key] = meta

    legs = {}
    for day, items in routes.items():
        legs[day] = [{
            'a': l['a'], 'b': l['b'], 'profile': l['profile'],
            'distance': round(l['distance']), 'duration': round(l['duration']),
            'ferries': len(l.get('ferries') or []),
        } for l in items]

    assets = {
        'routes': put('routes.json', json.dumps(routes, ensure_ascii=False, separators=(',', ':')).encode()),
        'maps': put('maps.json', (ROOT / 'data/maps.json').read_bytes()),
        'd3': put('d3.min.js', (ROOT / 'vendor/d3.min.js').read_bytes()),
        'maplibre': put('maplibre-gl.js', (ROOT / 'vendor/maplibre-gl.js').read_bytes()),
        'maplibreCss': put('maplibre-gl.css', (ROOT / 'vendor/maplibre-gl.css').read_bytes()),
    }
    trip = {'data': data, 'legs': legs, 'photos': photos, 'media': media, 'assets': assets,
            'tasks': extras['tasks'], 'sourcesNote': extras['sourcesNote']}
    trip_json = json.dumps(trip, ensure_ascii=False, separators=(',', ':'))
    version = h8((trip_json + ''.join((ROOT / f).read_text('utf-8') for f in
                  ('src/app.js', 'src/app.css', 'src/index.template.html', 'src/sw.template.js'))).encode())
    trip['version'] = version
    trip_json = json.dumps(trip, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

    parts = {
        '__CSS__': (ROOT / 'src/app.css').read_text('utf-8'),
        '__CUIDADOS__': (ROOT / 'src/content/cuidados.html').read_text('utf-8'),
        '__HOTELS__': (ROOT / 'src/content/hotels.html').read_text('utf-8'),
        '__RAMADAN__': (ROOT / 'src/content/ramadan.html').read_text('utf-8'),
        '__REVIEW__': (ROOT / 'src/content/review.html').read_text('utf-8'),
        '__FASES__': (ROOT / 'src/content/fases.html').read_text('utf-8'),
        '__TRIP__': trip_json,
        '__APP__': (ROOT / 'src/app.js').read_text('utf-8'),
    }
    html = (ROOT / 'src/index.template.html').read_text('utf-8')
    for token, value in parts.items():
        if html.count(token) != 1:
            raise ValueError(f'Ponto de inserção ausente ou duplicado: {token}')
        html = html.replace(token, value)
    (ROOT / 'index.html').write_text(html, 'utf-8')

    icons()
    manifest = {
        'name': 'Dubai & Hanói · fevereiro de 2027', 'short_name': 'Dubai & Hanói',
        'start_url': './#hoje', 'scope': './', 'display': 'standalone', 'lang': 'pt-BR',
        'background_color': '#f7f5ef', 'theme_color': '#235c4f',
        'icons': [{'src': f'assets/icon-{s}.png', 'sizes': f'{s}x{s}', 'type': 'image/png', 'purpose': 'any maskable'} for s in (192, 512)],
    }
    (ROOT / 'manifest.webmanifest').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), 'utf-8')

    precache = ['./', 'index.html', 'manifest.webmanifest', 'assets/icon-192.png', 'assets/icon-180.png']
    precache += [p['thumb'] for p in photos.values()]
    sw = (ROOT / 'src/sw.template.js').read_text('utf-8')
    sw = sw.replace('__VERSION__', version).replace('__PRECACHE__', json.dumps(precache))
    (ROOT / 'sw.js').write_text(sw, 'utf-8')

    size = lambda p: sum(f.stat().st_size for f in p.rglob('*') if f.is_file())
    print(f'Built index.html ({len(html.encode()):,} bytes), assets/ ({size(ASSETS):,} bytes), version {version}'
          + ('' if Image else ' — Pillow ausente: fotos copiadas sem redimensionar'))


if __name__ == '__main__':
    build()
