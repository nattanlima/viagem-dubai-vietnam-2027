# Dubai e Vietnã · fevereiro de 2027

Apresentação interativa de uma viagem a dois, com roteiro por dia, fotografias dos locais, trajetos pelas ruas e avisos de horário, acesso e reserva.

**[Abrir a apresentação](https://nattanlima.github.io/viagem-dubai-vietnam-2027/)**

## O que há no projeto

- Quinze dias de viagem, entre 11 e 25 de fevereiro de 2027.
- Fotos ou cartões ilustrativos de 46 locais, com ampliação e créditos.
- Setenta trechos calculados para carro e caminhada, incluindo restaurantes, hotéis e aeroportos.
- Mapa interativo com OpenFreeMap / OpenStreetMap, via MapLibre GL JS.
- Avisos em vermelho para horários, reservas e restrições que exigem atenção.
- Download de uma cópia da apresentação; roteiro e fotos disponíveis offline.

O mapa completo e os links externos precisam de internet. Tempos de deslocamento não incluem trânsito ao vivo, filas ou esperas. Hotéis, mesas e ingressos apresentados como propostas continuam sujeitos a confirmação.

## Dia 14/02: dia leve antes do voo para Hanói

| Horário local | Programa |
| --- | --- |
| Até 11h30 | Café, banho e organização das malas no hotel |
| 11h30–12h | Checkout; deixar as malas na guarda do hotel |
| 12h30–17h30 | Dubai Mall a pé: almoço sem pressa, Burj por fora e cafés |
| 18h–21h30 | Fontes e jantar casual sem reserva na região |
| 22h15 | Voltar a pé ao hotel, retirar e conferir as malas |
| 23h15 | Transfer do hotel para DXB Terminal 3 |
| Por volta de 00h de 15/02 | Chegada planejada ao aeroporto; voo às 03h40 |

Nenhum passeio saiu do roteiro: o Burj Khalifa passou para 24/02 (sessão das 14h) e Madinat Jumeirah + Pai Thai para a noite de 21/02. Após o checkout, o roteiro não conta com acesso ao quarto ou banho. A primeira estadia em Dubai considera 11–14/02, três diárias, com chegada após meia-noite de 12/02. O hotel indicado no mapa permanece uma sugestão.

## Hotel em Hanói

**Acoustic Hotel & Spa**, 39 Thợ Nhuộm, escolhido em 06/10/2026 para 15–21/02. Reservar Premier Suite ou prédio Acoustic Premium, quarto de fundos, e garantir quarto até 17h30 em 20/02. Confirmar se há elevador. Ainda sem reserva.

## Dia 20/02: almoço no restaurante visitado por Obama

O **Bún Chả Hương Liên**, na **24 Lê Văn Hưu**, entra das **12h30 às 13h45**, entre Hỏa Lò e o Museu Nacional. É o restaurante onde Barack Obama jantou com Anthony Bourdain em 23/05/2016. A ficha do Guia MICHELIN informa funcionamento diário das 08h às 20h e pagamento em dinheiro; reconfirmar para fevereiro de 2027. [Guia MICHELIN](https://guide.michelin.com/vn/en/ha-noi/ha-noi_2974158/restaurant/bun-cha-huong-lien) · [Registro da visita](https://vnexpress.net/ong-obama-goi-2-suat-bun-cha-ha-noi-3407803.html).

O Museu Nacional passa para 14h, a Ópera fica como parada breve opcional e o retorno ao hotel ocorre às 16h. Permanecem o jantar no Spice Garden às 18h e o transfer para HAN às 20h15. Nenhuma reserva de mesa foi feita.

## Dia 21/02: café da Ferrari na ida para Madinat

| Horário local | Programa |
| --- | --- |
| 15h30 | Saída do hotel de carro |
| 15h45–16h45 | Mille Miglia Gallery & Café, Al Quoz Industrial 1 |
| 17h–19h15 | Madinat Jumeirah, pôr do sol nos canais |
| 19h30–21h30 | Jantar no Pai Thai |

O **Mille Miglia** é um café-galeria independente dedicado à Ferrari, com um F1 da Scuderia exposto e memorabilia autografada. Fica na Sheikh Zayed Road, no caminho entre Downtown e Madinat. Google Maps informa 10h–20h todos os dias (consulta de 03/11/2026); o horário do Ramadã precisa ser confirmado. Se não abrir à tarde, a parada passa para as 10h de 22/02, na ida para a Marina.

## Executar e editar

O arquivo `index.html` é uma distribuição completa, com bibliotecas, fotos e dados incorporados. Pode ser aberto diretamente no navegador ou servido localmente:

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Abra `http://127.0.0.1:8000/`. Para editar, altere os arquivos em `src/` e `data/`, depois gere novamente:

```sh
python scripts/build.py
python tests/check_release.py
npm ci
npm test
```

`data/itinerary.json` define o roteiro; `data/routes.json` contém os percursos já calculados. Uma alteração de pontos ou ordem de visita requer atualizar também as rotas. O build não consulta serviços de roteamento nem faz reservas.

## Fontes e conteúdo público

Fontes de pesquisa e créditos fotográficos estão na apresentação. Referências privadas da planilha, comprovantes de voo, códigos de reserva, capturas pessoais e material intermediário não fazem parte deste repositório. A versão pública contém as datas e o roteiro proposto.

Consulte [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) para atribuições e condições dos materiais de terceiros. A publicação do repositório não transfere os direitos das fotografias.
