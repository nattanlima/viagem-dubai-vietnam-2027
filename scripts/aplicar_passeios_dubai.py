"""Encaixa a lista de passeios de Dubai (dez/2026) no roteiro de fevereiro de 2027.

Pedido do casal em 16/12/2026: Burj Khalifa no pôr do sol, The View at the Palm,
Miracle Garden, Museum of the Future, Dubai Frame, Dubai Mall + Fontes, Dubai
Aquarium e trem Etihad Rail para Abu Dhabi, com prazos de reserva e cenários.

Decisões (todas ajustáveis):
- 14/02: Aquarium das 14h às 16h dentro do Dubai Mall. O dia continua a pé perto
  do hotel e o horário do aeroporto não muda (saída 23h15, voo 03h40).
- 22/02 (seg): The View at the Palm de manhã, descanso, Miracle Garden à tarde e
  Global Village depois do iftar. Global Village sai da terça.
- 23/02 (ter): Marina e JBR de manhã; trem 13h14 Al Yalayis → MBZ City, Grande
  Mesquita Sheikh Zayed, trem 16h43 de volta; jantar no Atelier M.
- 24/02 (qua): Museu do Futuro só se reabrir; malas à tarde; Burj na sessão das
  17h30 (pôr do sol por volta de 18h20); fontes e Thiptara; dormir cedo.

Uso: python scripts/aplicar_passeios_dubai.py            (precisa de internet: rotas, fotos, estações)
     python scripts/aplicar_passeios_dubai.py --offline  (só dados e textos; teste local)
"""
import base64, glob, html, io, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = '2026-12-16'
OFFLINE = '--offline' in sys.argv
UA = {'User-Agent': 'viagem-dubai-vietnam-2027 (github.com/nattanlima/viagem-dubai-vietnam-2027)'}
OSRM = 'https://routing.openstreetmap.de/routed-{p}/route/v1/{p}/{a};{b}?overview=full&geometries=geojson&steps=true&generate_hints=false'
RAIL = 'https://www.etihadrail.ae/'
TRAIN_MIN = 64  # tabela de lançamento (out/2026): 64 min entre Al Yalayis e MBZ City


def load(name):
    return json.loads((ROOT / name).read_text('utf-8'))


def dump(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), 'utf-8')


def soft_replace(text, old, new, label):
    """Troca textos do site sem quebrar se outra branch já tiver mudado o trecho."""
    if new in text:
        return text
    if text.count(old) != 1:
        print(f'AVISO [{label}]: trecho não encontrado; texto mantido.')
        return text
    return text.replace(old, new)


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                return json.load(res)
        except Exception as exc:
            if attempt == 3:
                raise
            print(f'  nova tentativa ({exc})')
            time.sleep(3 * (attempt + 1))


data = load('data/itinerary.json')
items = data['items']
days = {d['n']: d for d in data['days']}
if 'millemiglia' not in items:
    raise SystemExit('Rode antes: python scripts/aplicar_mille_miglia.py')
APPLIED = 'aquarium' in items

# ------------------------------------------------------------------ locais novos
NEW_ITEMS = {
    'palm': {
        'id': 'palm',
        'name': 'The View at the Palm',
        'source': 'https://www.theviewpalm.ae/',
        'why': 'Mirante no 52º andar da The Palm Tower, com a Palm Jumeirah inteira vista de cima, o Atlantis no fim e a Marina ao fundo. É o ângulo que o Burj não mostra.',
        'hours': 'Site oficial: todos os dias, 9h–19h (consulta 16/12/2026). Sessões com hora marcada. Horário do Ramadã não divulgado.',
        'price': 'Entrada padrão (nível 52) a partir de AED 115 por adulto no site oficial (16/12/2026); horário do pôr do sol custa mais. The Next Level (nível 54) a partir de AED 190.',
        'book': 'Reservar com 15 a 30 dias de antecedência: entre 23/01 e 07/02/2027, sessão de 22/02 às 10h15. Conferir a política de cancelamento antes de pagar.',
        'tip': 'Entrada pelo Nakheel Mall, nível 1 (seguir placas "The View"). De manhã o ar costuma estar mais limpo e a sessão é mais barata. Almoço no próprio Nakheel Mall, que tem restaurantes abertos de dia no Ramadã.',
        'query': 'The View at the Palm Nakheel Mall Dubai',
        'kind': 'Passeio',
        'status': 'Reservar 23/01–07/02',
        'cost': 115,
        'currency': 'AED',
        'xy': [55.138696, 25.112592],
        'geo': 'https://www.google.com/maps/search/?api=1&query=The+View+at+the+Palm+Dubai',
        'geoNote': 'Ponto na The Palm Tower; o acesso é por dentro do Nakheel Mall.',
        'checked': TODAY,
        'alerts': [
            {'title': 'Sessão com hora marcada', 'text': 'Comprar a sessão de 22/02 às 10h15 entre 23/01 e 07/02. Se preferir o pôr do sol aqui, ver o plano B do dia 22.'},
        ],
    },
    'aquarium': {
        'id': 'aquarium',
        'name': 'Dubai Aquarium & Underwater Zoo',
        'source': 'https://www.thedubaiaquarium.com/',
        'extraSource': 'https://thedubaiaquarium.com/visit/ticket-information',
        'why': 'Túnel de 48 m por baixo do tanque gigante do Dubai Mall, mais o zoológico subaquático no andar de cima. Programa coberto e a poucos minutos a pé do hotel, ideal para o dia do checkout.',
        'hours': 'Aberto todos os dias do ano; segue o horário do Dubai Mall (em geral das 10h à noite). Confirmar a programação do Ramadã.',
        'price': 'Standard AED 199 por pessoa (túnel, Underwater Zoo e Penguin Cove). Ultimate AED 299 inclui barco de fundo de vidro e alimentação dos peixes.',
        'book': 'Reservar com 7 a 15 dias de antecedência: entre 30/01 e 07/02/2027, para 14/02 às 14h. Dá para ver o tanque principal de graça pelo shopping.',
        'tip': 'Fica no piso térreo (Ground Level) do Dubai Mall, perto da entrada principal. O ingresso Standard basta; reservar 1h30 a 2h.',
        'query': 'Dubai Aquarium and Underwater Zoo Dubai Mall',
        'kind': 'Passeio',
        'status': 'Reservar 30/01–07/02',
        'cost': 199,
        'currency': 'AED',
        'xy': [55.279489, 25.197652],
        'geo': 'https://www.google.com/maps/search/?api=1&query=Dubai+Aquarium+and+Underwater+Zoo',
        'geoNote': 'Dentro do Dubai Mall, piso térreo.',
        'checked': TODAY,
        'alerts': [],
    },
    'yalayis': {
        'id': 'yalayis',
        'name': 'Estação Al Yalayis · Etihad Rail',
        'source': RAIL,
        'extraSource': 'https://dubaimetrotrains.com/news/etihad-rail-dubai-station-opens-metro-link/',
        'why': 'Estação de passageiros da Etihad Rail em Dubai, aberta em 30/09/2026, em Jumeirah Golf Estates. Trem direto para Abu Dhabi em cerca de 1h.',
        'hours': 'Tabela de lançamento, dias úteis: Dubai → Abu Dhabi às 6h14, 7h14, 13h14, 17h14 e 18h14. Abu Dhabi → Dubai às 6h43, 7h43, 12h43, 16h43 e 17h43 (último). Fim de semana tem outra tabela.',
        'price': 'Comfort a partir de AED 39 por trecho; já apareceu a AED 49–59 em horários cheios. Premium a partir de AED 109. Preço muda com data e antecedência.',
        'book': 'Comprar ida e volta no app ou no site da Etihad Rail assim que a data abrir (vendas até cerca de 4 semanas antes, a partir de ~26/01/2027). Lugares marcados.',
        'tip': 'Do hotel é melhor ir de táxi (cerca de 30 min, 35 km). De metrô: linha vermelha sentido Expo 2020 até Jumeirah Golf Estates e passarela de 400 m. Chegar 20 min antes.',
        'query': 'Etihad Rail Al Yalayis Station Dubai',
        'kind': 'Trem',
        'status': 'Comprar a partir de ~26/01',
        'cost': 39,
        'currency': 'AED',
        'xy': [55.1695, 25.0215],
        'geo': 'https://www.google.com/maps/search/?api=1&query=Etihad+Rail+Al+Yalayis+Station',
        'geoNote': 'Ponto aproximado ao lado da estação de metrô Jumeirah Golf Estates; seguir as placas da Etihad Rail.',
        'checked': TODAY,
        'alerts': [
            {'title': 'Horário do trem', 'text': 'Ida 13h14, volta 16h43. O das 17h43 é o último para Dubai: se perder, só de táxi (cerca de 1h15). Reconfirmar a tabela de fevereiro no app.'},
        ],
    },
    'mbz': {
        'id': 'mbz',
        'name': 'Estação MBZ City · Abu Dhabi',
        'source': RAIL,
        'extraSource': 'https://tourtransfer.ae/blog/etihad-rail-dubai-abu-dhabi-train/',
        'why': 'Estação da Etihad Rail em Mohamed Bin Zayed City, perto do Dalma Mall. É a mais próxima da Grande Mesquita.',
        'hours': 'Trens de volta a Dubai nos dias úteis: 12h43, 16h43 e 17h43 (último). Ônibus da estação (AED 10) roda das 7h às 21h.',
        'price': 'Táxi até a Grande Mesquita: cerca de 15–20 min. Valor não cotado.',
        'book': 'Sem reserva. Combinar o táxi de volta com folga para o trem das 16h43.',
        'tip': 'Saída de táxis e aplicativos em frente à estação. Fica na periferia de Abu Dhabi; o Corniche e o Louvre ficam a 30–40 min.',
        'query': 'Etihad Rail Mohamed Bin Zayed City Station Abu Dhabi',
        'kind': 'Trem',
        'status': 'Reconfirmar 2027',
        'cost': None,
        'currency': None,
        'xy': [54.5300, 24.3380],
        'geo': 'https://www.google.com/maps/search/?api=1&query=Etihad+Rail+Mohamed+Bin+Zayed+City+Station',
        'geoNote': 'Ponto aproximado; a estação fica em MBZ City, perto do Dalma Mall.',
        'checked': TODAY,
        'alerts': [],
    },
    'mosque': {
        'id': 'mosque',
        'name': 'Grande Mesquita Sheikh Zayed',
        'source': 'https://www.szgmc.gov.ae/en/visitors',
        'extraSource': 'https://szgmc.gov.ae/en/worshippers/en-to-visiting-hours',
        'why': 'A maior mesquita dos Emirados: mármore branco, 82 cúpulas e o salão principal com um dos maiores tapetes do mundo. No Ramadã a atmosfera é especial.',
        'hours': 'Ramadã, primeiros 20 dias: visitantes das 9h às 18h e das 21h30 à 1h (sexta só à tarde). 23/02 deve cair por volta do 16º dia do Ramadã. Fora do Ramadã: 9h–21h.',
        'price': 'Taxa de visitante AED 10 por pessoa (turistas), cobrada desde set/2026. Tours culturais gratuitos.',
        'book': 'Obrigatório pré-agendar o passe de visitante online no site oficial. Fazer alguns dias antes, entre 16 e 20/02, já com a data e o horário de 14h45.',
        'tip': 'Roupa longa e larga cobrindo braços e pernas; mulheres com cabelo coberto (há abaya para empréstimo em alguns pontos, mas é melhor levar). Tirar os sapatos no salão. Reservar 1h15 a 1h30.',
        'query': 'Sheikh Zayed Grand Mosque Abu Dhabi',
        'kind': 'Passeio',
        'status': 'Passe online pendente',
        'cost': 10,
        'currency': 'AED',
        'xy': [54.474937, 24.412582],
        'geo': 'https://www.openstreetmap.org/search?query=Sheikh%20Zayed%20Grand%20Mosque',
        'checked': TODAY,
        'alerts': [
            {'title': 'Passe online e roupa', 'text': 'Sem passe pré-agendado não entra. Roupa longa e cabelo coberto para ela. Horário de visita no Ramadã: 9h–18h.'},
        ],
    },
}

if not APPLIED:
    items.update(NEW_ITEMS)

    # --------------------------------------------------- locais já existentes
    items['burj'].update({
        'why': 'Mirante do prédio mais alto do mundo. Sessão no fim da tarde: cidade de dia, pôr do sol por volta de 18h20 e as luzes acendendo.',
        'hours': 'Silver (níveis 124 e 125). Horário nobre de fim de tarde, aproximadamente 16h–19h. Horário do Ramadã a confirmar.',
        'price': 'Silver em horário nobre: cerca de AED 219 por adulto no site oficial (levantamento de 16/12/2026). Fora do horário nobre é mais barato. Varia por data e sessão.',
        'book': 'Reservar com 30 a 45 dias de antecedência: entre 10/01 e 25/01/2027, sessão de 24/02 às 17h30. Pôr do sol esgota primeiro. Conferir cancelamento no checkout.',
        'tip': 'Entrada do At the Top no Lower Ground do Dubai Mall. Chegar 30 min antes (margem nossa). Névoa pode reduzir a vista; se a previsão estiver ruim, perguntar sobre troca de horário.',
        'status': 'Reservar 10/01–25/01',
        'cost': 219,
        'checked': TODAY,
        'alerts': [
            {'title': 'Sessão das 17h30', 'text': 'Comprar a sessão de 24/02 às 17h30 entre 10/01 e 25/01. Se esgotar, a alternativa é 17h ou 18h no mesmo dia.'},
        ],
    })
    items['frame'].update({
        'price': 'AED 52,50 por adulto (site de ingressos, 16/12/2026).',
        'book': 'Reservar com 3 a 10 dias de antecedência: entre 03/02 e 10/02/2027, para 13/02 às 9h. Site: ticketingsales.dubaiframe.ae.',
        'source': 'https://ticketingsales.dubaiframe.ae/index.php?lang=en',
        'extraSource': 'https://www.dubaiframe.ae/index.php/en/plan-your-visit',
        'cost': 52.5,
        'status': 'Reservar 03/02–10/02',
        'checked': TODAY,
    })
    items['garden'].update({
        'hours': 'Temporada 15 (aberta desde 08/10/2026): todos os dias, 9h–21h, última entrada 20h30. Horário do Ramadã não divulgado.',
        'price': 'AED 100 por adulto (turista).',
        'book': 'Reservar com 3 a 7 dias de antecedência, depois de confirmar que estará aberto: entre 15/02 e 19/02/2027 (vocês estarão em Hanói; a compra é online).',
        'tip': 'Ir à tarde, a partir das 15h, com luz mais bonita e menos calor. Sem reentrada, drones ou comida de fora. Reservar 2h30.',
        'status': 'Reservar 15/02–19/02',
        'checked': TODAY,
        'alerts': [{'title': 'Ingresso e horário', 'text': 'Comprar entre 15 e 19/02, só depois de confirmar o funcionamento no Ramadã. Referência atual: 9h–21h.'}],
    })
    items['future'].update({
        'name': 'Museum of the Future — se reabrir',
        'hours': 'Fechado desde 01/09/2026 para renovação. Reabertura anunciada para o 1º trimestre de 2027, sem data. Imprensa local espera antes de 22/02, sem confirmação oficial.',
        'price': 'AED 169 era o preço antes do fechamento; o valor da reabertura não foi divulgado.',
        'book': 'Reservar com 30 a 45 dias de antecedência (10/01–25/01/2027) se os ingressos já estiverem à venda; se não, comprar assim que abrirem. Sessão de 24/02 às 10h.',
        'tip': 'Se não reabrir a tempo, a manhã de 24/02 fica livre para malas e compras. Reservar 2h.',
        'status': 'Condicional • fechado',
        'cost': 169,
        'currency': 'AED',
        'checked': TODAY,
        'alerts': [{'title': 'Reabertura sem data', 'text': 'Fechado para renovação; só entra se reabrir antes de 24/02 e houver ingresso. Acompanhar o site oficial a partir de janeiro.'}],
    })
    items['mall'].update({
        'hours': 'Shopping aberto todos os dias. No Ramadã as fontes não fazem os shows da tarde; os shows da noite começam depois do iftar (por volta de 18h20) e seguem a cada 30 min.',
        'price': 'Entrada gratuita; fontes gratuitas na área pública. Atrações internas são cobradas à parte.',
        'book': 'Não precisa reservar.',
        'tip': 'Melhores pontos para as fontes: a ponte do Souk Al Bahar e a orla do lago, perto do Thiptara. O Aquarium fica no piso térreo do shopping.',
        'checked': TODAY,
    })
    items['global'].update({
        'hours': 'Temporada 31: 14/10/2026 a maio/2027. No Ramadã de 2026 abriu às 17h e fechou à 1h de domingo a quarta. Horário de 2027 pendente.',
        'book': 'Comprar no site ou na bilheteria no próprio dia. A segunda-feira não tem restrição de público.',
        'tip': 'Chegar por volta de 18h e fazer o iftar nos pavilhões. Jantar é informal; reservar 3h30.',
        'checked': TODAY,
        'alerts': [{'title': 'Horário do Ramadã', 'text': 'Em 2026 abriu às 17h no Ramadã. Confirmar a programação da temporada 31 antes de sair do Miracle Garden.'}],
    })
    items['dxb']['alerts'] = [
        {'title': 'Horário de voo', 'text': 'Emirates em DXB: check-in costuma abrir 3h antes. Passar imigração até 90 min antes e estar no portão até 60 min antes do voo.'},
    ]
    items['dxb'].update({
        'source': 'https://www.emirates.com/english/manage-booking/check-in-options',
        'book': 'Chegar cerca de 3h antes. 15/02: voo 03h40, check-in a partir de ~00h40, imigração até 02h10, portão até 02h40. 25/02: voo 08h05, check-in a partir de ~05h05, imigração até 06h35, portão até 07h05.',
        'checked': TODAY,
    })

    # ------------------------------------------------------------------- dias
    days[12]['tips'] = [
        'Reservar jantar com flexibilidade.',
        'Almoço em restaurante/hotel durante o Ramadã; levar água, consumindo com discrição em espaços apropriados.',
        'No Ramadã as fontes só funcionam à noite, depois do iftar. O mirante do Burj fica para o pôr do sol de 24/02.',
    ]
    days[13]['events'][0]['note'] = 'Ingresso AED 52,50 por pessoa. Comprar entre 03 e 10/02.'

    d14 = days[14]
    d14['events'] = [
        {'time': '09:00–11:30', 'id': 'rove', 'duration': 'café e organização', 'note': 'Tomar banho, trocar de roupa e fechar as malas antes de entregar o quarto.'},
        {'time': '11:30–12:00', 'id': 'rove', 'duration': 'checkout e guarda das malas', 'note': 'Sair do quarto às 12h. Deixar malas no hotel, obter comprovante e combinar retirada às 22h15. Levar documentos, medicamentos e itens de mão.'},
        {'time': '12:30–14:00', 'id': 'mall', 'duration': 'almoço sem pressa', 'note': 'Dubai Mall a pé desde o hotel (15 min). Almoço em restaurante interno, aberto de dia no Ramadã.'},
        {'time': '14:00–16:00', 'id': 'aquarium', 'duration': 'túnel e Underwater Zoo', 'note': 'Ingresso Standard AED 199 por pessoa, comprado entre 30/01 e 07/02. Piso térreo do shopping; programa coberto, sem pressa.'},
        {'time': '16:00–17:30', 'id': 'mall', 'duration': 'cafés e Burj por fora', 'note': 'Tempo livre. Dá para voltar ao lobby do hotel a qualquer momento.'},
        {'time': '18:00–21:30', 'id': 'mall', 'duration': 'fontes e jantar sem reserva', 'note': 'No Ramadã os shows começam depois do iftar (por volta de 18h20), a cada 30 min. É Dia dos Namorados e Ramadã: depois do iftar os restaurantes enchem, então escolher lugar com fila curta. Encerrar até 21h30.'},
        {'time': '22:15–23:15', 'id': 'rove', 'duration': 'retirada das malas e saída', 'note': 'Voltar a pé. Retirar e conferir as malas até 22h45; combinar pequena espera no saguão. Sem quarto ou banho. Motorista no hotel às 23h15.'},
        {'time': '23:15 → 23:40', 'id': 'dxb', 'duration': 'transfer de 17 min sem trânsito', 'note': 'Hotel → DXB T3: 14 km. Chegada por volta de 23h40 com margem para trânsito. EK394 às 03h40: check-in a partir de ~00h40, imigração até 02h10, portão até 02h40.'},
    ]
    d14['route'] = [
        {'id': 'rove', 'profile': 'start', 'mode': 'Início'},
        {'id': 'mall', 'profile': 'foot', 'mode': 'A pé'},
        {'id': 'aquarium', 'profile': 'foot', 'mode': 'A pé'},
        {'id': 'rove', 'profile': 'foot', 'mode': 'A pé'},
        {'id': 'dxb', 'profile': 'car', 'mode': 'Carro / táxi'},
    ]
    d14['title'] = 'Checkout, Aquarium no Dubai Mall e voo para o Vietnã'
    d14['intro'] = 'Só um ingresso no dia: o Aquarium, dentro do Dubai Mall. Depois do checkout tudo fica a poucos minutos a pé do hotel, para voltar às malas sem pressa e seguir para DXB.'
    d14['tips'] = [
        'Único horário marcado: Aquarium às 14h, a 15 min a pé do hotel. O resto do dia é livre.',
        'Tomar banho e separar roupas antes do checkout; depois das 12h o plano não conta com quarto.',
        'Guardar o comprovante das malas e alinhar a retirada às 22h15 com a recepção. Documentos e medicamentos ficam com vocês.',
        'Confirmar o motorista hotel → DXB T3 às 23h15. Fazer o check-in online da Emirates durante o dia.',
        'Burj Khalifa vai para o pôr do sol de 24/02; Madinat + Pai Thai ficam na noite de 21/02.',
    ]
    d14['warning'] = '14/02: checkout às 12h; malas no hotel. Aquarium às 14h, tudo a pé perto do hotel. Retorno às 22h15 para retirada, sem quarto/banho. Saída ao aeroporto às 23h15; voo 03h40 de 15/02.'

    d22 = days[22]
    d22.update({
        'title': 'Palm do alto, flores e Global Village',
        'intro': 'Mirante da Palm de manhã, descanso no hotel, Miracle Garden com a luz do fim da tarde e iftar no Global Village.',
        'events': [
            {'time': '10:15–11:30', 'id': 'palm', 'duration': 'mirante (1h15)', 'note': 'Saída do hotel às 9h40, cerca de 30 min de carro. Sessão das 10h15 comprada entre 23/01 e 07/02.'},
            {'time': '11:30–12:30', 'id': 'palm', 'duration': 'almoço no Nakheel Mall', 'note': 'Restaurantes do shopping abertos de dia no Ramadã.'},
            {'time': '13:00–14:45', 'id': 'rove', 'duration': 'descanso', 'note': 'Volta ao hotel para descansar antes da tarde longa.'},
            {'time': '15:15–17:45', 'id': 'garden', 'duration': '2h30', 'note': 'Saída às 14h50, cerca de 25 min de carro. Ingresso comprado entre 15 e 19/02.'},
            {'time': '18:00–21:30', 'id': 'global', 'duration': 'iftar e pavilhões', 'note': 'Cerca de 20 min do Miracle Garden. Iftar por volta de 18h20 nos pavilhões. Horário do Ramadã a confirmar.'},
            {'time': '22:00', 'id': 'rove', 'duration': 'descanso', 'note': 'Volta de carro, cerca de 30 min.'},
        ],
        'route': [
            {'id': 'rove', 'profile': 'start', 'mode': 'Início'},
            {'id': 'palm', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'rove', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'garden', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'global', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'rove', 'profile': 'car', 'mode': 'Carro / táxi'},
        ],
        'tips': [
            'Plano B, pôr do sol na Palm: Miracle Garden às 9h30, descanso, The View às 17h (horário nobre, mais caro) e Global Village às 19h30.',
            'Se o cansaço pesar, pular a volta ao hotel e almoçar com calma no Nakheel Mall; Palm → Miracle Garden leva cerca de 20 min.',
            'Global Village na segunda evita a regra de público da terça.',
            'Na saída do Miracle Garden (17h45) o trânsito antes do iftar é pesado; o Global Village fica perto.',
        ],
        'warning': 'Dois ingressos com data: The View (10h15) e Miracle Garden. Global Village: confirmar o horário do Ramadã.',
    })

    d23 = days[23]
    d23.update({
        'title': 'Marina de manhã e Abu Dhabi de trem',
        'intro': 'Orla da Marina e JBR de manhã; trem Etihad Rail para a Grande Mesquita Sheikh Zayed à tarde; jantar com vista na Marina.',
        'events': [
            {'time': '10:00–11:15', 'id': 'marina', 'duration': 'passeio pela orla', 'note': 'Saída do hotel às 9h30, cerca de 30 min de carro.'},
            {'time': '11:15–12:30', 'id': 'jbr', 'duration': 'almoço e praia', 'note': 'Restaurantes da The Walk abertos de dia no Ramadã. Pedir o táxi às 12h35.'},
            {'time': '13:14', 'id': 'yalayis', 'duration': 'trem para Abu Dhabi (64 min)', 'note': 'Táxi JBR → Al Yalayis em cerca de 20 min; estar na estação às 12h55. Chegada em MBZ City às 14h18.'},
            {'time': '14:18', 'id': 'mbz', 'duration': 'táxi até a mesquita', 'note': 'Cerca de 15–20 min de carro.'},
            {'time': '14:45–16:00', 'id': 'mosque', 'duration': 'visita (1h15)', 'note': 'Passe online pré-agendado. Pátio, salão principal e cúpulas. Saída às 16h, sem esticar.'},
            {'time': '16:43', 'id': 'mbz', 'duration': 'trem de volta (64 min)', 'note': 'Táxi às 16h, na estação às 16h25. Se atrasar, o das 17h43 é o último.'},
            {'time': '17:47', 'id': 'yalayis', 'duration': 'chegada em Dubai', 'note': 'Táxi direto para a Marina, cerca de 20 min.'},
            {'time': '18:10–19:00', 'id': 'atelier', 'duration': 'pôr do sol na Marina', 'note': 'Caminhar pela Marina Walk até o Pier 7; pôr do sol por volta de 18h20.'},
            {'time': '19:00–21:00', 'id': 'atelier', 'duration': 'jantar de 2h', 'note': 'Mesa a confirmar. Se o trem das 17h43 for usado, mover a mesa para 19h30.'},
            {'time': '21:30', 'id': 'rove', 'duration': 'descanso', 'note': 'Volta de carro, cerca de 30 min.'},
        ],
        'route': [
            {'id': 'rove', 'profile': 'start', 'mode': 'Início'},
            {'id': 'marina', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'jbr', 'profile': 'foot', 'mode': 'A pé'},
            {'id': 'yalayis', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'mbz', 'profile': 'train', 'mode': 'Trem Etihad Rail'},
            {'id': 'mosque', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'mbz', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'yalayis', 'profile': 'train', 'mode': 'Trem Etihad Rail'},
            {'id': 'atelier', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'rove', 'profile': 'car', 'mode': 'Carro / táxi'},
        ],
        'tips': [
            'Comprar ida (13h14) e volta (16h43) juntas no app da Etihad Rail, a partir de ~26/01. Comfort a partir de AED 39 por trecho.',
            'Pré-agendar o passe da mesquita (AED 10 por pessoa) entre 16 e 20/02. Roupa longa; ela com cabelo coberto.',
            'Plano A, dia inteiro em Abu Dhabi: trem 7h14 (saída do hotel 6h25), mesquita às 9h, Louvre Abu Dhabi (aberto terça) das 11h30 às 14h30, trem 16h43. Marina só à noite.',
            'Se perder o trem das 17h43, a volta é de táxi: cerca de 1h15 até a Marina.',
            'A tabela de trens é a de lançamento (out/2026). Reconfirmar no app na semana da viagem.',
        ],
        'warning': 'Trem com hora marcada: ida 13h14, volta 16h43 (último às 17h43). Mesquita exige passe online e roupa adequada.',
    })

    d24 = days[24]
    d24.update({
        'title': 'Museu do Futuro, malas e Burj no pôr do sol',
        'intro': 'Museu do Futuro só se reabrir. Malas prontas à tarde, Burj Khalifa no pôr do sol, fontes e jantar ao lado do hotel. Amanhã o voo é cedo.',
        'events': [
            {'time': '10:00–12:00 se reabrir', 'id': 'future', 'duration': '2h', 'note': 'Somente com ingresso. Se continuar fechado, manhã livre para malas e compras.'},
            {'time': '12:30–14:00', 'id': 'mall', 'duration': 'almoço e compras finais', 'note': 'Restaurantes internos do Dubai Mall abertos de dia no Ramadã.'},
            {'time': '14:00–16:45', 'id': 'rove', 'duration': 'malas e descanso', 'note': 'Deixar as malas fechadas antes do Burj. Separar documentos e roupa da viagem.'},
            {'time': '17:30–19:00', 'id': 'burj', 'duration': 'mirante no pôr do sol', 'note': 'Sessão das 17h30, comprada entre 10/01 e 25/01. Sair a pé do hotel às 16h50 para estar no acesso às 17h. Pôr do sol por volta de 18h20.'},
            {'time': '19:30–21:00', 'id': 'thiptara', 'duration': 'jantar com as fontes', 'note': 'Mesa na varanda do lago para ver as fontes. Encerrar até 21h.'},
            {'time': '21:15', 'id': 'rove', 'duration': 'dormir cedo', 'note': 'Despertador às 03h50; saída às 04h15–04h30.'},
        ],
        'route': [
            {'id': 'rove', 'profile': 'start', 'mode': 'Início'},
            {'id': 'future', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'mall', 'profile': 'car', 'mode': 'Carro / táxi'},
            {'id': 'rove', 'profile': 'foot', 'mode': 'A pé'},
            {'id': 'burj', 'profile': 'foot', 'mode': 'A pé'},
            {'id': 'thiptara', 'profile': 'foot', 'mode': 'A pé'},
            {'id': 'rove', 'profile': 'car', 'mode': 'Carro / táxi'},
        ],
        'tips': [
            'Comprar a sessão do Burj das 17h30 entre 10/01 e 25/01. Se esgotar: 17h ou 18h no mesmo dia, ou fora do horário nobre (mais barato).',
            'Museu do Futuro: acompanhar a reabertura a partir de janeiro. Sem ingresso, a manhã é livre.',
            'Conferir terminal, bagagem e transfer da madrugada antes do Burj.',
            'Evitar safari, Abu Dhabi e Global Village neste dia.',
        ],
        'warning': 'Burj com sessão às 17h30 e voo às 08h05 de amanhã: malas fechadas antes das 16h45 e jantar até 21h.',
    })

    d25 = days[25]
    d25['events'] = [
        {'time': '04:15–04:30', 'id': 'rove', 'duration': 'checkout', 'note': 'Motorista combinado na véspera.'},
        {'time': '04:50 alvo', 'id': 'dxb', 'duration': 'check-in', 'note': 'Hotel → DXB T3 em 17 min sem trânsito. EK247 às 08h05: check-in a partir de ~05h05, imigração até 06h35, portão até 07h05. GIG T2 15h55.'},
    ]

    data['revision'] = 'Passeios de Dubai encaixados: Aquarium 14/02, The View + Miracle Garden 22/02, trem para Abu Dhabi 23/02, Burj no pôr do sol 24/02 · 16/12/2026'
    data['updatedAt'] = TODAY
    data['checked'] = '16/12/2026'
    dump('data/itinerary.json', data)

    # ---------------------------------------------------------- textos do site
    p = ROOT / 'src/presentation.template'
    t = p.read_text('utf-8')
    t = soft_replace(t, '<p>Café da Ferrari no Mille Miglia e Madinat na noite de chegada, Marina/JBR e parques. Burj Khalifa no dia 24; voo de volta na manhã de 25/02.</p>',
                     '<p>Café da Ferrari e Madinat na chegada; The View at the Palm, Miracle Garden e Global Village; Marina e trem para a Grande Mesquita de Abu Dhabi; Burj Khalifa no pôr do sol de 24/02. Voo de volta na manhã de 25/02.</p>', 'visão geral 21-24')
    t = soft_replace(t, 'Downtown, Frame, Al Fahidi e Creek. Dia 14 leve, a pé perto do hotel, antes do voo para o Vietnã.',
                     'Downtown, Frame, Al Fahidi e Creek. Dia 14 com Aquarium no Dubai Mall, a pé perto do hotel, antes do voo para o Vietnã.', 'visão geral 12-14')
    t = soft_replace(t, '<li><b>22:</b> reservar jantar na Marina e prever trânsito antes do pôr do sol.</li><li><b>23:</b> confirmar o horário especial do Global Village antes de comprar.</li><li><b>24:</b> Burj às 14h, jantar próximo da base e dormir cedo para sair às 04h15–04h30.</li>',
                     '<li><b>22:</b> The View de manhã, Miracle Garden à tarde e iftar no Global Village (confirmar horário do Ramadã).</li><li><b>23:</b> mesquita de Abu Dhabi aberta a visitantes das 9h às 18h no Ramadã; passe online obrigatório. Jantar na Marina depois do iftar.</li><li><b>24:</b> Burj às 17h30 no pôr do sol, fontes e jantar ao lado da base; dormir cedo para sair às 04h15–04h30.</li>', 'ramadã 22-24')
    t = soft_replace(t, '<li><b>14:</b> checkout às 12h e malas guardadas no hotel. Dia sem reservas, a pé perto do hotel;',
                     '<li><b>14:</b> checkout às 12h e malas guardadas no hotel. Aquarium às 14h, a pé perto do hotel;', 'ramadã 14')
    t = soft_replace(t, 'Confirmar separadamente a programação de Abu Dhabi se essa alternativa for escolhida.',
                     'No Ramadã as fontes do Dubai Mall só funcionam à noite, depois do iftar.', 'ramadã abu dhabi')
    t = soft_replace(t, '<li>Dia 14 sem compromissos: Burj passou para 24/02 (sessão 14h) e Madinat + Pai Thai para a noite de 21/02. Museu do Futuro condicional.</li>',
                     '<li>Dia 14 leve: só o Aquarium às 14h. Burj no pôr do sol de 24/02 (sessão 17h30) e Madinat + Pai Thai na noite de 21/02. Museu do Futuro condicional.</li><li>16/12/2026: The View at the Palm e Miracle Garden em 22/02, trem Etihad Rail para a Grande Mesquita em 23/02, com Marina de manhã.</li>', 'revisão 14')
    t = soft_replace(t, '<li>Miracle Garden + Global Village agrupados sem voltar ao hotel.</li>',
                     '<li>Miracle Garden + Global Village agrupados no fim da tarde de 22/02.</li>', 'revisão garden')
    t = soft_replace(t, '<summary>Abu Dhabi ou safari no deserto</summary><p>Escolher um deles como substituição do dia 22. Abu Dhabi ocupa quase o dia todo e requer verificar visita à mesquita no Ramadã. Safari exige operador e programa definidos; não colocar na noite de 14 ou 24 antes dos voos. Preços ainda não obtidos.</p>',
                     '<summary>Abu Dhabi dia inteiro ou safari no deserto</summary><p>Abu Dhabi já entra em 23/02 à tarde, de trem. Para o dia inteiro com o Louvre (fechado às segundas), usar o plano A do dia 23: trem 7h14, mesquita às 9h, Louvre às 11h30, volta às 16h43. Safari substituiria o Global Village de 22/02; não colocar na noite de 14 ou 24 antes dos voos.</p>', 'alternativa abu dhabi')
    t = soft_replace(t, '<summary>Palm Jumeirah</summary><p>Alternativa para parte do dia 22 ou bloco curto de 24. O mirante The View exige ingresso próprio; passeio na Palm não inclui automaticamente esse acesso. Preço, sessão e transporte devem ser verificados após escolha.</p>',
                     '<summary>The View at the Palm no pôr do sol</summary><p>O mirante entra em 22/02 às 10h15. Para ver o pôr do sol de lá, usar o plano B do dia 22: Miracle Garden de manhã e The View às 17h, em horário nobre e mais caro.</p>', 'alternativa palm')
    t = soft_replace(t, '<li>Reabertura do Museu do Futuro; acesso B-52 e D67.</li>',
                     '<li>Reabertura do Museu do Futuro; tabela de fevereiro da Etihad Rail; acesso B-52 e D67.</li>', 'pendências')
    t = soft_replace(t, '<span class="amount">AED 300</span><p>Frame (100) + Miracle Garden (a partir de 200). Global Village ainda sem preço válido para a temporada da viagem.</p><p class="small">Burj Silver opcional: + AED 378 pela referência atual.</p>',
                     '<span class="amount">AED 1.700–1.790</span><p>Por casal: Burj no pôr do sol (438), Aquarium (398), The View (230), Miracle Garden (200), Frame (105), trem ida e volta (156–236) e mesquita (20). Referências de 16/12/2026.</p><p class="small">Museu do Futuro, se reabrir: + AED 338 pelo preço anterior. Global Village e táxis à parte.</p>', 'valores dubai')
    t = soft_replace(t, 'Alternativas como cruzeiro, safari ou Abu Dhabi não devem ser somadas ao roteiro sem escolha.',
                     'Alternativas como cruzeiro ou safari não devem ser somadas ao roteiro sem escolha.', 'valores alternativas')
    t = soft_replace(t, 'Fotos específicas dos 45 locais', 'Fotos ou cartões ilustrativos dos 51 locais', 'revisão fotos')
    p.write_text(t, 'utf-8')

    p = ROOT / 'src/app.js'
    a = p.read_text('utf-8')
    a = soft_replace(a, "'Reservar Pai Thai em 21/02 e sessão do Burj em 24/02 às 14h',",
                     "'Reservar Pai Thai em 21/02','Burj 24/02 às 17h30: comprar entre 10/01 e 25/01','The View at the Palm 22/02 às 10h15: comprar entre 23/01 e 07/02','Trem Etihad Rail 23/02 (13h14 e 16h43): comprar a partir de ~26/01','Aquarium 14/02 às 14h: comprar entre 30/01 e 07/02','Dubai Frame 13/02 às 9h: comprar entre 03/02 e 10/02','Passe da Grande Mesquita 23/02 às 14h45: agendar entre 16 e 20/02','Miracle Garden 22/02: comprar entre 15 e 19/02','Museu do Futuro: acompanhar a reabertura e comprar 24/02 às 10h',", 'tarefas reservas')
    # Trechos de trem: cor e rótulo próprios no mapa e no painel do trecho.
    a = soft_replace(a, "'line-color':['match',['get','profile'],'foot','#187657','#2169a8']",
                     "'line-color':['match',['get','profile'],'foot','#187657','train','#7a4fa0','#2169a8']", 'cor trem mapa')
    a = soft_replace(a, "stroke=\"${l.profile==='foot'?'#187657':'#2169a8'}\"",
                     "stroke=\"${l.profile==='foot'?'#187657':l.profile==='train'?'#7a4fa0':'#2169a8'}\"", 'cor trem svg')
    a = soft_replace(a, "<b>${boat?'A pé + travessia':l.profile==='foot'?'A pé':'Carro / táxi'}</b>",
                     "<b>${boat?'A pé + travessia':l.profile==='foot'?'A pé':l.profile==='train'?'Trem Etihad Rail':'Carro / táxi'}</b>", 'rótulo trem')
    a = soft_replace(a, "${boat?'Inclui travessia mapeada; confirmar linha, espera e funcionamento do abra no cais.':l.profile==='car'?",
                     "${boat?'Inclui travessia mapeada; confirmar linha, espera e funcionamento do abra no cais.':l.profile==='train'?'Tempo da tabela de lançamento da Etihad Rail; o traçado no mapa acompanha a rodovia e é ilustrativo.':l.profile==='car'?", 'nota trem')
    a = soft_replace(a, "+'&travelmode='+(l.profile==='foot'?'walking':'driving');",
                     "+'&travelmode='+(l.profile==='foot'?'walking':l.profile==='train'?'transit':'driving');", 'navegação trem')
    a = soft_replace(a, '<span>● Verde: a pé / travessia</span>', '<span>● Verde: a pé / travessia</span><span>● Roxo: trem</span>', 'legenda trem')
    a = soft_replace(a, 'Mille Miglia em 03/11/2026.', 'Mille Miglia em 03/11/2026; passeios de Dubai em 16/12/2026.', 'fontes')
    p.write_text(a, 'utf-8')

    p = ROOT / 'README.md'
    r = p.read_text('utf-8')
    r = soft_replace(r, 'Fotos ou cartões ilustrativos de 46 locais', 'Fotos ou cartões ilustrativos de 51 locais', 'readme fotos')
    r = soft_replace(r, 'Setenta trechos calculados para carro e caminhada', 'Setenta e nove trechos calculados para carro, caminhada e trem', 'readme trechos')
    r = soft_replace(r, '## Executar e editar', '''## Passeios de Dubai e reservas (revisão de 16/12/2026)

| Data | Passeio | Horário | Comprar entre | Valor por adulto |
| --- | --- | --- | --- | --- |
| 13/02 sáb | Dubai Frame | 9h | 03/02 e 10/02 | AED 52,50 |
| 14/02 dom | Dubai Aquarium & Underwater Zoo | 14h–16h | 30/01 e 07/02 | AED 199 |
| 12, 14 e 24/02 | Dubai Mall + Fontes | noite, depois do iftar | não precisa | grátis |
| 22/02 seg | The View at the Palm | 10h15 | 23/01 e 07/02 | a partir de AED 115 |
| 22/02 seg | Dubai Miracle Garden | 15h15–17h45 | 15/02 e 19/02 | AED 100 |
| 23/02 ter | Trem Etihad Rail (ida 13h14, volta 16h43) | 13h14–17h47 | a partir de ~26/01 | AED 39–59 por trecho |
| 23/02 ter | Grande Mesquita Sheikh Zayed | 14h45–16h | passe online, 16/02 a 20/02 | AED 10 |
| 24/02 qua | Museum of the Future (se reabrir) | 10h | 10/01 e 25/01, se à venda | AED 169 (antes do fechamento) |
| 24/02 qua | Burj Khalifa, At the Top no pôr do sol | 17h30 | 10/01 e 25/01 | cerca de AED 219 |

**Aeroporto.** 14/02: saída do hotel às 23h15, DXB T3 por volta de 23h40 (17 min sem trânsito); EK394 às 03h40, check-in a partir de ~00h40, imigração até 02h10, portão até 02h40. 25/02: saída às 04h15–04h30, DXB por volta de 04h50; EK247 às 08h05, portão até 07h05.

**Cenários.** O Museu do Futuro está fechado desde 01/09/2026, com reabertura prevista para o 1º trimestre de 2027 sem data; se não reabrir, a manhã de 24/02 fica livre. Para o pôr do sol na Palm, o dia 22 inverte: Miracle Garden de manhã e The View às 17h. Para Abu Dhabi o dia inteiro com o Louvre, o dia 23 usa o trem das 7h14. O trem das 17h43 é o último de volta a Dubai.

Os prazos são recomendações para garantir bons horários, não exigências oficiais. A viagem cai no Ramadã (início previsto em 08/02/2027): conferir horários especiais antes de comprar.

## Executar e editar''', 'readme passeios')
    p.write_text(r, 'utf-8')

# ------------------------------------------------------------ estações (geocodificação)
STATIONS = {
    'yalayis': (['Al Yalayis Station', 'Etihad Rail Al Yalayis', 'Jumeirah Golf Estates metro station'], (55.05, 24.90, 55.30, 25.10)),
    'mbz': (['Mohamed Bin Zayed City Station', 'Etihad Rail station Mohamed Bin Zayed City', 'Etihad Rail Abu Dhabi passenger station'], (54.40, 24.25, 54.70, 24.45)),
}
if not OFFLINE and not items['yalayis'].get('geocoded'):
    for key, (queries, (x0, y0, x1, y1)) in STATIONS.items():
        found = None
        for q in queries:
            url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 5, 'viewbox': f'{x0},{y1},{x1},{y0}', 'bounded': 1})
            try:
                res = get_json(url)
            except Exception as exc:
                print(f'  geocodificação falhou para {q!r}: {exc}')
                res = []
            time.sleep(1.2)
            if res:
                found = (q, res[0])
                break
        if found:
            q, hit = found
            items[key]['xy'] = [round(float(hit['lon']), 7), round(float(hit['lat']), 7)]
            items[key]['geo'] = f"https://www.openstreetmap.org/{hit['osm_type']}/{hit['osm_id']}"
            exact = 'metro' not in q.lower()
            items[key]['geoNote'] = ('Ponto da estação no OpenStreetMap.' if exact else
                                     'Ponto na estação de metrô Jumeirah Golf Estates; a estação da Etihad Rail fica a 400 m pela passarela.')
            print(f'{key}: {q!r} → {items[key]["xy"]} ({hit.get("display_name", "")[:90]})')
        else:
            print(f'AVISO {key}: estação não encontrada; mantido ponto aproximado {items[key]["xy"]}.')
    items['yalayis']['geocoded'] = TODAY
    dump('data/itinerary.json', data)

# ------------------------------------------------------------------ fotos
def _font(name, size):
    from PIL import ImageFont
    for path in glob.glob(f'/usr/share/fonts/**/{name}', recursive=True):
        return ImageFont.truetype(path, size)
    raise SystemExit(f'Fonte {name} não encontrada (instale fonts-dejavu-core)')


def card(top, title, subtitle, facts, color='#7a4fa0'):
    from PIL import Image, ImageDraw
    W, H, S = 900, 650, 2
    im = Image.new('RGB', (W * S, H * S), '#f7f5ef'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * S, 210 * S], fill=color)
    for i in range(6):  # trilhos estilizados
        y = (60 + i * 22) * S
        d.line([0, y, W * S, y + 40 * S], fill='#f7f5ef', width=3 * S)
    d.rectangle([0, 196 * S, W * S, 210 * S], fill='#e9d6b8')
    d.text((60 * S, 258 * S), top, font=_font('DejaVuSans-Bold.ttf', 15 * S), fill=color)
    d.text((58 * S, 290 * S), title, font=_font('DejaVuSerif.ttf', 46 * S), fill='#172f35')
    d.text((60 * S, 366 * S), subtitle, font=_font('DejaVuSans.ttf', 22 * S), fill='#53686a')
    d.line([60 * S, 425 * S, (W - 60) * S, 425 * S], fill='#dce2dc', width=2 * S)
    for i, (x1, x2) in enumerate(facts):
        x = 60 + i * 270
        d.text((x * S, 452 * S), x1, font=_font('DejaVuSerif.ttf', 28 * S), fill='#172f35')
        d.text((x * S, 496 * S), x2, font=_font('DejaVuSans.ttf', 16 * S), fill='#53686a')
    d.text((60 * S, 586 * S), 'Imagem ilustrativa do projeto, sem foto de terceiros.', font=_font('DejaVuSans.ttf', 14 * S), fill='#53686a')
    im = im.resize((W, H), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=88, optimize=True)
    return buf.getvalue()


CARDS = {
    'yalayis': ('DUBAI · 23/02 · TREM PARA ABU DHABI', 'Estação Al Yalayis', 'Etihad Rail · Jumeirah Golf Estates', [('13h14', 'ida'), ('64 min', 'até MBZ City'), ('16h43', 'volta')]),
    'mbz': ('ABU DHABI · 23/02', 'Estação MBZ City', 'Etihad Rail · perto do Dalma Mall', [('14h18', 'chegada'), ('15–20 min', 'até a mesquita'), ('17h43', 'último trem')]),
}
COMMONS = {
    'palm': (['The Palm Tower Dubai', 'Palm Jumeirah aerial view', 'Palm Jumeirah from above'], ('palm tower', 'palm jumeirah', 'palm_jumeirah')),
    'aquarium': (['Dubai Aquarium Underwater Zoo tunnel', 'Dubai Aquarium Dubai Mall'], ('aquarium',)),
    'mosque': (['Sheikh Zayed Grand Mosque', 'Sheikh Zayed Mosque Abu Dhabi', 'Grand Mosque Abu Dhabi'], ('zayed', 'grand mosque')),
}
FREE = re.compile(r'^(CC BY(-SA)? [0-9.]+|CC0|Public domain)', re.I)


def commons_photo(key):
    from PIL import Image
    queries, words = COMMONS[key]
    for q in queries:
        url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({
            'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': f'filetype:bitmap {q}',
            'gsrnamespace': 6, 'gsrlimit': 15, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime', 'iiurlwidth': 960})
        try:
            pages = sorted(get_json(url).get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
        except Exception as exc:
            print(f'  Commons falhou para {q!r}: {exc}')
            continue
        for page in pages:
            info = (page.get('imageinfo') or [{}])[0]
            meta = info.get('extmetadata', {})
            lic = meta.get('LicenseShortName', {}).get('value', '')
            title = page.get('title', '')
            if info.get('mime') != 'image/jpeg' or not FREE.match(lic) or not any(w in title.lower() for w in words):
                print(f'  descartada: {title[:70]} · {info.get("mime")} · {lic}')
                continue
            req = urllib.request.Request(info['thumburl'], headers=UA)
            with urllib.request.urlopen(req, timeout=60) as res:
                im = Image.open(io.BytesIO(res.read())).convert('RGB')
            im.thumbnail((960, 960))
            buf = io.BytesIO(); im.save(buf, 'JPEG', quality=82, optimize=True)
            artist = html.unescape(re.sub(r'<[^>]+>', '', meta.get('Artist', {}).get('value', 'Wikimedia Commons'))).strip()
            print(f'{key}: {title} · {lic} · {artist[:60]}')
            return {
                'url': info['thumburl'], 'source': info['descriptionurl'], 'credit': artist[:120] or 'Wikimedia Commons',
                'license': lic, 'caption': items[key]['name'], 'title': title,
                'licenseUrl': meta.get('LicenseUrl', {}).get('value', '') or info['descriptionurl'],
                'src': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(),
            }
    return None


photos = load('data/photos.json')
changed = False
for key in NEW_ITEMS:
    if key in photos and photos[key].get('credit') != 'OFFLINE':
        continue
    entry = None
    if key in COMMONS and not OFFLINE:
        entry = commons_photo(key)
    if entry is None:
        name = items[key]['name']
        top, title, sub, facts = CARDS.get(key, ('DUBAI · FEVEREIRO 2027', name.split(' · ')[0][:22], items[key]['kind'], [('', ''), ('', ''), ('', '')]))
        entry = {'url': items[key]['source'], 'source': items[key]['source'],
                 'credit': 'OFFLINE' if OFFLINE and key in COMMONS else 'Cartão ilustrativo do projeto',
                 'license': 'Ilustração própria; sem foto de terceiros', 'caption': name, 'title': name,
                 'src': 'data:image/jpeg;base64,' + base64.b64encode(card(top, title, sub, facts)).decode()}
        if key in COMMONS and not OFFLINE:
            print(f'AVISO {key}: sem foto livre no Commons; usado cartão ilustrativo.')
    photos[key] = entry
    changed = True
if changed:
    dump('data/photos.json', photos)

# ------------------------------------------------------------------ rotas
old = load('data/routes.json')
reuse = {}
for legs in old.values():
    for leg in legs:
        if leg.get('checked') != 'OFFLINE':
            reuse.setdefault((leg['a'], leg['b'], leg['profile']), leg)
            # trechos do hotel: posição não mudou, rota vale nos dois sentidos de dia
moved = {k for k in ('yalayis', 'mbz')}


def fetch(a, b, profile):
    pa, pb = items[a]['xy'], items[b]['xy']
    osrm_profile = 'car' if profile == 'train' else profile
    url = OSRM.format(p=osrm_profile, a=f'{pa[0]:.7f},{pa[1]:.7f}', b=f'{pb[0]:.7f},{pb[1]:.7f}')
    js = get_json(url)
    route = js['routes'][0]
    steps = [s for leg in route['legs'] for s in leg['steps']]
    streets = []
    for s in steps:
        name = s.get('name') or ''
        if name and name not in streets:
            streets.append(name)
    time.sleep(1.2)  # respeitar o servidor público
    leg = {
        'a': a, 'b': b, 'profile': profile,
        'coordinates': [[round(x, 6), round(y, 6)] for x, y in route['geometry']['coordinates']],
        'distance': round(route['distance'], 1), 'duration': round(route['duration'], 1),
        'snaps': [w['distance'] for w in js['waypoints']], 'ferries': [],
        'source': url, 'streets': streets[:10], 'checked': TODAY,
    }
    if leg['distance'] < 30 or len(leg['coordinates']) < 3:
        # Os dois pontos caem na mesma via (ex.: dentro do Dubai Mall): trecho interno em linha reta.
        import math
        dx = (pb[0] - pa[0]) * 111320 * math.cos(math.radians((pa[1] + pb[1]) / 2)); dy = (pb[1] - pa[1]) * 110540
        dist = max(round(math.hypot(dx, dy) * 1.3, 1), 50.0)
        leg.update({'coordinates': [list(pa), [(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2], list(pb)], 'distance': dist,
                    'duration': round(dist / 1.2, 1), 'streets': ['Trecho interno, sem rota mapeada'], 'snaps': [0, 0]})
    if profile == 'train':
        leg.update({'duration': TRAIN_MIN * 60.0, 'streets': ['Etihad Rail'], 'source': RAIL, 'snaps': [0, 0]})
    return leg


new_routes, fetched = {}, 0
for day in data['days']:
    legs = []
    for i in range(len(day['route']) - 1):
        a, b = day['route'][i]['id'], day['route'][i + 1]['id']
        profile = day['route'][i + 1]['profile']
        key = (a, b, profile)
        if key in reuse and not ({a, b} & moved and reuse[key].get('checked') != TODAY):
            legs.append(reuse[key])
        elif OFFLINE:
            pa, pb = items[a]['xy'], items[b]['xy']
            legs.append({'a': a, 'b': b, 'profile': profile, 'coordinates': [pa, [(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2], pb],
                         'distance': 1, 'duration': 1, 'snaps': [0, 0], 'ferries': [], 'source': 'https://offline.invalid', 'streets': [], 'checked': 'OFFLINE'})
        else:
            print(f'rota {day["n"]}/02: {a} → {b} ({profile})')
            legs.append(fetch(a, b, profile)); fetched += 1
    new_routes[str(day['n'])] = legs
dump('data/routes.json', new_routes)
total = sum(map(len, new_routes.values()))
print(f'OK: {len(items)} locais, {total} trechos ({fetched} calculados agora){" — MODO OFFLINE, não publicar" if OFFLINE else ""}.')
for n in (14, 22, 23, 24, 25):
    for leg in new_routes[str(n)]:
        if leg['profile'] != 'foot':
            print(f'  {n}/02 {leg["a"]} → {leg["b"]} ({leg["profile"]}): {leg["distance"] / 1000:.1f} km, {round(leg["duration"] / 60)} min')
