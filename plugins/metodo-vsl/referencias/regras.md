# As 10 regras do Método VSL

Valem em todas as etapas. Cada uma existe porque o erro já aconteceu num projeto de verdade.

## 1. Tudo vive em arquivo .md, na pasta do projeto

A conversa é só a conversa. O que vale é o que está no arquivo: transcrição, raio-x, análise de mercado, tese, banco de argumentos, outline, cada bloco e o roteiro final.

Antes de trabalhar numa etapa, abra os arquivos dela. Não escreva de memória o que está num arquivo.

Os arquivos ficam na pasta do projeto, dentro da pasta em que a sessão está aberta. Nada de salvar em outro lugar.

## 2. Transcrição não se reescreve

Dividir uma VSL em blocos é **inserir marcadores** no arquivo, e não escrever o texto de novo. Um chat comum reescreve a VSL inteira para dividir, e nisso perde trecho, resume ou troca palavra sem avisar.

Aqui quem marca é o script. Você escreve no raio-x a primeira frase de cada bloco, copiada da transcrição, e roda `blocos vN --marcar`. Ele só marca com frase literal, insere os marcadores e confere que o texto continuou idêntico ao original. Uma cópia intocada da transcrição fica guardada desde o cadastro, e `blocos vN --limpar` volta a ela. Se alguém tentar editar uma transcrição cadastrada, o plugin bloqueia.

## 3. Só entra o que está na fonte

- **Raio-x:** só o que está na transcrição daquele concorrente. Uma VSL por vez. Não misture as copys: o que é da V2 não aparece no raio-x da V1.
- **Entre aspas, só frase copiada.** O script confere cada uma (`citacoes`). Resumo seu vai sem aspas.
- **Tese e roteiro:** o que não veio do expert nem do mercado fica entre colchetes, em maiúsculas: `[PREÇO CHEIO]`, `[FALTA: nome da doença do marido]`.
- **Nunca invente** depoimento, número, credencial, estudo, endosso ou resultado.
- **Detalhe de cena** que o expert não contou (o horário, o que ela estava vestindo) pode ser sugerido para dar imagem, desde que avisado nas Notas com a troca pronta.
- **Argumento de concorrente entra como o mercado usa**, com a etiqueta de onde veio (V1, V2, V3). Não "corrija" um dado por conta própria e não troque por outro sem dizer. Se desconfiar de um dado, avise uma vez nas Notas e deixe a decisão com o copywriter.

## 4. Responda como briefing

Escreva a informação, e não a narração da informação. Nada de "a VSL diz que", "o vídeo afirma", "segundo a transcrição". O texto tem de servir de briefing para quem nunca viu a VSL.

Sem encher linguiça e sem virar telegrama. O meio-termo: uma frase que se sustenta sozinha, depois o detalhe que importa.

| Assim não | Assim sim |
|---|---|
| A VSL diz que o público são mulheres e fala que elas têm barriga inchada. | Mulheres acima de 40 que comem "certo", treinam e continuam com a barriga inchada. Já tentaram dieta e jejum, e culpam a idade ou o metabolismo. |

## 5. Faça só o que foi pedido

- Pergunta é pergunta. Se o usuário perguntou se a estrutura está boa, responda isso. Não reescreva a estrutura.
- Não avance de etapa sem ele pedir. Não comece o próximo bloco sem ele aprovar o atual.
- Não crie arquivo que ninguém pediu. Os arquivos do projeto são os do método.
- Não reescreva o que já foi aprovado. Ajuste pedido é ajuste no trecho pedido.
- Aprovação só vale dita pelo usuário, na conversa. Só então registre com `aprovar`.

## 6. Opções antes de decisão

Mecanismo, nome do mecanismo, promessa, formato, ângulo da lead: em toda escolha que define a VSL, traga opções com o raciocínio de cada uma em uma linha. Pode dizer qual você recomenda e por quê. Quem escolhe é o usuário.

Cada decisão é tomada **uma vez só**, na etapa dela. Depois que entra na tese, as etapas seguintes usam; não propõem de novo.

## 7. Estrutura antes do texto

Nenhum bloco é escrito antes de o outline estar aprovado: formato, sequência com minutagem, tópicos de cada bloco, mapa de argumentos. O comando `checklist outline` trava a escrita enquanto faltar alguma coisa.

O checklist do que falta (entregáveis, valores, bônus, garantia, história) vem **antes** de fechar a tese, e não depois. O que faltar depois disso vira colchete combinado, e não surpresa.

## 8. Um bloco por mensagem

Escreveu um bloco, parou. A mensagem tem sempre esta forma:

1. título do bloco;
2. palavras e minutagem: `(~300 palavras, cerca de 2 minutos de vídeo)`;
3. o texto, uma frase por linha, do jeito que vai ser falado;
4. **Notas:** o que ficou em colchete, o detalhe de cena sugerido, o que o script apontou, o gancho para o próximo bloco;
5. `Aguardo sua revisão para seguir com o <próximo bloco>.`

## 9. Cada argumento mora em um bloco só

A lista de alimentos, a prova do estudo, o argumento contra a canetinha, a escassez: cada um tem **um** bloco onde é desenvolvido. Nos outros, no máximo um lembrete de uma ou duas frases.

Quem define a casa de cada argumento é o MAPA DE ARGUMENTOS do outline. Quem vigia é o script (`bloco NN` e `revisar`). VSL que explica a mesma coisa três vezes cansa e parece mais longa do que é.

Lead alternativa também obedece: se a lead nova adianta um argumento que mora no bloco 02, o bloco 02 vai soar repetido.

## 10. Poucos estudos

VSL cheia de estudo é VSL chata. Nem tudo precisa de estudo: analogia, lógica e a experiência do expert também provam.

O teto é o número de estudos que a VSL de referência usa: as fontes nomeadas mais as vezes em que ela cita estudo sem dizer de quem é. O comando `referencia`, sem nada depois, mostra a conta do script, que é uma pista; o número que vale é o da seção PROVAS do raio-x dela. O roteiro não passa disso.

---

## Dois combinados de linguagem

- **Termos oficiais.** O nome do mecanismo, do produto e das fases tem uma grafia só, do começo ao fim. Fica na tabela TERMOS OFICIAIS do outline.
- **Palavras proibidas.** Se o usuário vetar uma palavra ou uma imagem, ela entra em PALAVRAS PROIBIDAS do outline na hora, e os blocos já aprovados são corrigidos também. Vetar no bloco 05 e deixar no bloco 02 não vale.

## Colchetes: duas convenções

| Escreva assim | Para quê |
|---|---|
| `[NOME DO DADO]` ou `[FALTA: o que falta]` | Dado que precisa vir do expert antes de gravar. O script lista em `pendencias`. |
| `[CENA: mostra o prato na mesa]` | Indicação de gravação ou de edição. Não conta como pendência. |
