---
name: vsl-raio-x
description: "Etapa #01 do Método VSL: monta o raio-x (one pager) de UMA VSL de concorrente a partir da transcrição: ângulo de mercado, nível de sofisticação, blocos com minutagem, mecanismo do problema e da solução, pontos lógicos, provas, entregáveis, one belief, promessas, dores, desejos, crenças, soluções comuns e situações. Marca os blocos na transcrição sem reescrever o texto e confere cada citação. Use quando pedirem raio-x, one pager, análise ou dissecação de uma VSL de concorrente, dividir uma VSL em blocos, ou extrair mecanismo, pontos lógicos, promessas ou dores de uma VSL."
---

# #01 — Raio-X (um por concorrente)

**Entra:** a transcrição de um concorrente, já cadastrada (`01-concorrentes/vN-nome/transcricao.md`).
**Sai:** `01-concorrentes/vN-nome/raio-x.md` preenchido, com os blocos marcados na transcrição e as citações conferidas.

O raio-x é a ficha de **uma** VSL. É dele que saem, mais à frente, a análise de mercado e o banco de argumentos. Se ele vier contaminado ou resumido demais, tudo que vem depois herda o erro.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido, o script fica em `<pasta desta skill>/../../scripts/vsl.py`. Abaixo, `vsl.py <comando>` quer dizer o comando completo.

## Antes de começar

1. Rode `vsl.py status` e veja qual concorrente é o da vez. Se não há projeto ou transcrição cadastrada, volte para a skill `vsl`.
2. Leia `referencias/regras.md`. `referencias/` e `modelos/` ficam na pasta do método, duas pastas acima desta skill; o `status` imprime o caminho dela na última linha.
3. **Isolamento.** Das pastas de concorrentes, nesta etapa você abre **só** a deste. Não abra a transcrição nem o raio-x dos outros, e não use nada que lembre deles. O que é da V2 não entra no raio-x da V1. As VSLs só se encontram na etapa #02.
4. Se der, faça um raio-x por conversa. É o jeito mais seguro de não misturar.

## Passo a passo

### 1. Leia a transcrição inteira

Do começo ao fim, antes de preencher qualquer coisa. Não trabalhe por amostra.

### 2. Marque os blocos

O `raio-x.md` já está na pasta do concorrente, com os títulos das seções e comentários de instrução. Preencha embaixo de cada título; os comentários podem ficar, o script ignora.

Preencha primeiro a seção **BLOCOS DA VSL (ORDEM)**. Para cada bloco e sub-bloco, a **primeira frase** entre aspas, copiada da transcrição sem ajuste:

```markdown
#### 1. LEAD
> “primeira frase do bloco”
- **1.1 Regras do desafio:** “primeira frase do sub-bloco”

#### 2. MECANISMO DO PROBLEMA
> “primeira frase do bloco”
```

- Uma frase basta, mesmo curta. O script procura a partir do bloco anterior, então frase que se repete no vídeo não confunde.
- Comece onde a frase começa na transcrição, e não no meio dela.
- Sub-bloco dentro de sub-bloco (6.3.1) também vale.

Depois rode:

```bash
vsl.py blocos v1 --marcar
```

O script procura cada frase e insere os marcadores de bloco e de sub-bloco na transcrição (`## [BLOCO 1] LEAD`, `### [1.1] Nome`). Ele responde de dois jeitos:

- **`Blocos marcados`:** pronto. O texto continuou idêntico, e isso foi conferido. Se vier junto um `Confira: marcador(es) no meio de uma frase`, a primeira frase daquele bloco foi copiada a partir do meio: corrija no raio-x e rode de novo.
- **`NÃO MARQUEI`:** nada foi gravado. Uma frase não está na transcrição do jeito que você escreveu (ele mostra o trecho mais parecido), ou a ordem dos blocos não bate com a do vídeo. Corrija no raio-x e rode de novo.

**Nunca edite a transcrição à mão para "ajudar".** Para tirar os marcadores e voltar ao arquivo do cadastro: `vsl.py blocos v1 --limpar`.

Cole em **Minutagem**, dentro da seção de blocos, a tabela que ele imprime, com a linha de cabeçalho. `vsl.py blocos v1 --sub` imprime a mesma tabela com os sub-blocos; a marcação é a mesma. A minutagem é uma estimativa pela contagem de palavras (150 por minuto). Se a duração do vídeo foi informada no cadastro, o script usa o ritmo real. Se você mudar um bloco depois, rode de novo e troque a tabela.

Como reconhecer cada bloco: `referencias/blocos-da-vsl.md`. Se um bloco não existe nessa VSL, escreva isso em **Pontos de atenção**.

### 3. Preencha as outras seções

Use o guia "As seções: para que serve e o que perguntar", logo abaixo. Ordem que funciona melhor: pontos lógicos, mecanismos, provas, entregáveis, one belief, promessas, persona (dores, desejos, crenças, soluções comuns, situações) e, por último, ângulo, sofisticação e formato, que ficam no topo do arquivo.

Para as provas, rode `vsl.py estudos v1`. Ele lista as frases que têm as palavras estudo, pesquisa, literatura ou o nome de uma instituição. É uma pista, e não a lista: entra frase que só anuncia o estudo, e fica de fora prova contada sem essas palavras ("isso foi testado em homens de 40 anos"). Confira lendo e escreva em PROVAS a contagem que vale: quantos estudos diferentes, em quantas paradas, quantos com a fonte nomeada. É dessa contagem que sai o teto de estudos da nossa VSL.

### 4. Confira as citações

```bash
vsl.py citacoes v1
```

Ele procura na transcrição cada trecho que está entre aspas no raio-x. Compara as palavras, na ordem; pontuação e maiúsculas não contam.

- **Não encontrada:** ou não é literal (tire as aspas), ou não está nesta VSL (tire a frase). Vale para qualquer trecho de três palavras ou mais.
- **Quase:** ajuste para ficar igual à transcrição.
- **De outra VSL:** contaminação. Tire.
- **Aviso:** aspas de uma ou duas palavras, ou dentro de CRENÇAS e ONE BELIEF, que ele não achou. Não trava, mas leia cada um: se for fala da VSL, corrija; se for expressão sua ou a voz do público, tire as aspas.

Corrija e rode de novo até dar `RESULTADO: OK`. Se a frase corrigida for a primeira frase de um bloco, rode `vsl.py blocos v1 --marcar` de novo.

### 5. Mostre e peça a aprovação

No chat, **não cole o arquivo inteiro**. Mostre um resumo curto:

- ângulo e público, em duas ou três linhas;
- nível de sofisticação e o porquê, em uma linha;
- mecanismo do problema e mecanismo da solução, uma frase cada;
- a tabela só dos blocos, sem os sub-blocos (`vsl.py blocos v1`);
- os pontos de atenção e o que essa VSL **não** tem.

Diga onde está o arquivo completo. Quando o usuário aprovar com as palavras dele:

```bash
vsl.py aprovar raio-x v1
```

Depois pare. O próximo raio-x só começa quando ele pedir.

## As seções: para que serve e o que perguntar

A pergunta de cada seção é feita **para a transcrição**. A resposta vai para o arquivo, no tom de briefing.

### ÂNGULO DE MERCADO

*Para que serve:* descobrir quem realmente compra aquela promessa, qual dor ou desejo central está sendo ativado e qual narrativa a VSL usa para se diferenciar no leilão.

> Preciso que me descreva em uma frase qual o ângulo de mercado em que essa VSL está atuando. Quero saber quem é o seu público.

No arquivo: **Ângulo:** uma frase. **Público:** quem é, o que já tentou, quem ou o que culpa.

### NÍVEL DE SOFISTICAÇÃO

*Para que serve:* entender se o mercado ainda responde a promessa direta ou exige mecanismo mais elaborado; ver se o diferencial vem de explicação, aprofundamento ou curiosidade; ajustar a nossa comunicação ao nível do prospect.

> Quero saber qual o nível de sofisticação que essa VSL tem. Temos basicamente 4 níveis:
>
> 1. O prospect sabe apenas do seu problema, então a copy é focada só em promessa.
> 2. A VSL levanta algo familiar ou conhecido, mas se aprofunda na explicação de por que o prospect não teve resultado e do motivo pelo qual agora vai ter.
> 3. O prospect já tem certa familiaridade ou conhece a causa do problema, então os mecanismos não são tão detalhados quanto no nível 2.
> 4. A VSL traz um elemento de curiosidade, como o truque do limão (emagrecimento) ou a lista de favoritos (viralização). Além do mecanismo, ela coloca algo curioso para superar a sofisticação anterior.
>
> Seja bem direto: diga qual é o nível e levante os argumentos que sustentam esse nível.

No arquivo: **Nível:** o número, em uma linha. **Por que:** em tópicos. **Resumo:** em uma frase.

### FORMATO

Só anotar o que a transcrição deixa ver: quem fala e com que recurso (desafio em dias, depoimentos no meio, demonstração). Cenário, slides e objeto em cena não aparecem em texto: escreva "a transcrição não mostra" ou pergunte ao usuário, que viu o vídeo.

### BLOCOS DA VSL (ORDEM)

*Para que serve:* ver se a VSL é rasa (promessa) ou profunda (mecanismo) e onde ela gasta o tempo.

> As VSLs normalmente têm alguns blocos. Preciso que me ajude a identificar o primeiro parágrafo de cada um deles, ou seja, onde cada bloco começa:
>
> - **Lead:** o início da VSL.
> - **Background Story:** onde o expert se apresenta ou coloca as credenciais.
> - **Emotional Story:** onde entra uma história pessoal ou de terceiros sobre uma transformação, ou para conexão com o público.
> - **Discovery Story:** como o expert descobriu o que está ensinando.
> - **Tese de Marketing:** por que o problema acontece, por que a pessoa não conseguiu resolver antes e como e por qual motivo agora vai funcionar.
> - **Product Build Up:** onde o expert começa a falar do produto. Normalmente começa de forma indireta, com bullets, fases, semanas. É onde ele dá a entender que existe uma solução compactada.
> - **Oferta:** onde começa a ancoragem, normalmente algo como "agora você deve estar se perguntando quanto isso vai custar".
>
> Me entregue o primeiro parágrafo de cada parte para eu identificar onde começa.

No arquivo, de cada bloco vai só a **primeira frase**, copiada sem ajuste: é ela que o script procura na transcrição.

Use os nomes que a VSL pede: se a tese vem em dois blocos, separe em MECANISMO DO PROBLEMA e MECANISMO DA SOLUÇÃO; se há fechamento, FAQ ou quebra de objeção, nomeie. Se o inimigo comum tem um trecho só dele, é um bloco; se está diluído na explicação do problema, fica dentro do mecanismo do problema.

Se um bloco volta mais tarde (a tese em fatias, a história em duas partes), abra outro bloco com o mesmo nome e um complemento: `MECANISMO DO PROBLEMA (2ª PARTE: OS GALHOS)`. A etapa #02 reconhece o bloco pelo nome.

### PONTOS LÓGICOS

*Para que serve:* é a espinha do mecanismo. Mostra por quais passos a VSL torna a tese acreditável.

> Uma VSL bem escalada normalmente tem 3 papéis: 1) falar de uma dor e de um desejo urgentes; 2) explicar o motivo de o problema estar acontecendo; 3) explicar como uma solução nova vai ajudar. Tudo isso precisa ser crível. Para isso toda VSL tem um bloco importante, a TESE DE MARKETING (MECANISMO), e o mecanismo passa por argumentações lógicas.
>
> Por exemplo, em vez de falar "é importante tomar água", um mecanismo teria pontos lógicos:
>
> 1. A maior parte do seu corpo é composta por água.
> 2. A água é o transporte dos nutrientes, do sangue…
> 3. Sem ela seu corpo começa a não funcionar, afetando os órgãos.
> 4. Logo, tomar água não é uma questão de querer, é uma questão de continuar vivo.
>
> Liste o mecanismo desta VSL, colocando os pontos lógicos pelos quais a tese foi sendo construída.

No arquivo: numerados em sequência, em dois grupos: **por que a pessoa não consegue** e **por que agora vai funcionar**.

### MECANISMO DO PROBLEMA e MECANISMO DA SOLUÇÃO

> Me resuma em 1 frase o mecanismo do problema e, em outra, o mecanismo da solução.

A primeira frase de cada um tem de se sustentar sozinha. Depois dela, o detalhe: no problema, a causa e o inimigo; na solução, o que é feito, em que ordem, e o que a VSL deixa de explicar.

### PROVAS

*Para que serve:* saber com o que a VSL se faz acreditável e quantas vezes ela para para provar. É daqui que sai o teto de estudos da nossa VSL.

Uma linha por prova: o que afirma, a fonte que ela cita, em que bloco aparece. Entram estudo, instituição, autoridade, número, demonstração e depoimento. Escreva o dado como a VSL diz. Você não está validando o estudo, está registrando o que o mercado usa.

### ENTREGÁVEIS

*Para que serve:* ver se o produto aparece explícito (nome e entrega clara) ou implícito (diluído na explicação); se a VSL mostra como aquilo acontece na prática ou vende só a ideia; como a solução é estruturada (método, fases, pilares, passo a passo); e se a entrega reforça o mecanismo ou está solta dele.

> Depois da tese temos a construção do produto: o que a pessoa vai receber. Isso pode ser dito diretamente ("seja bem-vinda ao método X, ao entrar você recebe…") ou apresentado indiretamente, depois da explicação da solução, com pilares, fases, semanas, bullets. Liste todos os entregáveis desta VSL.

No arquivo: o que é apresentado de forma **indireta**, o que é apresentado de forma **direta**, os **bônus** com o valor de cada um e a **oferta** (âncora, preço, parcelas, garantia, escassez). Em **Atenção aos valores**, anote conta que não fecha e valor que a VSL não diz.

O trecho exato do Product Build Up não precisa ser copiado: ele já está delimitado na transcrição pelo marcador do bloco. Cite o número do bloco.

### ONE BELIEF

*Para que serve:* descobrir a crença mínima necessária para a venda acontecer.

> Existe um conceito chamado One Belief: as pessoas só compram se acreditarem em uma crença, que tem esta forma: "Esta nova oportunidade é a chave para satisfazer seu desejo e só é alcançável através do meu novo mecanismo." Identifique o One Belief desta oferta.

### PROMESSAS

*Para que serve:* saber o que o mercado promete, com que prazo e com que número.

> Com base na VSL que estamos trabalhando, liste as principais promessas feitas.

### DORES, DESEJOS, CRENÇAS, SOLUÇÕES COMUNS e SITUAÇÕES DE CONEXÃO

*Para que serve:* é a persona como o mercado a descreve. Mais de 80% da copy já existe aqui.

> Liste as principais "dores" mencionadas.
> Liste os principais "desejos" mencionados.
> Liste as principais "crenças, objeções e preconceitos" mencionados.
> Liste as principais "soluções comuns" mencionadas.
> Liste as principais "situações do dia a dia da pessoa" mencionadas: como é o dia a dia dela convivendo com o problema.

Fique perto das palavras da VSL. Quando a frase for boa, cite entre aspas.

CRENÇAS tem três grupos no arquivo: a **crença que a VSL quebra** (o que o público acredita e ela desmente), a **objeção respondida** (a dúvida de compra que ela responde) e o **preconceito tratado** (a desconfiança sobre o produto, o método ou o expert). Quando você escrever a crença com as suas palavras, porque a VSL não a diz assim, escreva sem aspas.

## O tom

Regra 3. Escreva a informação, e não "a VSL diz que". O usuário já corrigiu isso mais de uma vez: nada de resposta inflada, nada de telegrama. Uma frase que se sustenta, depois o detalhe que importa.

Exemplo de tom e de profundidade: `referencias/exemplos/raio-x-exemplo.md`. É um raio-x de antes deste modelo: não tem FORMATO, PROVAS nem a tabela de minutagem, e os títulos estão em outro nível. A estrutura que vale é a do `raio-x.md` que já está na pasta do concorrente. O exemplo é de outra oferta: nada dele entra no seu raio-x.

## Se o usuário preferir seção por seção

Ele pode mandar as perguntas uma a uma. Nesse caso responda **só** a seção pedida, grave no arquivo e pare. Não adiante as outras.

## Não faça

- Não misture VSLs.
- Não ponha entre aspas o que não está escrito na transcrição.
- Não complete o que a VSL não diz com o que "costuma ser". Escreva que ela não diz.
- Não corrija dado nem estudo da VSL. Registre como ela usa.
- Não comece a análise de mercado nem a tese aqui.
