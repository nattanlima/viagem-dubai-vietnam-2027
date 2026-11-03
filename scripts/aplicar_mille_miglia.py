"""Inclui o Mille Miglia Gallery & Café (café-galeria da Ferrari) em 21/02.

Decisão de 03/11/2026: parada de 1h na ida do hotel para Madinat, que fica no
mesmo eixo da Sheikh Zayed Road. Nenhum passeio sai do roteiro; Madinat passa
a 17h00–19h15 e o Pai Thai segue às 19h30.

Pré-requisito: scripts/aplicar_acoustic_dia14.py já aplicado (é ele que leva
Madinat + Pai Thai para 21/02).

Uso: python scripts/aplicar_mille_miglia.py            (precisa de internet para as rotas)
     python scripts/aplicar_mille_miglia.py --offline  (só dados e textos; teste local)
"""
import base64, glob, io, json, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = '2026-11-03'
OFFLINE = '--offline' in sys.argv
OSRM = 'https://routing.openstreetmap.de/routed-{p}/route/v1/{p}/{a};{b}?overview=full&geometries=geojson&steps=true&generate_hints=false'
SOURCE = 'https://www.mmgallery.ae/'


def load(name):
    return json.loads((ROOT / name).read_text('utf-8'))


def dump(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), 'utf-8')


def replace_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f'[{label}] esperava 1 ocorrência, achei {n}: {old[:80]!r}')
    return text.replace(old, new)


data = load('data/itinerary.json')
items = data['items']
days = {d['n']: d for d in data['days']}
if not items['base']['name'].startswith('Acoustic') or 'madinat' not in {e['id'] for e in days[21]['events']}:
    raise SystemExit('Rode antes: python scripts/aplicar_acoustic_dia14.py')
APPLIED = 'millemiglia' in items

# ---------------------------------------------------------------- itinerário
if not APPLIED:
    items['millemiglia'] = {
        'id': 'millemiglia',
        'name': 'Mille Miglia Gallery & Café',
        'source': SOURCE,
        'extraSource': 'https://curlytales.com/plan-your-next-coffee-date-at-dubais-mille-miglia-gallery-cafe-home-to-a-real-ferrari-f1-car/',
        'why': 'Café-galeria independente dedicado à Ferrari em Al Quoz: F1 da Scuderia exposto, pit wall autografado por Leclerc e Sainz, carros clássicos e memorabilia à venda. 4,7 no Google com 410 avaliações (consulta 03/11/2026). Fica no caminho entre Downtown e Madinat.',
        'hours': 'Google Maps: todos os dias, 10h–20h (consulta 03/11/2026). Matérias de 2024 citavam até 21h. Horário do Ramadã não divulgado.',
        'price': 'Sem ingresso informado; consumo pago à parte. Avaliações citam preços um pouco acima da média.',
        'book': 'Sem reserva. Confirmar o horário do Ramadã pelo telefone +971 52 646 3745.',
        'tip': 'Não é loja oficial da Ferrari. Fica numa via de serviço da Sheikh Zayed Road (Al Shafar Investment Bldg, Al Quoz Industrial 1); passar ao motorista o pino do Google Maps. Quase tudo exposto está à venda.',
        'query': 'Mille Miglia Gallery and Cafe Al Quoz Dubai',
        'kind': 'Café',
        'status': 'Reconfirmar 2027',
        'cost': None,
        'currency': None,
        'xy': [55.228319, 25.1521857],
        'geo': 'https://www.google.com/maps/search/?api=1&query=Mille+Miglia+Gallery+and+Cafe+Dubai&query_place_id=ChIJSwpMbB5pXz4RojNul009SRE',
        'checked': TODAY,
        'alerts': [
            {'title': 'Horário no Ramadã', 'text': 'A viagem cai no Ramadã. Confirmar se o café abre às 15h45 de 21/02. Se não abrir à tarde, mover para as 10h de 22/02, também no caminho da Marina.'},
        ],
    }

    d21 = days[21]
    d21.update({
        'title': 'Volta a Dubai, café Ferrari e noite em Madinat',
        'intro': 'EK395 pousa às 05h. Dormir até a tarde; na ida para Madinat, café no Mille Miglia, e jantar no Pai Thai.',
        'events': [
            {'time': '05:00', 'id': 'dxb', 'duration': '1h–2h', 'note': ''},
            {'time': '07:00 aprox.', 'id': 'rove', 'duration': 'descanso', 'note': 'Acesso ao quarto somente com entrada cedo garantida ou diária 20→21. Sair por volta de 15h30.'},
            {'time': '15:45–16:45', 'id': 'millemiglia', 'duration': 'café e galeria (1h)', 'note': 'Parada na ida para Madinat, sem reserva: 15–20min de carro desde o hotel pela Sheikh Zayed Road. F1 da Ferrari, pit wall autografado e carros clássicos. Horário do Ramadã a confirmar.'},
            {'time': '17:00–19:15', 'id': 'madinat', 'duration': 'passeio com pausas', 'note': 'Cerca de 15min de carro desde o Mille Miglia. Caminhar pelos canais com pausas; pôr do sol por volta de 18h20, com o Burj Al Arab ao fundo. Ficar na região do jantar. Veio do dia 14.'},
            {'time': '19:30–21:30', 'id': 'pai', 'duration': 'jantar de 2h', 'note': 'Mesa a confirmar. Verificar funcionamento no Ramadã. Veio do dia 14.'},
            {'time': '22:15', 'id': 'rove', 'duration': 'descanso', 'note': 'Volta de carro ao hotel.'},
        ],
        'route': [
            {'id': 'dxb', 'profile': 'start', 'mode': 'Início'},
            {'id': 'rove', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'millemiglia', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'madinat', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'pai', 'profile': 'foot', 'mode': 'A pé'},
            {'id': 'rove', 'profile': 'car', 'mode': 'Carro / táxi'},
        ],
        'tips': [
            'Não programar nada antes do meio da tarde depois do voo noturno.',
            'Confirmar entrada cedo antes de pagar tarifa; recepção 24h não significa quarto disponível.',
            'Mille Miglia fica no eixo hotel → Madinat: o desvio é de poucos minutos. Se o Ramadã mudar o horário, a parada vai para as 10h de 22/02, na ida para a Marina.',
            'Se o cansaço pesar, encurtar o café ou Madinat e manter o jantar; Madinat → Pai Thai é a pé.',
            'Dubai Mall e Thiptara continuam nos dias 12 e 24.',
        ],
        'warning': 'Rove só garante check-in padrão às 16h. Madinat e Pai Thai vieram do dia 14. Mille Miglia: confirmar horário do Ramadã antes de sair do hotel.',
    })

    data['revision'] = 'Mille Miglia (café-galeria da Ferrari) na ida para Madinat em 21/02 · 03/11/2026'
    data['updatedAt'] = TODAY
    dump('data/itinerary.json', data)

    # ---------------------------------------------------------- textos do site
    p = ROOT / 'src/presentation.template'
    t = p.read_text('utf-8')
    t = replace_once(t, '<p>Madinat na noite de chegada, Marina/JBR e parques. Burj Khalifa no dia 24; voo de volta na manhã de 25/02.</p>',
                     '<p>Café da Ferrari no Mille Miglia e Madinat na noite de chegada, Marina/JBR e parques. Burj Khalifa no dia 24; voo de volta na manhã de 25/02.</p>', 'overview 21-24')
    t = replace_once(t, 'Roteiro atualizado em 06/10/2026', 'Roteiro atualizado em 03/11/2026', 'data')
    t = replace_once(t, '<li><b>21:</b> descanso até a tarde; Madinat e Pai Thai à noite, com mesa reservada.</li>',
                     '<li><b>21:</b> descanso até a tarde; Mille Miglia às 15h45 (confirmar horário do Ramadã), Madinat e Pai Thai à noite, com mesa reservada.</li>', 'ramadã 21')
    t = replace_once(t, '<li>Miracle Garden + Global Village agrupados sem voltar ao hotel.</li>',
                     '<li>Miracle Garden + Global Village agrupados sem voltar ao hotel.</li><li>21/02: Mille Miglia, café-galeria da Ferrari, na ida para Madinat; nenhum passeio saiu.</li>', 'revisão 21')
    p.write_text(t, 'utf-8')

    p = ROOT / 'src/app.js'
    a = p.read_text('utf-8')
    a = replace_once(a, "'Reservar Pai Thai em 21/02 e sessão do Burj em 24/02 às 14h'];",
                     "'Reservar Pai Thai em 21/02 e sessão do Burj em 24/02 às 14h','Confirmar horário do Mille Miglia no Ramadã (21/02, 15h45)'];", 'tarefa mille miglia')
    a = replace_once(a, 'Acoustic Hotel &amp; Spa e novo dia 14 em 06/10/2026.',
                     'Acoustic Hotel &amp; Spa e novo dia 14 em 06/10/2026; Mille Miglia em 03/11/2026.', 'fontes')
    p.write_text(a, 'utf-8')

    p = ROOT / 'README.md'
    r = p.read_text('utf-8')
    r = replace_once(r, 'Fotos identificadas de 45 locais', 'Fotos ou cartões ilustrativos de 46 locais', 'readme fotos')
    r = replace_once(r, 'Sessenta e nove trechos calculados', 'Setenta trechos calculados', 'readme trechos')
    r = replace_once(r, '## Executar e editar', '''## Dia 21/02: café da Ferrari na ida para Madinat

| Horário local | Programa |
| --- | --- |
| 15h30 | Saída do hotel de carro |
| 15h45–16h45 | Mille Miglia Gallery & Café, Al Quoz Industrial 1 |
| 17h–19h15 | Madinat Jumeirah, pôr do sol nos canais |
| 19h30–21h30 | Jantar no Pai Thai |

O **Mille Miglia** é um café-galeria independente dedicado à Ferrari, com um F1 da Scuderia exposto e memorabilia autografada. Fica na Sheikh Zayed Road, no caminho entre Downtown e Madinat. Google Maps informa 10h–20h todos os dias (consulta de 03/11/2026); o horário do Ramadã precisa ser confirmado. Se não abrir à tarde, a parada passa para as 10h de 22/02, na ida para a Marina.

## Executar e editar''', 'readme dia 21')
    p.write_text(r, 'utf-8')

# ---------------------------------------------------------------- imagem
def _font(name, size):
    from PIL import ImageFont
    for path in glob.glob(f'/usr/share/fonts/**/{name}', recursive=True):
        return ImageFont.truetype(path, size)
    raise SystemExit(f'Fonte {name} não encontrada (instale fonts-dejavu-core)')


def cafe_card():
    from PIL import Image, ImageDraw
    W, H, S = 900, 650, 2
    im = Image.new('RGB', (W * S, H * S), '#f7f5ef'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * S, 210 * S], fill='#235c4f')
    sq = 26
    for row in range(2):  # faixa quadriculada de chegada
        for col in range(W // sq + 1):
            if (row + col) % 2 == 0:
                d.rectangle([col * sq * S, (24 + row * sq) * S, (col + 1) * sq * S, (24 + (row + 1) * sq) * S], fill='#f7f5ef')
    d.rectangle([0, 128 * S, W * S, 146 * S], fill='#b3261e')
    d.rectangle([0, 152 * S, W * S, 158 * S], fill='#b3261e')
    d.rectangle([0, 196 * S, W * S, 210 * S], fill='#e9d6b8')
    d.text((60 * S, 258 * S), 'DUBAI · 21/02 · NA IDA PARA MADINAT', font=_font('DejaVuSans-Bold.ttf', 15 * S), fill='#235c4f')
    d.text((58 * S, 290 * S), 'Mille Miglia Café', font=_font('DejaVuSerif.ttf', 54 * S), fill='#172f35')
    d.text((60 * S, 372 * S), 'Café-galeria com tema Ferrari · Al Quoz', font=_font('DejaVuSans.ttf', 22 * S), fill='#53686a')
    d.line([60 * S, 425 * S, (W - 60) * S, 425 * S], fill='#dce2dc', width=2 * S)
    for i, (a, b) in enumerate([('15h45', 'parada de 1h'), ('F1 Ferrari', 'exposto no café'), ('4,7', 'Google, 410 avaliações')]):
        x = 60 + i * 270
        d.text((x * S, 452 * S), a, font=_font('DejaVuSerif.ttf', 28 * S), fill='#172f35')
        d.text((x * S, 496 * S), b, font=_font('DejaVuSans.ttf', 16 * S), fill='#53686a')
    d.text((60 * S, 586 * S), 'Imagem ilustrativa do projeto. Fotos no site e no Instagram do café.', font=_font('DejaVuSans.ttf', 14 * S), fill='#53686a')
    im = im.resize((W, H), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=88, optimize=True)
    return buf.getvalue()


photos = load('data/photos.json')
if 'millemiglia' not in photos:
    photos['millemiglia'] = {
        'url': SOURCE,
        'source': SOURCE,
        'credit': 'Cartão ilustrativo do projeto',
        'license': 'Ilustração própria; sem foto de terceiros',
        'caption': 'Mille Miglia Gallery & Café · Al Quoz. Fotos no site do café.',
        'title': 'Mille Miglia Gallery & Café',
        'src': 'data:image/jpeg;base64,' + base64.b64encode(cafe_card()).decode(),
    }
    dump('data/photos.json', photos)

# ---------------------------------------------------------------- rotas
old = load('data/routes.json')
reuse = {}
for legs in old.values():
    for leg in legs:
        if leg.get('checked') != 'OFFLINE':
            reuse.setdefault((leg['a'], leg['b'], leg['profile']), leg)


def fetch(a, b, profile):
    pa, pb = items[a]['xy'], items[b]['xy']
    url = OSRM.format(p=profile, a=f'{pa[0]:.7f},{pa[1]:.7f}', b=f'{pb[0]:.7f},{pb[1]:.7f}')
    req = urllib.request.Request(url, headers={'User-Agent': 'viagem-dubai-vietnam-2027 (github.com/nattanlima)'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                js = json.load(res)
            break
        except Exception as exc:
            if attempt == 3:
                raise SystemExit(f'Falha ao calcular {a} → {b} ({profile}): {exc}')
            time.sleep(3 * (attempt + 1))
    route = js['routes'][0]
    steps = [s for leg in route['legs'] for s in leg['steps']]
    streets = []
    for s in steps:
        name = s.get('name') or ''
        if name and name not in streets:
            streets.append(name)
    ferries = []
    for s in steps:
        if s.get('mode') == 'ferry' and s.get('name') and s['name'] not in ferries:
            ferries.append(s['name'])
    time.sleep(1.2)  # respeitar o servidor público
    return {
        'a': a, 'b': b, 'profile': profile,
        'coordinates': [[round(x, 6), round(y, 6)] for x, y in route['geometry']['coordinates']],
        'distance': round(route['distance'], 1), 'duration': round(route['duration'], 1),
        'snaps': [w['distance'] for w in js['waypoints']], 'ferries': ferries,
        'source': url, 'streets': streets[:10], 'checked': TODAY,
    }


new_routes, fetched = {}, 0
for day in data['days']:
    legs = []
    for i in range(len(day['route']) - 1):
        a, b = day['route'][i]['id'], day['route'][i + 1]['id']
        profile = day['route'][i + 1]['profile']
        key = (a, b, profile)
        if key in reuse:
            legs.append(reuse[key])
        elif OFFLINE:
            pa, pb = items[a]['xy'], items[b]['xy']
            legs.append({'a': a, 'b': b, 'profile': profile, 'coordinates': [pa, [(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2], pb],
                         'distance': 1, 'duration': 1, 'snaps': [0, 0], 'ferries': [], 'source': 'https://offline.invalid', 'streets': [], 'checked': 'OFFLINE'})
        else:
            legs.append(fetch(a, b, profile)); fetched += 1
    new_routes[str(day['n'])] = legs
dump('data/routes.json', new_routes)
total = sum(map(len, new_routes.values()))
print(f'Rotas: {total} trechos, {fetched} recalculados agora' + (' (OFFLINE: trechos falsos, não publicar)' if OFFLINE else ''))
