---
name: vsl-raio-x
description: "Etapa #01 do Método VSL: monta o raio-x (one pager) de UMA VSL de concorrente a partir da transcrição: ângulo de mercado, nível de sofisticação, blocos da VSL com o primeiro parágrafo de cada um, mecanismo do problema e da solução, pontos lógicos, entregáveis, one believe, promessas, dores, desejos, crenças, soluções comuns e situações. Marca os blocos na transcrição sem reescrever o texto e confere cada citação. Use quando pedirem raio-x, one pager, análise ou dissecação de uma VSL de concorrente, dividir uma VSL em blocos, ou extrair mecanismo, pontos lógicos, promessas ou dores de uma VSL."
---

# #01 — Raio-X (um por concorrente)

**Entra:** a transcrição de um concorrente, já cadastrada (`01-concorrentes/vN-nome/transcricao.md`).
**Sai:** `01-concorrentes/vN-nome/raio-x.md`, o one pager dessa VSL, com os blocos marcados na transcrição e as citações conferidas.

O raio-x é a ficha de **uma** VSL. É dele que saem, mais à frente, a análise de mercado e o banco de argumentos. Se ele vier contaminado ou resumido demais, tudo que vem depois herda o erro.

## O formato da entrega

O `raio-x.md` é um one pager com estas seções, nesta ordem, e nada além delas:

1. ONE PAGER, e embaixo o nome do produto ou do truque com o expert entre parênteses: `Truque do Chá Gelado (Dra. Ana Lima)`.
2. ÂNGULO DE MERCADO
3. NÍVEL DE SOFISTICAÇÃO
4. BLOCOS DA VSL (ORDEM)
5. MECANISMO DO PROBLEMA
6. MECANISMO DA SOLUÇÃO
7. PONTOS LÓGICOS
8. ENTREGÁVEIS
9. ONE BELIEVE
10. PROMESSAS
11. DORES
12. DESEJOS
13. CRENÇAS, OBJEÇÕES E PRECONCEITOS
14. SOLUÇÕES COMUNS
15. SITUAÇÕES DE CONEXÃO

O arquivo já está na pasta do concorrente com esses títulos. Preencha embaixo de cada um. **Não acrescente** seção de formato, de provas, tabela de minutagem, sub-blocos ou qualquer outra coisa que não esteja nesta lista. O que cada seção leva está no guia mais abaixo.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido, o script fica em `<pasta desta skill>/../../scripts/vsl.py`. Abaixo, `vsl.py <comando>` quer dizer o comando completo.

## Antes de começar

1. Rode `vsl.py status` e veja qual concorrente é o da vez. Se não há projeto ou transcrição cadastrada, volte para a skill `vsl`.
2. Leia `referencias/regras.md`. `referencias/` e `modelos/` ficam na pasta do método, duas pastas acima desta skill; o `status` imprime o caminho dela na última linha.
3. **Isolamento.** Das pastas de concorrentes, nesta etapa você abre **só** a deste. Não abra a transcrição nem o raio-x dos outros, e não use nada que lembre deles. O que é da V2 não entra no raio-x da V1. As VSLs só se encontram na etapa #02.

## Passo a passo

### 1. Leia a transcrição inteira

Do começo ao fim, antes de preencher qualquer coisa. Não trabalhe por amostra.

### 2. Responda cada prompt para a transcrição

Os prompts estão no guia abaixo, um por seção. Faça cada pergunta para a transcrição e escreva a resposta no arquivo, no tom de briefing. Ordem que funciona melhor: blocos, pontos lógicos, mecanismos, entregáveis, one believe, promessas, dores, desejos, crenças, soluções comuns, situações e, por último, ângulo e sofisticação, que ficam no topo do arquivo.

### 3. Marque os blocos na transcrição

Com a seção BLOCOS DA VSL preenchida, rode:

```bash
vsl.py blocos v1 --marcar
```

O script procura o começo de cada bloco e insere os marcadores na transcrição (`## [BLOCO 1] LEAD`). É isso que permite medir a duração de cada bloco nas etapas seguintes. A medida fica no script (`vsl.py blocos v1`) e não entra no raio-x. Ele responde de dois jeitos:

- **`Blocos marcados`:** pronto. O texto continuou idêntico, e isso foi conferido. Se vier junto um `Confira: marcador(es) no meio de uma frase`, o parágrafo daquele bloco foi copiado a partir do meio: corrija no raio-x e rode de novo.
- **`NÃO MARQUEI`:** nada foi gravado. Um parágrafo não está na transcrição do jeito que você escreveu (ele mostra o trecho mais parecido), ou a ordem dos blocos não bate com a do vídeo. Corrija no raio-x e rode de novo.

**Nunca edite a transcrição à mão para "ajudar".** Para tirar os marcadores e voltar ao arquivo do cadastro: `vsl.py blocos v1 --limpar`.

### 4. Confira as citações

```bash
vsl.py citacoes v1
```

Ele procura na transcrição cada trecho que está entre aspas no raio-x. Compara as palavras, na ordem; pontuação e maiúsculas não contam.

- **Não encontrada:** ou não é literal (tire as aspas), ou não está nesta VSL (tire a frase). Vale para qualquer trecho de três palavras ou mais.
- **Quase:** ajuste para ficar igual à transcrição.
- **De outra VSL:** contaminação. Tire.
- **Aviso:** aspas de uma ou duas palavras, ou dentro de CRENÇAS e ONE BELIEVE, que ele não achou. Não trava, mas leia cada um: se for fala da VSL, corrija; se for expressão sua ou a voz do público, tire as aspas.

Corrija e rode de novo até dar `RESULTADO: OK`. Se o trecho corrigido for o começo de um bloco, rode `vsl.py blocos v1 --marcar` de novo.

### 5. Mostre e peça a aprovação

No chat, **não cole o arquivo inteiro**. Mostre um resumo curto:

- ângulo e público, em duas ou três linhas;
- nível de sofisticação e o porquê, em uma linha;
- mecanismo do problema e mecanismo da solução, uma frase cada;
- a lista dos blocos, na ordem, só com os nomes;
- os pontos de atenção.

Diga onde está o arquivo completo. Quando o usuário aprovar com as palavras dele:

```bash
vsl.py aprovar raio-x v1
```

Depois pare. O próximo raio-x só começa quando ele pedir.

## As seções: o prompt e o que vai no arquivo

A pergunta de cada seção é feita **para a transcrição**. A resposta vai para o arquivo, no tom de briefing.

### Título

Embaixo de ONE PAGER, o nome do produto ou do truque que a VSL vende e, entre parênteses, quem apresenta: `Truque do Chá Gelado (Dra. Ana Lima)`. É o mesmo nome do cadastro do concorrente.

### ÂNGULO DE MERCADO

> Preciso que me descreva em uma frase qual o ângulo de mercado que essa VSL está atuando, quero saber quem é seu público.

No arquivo: **Ângulo:** um parágrafo com a promessa, o mecanismo e a narrativa que diferencia a VSL. **Público:** um parágrafo com quem é, como vive o problema e o que já tentou.

### NÍVEL DE SOFISTICAÇÃO

> Quero saber qual o nível de sofisticação que essa VSL tem, temos basicamente 4 níveis importantes:
> 1. O prospect que a VSL trabalha sabe apenas seu problema, logo a abordagem da copy acaba sendo focada em apenas promessa.
> 2. O prospect que a VSL trabalha até levanta algo familiar ou conhecido, mas se aprofunda nessa explicação do porquê não teve resultado e do motivo que vai ter.
> 3. O prospect que a VSL trabalha já tem uma certa familiaridade ou conhece a causa do problema, então os mecanismos não são tão detalhados quanto na fase 2.
> 4. O prospect que a VSL trabalha traz algum elemento de curiosidade, como truque do limão (emagrecimento), lista de favoritos (viralização); além de trazer um mecanismo, ele implementa algo curioso para superar a sofisticação anterior.
>
> Quero que seja bem direto, me respondendo qual é o nível de sofisticação e levantando argumentos para sustentar esse nível.

No arquivo: **Nível 4.** numa linha. **Por que:** um tópico por argumento, cada um começando com a afirmação curta em negrito e depois a explicação (**O truque é o centro da VSL.** O gancho do lead é a receita…). **Resumo:** um parágrafo curto.

### BLOCOS DA VSL (ORDEM)

> As VSLs normalmente têm alguns blocos. Preciso que me ajude a identificar o primeiro parágrafo de cada um deles, ou seja, onde inicia cada um desses blocos:
> - **Lead:** início da VSL.
> - **Background Story:** onde normalmente o expert se apresenta ou coloca suas credenciais.
> - **Emotional Story:** onde entra uma história pessoal ou de terceiros sobre uma transformação, ou então para conexão com o público.
> - **Discovery Story:** como o expert descobriu o que está ensinando.
> - **Tese de Marketing:** o porquê de o problema da pessoa acontecer, por que ela não conseguiu resolver antes e como e por qual motivo agora vai funcionar.
> - **Product Build Up:** onde o expert começa a falar do produto. Normalmente começa indiretamente, falando de bullets, fases, semanas. É onde ele já começa a dar a entender que existe uma solução compactada.
> - **Oferta:** onde começa a ancoragem, normalmente algo como "agora você deve estar se perguntando quanto isso vai custar".
>
> Me entregue o primeiro parágrafo de cada parte da VSL para eu identificar onde começa.

No arquivo, os blocos na ordem em que aparecem no vídeo, numerados, e embaixo de cada um o primeiro parágrafo entre aspas, copiado da transcrição sem ajuste (uma ou duas frases bastam; pode terminar em reticências):

```markdown
**1. Lead**
“primeiro parágrafo do Lead, copiado da transcrição”
**2. Discovery Story**
“primeiro parágrafo da Discovery Story…”
**7. Oferta**
“primeiro parágrafo da Oferta…”
A ancoragem de preço começa em: “frase em que a ancoragem começa…”
**8. Emotional Story (dentro da Oferta)**
“primeiro parágrafo da Emotional Story…”
**Pontos de atenção:**
- **Bloco sem categoria:** entre o Lead e a Discovery há um bloco de “inimigo comum” que não se encaixa nas categorias. Ele começa em “frase da transcrição”.
- **FAQ:** depois do fechamento há um FAQ, que começa em “frase da transcrição”.
```

- Use só os nomes das categorias do prompt. A Tese de Marketing entra como dois blocos: **Mecanismo do Problema** e **Mecanismo da Solução**.
- Um bloco que aparece dentro de outro ganha o complemento entre parênteses: `Emotional Story (dentro da Oferta)`.
- Se a categoria não existe nessa VSL, ela não entra na lista; diga isso em Pontos de atenção se fizer falta.
- Na Oferta, acrescente a linha `A ancoragem de preço começa em:` com a frase da transcrição.
- O que não cabe nas categorias (inimigo comum, conexão emocional com o público, FAQ, fechamento) **não vira bloco**: vai em **Pontos de atenção**, com o que é, onde fica e a frase em que começa.
- Sem sub-blocos e sem tabela de minutagem.
- Comece onde a frase começa na transcrição, e não no meio dela. O script procura a partir do bloco anterior, então frase que se repete no vídeo não confunde.

Como reconhecer cada bloco: `referencias/blocos-da-vsl.md`.

### MECANISMO DO PROBLEMA e MECANISMO DA SOLUÇÃO

> Me resuma em 1 frase o mecanismo do problema e o mecanismo da solução em outra.

No arquivo: um parágrafo curto em cada seção. A primeira frase se sustenta sozinha; as seguintes dão a causa e o resultado.

### PONTOS LÓGICOS

> Uma VSL bem escalada normalmente tem 3 papéis importantes:
> 1. Fala de uma dor e desejo urgente.
> 2. Explica o motivo do problema estar acontecendo.
> 3. Explica como uma solução nova vai ajudar.
>
> E tudo isso precisa ser crível. Para isso toda VSL tem um bloco bem importante, a "TESE DE MARKETING (MECANISMO)", e o mecanismo normalmente passa por argumentações lógicas. Por exemplo, ao invés de falar "é importante tomar água", um mecanismo teria pontos lógicos:
> 1. A maior parte do seu corpo é composta por água.
> 2. A água é o transporte importante dos nutrientes, do sangue…
> 3. Sem isso seu corpo começa a não funcionar, afetando seus órgãos.
> 4. Logo, tomar água não é uma questão de querer, é uma questão de continuar vivo.
>
> O que preciso é que me liste o mecanismo da VSL que te mandei, colocando os pontos lógicos pelos quais a tese foi sendo construída.

No arquivo: dois grupos, **Mecanismo do problema: por que a pessoa não…** (complete com o problema da VSL: não emagrece, não dorme…) e **Mecanismo da solução: por que agora vai funcionar**. Pontos numerados em sequência; o último de cada grupo começa com "Logo,".

### ENTREGÁVEIS

> Depois da tese temos a construção do produto, o que a pessoa vai receber. Isso pode ser falado diretamente, como: seja bem-vindo ao produto/método/app X, o que vai receber ao entrar vai ser X… Ou também pode ser apresentado indiretamente, após a explicação da solução, com pilares, fases, semanas, bullet points…

No arquivo:

- **Apresentados de forma indireta:** o que aparece antes da oferta (a receita, as fases, os pilares), com o que a VSL não revela.
- **Apresentados de forma direta (Nome do produto, R$ preço):** o que a pessoa recebe ao comprar.
- **N bônus** (troque o título pelo número: `6 bônus`): tabela com as colunas Bônus e Valor.
- Embaixo da tabela, uma frase: se os valores batem (quanto somam os bônus, o total com o produto) e qual é a oferta final (preço, parcelas, condição).

### ONE BELIEVE

> Existe algo chamado "One Believe", um conceito que explica que as pessoas compram apenas se acreditarem em uma crença, e ela é assim: "Esta nova oportunidade é a chave para satisfazer seu desejo e só é alcançável através do meu novo mecanismo." O que preciso é que identifique o One Believe dessa oferta e me mande ela.

No arquivo: um parágrafo, nesse molde.

### PROMESSAS

> Agora, com base na VSL que estamos trabalhando, preciso que me liste as principais promessas feitas.

No arquivo: **Promessa principal** primeiro, depois as outras em grupos por tema, cada grupo com um título em negrito (Emagrecimento, Saúde, Facilidade, Risco…). A garantia entra em Risco.

### DORES

> Agora, com base na VSL que estamos trabalhando, preciso que me liste as principais "dores" mencionadas.

### DESEJOS

> Agora, com base na VSL que estamos trabalhando, preciso que me liste os principais "desejos" mencionados.

Dores e desejos: em grupos por tema, cada grupo com um título em negrito. Fique perto das palavras da VSL.

### CRENÇAS, OBJEÇÕES E PRECONCEITOS

> Agora, com base na VSL que estamos trabalhando, preciso que me liste as principais "Crenças, Objeções e Preconceitos" mencionados.

No arquivo, três grupos: **Crenças que a VSL quebra** (a crença entre aspas, depois a resposta da VSL), **Objeções respondidas** (a pergunta entre aspas, depois a resposta) e **Preconceitos tratados**. A crença e a pergunta ficam entre aspas porque são a voz do público; o script só avisa, não trava.

### SOLUÇÕES COMUNS

> Agora, com base na VSL que estamos trabalhando, preciso que me liste as principais "soluções comuns" mencionadas.

No arquivo: uma linha por solução, com o que a VSL diz dela depois dos dois-pontos.

### SITUAÇÕES DE CONEXÃO

> Agora, com base na VSL que estamos trabalhando, preciso que me liste as principais "situações do dia a dia da pessoa" mencionadas. Tipo, como é o dia a dia dela convivendo com o problema.

No arquivo: em grupos por momento do dia ou da vida, cada grupo com um título em negrito (Ao acordar, Na alimentação, No dia a dia, Na rotina de tentativas, Na cabeça).

## O tom

Regra 3. Escreva a informação, e não "a VSL diz que". Nada de resposta inflada, nada de telegrama. Uma frase que se sustenta, depois o detalhe que importa.

Exemplo de tom e de profundidade: `referencias/exemplos/raio-x-exemplo.md`. Ele é de antes deste formato e tem sub-blocos nos blocos da VSL: não copie isso. A estrutura que vale é a do `raio-x.md` que está na pasta do concorrente. O exemplo é de outra oferta: nada dele entra no seu raio-x.

## Se o usuário preferir seção por seção

Ele pode mandar os prompts um a um. Nesse caso responda **só** a seção pedida, grave no arquivo e pare. Não adiante as outras.

## Não faça

- Não misture VSLs.
- Não acrescente seções, tabelas ou sub-blocos fora do formato.
- Não ponha entre aspas o que não está escrito na transcrição.
- Não complete o que a VSL não diz com o que "costuma ser". Escreva que ela não diz.
- Não corrija dado nem estudo da VSL. Registre como ela usa.
- Não comece a análise de mercado nem a tese aqui.
