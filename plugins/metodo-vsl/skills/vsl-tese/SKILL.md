---
name: vsl-tese
description: "Etapa #03 do Método VSL: constrói a tese de marketing da oferta junto com o usuário, seção por seção: ângulo, one belief, mecanismo do problema e da solução, nome do mecanismo, pontos lógicos, promessas, entregáveis, oferta, história do expert, dores e desejos. Antes disso recolhe o material do expert (entrevista e brief) e, depois, monta o banco de argumentos que vai sustentar a escrita. Use quando pedirem para montar a tese de marketing, o briefing da oferta, o one pager da própria oferta, definir mecanismo, nome do mecanismo, promessa ou pontos lógicos, preencher o documento do expert ou montar o banco de argumentos."
---

# #03 — Tese de marketing

**Entra:** `02-mercado.md` aprovado e o material do expert.
**Sai:** `03-expert.md` (material bruto), `03-tese.md` (a tese) e `03-argumentos.md` (o banco de argumentos).

A tese é o briefing da nossa oferta, no mesmo formato do raio-x dos concorrentes. A diferença é que aqui nada é extraído: tudo é **decidido**. E decidido uma vez só. Mecanismo, nome e promessa que entram na tese não voltam a ser discutidos nas etapas seguintes.

Construímos a tese juntos, bloco por bloco. Você propõe, o usuário escolhe.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido: `<pasta desta skill>/../../scripts/vsl.py`.

## Antes de começar

1. `vsl.py status`. A análise de mercado precisa estar aprovada.
2. Leia `referencias/regras.md`, `02-mercado.md` inteiro e os raio-x.
3. Veja o exemplo de tese pronta em `referencias/exemplos/tese-exemplo.md`.

## Parte 1 — Expert e brief, antes de decidir qualquer coisa

O checklist do que falta vem **antes** da tese. Quando ele fica para depois, o roteiro sai cheio de colchete: sem entregável, sem preço, sem bônus, sem garantia.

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

- Peça ao usuário o que ele já tem: briefing do cliente, entrevista transcrita, página de vendas, mensagens. **Extraia** desse material as respostas e cole no arquivo com as palavras do expert. Não resuma e não melhore: este arquivo é fonte, igual à transcrição de um concorrente.
- O que o material não responde fica `[FALTA: …]`. Não preencha com o que seria plausível.
- Se o material se contradiz (dois preços, duas versões da história), aponte a contradição e pergunte qual vale.
- No fim, entregue ao usuário a **lista de perguntas para o expert**: só o que ficou como FALTA, em ordem de importância para a VSL. Preço, garantia, bônus, entregáveis e provas sociais vêm primeiro.

O usuário decide se busca as respostas agora ou se segue com colchetes. Se seguir, cada colchete fica combinado.

## Parte 2 — A tese, seção por seção

Uma seção por vez. Mostre a proposta, ajuste com ele, grave no arquivo, passe para a próxima. Em toda decisão, traga **opções** com o raciocínio de cada uma em uma linha, diga qual você recomenda e deixe ele escolher (regra 6).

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

Nem todo ponto precisa de estudo. Analogia, lógica e a experiência do expert também provam (regra 10). Ponto sem nenhuma sustentação vai para o banco com ⚠️.

### 6. PROMESSAS — 3 opções para a principal

Em dois degraus: primeiro o que a pessoa passa a conseguir fazer; depois o que ela ganha com isso. Sempre com **prazo**. Os números e os prazos saem do expert e do que o mercado promete. Se o expert não deu número, a promessa leva colchete; não invente resultado. Depois das primárias, as secundárias.

### 7. HISTÓRIA DO EXPERT

Três partes, tiradas do `03-expert.md`:

- **Background:** credenciais.
- **Emotional:** o pior momento, o ponto de virada e o que mudou depois.
- **Discovery:** como chegou ao método.

Aponte o trecho da história que mais ajuda esta VSL e diga o motivo. Não enfeite: detalhe que o expert não contou fica em colchete.

### 8. ENTREGÁVEIS, OFERTA e PROVAS SOCIAIS

São dados, e não decisões. Vêm do expert. Preencha a tabela da oferta (nome, preço cheio, preço, parcelas, garantia, bônus, plataforma, escassez real). O que não veio fica em colchete e entra na lista de pendências.

Depoimento só o real, com o nome e o número que o expert passou.

### 9. DORES e DESEJOS

Da persona do mercado (`02-mercado.md`), escolha as que servem ao nosso ângulo. Mantenha a frase do público.

### 10. BLOCOS DA VSL (ORDEM)

Só a ordem dos blocos, um por linha. A minutagem e os tópicos são da etapa #04.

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
- Frase copiada vai entre aspas. O script confere se ela existe na VSL indicada.
- **Argumento de concorrente entra como o mercado usa.** Não corrija o dado e não vá atrás da fonte original por conta própria. A etiqueta já diz de onde veio.
- **⚠️** marca o que a tese afirma e nenhuma fonte sustenta. Para cada ⚠️, proponha ao usuário um destes caminhos: pedir ao expert, reposicionar a afirmação, sustentar com lógica ou analogia, ou pesquisar uma fonte.
- **Pesquisa na web só para cobrir um ⚠️, e só se o usuário pedir.** Para cada achado: o fato em uma linha, de onde veio (com link) e em que ponto lógico ele entra. Se a ligação com a tese for fraca, ou se não houver prova boa, diga isso em vez de forçar. E respeite o teto: o roteiro não vai usar mais estudos do que a VSL de referência (regra 10).

Este é o único documento de munição do projeto. Não crie outro na hora de escrever.

## Parte 4 — Conferência e aprovação

```bash
vsl.py citacoes banco
vsl.py checklist tese
```

- `citacoes banco` confere as aspas e as etiquetas do banco.
- `checklist tese` diz o que está completo, o que trava e que dados faltam. Enquanto houver item essencial faltando, ele devolve `NÃO SEGUE`.

Mostre ao usuário o resultado do checklist e a lista de dados que vão virar colchete. Quando ele aprovar:

```bash
vsl.py aprovar tese
```

E pare. O outline só começa quando ele pedir.

## Não faça

- Não escolha mecanismo, nome ou promessa pelo usuário.
- Não invente dado do expert. Colchete.
- Não escreva texto de VSL aqui. A tese é briefing.
- Não reabra na etapa seguinte o que foi decidido aqui. Se o usuário quiser mudar, muda-se **na tese**, e a aprovação é refeita.
