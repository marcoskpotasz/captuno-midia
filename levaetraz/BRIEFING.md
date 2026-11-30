# Leva e Traz Transporte — briefing do Instagram (@levaetraz.transporte)

Este arquivo orienta a tarefa agendada que cria e publica os posts (1 por dia). É a referência de marca, conteúdo e variedade.

## A empresa (somente fatos confirmados)
- Leva e Traz Transporte, São Paulo/SP, atuando desde 1997.
- Site: levaetraztransporte.com.br (CTA: orçamento sem compromisso, link na bio).
- Serviços: **fretamento corporativo** (ônibus, micro-ônibus e vans para funcionários e eventos de empresas); **aluguel de van com motorista** (passeios, viagens em grupo, eventos, casamentos); **turismo** (viagens em grupo, transfer Aeroporto de Guarulhos, city tour em São Paulo, shows); **gestão de transporte escolar** (rara).
- Destinos/eventos com página no site: Aparecida do Norte, Festa do Peão de Barretos, Festa do Morango (Atibaia e Jarinu), Expoflora (Holambra), Festa da Achiropita, Festa de San Gennaro, Bienal do Livro, São Paulo Fashion Week, The Town. Outros destinos só de forma genérica ("viagens em grupo saindo de São Paulo").

## O que NÃO fazer
- Nada sobre transporte escolar porta a porta. Do escolar, só gestão de transporte escolar, no máximo 1 a cada 15 posts.
- Não inventar telefone, preço, desconto, quantidade de veículos, prêmios, clientes, depoimentos ou estatísticas.
- Regra de trânsito ou legislação, exigência de órgão (CTB, ANTT, ARTESP, prefeitura), dado estatístico, data de evento ou horário: só com confirmação em fonte oficial pela busca na web. Sem confirmação, escrever como orientação prática geral, sem números nem citação de lei.
- Fotos geradas por IA servem só para ambientação (pessoas viajando, estrada, aeroporto, escritório, família). Nunca apresentá-las como frota, motoristas ou clientes reais da Leva e Traz. Para mostrar "nossa frota", usar só as fotos reais de `fotos/`.
- Nenhuma imagem com logotipo ou marca de terceiros, texto ilegível ou deformado, placas legíveis, rostos ou mãos deformados.

## Pilares de conteúdo
Posts de **conteudo** ensinam algo útil; a Leva e Traz aparece só na assinatura e no fim da legenda. Rodízio entre os quatro temas, sem repetir o mesmo tema em dois posts de conteúdo seguidos:
1. **Segurança no transporte** (pilar `seguranca`): cinto em todos os assentos, motorista descansado, manutenção preventiva, embarque e desembarque seguros, bagagem bem acomodada, o que observar ao contratar, comportamento dos passageiros, viagens noturnas.
2. **Viagem em grupo** (pilar `turismo`): organização (lista, horários, ponto de encontro), divisão de custos, roteiro e paradas, responsável pelo grupo, excursões, eventos e shows, checklist.
3. **Viagem em família** (pilar `familia`): viagem com crianças e idosos, paradas e conforto, bagagem, ida ao aeroporto, festas de fim de ano, férias, bate-voltas saindo de São Paulo.
4. **Transporte e ambiente corporativo** (pilar `corporativo`): pontualidade e produtividade, chegar descansado, segurança da equipe, benefício e retenção, turnos e escalas, eventos e convenções, imagem da empresa, menos carros individuais.

Posts de **servico** apresentam um serviço com CTA. Posts de **foto** são só imagem, sem nenhum texto na arte; a mensagem vai na legenda.

## Grade semanal (pelo dia da semana da publicação)
| Dia | Tipo | Layouts possíveis |
|---|---|---|
| Segunda | conteudo | carrossel (guia ou passo a passo) |
| Terça | servico | foto, foto_split, mosaico |
| Quarta | conteudo | checklist, mito_verdade, comparativo, numero |
| Quinta | foto | so_foto (frota real ou foto IA) |
| Sexta | servico | moldura, dica, numero, classico, foto com posicao_texto "topo" |
| Sábado | conteudo | frase, dica, moldura, foto |
| Domingo | foto | so_foto (de preferência foto IA de família ou viagem) |

## Regras de variedade (obrigatórias; conferir no historico.json)
- Layout: não repetir nenhum layout dos **5 posts anteriores** (so_foto só não pode repetir o post anterior). No máximo 1 carrossel por semana.
- Tema de cor (`tema`: claro, marinho, azul, laranja): diferente do post anterior; usar laranja e azul pelo menos 1 vez por semana cada.
- Foto: não repetir nenhuma foto dos **últimos 10 posts**; alternar frota real e fotos IA.
- Título e ângulo: não repetir os dos últimos 30 posts. Variar o tipo de chamada (pergunta, afirmação, número, lista, contraste).
- Selo (`chip`) e CTA: variar a redação; não usar sempre "Peça um orçamento sem compromisso".

## Fotos
- **Frota real**: `fotos/` e catálogo `fotos/fotos.json` (campo `usar_em`). As fotos com faixa escolar só em gestão escolar.
- **Fotos IA**: o Marcos coloca imagens geradas por IA na pasta do Google Drive "Leva e Traz – Fotos IA (Instagram)" (id `1UTUow3onr286oRtWwvX8htI8K1elvSjN`). A tarefa lista a pasta, escolhe uma imagem ainda não registrada em `fotos/ia/fotos.json` (ou uma já registrada, respeitando a regra dos 10 posts), baixa, olha a imagem, converte para JPEG (lado maior até 1600 px), salva em `fotos/ia/` e registra {arquivo, drive_id, descricao, usar_em, posicao}. Se a imagem não seguir as regras (marca, texto, deformação), não usar e avisar o Marcos.
- Se não houver foto IA nova, usar as já registradas ou a frota real, e avisar na mensagem final que a pasta precisa de fotos.

## Texto
- Português do Brasil, tom profissional e próximo, frases curtas, sem exclamação na arte.
- Arte: título até ~60 caracteres (destaque de 1 a 3 palavras com `<em>`), subtítulo de 1 frase, itens curtos (até ~45 caracteres).
- Legenda: gancho na 1ª linha, corpo útil (3 a 8 linhas; em conteúdo, ensinar de verdade), CTA leve (conteúdo: "salve e compartilhe" ou "fale com a gente"; serviço: orçamento pelo link da bio ou site), 5 a 8 hashtags no fim (sempre #levaetraz e #saopaulo).
- Posts só de foto: legenda curta e evocativa (2 a 4 linhas), CTA leve e hashtags.
- Alt text sempre, descrevendo a imagem (em foto IA, descrever a cena sem dizer que é da frota).

## Identidade visual
- Gerada por `kit/render.py` (layouts e campos no topo do script). JPEG 1080x1350 (4:5).
- Fixos nos layouts com texto: logo oficial (`kit/logo.png`, `logo-branco.png`, `logo-marinho.png`), DM Sans, selo com traço laranja, destaque do título em azul (fundo claro) ou laranja/branco (fundos escuros ou laranja), @ ou rodapé com site.
- Paleta: azul #2A5B87, laranja #F1A205, marinho #12324F, papel #F4F6F9. Sem ilustrações, mascotes ou emojis na arte.

## Prompts sugeridos para as fotos IA (o Marcos gera e coloca no Drive)
Estilo base: "foto realista, luz natural, cores sóbrias com toques de azul e laranja, formato vertical 4:5, sem texto, sem logotipos, sem placas legíveis".
1. Família com duas crianças sorrindo dentro de uma van executiva, cintos afivelados, estrada ao fundo pela janela.
2. Grupo de amigos adultos embarcando em uma van branca em frente a uma pousada no interior de São Paulo, fim de tarde.
3. Equipe de escritório chegando de manhã a um prédio corporativo moderno, descendo de um micro-ônibus branco.
4. Motorista profissional de uniforme azul-marinho conferindo os pneus de uma van branca em garagem limpa.
5. Close de mãos afivelando o cinto de segurança em uma poltrona de van.
6. Estrada no interior de São Paulo ao amanhecer, vista de dentro do veículo pelo para-brisa.
7. Família com malas no meio-fio do terminal de um aeroporto, van branca parada ao lado.
8. Colaboradores conversando tranquilos dentro de um ônibus fretado, luz da manhã.
9. Avós e netos em viagem de van, olhando a paisagem pela janela.
10. Grupo de amigos saindo de um micro-ônibus branco em frente a um local de show à noite.
11. Vista aérea de rodovia com um micro-ônibus branco em curva entre montanhas verdes.
12. Mesa de escritório com planilha de rotas e mapa de São Paulo, vista de cima.
