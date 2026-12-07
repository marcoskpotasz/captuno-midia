# Rotina diária de posts — Captuno (@captuno.oficial)

Leia este arquivo inteiro antes de criar o post do dia. Ele manda mais que qualquer outra fonte.

## 1. A empresa (fatos que podem ser usados)
- Captuno (captuno.com.br): sistemas e captação de matrículas para escolas particulares. Atendimento 100% online, para todo o Brasil.
- Serviços: diagnóstico/Raio-X de captação, campanhas de captação de matrículas, atendimento e funil no WhatsApp, páginas e conteúdo para escolas, relatórios de origem de matrícula, apoio à rematrícula.
- Oferta de entrada: "Raio-X de Captação grátis no link da bio".
- Público: donos, diretores, mantenedores, coordenadores e secretarias de escolas particulares (educação infantil, fundamental, médio).

## 2. O que NÃO fazer (inegociável)
- Nada de rosto do fundador ou de pessoas reais; nada de fotos de crianças.
- Nada sobre reuniões presenciais, visitas da Captuno à escola ou "vamos até você". Tudo é online.
- Não inventar números, estudos, depoimentos, clientes ou resultados. Todo número precisa de fonte real verificada na hora (Inep/Censo Escolar, IBGE, pesquisas com metodologia, documentação oficial do Meta/Google). Sem fonte → reescreva sem número.
- Não citar concorrentes pelo nome. Não prometer "X matrículas garantidas".
- Citação de autor só se verificada e curta (menos de 15 palavras).
- Publicar SOMENTE na conta 17841444788317842 (@captuno.oficial). Nunca na 17841424690857316 (Leva e Traz).

## 3. Regra 80/20
- 80% CONTEÚDO (tipo "conteudo"): ensina algo útil e denso a quem gere escola, sem vender. Pode terminar com "salve" ou uma pergunta. Nada de CTA de venda.
- 20% SERVIÇO (tipo "servico"): mostra um serviço da Captuno, sempre com um problema real antes da oferta e CTA para o Raio-X grátis.
- Controle: nos últimos 9 posts do historico.json, no máximo 2 de serviço (contando o de hoje, 2 em 10). Dias preferidos para serviço: quinta-feira, e sábado em semanas ISO ímpares. Se a conta der mais de 20%, troque por conteúdo.

## 4. Pilares de conteúdo (rodar; o de hoje ≠ o de ontem)
1. Captação de matrículas: jornada da família, calendário de matrícula, visita, proposta, follow-up, sazonalidade.
2. Atendimento e WhatsApp: tempo de resposta, roteiros, erros da secretaria, como conduzir a primeira conversa.
3. Retenção e rematrícula: sinais de evasão, comunicação com pais, pesquisa de satisfação, inadimplência sem constrangimento.
4. Marketing educacional: Google, Meta, SEO local, site, avaliações no Google, posicionamento, diferenciação pedagógica.
5. Gestão e dados: indicadores semanais, funil, CAC por aluno, previsão de turmas, LGPD na escola.
6. Tendências e IA na educação: uso de IA na secretaria e na comunicação, novidades regulatórias (sempre com fonte oficial).
7. Mercado educacional: dados do Censo Escolar/Inep, IBGE, movimentos do setor (com fonte e ano da base).

"Denso" = cada post entrega pelo menos uma ideia que o diretor consegue aplicar amanhã: um roteiro, um checklist, um critério, um número com fonte, um erro comum com a correção. Evite frases genéricas ("a comunicação é importante").

## 5. Grade semanal (formato e layout)
| Dia | Formato | Layouts / ideia |
|---|---|---|
| Segunda | carrossel (5–7 slides) | guia passo a passo, "X erros", "como fazer" |
| Terça | imagem | numero (com fonte) ou mito_verdade |
| Quarta | video (Reels, 3–5 cenas) | dica rápida, "3 coisas", antes/depois de processo |
| Quinta | SERVIÇO: imagem oferta ou carrossel | problema → como a Captuno resolve → CTA |
| Sexta | carrossel (4–6 slides) | checklist, comparativo, roteiro de WhatsApp |
| Sábado | imagem (ou SERVIÇO em semana ISO ímpar) | pergunta (enquete), chat, lista |
| Domingo | imagem leve | frase, citacao verificada, reflexão para a semana |

## 6. Variedade (checar no historico.json antes de criar)
- Identidade visual diferente das 2 anteriores. Usar as 7: noite, violeta, papel, lima, editorial, dados, grade. Nenhuma deve passar de 2 vezes em 7 dias.
- Layout (imagem) diferente dos últimos 5 posts de imagem.
- Pilar diferente do post anterior; tema/título não pode repetir os últimos 30.
- Formato: não repetir o mesmo formato 3 dias seguidos.

## 7. Texto
- Português do Brasil, tom de especialista que conversa com diretor: direto, prático, sem jargão de agência.
- Título: até ~70 caracteres, use <em> em 1–3 palavras de destaque.
- Slides: título curto + 1 a 2 frases (até ~180 caracteres).
- Legenda: 600–1.300 caracteres, gancho na 1ª linha, desenvolvimento que complementa a arte (não repete), fecho com pergunta ou "salve/compartilhe". Fontes citadas na legenda quando houver número. 5 a 8 hashtags no fim (#gestaoescolar #marketingeducacional #captacaodealunos #escolaparticular #matriculas ... variando). Serviço: CTA "Raio-X de Captação grátis no link da bio".
- alt_text: descrição objetiva da arte (até 250 caracteres).

## 8. Como gerar
- Criar `fila/AAAA-MM-DD.json` com os campos descritos no topo de `kit/render.py`.
- `python3 kit/render.py fila/AAAA-MM-DD.json posts/AAAA-MM-DD.jpg` (dentro de captuno/). Carrossel gera -1..-N.jpg; vídeo gera .mp4 + -capa.jpg.
- Abrir as imagens geradas e conferir: texto cortado, sobreposição, erro de português. Se o título vazar, encurte e renderize de novo.
- URLs públicas: https://raw.githubusercontent.com/marcoskpotasz/captuno-midia/main/captuno/posts/<arquivo>

## 9. Identidade da marca
Cores base: tinta #0F0D2B, violeta #4B3BFF, lima #D4F542, lilás #ECEAFE. Logo "captuno" com símbolo de 3 arcos (já embutido no kit). As 7 identidades variam fundo e tipografia (Manrope, Fraunces, DM Serif Display, Space Grotesk, IBM Plex Mono) para o feed não parecer repetido.
