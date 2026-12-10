---
name: vsl-mercado
description: "Etapa #02 do Método VSL: análise de mercado. Coloca os raio-x dos concorrentes lado a lado e compara a estrutura das VSLs (ordem dos blocos e minutagem), o nível de sofisticação, os mecanismos, as promessas, as ofertas, as provas e a persona, para achar o padrão do nicho e as brechas. Termina com a escolha da VSL de referência. Use quando pedirem para comparar as VSLs, comparar os outlines, achar o padrão do mercado, montar a análise de mercado ou a bíblia do nicho, ou escolher a VSL de referência."
---

# #02 — Análise de mercado

**Entra:** os raio-x aprovados (etapa #01).
**Sai:** `02-mercado.md`, com a VSL de referência escolhida.

É aqui que as VSLs se encontram pela primeira vez. A pergunta da etapa:

> Compare a estrutura das 3 VSLs e me diga se tem algum padrão. Compare os outlines delas.

A análise de mercado é o documento que as etapas seguintes consultam para saber o que funciona no nicho. Ela ocupa o lugar da "bíblia do nicho": é um arquivo só, e não se refaz depois.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido: `<pasta desta skill>/../../scripts/vsl.py`.

## Antes de começar

1. `vsl.py status`. Todos os raio-x precisam estar aprovados. Se faltar algum, diga qual e pare: comparar raio-x incompleto dá padrão falso.
2. Leia `referencias/regras.md`.
3. Leia os raio-x inteiros. **Nesta etapa nada novo é tirado das transcrições.** Tudo sai dos raio-x. Se faltar uma informação, o conserto é no raio-x daquele concorrente, e não aqui.

## Passo a passo

### 1. Estrutura

```bash
vsl.py comparar
```

O script imprime três tabelas: a ordem dos blocos de cada VSL com a duração, onde cada parte começa e quanto dura, e a ordem resumida. Cole as três em **ESTRUTURA** e escreva a leitura embaixo:

- **Padrão:** o que as VSLs têm em comum. Que blocos todas têm, em que ordem, quanto tempo levam até a oferta, quanto dura a lead.
- **Diferenças:** quem foge do padrão e como.

Sempre com a contagem: "3/3 abrem com demonstração", "2/3 colocam a história depois do mecanismo".

### 2. Sofisticação do mercado

O nível de cada VSL, lado a lado, e o que isso pede da nossa. A decisão que sai daqui é uma destas três: **sofisticar o mecanismo**, **simplificar a mensagem** ou **criar um ângulo novo de curiosidade**. Não decida sozinho: descreva o cenário e deixe a escolha para o passo 7.

### 3. Mecanismos lado a lado

Uma tabela, uma coluna por VSL:

| | V1 | V2 | V3 |
|---|---|---|---|
| Mecanismo do problema | | | |
| Mecanismo da solução | | | |
| Nome ou elemento de curiosidade | | | |
| Inimigo | | | |
| One belief | | | |

Embaixo, em uma ou duas frases: no que os mecanismos são iguais e no que cada um se diferencia. Se duas VSLs vendem o mesmo produto com teses diferentes, diga qual é a diferença.

### 4. Promessas, ofertas e provas

- **PROMESSAS DO MERCADO:** quais se repetem, com que prazo e com que número.
- **ENTREGÁVEIS E OFERTAS:** produto, formato da entrega, preço, garantia e bônus de cada uma.
- **PROVAS QUE O MERCADO USA:** os estudos, as autoridades e os números que aparecem, e em quantas VSLs. Anote quantos estudos cada VSL usa: `vsl.py estudos` lista as frases que citam estudo em cada uma; confira lendo.

### 5. Persona do mercado

Dores, desejos, crenças, soluções comuns e situações **que se repetem**, com a contagem (3/3, 2/3, 1/3). O que aparece em uma VSL só também entra, marcado como 1/3: pode ser a brecha.

Mantenha a frase como está no raio-x. Não reescreva em linguagem de relatório.

### 6. Voz do cliente (opcional)

Só faça se o usuário pedir. As dores, os desejos e as crenças já vieram dos raio-x; pesquisar tudo de novo é repetir trabalho. A voz do cliente serve para uma coisa só: **linguagem**. Como esse público escreve quando ninguém está vendendo nada para ele.

Se ele pedir:

- procure comentários reais (YouTube, Instagram, Facebook, Reddit, fóruns e blogs brasileiros);
- transcreva cada fala exatamente como está, erros de português incluídos, sem resumir nem reescrever;
- cada fala com o link de onde saiu. Sem link, não entra;
- feche com as 10 expressões que esse público mais usa.

Se você não tem acesso à web nesta sessão, diga isso. Não escreva falas "típicas" de cabeça: fala inventada é pior do que não ter fala.

### 7. Brechas e decisões

**BRECHAS:** o que ninguém diz, o que todo mundo diz igual, onde dá para ser diferente.

**DECISÕES:** aqui você pergunta. Traga a sua recomendação com o motivo em uma linha, e espere a resposta:

1. **Qual é a VSL de referência?** É a base da nossa VSL: dá a minutagem, o teto de estudos e o ponto de partida da estrutura. Normalmente a mais próxima do nosso expert e do nosso produto.
2. **O que pegamos de cada VSL?** Isso vale também para a estrutura: ela pode ser uma mistura das três, com a referência de base e blocos das outras duas encaixados nela. Por exemplo: a estrutura da V2 de base; da V1, a Discovery Story no lugar do inimigo comum e o argumento contra o remédio; da V3, o gancho e a quebra de objeção antes da oferta. Quando a peça for um bloco, escreva de qual VSL ele vem e onde entra.
3. **Que nível de sofisticação vamos mirar?**

Quando ele responder, registre a referência:

```bash
vsl.py referencia v2
```

Com o `v2` depois, o comando registra a referência. Depois disso, `vsl.py referencia` sozinho só mostra qual é. O script responde com a conta de estudos dessa VSL: as fontes que ela nomeia mais as vezes em que cita estudo sem dizer de quem é. É uma pista: confira lendo as frases que `vsl.py estudos v2` lista. O número que valer vai ser o teto de estudos do nosso roteiro (regra 9). Escreva as três decisões na seção DECISÕES.

### 8. Aprovação

Mostre no chat o resumo: o padrão de estrutura em três ou quatro linhas, a tabela de mecanismos, as brechas e as decisões. Diga onde está o arquivo. Quando ele aprovar:

```bash
vsl.py aprovar mercado
```

E pare. A tese só começa quando ele pedir.

## Não faça

- Não extraia nada novo das transcrições aqui.
- Não escolha a referência nem o ângulo pelo usuário.
- Não comece a propor mecanismo, nome ou promessa: isso é a etapa #03.
- Não transforme o padrão em regra. "2/3 fazem assim" é uma informação, e não uma ordem.
