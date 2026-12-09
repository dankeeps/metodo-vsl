---
name: vsl-outline
description: "Etapa #04 do Método VSL: monta o outline, a planta do roteiro, antes de escrever qualquer bloco: formato da VSL, sequência de blocos com minutagem, tópicos de cada bloco, mapa de argumentos (em que bloco cada argumento mora), termos oficiais, palavras proibidas e teto de estudos. Roda o checklist que libera a escrita. Use quando pedirem o outline, a estrutura, o formato ou a sequência de blocos da VSL, a minutagem de cada bloco, o checklist antes de escrever, ou quando quiserem começar a escrever e o outline ainda não existir."
---

# #04 — Outline

**Entra:** a tese aprovada (`03-tese.md`, `03-argumentos.md`) e a análise de mercado.
**Sai:** `04-outline.md` aprovado. Sem ele, nenhum bloco é escrito.

O outline é a planta. Ele existe para que a VSL não se repita: a mesma lista de alimentos em três blocos, o mesmo argumento contra a canetinha em quatro, a escassez dita três vezes. Tudo isso nasce de escrever sem decidir antes **onde cada coisa mora**.

Aqui não se escreve texto de VSL. Aqui se decide.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido: `<pasta desta skill>/../../scripts/vsl.py`.

## Antes de começar

1. `vsl.py status`. A tese precisa estar aprovada.
2. Leia `referencias/regras.md`, `referencias/blocos-da-vsl.md`, a tese, o banco de argumentos e `02-mercado.md`.
3. Veja a minutagem da VSL de referência: `vsl.py blocos v2 --sub` (troque pelo número da referência).

## Passo a passo

Faça na ordem. Mostre cada parte ao usuário antes de seguir para a próxima, e **não comece a escrever nada**.

### 1. FORMATO

Diga em que formato esta VSL deve ser gravada e por quê. A justificativa sai de três lugares: os formatos que aparecem em `02-mercado.md`, o que o expert tem para mostrar e o mecanismo da tese. Se houver dois formatos que servem, apresente os dois e diga qual você escolheria. A decisão é do usuário.

### 2. SEQUÊNCIA DE BLOCOS

A lista exata de blocos, na ordem, com a função de cada um **nesta VSL** (não a definição genérica) e a duração.

| # | Bloco | Função nesta VSL | Min | Palavras |
|---|---|---|---|---|
| 01 | Lead | Abrir com o café da manhã coberto e prometer o protocolo de 14 dias | 2:45 | |
| 02 | Mecanismo do problema | … | 5:00 | |

- Numeração simples: 01, 02, 03. Sem 2.1.
- A minutagem parte da VSL de referência. Deixe a coluna Palavras vazia: o script calcula a 150 palavras por minuto.
- Pergunte ao usuário a duração total que ele quer e a duração da lead. Lead é onde ele mais costuma ter opinião.
- A ordem parte de BLOCOS DA VSL da tese. Se você acha que outra ordem serve melhor, proponha e explique; não troque sozinho.

### 3. TÓPICOS POR BLOCO

Para cada bloco, os tópicos na ordem em que vão ser ditos. É a estrutura do bloco antes do texto.

```markdown
### 01 Lead
- gancho: o prato "saudável" coberto por panos
- virada: todos esses alimentos mantêm a inflamação ligada
- promessa: protocolo de 14 dias, com comida de verdade
- qualificação: 4 perguntas de sim ou não
- ponte: "deixa eu te explicar o que está acontecendo dentro de você"
```

O título de cada grupo leva o número do bloco.

### 4. MAPA DE ARGUMENTOS

A parte mais importante do outline. **Cada argumento mora em um bloco só.**

| ID | Argumento | Mora em | Palavras-chave | Lembrete em |
|---|---|---|---|---|
| PL4 | A lista dos alimentos que parecem saudáveis | 02 | pão integral, iogurte, granola, peito de peru | 05 |
| PL9 | A caneta trata o efeito e o peso volta | 05 | canet, injeção | 08 |
| ESCASSEZ | Vagas com o botão verde | 08 | botão verde, vagas | 09 |

- **ID:** `PL<n>` para ponto lógico da tese (`PL4`, `PL5-7` para um grupo). Para o resto, um nome curto: `LISTA-ALIMENTOS`, `ANCORA-PRECO`, `GARANTIA`, `DEPOIMENTOS`.
- **Mora em:** o número de **um** bloco.
- **Palavras-chave:** de 2 a 5 termos que só aparecem quando esse argumento é dito. É por eles que o script vigia. Pode ser o começo da palavra: `canet` pega caneta e canetinha.
- **Lembrete em:** os blocos onde o argumento pode voltar em uma ou duas frases.

O que entra no mapa: todos os pontos lógicos, cada prova e cada estudo, as listas, as histórias, a âncora de preço, a garantia, a escassez, a chamada para a ação, os depoimentos.

Três fronteiras para decidir aqui, e não na hora de escrever (detalhes em `referencias/blocos-da-vsl.md`):

1. **Lead × mecanismo do problema:** o que a lead mostra e o que ela guarda.
2. **Mecanismo da solução × Product Build Up:** o primeiro explica por que funciona; o segundo, o que a pessoa recebe. As fases são explicadas por inteiro em um só.
3. **Prova × oferta × fechamento:** onde ficam os depoimentos, a escassez e a chamada final.

### 5. TERMOS OFICIAIS e PALAVRAS PROIBIDAS

**Termos oficiais:** o nome do mecanismo, do produto, das fases e dos apelidos, com uma grafia só. Na coluna "Não usar", as variações que não devem aparecer.

**Palavras proibidas:** pergunte ao usuário se há palavra, imagem ou comparação que ele não quer no roteiro. Uma por linha. Com `*` no fim pega a família inteira: `incend*` pega incêndio, incendiar, incendiando.

Se ele vetar uma palavra mais tarde, no meio da escrita, ela entra aqui na hora.

### 6. TETO DE ESTUDOS

```bash
vsl.py referencia
```

Sem nada depois, o comando só mostra a VSL de referência que foi escolhida na etapa #02, os blocos dela e a conta de estudos: as fontes que ela nomeia mais as vezes em que cita estudo sem dizer de quem é. A conta do script é uma pista. O número que vale é o da seção PROVAS do raio-x dela; se os dois não baterem, mostre os dois ao usuário e pergunte qual fica.

Escreva na seção `**Teto:** N` e, na tabela, quais estudos do banco vão ser usados e em que bloco. Escolha os mais fortes. O resto do banco fica de reserva.

### 7. PENDÊNCIAS ACEITAS

Liste os dados que ainda não chegaram do expert e vão entre colchetes no texto. O usuário precisa saber disso **agora**, e não descobrir no bloco da oferta.

### 8. Checklist

```bash
vsl.py checklist outline
```

Ele confere se há formato, sequência com minutagem, tópicos para todos os blocos e mapa de argumentos válido. Avisa também se algum ponto lógico da tese ficou sem casa. Enquanto devolver `NÃO ESCREVA`, corrija.

Além do que o script confere, olhe você mesmo, bloco por bloco: **tenho no banco e no expert o que este bloco precisa?** Para cada bloco sem munição, diga o que falta.

### 9. Aprovação

Mostre ao usuário a sequência de blocos com a duração total, o mapa de argumentos e as pendências. Quando ele aprovar:

```bash
vsl.py aprovar outline
```

E pare. A escrita começa quando ele pedir.

## Leads alternativas

A lead principal é definida aqui. Leads alternativas são escritas depois que o roteiro está pronto, na etapa #05, cada uma por um ângulo diferente. Como todas desembocam no mesmo bloco 02, vale anotar já nos tópicos da lead o que **nenhuma** lead pode adiantar.

## Não faça

- Não escreva bloco nenhum aqui, nem "só um rascunho da lead".
- Não reabra mecanismo, nome ou promessa. Se precisar mudar, volta-se à tese.
- Não deixe argumento morando em dois blocos "porque é importante". Importante é dizer bem uma vez.
- Não aprove sozinho.
