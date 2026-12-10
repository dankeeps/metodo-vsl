---
name: vsl-tese
description: "Etapa #03 do Método VSL: constrói a tese de marketing da oferta junto com o usuário, seção por seção (ângulo, one belief, mecanismo do problema e da solução, nome do mecanismo, pontos lógicos, promessas, entregáveis, oferta, história, dores e desejos) e, no mesmo arquivo, o outline da VSL: formato, blocos com minutagem, tópicos de cada bloco, mapa de argumentos, termos oficiais, palavras proibidas e teto de estudos. Antes recolhe o material do expert e monta o banco de argumentos. No fim roda o checklist que libera a escrita. Use quando pedirem a tese de marketing, o briefing ou o one pager da própria oferta, mecanismo, nome do mecanismo, promessa ou pontos lógicos, o documento do expert, o banco de argumentos, o outline, a estrutura, o formato, a sequência ou a minutagem dos blocos, o checklist antes de escrever, ou quando quiserem começar a escrever e a tese ainda não estiver fechada."
---

# #03 — Tese de marketing

**Entra:** `02-mercado.md` aprovado e o material do expert.
**Sai:** `03-tese.md`, a tese com o outline dentro dela. Junto vão os dois arquivos de apoio: `03-expert.md` (o material bruto do expert) e `03-argumentos.md` (o banco de argumentos). Sem a tese aprovada, nenhum bloco é escrito.

A tese é o briefing da nossa oferta, no mesmo formato do raio-x dos concorrentes. A diferença é que aqui nada é extraído: tudo é **decidido**. E decidido uma vez só. Mecanismo, nome e promessa que entram na tese não voltam a ser discutidos nas etapas seguintes.

O outline faz parte da tese e fica no mesmo arquivo. É a planta do roteiro: em que formato a VSL vai ser gravada, quais são os blocos, quanto dura cada um e **onde cada argumento mora**. Não é uma etapa à parte, porque é a mesma lógica: o que a VSL defende e em que ordem ela defende.

Construímos a tese juntos, seção por seção. Você propõe, o usuário escolhe.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido: `<pasta desta skill>/../../scripts/vsl.py`.

## Antes de começar

1. `vsl.py status`. A análise de mercado precisa estar aprovada. Se o projeto aparece com a oferta a definir, pergunte o nome da oferta, do expert e o nicho, e registre com `vsl.py oferta "Nome" --expert "Nome" --nicho "nicho"`.
2. Leia `referencias/regras.md`, `referencias/blocos-da-vsl.md`, `02-mercado.md` inteiro e os raio-x.
3. Veja o exemplo de tese pronta em `referencias/exemplos/tese-exemplo.md`.

## Parte 1 — Expert e brief, antes de decidir qualquer coisa

O checklist do que falta vem **antes** da tese. Quando ele fica para depois, o roteiro chega na oferta sem entregável, sem preço, sem bônus e sem garantia.

Abra `03-expert.md`. Ele tem três partes:

**Expert (entrevista):**
1. Quais suas promessas?
2. Por que e como seu produto funciona?
3. Qual sua história?
4. Como encontrou seu método?
5. Quais as soluções do mercado?
6. Por que as soluções do mercado não funcionam?
7. Quais produtos tem?
8. Quais as provas sociais?

**Brief:**
1. Qual nome do produto?
2. Qual a oferta do produto?
3. Quais os bônus do produto?
4. Qual o mecanismo?
5. Qual história emocional?
6. Qual Discovery Story?
7. Qual Background Story?
8. Qual formato da VSL?
9. Quais as provas?

**O que a pessoa faz na prática:** as fases, os passos, a duração de cada um e os exemplos concretos (a lista de alimentos, a receita, a rotina do primeiro dia).

Como preencher:

- Peça ao usuário o que ele já tem: briefing do cliente, entrevista transcrita, página de vendas, mensagens. **Extraia** desse material as respostas e cole no arquivo com as palavras do expert. Não resuma e não melhore: este arquivo é o registro do que o expert disse.
- O que o material não responde fica `[FALTA: …]`.
- Se o material se contradiz (dois preços, duas versões da história), aponte a contradição e pergunte qual vale.
- No fim, entregue ao usuário a **lista de perguntas para o expert**: só o que ficou como FALTA, em ordem de importância para a VSL. Preço, garantia, bônus, entregáveis e provas sociais vêm primeiro.

O usuário decide se busca as respostas agora ou se segue sem elas.

## Parte 2 — A tese, seção por seção

Uma seção por vez. Mostre a proposta, ajuste com ele, grave no arquivo, passe para a próxima. Em toda decisão, traga **opções** com o raciocínio de cada uma em uma linha, diga qual você recomenda e deixe ele escolher (regra 5).

### 1. ÂNGULO DE MERCADO

Com base na brecha e na decisão de sofisticação da análise de mercado. **Ângulo:** uma frase. **Público:** quem é, o que já tentou, quem culpa.

### 2. MECANISMO DO PROBLEMA — 2 opções

O que trava o resultado sem a pessoa perceber? Qual é a causa de fundo? Quem ou o que leva a culpa? Cada opção em um parágrafo cuja primeira frase se sustenta sozinha, e com uma linha dizendo de onde ela sai: do que o expert contou, do que o mercado já usa (V1, V2, V3) ou dos dois.

### 3. MECANISMO DA SOLUÇÃO — 2 opções, e o nome — 5 opções

De que jeito o produto desfaz essa trava? O que ele tem que as soluções já tentadas pelo público não têm? A solução tem de responder ao problema escolhido no item 2, ponto por ponto, e bater com o que a pessoa faz na prática (`03-expert.md`).

Depois, o **nome do mecanismo**: curto, de conversa, com uma ponta de curiosidade, fácil de repetir. Cinco opções. O nome escolhido vai para a linha `**Nome do mecanismo:**` e vira termo oficial.

### 4. ONE BELIEF

Uma frase, nesta forma:

> Esta nova oportunidade é a chave para satisfazer seu desejo e só é alcançável através do meu novo mecanismo.

### 5. PONTOS LÓGICOS

O caminho pelo qual a tese se torna acreditável. Numerados em sequência do 1 ao último, em dois grupos: **por que a pessoa não consegue** e **por que agora vai funcionar**. Cada ponto:

```markdown
4. A afirmação, em uma frase.
   A explicação curta.
   *Prova:* o que sustenta (V2, estudo tal; ou a experiência do expert).
```

Nem todo ponto precisa de estudo. Analogia, lógica e a experiência do expert também provam (regra 9). Ponto sem nenhuma sustentação vai para o banco com ⚠️.

### 6. PROMESSAS — 3 opções para a principal

Em dois degraus: primeiro o que a pessoa passa a conseguir fazer; depois o que ela ganha com isso. Sempre com **prazo**. Depois das primárias, as secundárias.

### 7. HISTÓRIA DO EXPERT

Três partes, a partir do `03-expert.md`:

- **Background:** credenciais.
- **Emotional:** o pior momento, o ponto de virada e o que mudou depois.
- **Discovery:** como chegou ao método.

Aponte o trecho da história que mais ajuda esta VSL e diga o motivo.

### 8. ENTREGÁVEIS, OFERTA e PROVAS SOCIAIS

Parta do `03-expert.md`. Preencha a tabela da oferta (nome, preço cheio, preço, parcelas, garantia, bônus, plataforma, escassez).

### 9. DORES e DESEJOS

Da persona do mercado (`02-mercado.md`), escolha as que servem ao nosso ângulo. Mantenha a frase do público.

## Parte 3 — O banco de argumentos

`03-argumentos.md` é a munição da escrita. Ele responde: para cada ponto lógico, **o que já existe** para sustentá-lo?

Monte um grupo por ponto lógico (ou família de pontos). Em cada grupo, liste o que os raio-x e o expert já dizem sobre aquilo. Cada argumento é um item e termina com a origem:

```markdown
### 2. “O intestino decide se você emagrece” (PL 2–3)

- **Mesma comida, resultados opostos.** No estudo citado, quem tinha o intestino saudável emagreceu e quem não tinha ganhou peso. **(V2)**
- **Vinte anos de consultório.** “A paciente fazia tudo certo e voltava mais pesada.” **(EXPERT)**
- ⚠️ **Papaína:** nenhuma VSL cita mamão ou papaína. Falta sustentação.
```

Regras do banco:

- Origem sempre: `(V1)`, `(V2 + V3)`, `(EXPERT)` ou `(PESQUISA: link)`.
- Frase copiada de um concorrente vai entre aspas. O script confere se ela existe na VSL indicada.
- **Argumento de concorrente entra como o mercado usa.** Não corrija o dado e não vá atrás da fonte original por conta própria. A etiqueta já diz de onde veio.
- **⚠️** marca o que a tese afirma e o banco ainda não tem o que sustente. Para cada ⚠️, proponha ao usuário um destes caminhos: pedir ao expert, reposicionar a afirmação, sustentar com lógica ou analogia, ou pesquisar uma fonte.
- **Pesquisa na web só para cobrir um ⚠️, e só se o usuário pedir.** Para cada achado: o fato em uma linha, de onde veio (com link) e em que ponto lógico ele entra. Se a ligação com a tese for fraca, diga isso em vez de forçar. E respeite o teto: o roteiro não vai usar mais estudos do que a VSL de referência (regra 9).

Este é o único documento de munição do projeto. Não crie outro na hora de escrever.

## Parte 4 — O outline, dentro da tese

Fica no fim do `03-tese.md`, na seção OUTLINE. Ele existe para que a VSL não se repita: a mesma lista de alimentos em três blocos, o mesmo argumento contra a canetinha em quatro, a escassez dita três vezes. Tudo isso nasce de escrever sem decidir antes **onde cada coisa mora**.

Aqui não se escreve texto de VSL. Aqui se decide. Faça na ordem e mostre cada parte ao usuário antes de seguir para a próxima.

Antes, veja a minutagem da VSL de referência: `vsl.py blocos v2 --sub` (troque pelo número da referência).

### 1. FORMATO

Diga em que formato esta VSL deve ser gravada e por quê. A justificativa sai de três lugares: os formatos que aparecem em `02-mercado.md`, o que o expert tem para mostrar e o mecanismo da tese. Se houver dois formatos que servem, apresente os dois e diga qual você escolheria. A decisão é do usuário.

### 2. BLOCOS DA VSL

A lista exata de blocos, na ordem, com a função de cada um **nesta VSL** (não a definição genérica) e a duração.

| # | Bloco | Função nesta VSL | Min | Palavras |
|---|---|---|---|---|
| 01 | Lead | Abrir com o café da manhã coberto e prometer o protocolo de 14 dias | 2:45 | |
| 02 | Mecanismo do problema | … | 5:00 | |

- Numeração simples: 01, 02, 03. Sem 2.1.
- A minutagem parte da VSL de referência. Deixe a coluna Palavras vazia: o script calcula a 150 palavras por minuto.
- Pergunte ao usuário a duração total que ele quer e a duração da lead. Lead é onde ele mais costuma ter opinião.
- A ordem parte da VSL de referência (`vsl.py referencia` mostra os blocos dela). Se em DECISÕES, no `02-mercado.md`, ficou combinada uma mistura, encaixe os blocos das outras VSLs onde foi decidido. Na função de cada um desses blocos, escreva de qual VSL ele veio ("veio da V1"); a duração dele nessa VSL está em `vsl.py blocos v1 --sub`. Se você acha que outra ordem serve melhor a esta tese, proponha e explique; quem decide é o usuário.

### 3. TÓPICOS POR BLOCO

Para cada bloco, os tópicos na ordem em que vão ser ditos. É a estrutura do bloco antes do texto.

```markdown
#### 01 Lead
- gancho: o prato "saudável" coberto por panos
- virada: todos esses alimentos mantêm a inflamação ligada
- promessa: protocolo de 14 dias, com comida de verdade
- qualificação: 4 perguntas de sim ou não
- ponte: "deixa eu te explicar o que está acontecendo dentro de você"
```

O título de cada grupo começa pelo número do bloco.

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

Se ele vetar uma palavra mais tarde, no meio da escrita, ela entra aqui na hora. Essa lista é a única parte da tese que pode crescer sem desfazer a aprovação.

### 6. TETO DE ESTUDOS

```bash
vsl.py referencia
```

Sem nada depois, o comando só mostra a VSL de referência que foi escolhida na etapa #02, os blocos dela e a conta de estudos: as fontes que ela nomeia mais as vezes em que cita estudo sem dizer de quem é. A conta do script é uma pista. O número que vale sai lendo as frases que `vsl.py estudos vN` lista para ela; se a sua contagem e a do script não baterem, mostre as duas ao usuário e pergunte qual fica.

Escreva na seção `**Teto:** N` e, na tabela, quais estudos do banco vão ser usados e em que bloco. Escolha os mais fortes. O resto do banco fica de reserva.

### 7. PENDÊNCIAS ACEITAS

Liste os dados que ainda não chegaram do expert. O usuário precisa saber disso **agora**, e não descobrir no bloco da oferta.

## Parte 5 — Conferência e aprovação

```bash
vsl.py citacoes banco
vsl.py checklist tese
```

- `citacoes banco` confere as aspas e as etiquetas do banco.
- `checklist tese` confere as duas partes do arquivo. Na tese: o que está completo, o que trava e que dados estão em aberto. No outline: formato, blocos com minutagem, tópicos para todos os blocos e mapa de argumentos válido. Avisa também se algum ponto lógico ficou sem casa no mapa. Enquanto devolver `NÃO ESCREVA`, corrija.

Além do que o script confere, olhe você mesmo, bloco por bloco: **tenho no banco e no expert o que este bloco precisa?** Para cada bloco sem munição, diga o que falta.

Mostre ao usuário o resultado do checklist, os blocos com a duração total, o mapa de argumentos e a lista dos dados em aberto. Quando ele aprovar:

```bash
vsl.py aprovar tese
```

É uma aprovação só, para o arquivo inteiro. E pare. A escrita começa quando ele pedir.

Qualquer mudança no `03-tese.md` ou no banco depois disso desfaz a aprovação (menos a lista de PALAVRAS PROIBIDAS): mostre o que mudou e peça a aprovação de novo.

## Leads alternativas

A lead principal é definida aqui. Leads alternativas são escritas depois que o roteiro está pronto, na etapa #04, cada uma por um ângulo diferente. Como todas desembocam no mesmo bloco 02, vale anotar já nos tópicos da lead o que **nenhuma** lead pode adiantar.

## Não faça

- Não escolha mecanismo, nome ou promessa pelo usuário.
- Não escreva texto de VSL aqui, nem "só um rascunho da lead". A tese é briefing.
- Não deixe argumento morando em dois blocos "porque é importante". Importante é dizer bem uma vez.
- Não reabra na etapa seguinte o que foi decidido aqui. Se o usuário quiser mudar, muda-se **na tese**, e a aprovação é refeita.
- Não aprove sozinho.
