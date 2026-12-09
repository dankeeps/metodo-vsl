# metodo-vsl

Plugin do Método VSL para Claude Code: leva uma VSL (vídeo de vendas) do raio-x dos concorrentes ao roteiro final, em etapas, com tudo salvo em arquivos `.md` na pasta do projeto.

| Pasta | O que tem |
|---|---|
| `skills/` | Seis skills: `vsl` (porta de entrada), `vsl-raio-x`, `vsl-mercado`, `vsl-tese` (a tese, com o outline dentro dela), `vsl-escrita` e `vsl-revisao` |
| `scripts/vsl.py` | O script do método: cria o projeto, marca os blocos sem reescrever a transcrição, confere citações, trava a escrita sem a tese fechada, aponta repetição e junta o roteiro |
| `scripts/guarda.py` + `hooks/` | A trava que impede editar a transcrição de um concorrente já cadastrada |
| `modelos/` | O modelo de cada arquivo do projeto |
| `referencias/` | As regras, os blocos de uma VSL, a origem do método, os prompts originais e dois exemplos prontos |

Não usa rede e não instala dependência: só Python 3.9+ com a biblioteca padrão.

Instalação e uso: veja o `README.md` e o `INSTALADOR.md` na raiz do repositório. Direto do GitHub, no terminal:

```bash
claude plugin install metodo-vsl --marketplace dankeeps/metodo-vsl
```
