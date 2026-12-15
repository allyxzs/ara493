![ARA 493 Flashcards em ação: cartões no varal, um vira e recebe nota 4](assets/demo.gif)

# ARA 493 · Flashcards

<img src="assets/logo.svg" width="96" align="right" alt="Cartão pendurado com pregadores de madeira">

**Pendure hoje, lembre amanhã.**

Cartões de estudo com **repetição espaçada (SM-2)**, baralhos locais e
estatísticas de retenção — da família ARA 4xx: ferramentas de dev locais
e privadas que rodam na sua máquina, sem mandar nada para a nuvem.
O Flashcards é um **varal**: cada cartão pende de uma corda com barriga,
preso por dois pregadores de madeira, balança quando o mouse passa,
vira ao clicar e, depois da nota de 0 a 5, o SM-2 marca o dia em que
ele volta para a fila. Só Python stdlib, zero dependências, offline.

![O varal com os 12 cartões da demo](assets/print.png)

## O que ele faz

- **SM-2 clássico** (Wozniak): qualidade 0–5; abaixo de 3 a sequência
  recomeça com intervalo de 1 dia; acertos seguem 1 dia → 6 dias →
  intervalo × facilidade (EF, piso 1,30, início 2,50);
- **baralhos locais** em TSV (`frente<TAB>verso<TAB>baralho<TAB>tags`)
  ou JSON com o estado completo do cartão — seus arquivos, no seu disco;
- **estatísticas de retenção**: fila de hoje (atrasados primeiro),
  novos/jovens/maduros (intervalo ≥ 21 dias), retenção geral e por
  baralho, facilidade média, lapsos e "sanguessugas" (≥ 3 lapsos);
- **previsão de 7 dias** de quantos cartões vencem por dia;
- **varal web** para estudar clicando: virar, dar nota, filtrar por
  baralho, pendurar cartão novo e exportar o baralho em TSV;
- **API JSON** local para integrar com seus scripts.

Nenhum dado sai da máquina: o servidor escuta só em `127.0.0.1:4930`,
a página não usa CDN nem fontes externas e estudar acontece no
navegador. Não há sincronização, conta nem telemetria — de propósito.

## Demo

Baralho embutido de 12 cartões (Git, Python e HTTP), com data de
referência **fixa** (2026-12-14) para a saída ser sempre a mesma,
inclusive dentro de um clone git:

```console
$ ./bin/ara493 demo
ARA 493 FLASHCARDS — cartões de estudo com repetição espaçada (SM-2)
Pendure hoje, lembre amanhã
Origem: baralho embutido · referência fixa 2026-12-14
Cartões: 12 em 3 baralhos (Git, HTTP, Python)
Na fila: 8 (3 atrasados, 5 para hoje) · futuros 4
Novos 2 · jovens 8 · maduros 2 (intervalo ≥ 21 dias)
Revisões registradas: 35 · acertos (qualidade ≥ 3): 28 · retenção 80,0%
Facilidade média (EF): 2,51 · lapsos 7 · sanguessugas: c10

Retenção por baralho:
  Git      4 cartões · 4 na fila · retenção 77,8% (7/9)
  HTTP     4 cartões · 3 na fila · retenção 70,0% (7/10)
  Python   4 cartões · 1 na fila · retenção 87,5% (14/16)

Fila de hoje (mais atrasado primeiro): c10, c06, c02, c01, c03, c04, c09, c12

Previsão dos próximos 7 dias (hoje inclui os atrasados):
  2026-12-14   8 ▮▮▮▮▮▮▮▮
  2026-12-15   1 ▮
  2026-12-16   1 ▮
  2026-12-17   0
  2026-12-18   0
  2026-12-19   0
  2026-12-20   1 ▮

SM-2 no cartão c01 (repetições 3, EF 2,60, intervalo 16 dias):
  qualidade 2 (quase): repetições 0, EF 2,28, volta em 1 dia(s) (2026-12-15)
  qualidade 3 (difícil): repetições 4, EF 2,46, volta em 42 dia(s) (2027-01-25)
  qualidade 4 (bom): repetições 4, EF 2,60, volta em 42 dia(s) (2027-01-25)
  qualidade 5 (fácil): repetições 4, EF 2,70, volta em 42 dia(s) (2027-01-25)
```

![Previsão de 7 dias desenhada como cartões no varal](assets/grafico.svg)

O gráfico acima é gerado pelo próprio código (`./bin/ara493 grafico`)
e conferido byte a byte no CI. Repare no cartão **c10** (ETag fraco):
3 lapsos, EF 2,18 — é a sanguessuga do varal, candidata a ser
reescrita em duas perguntas menores.

## Como rodar

Requer Python 3.10+ (só stdlib).

```console
./bin/ara493 demo [--json]                 # baralho embutido
./bin/ara493 analise exemplo/baralho.tsv   # seu baralho local (alias: scan)
./bin/ara493 analise baralho.json --data 2026-12-20 --json
./bin/ara493 serve                         # varal em http://127.0.0.1:4930
./bin/ara493 grafico                       # regenera assets/grafico.svg
./bin/ara493 help
make test                                  # suíte unittest (24 testes)
make check                                 # testes + demo + diff do gráfico
```

### Formato do baralho

TSV, um cartão por linha (`#` comenta):

```tsv
Git: como reescrever os últimos 3 commits?	git rebase -i HEAD~3	Git	rebase
HTTP: 304 significa o quê?	Not Modified: use a cópia do cache	HTTP	cache
```

Ou JSON com o estado do SM-2 (`repeticoes`, `facilidade`, `intervalo`,
`vencimento`, `lapsos`, `historico`) para retomar de onde parou.
O exemplo em [`exemplo/baralho.tsv`](exemplo/baralho.tsv) tem 4 cartões
novos: `analise` mostra os 4 na fila, retenção ainda sem dados.

## O varal web e a API

`serve` sobe **só em 127.0.0.1:4930** uma parede rebocada com cordas
de varal: cartões pautados pendurados por pregadores de madeira
(desenhados em SVG), faixa colorida por baralho, balanço ao passar o
mouse, virada 3D ao clicar (ou Enter/Espaço) e botões de nota 0–5 que
recalculam o SM-2 na hora. Embaixo, o "cesto de hoje" com as
estatísticas e um caderno pautado para pendurar cartão novo e exportar
TSV. Página única, offline, fontes do sistema.

| Rota | Método | O que faz |
| --- | --- | --- |
| `/` | GET | o varal |
| `/api/saude` | GET | `{"ok": true, "agente": 493, "porta": 4930}` |
| `/api/demo` | GET | cartões, estatísticas e simulação SM-2 da demo |
| `/api/revisar` | POST | aplica o SM-2: `{qualidade, repeticoes, facilidade, intervalo, historico, data}` → cartão atualizado |
| `/api/analisar` | POST | `{texto, data}` com baralho TSV/JSON → cartões + estatísticas |

Erros seguem o combinado: **400** para entrada inválida (ex.:
qualidade 9), **404** para rota desconhecida, **405** para método
errado na rota certa.

```console
$ curl -s -X POST 127.0.0.1:4930/api/revisar -H 'Content-Type: application/json' \
    -d '{"repeticoes":3,"facilidade":2.6,"intervalo":16,"historico":[5,4,5],"qualidade":4,"data":"2026-12-14"}'
{"cartao": {"id": "c01", ..., "repeticoes": 4, "facilidade": 2.6,
            "intervalo": 42, "vencimento": "2027-01-25", ...}}
```

## Testes

```console
$ make test
Ran 24 tests in ...s
OK
```

A suíte cobre a escada de intervalos do SM-2 (1 → 6 → ×EF), o piso de
facilidade, lapso só depois da primeira revisão, os valores-âncora da
demo (fila 8, retenção 80,0%, previsão `[8,1,1,0,0,0,1]`), leitura
TSV/JSON e seus erros, o gráfico byte a byte, a página offline e a API
200/400/404/405 num servidor efêmero.

## Estrutura

```
bin/ara493                 lançador (só stdlib)
src/flashcards/core.py     SM-2, baralhos, estatísticas, demo embutida
src/flashcards/report.py   relatório de texto
src/flashcards/grafico.py  SVG da previsão de 7 dias
src/flashcards/web.py      o varal (HTML/CSS/JS à mão, offline)
src/flashcards/server.py   servidor 127.0.0.1:4930 + API JSON
src/flashcards/cli.py      demo / analise / serve / grafico / help
exemplo/baralho.tsv        baralho de exemplo
tools/make_assets.py       gera print.png e demo.gif (PIL, 820×460)
tests/test_flashcards.py   24 testes unittest
assets/                    logo.svg, grafico.svg, print.png, demo.gif
```

## Limitações honestas

- É SM-2 clássico, não FSRS: sem otimização de parâmetros por
  histórico nem "fuzz" de intervalos — previsível de propósito.
- O varal web estuda em memória: recarregar volta à demo. Para guardar
  o estado, exporte o TSV ou use a API/`analise` com seu arquivo JSON.
- Sem imagens/áudio nos cartões, sem sincronização entre máquinas e
  sem importador de `.apkg` — texto puro, local, simples de auditar.
- A retenção é a fração de notas ≥ 3 no histórico registrado; cartões
  sem histórico não entram na conta (mostra `—`, não inventa número).

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
