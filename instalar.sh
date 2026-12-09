#!/usr/bin/env bash
# Instalador do Metodo VSL. Roda uma vez.
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Metodo VSL — instalando"
echo "==> Pasta: $DIR"
echo ""

# 1) requisitos
if ! command -v claude >/dev/null 2>&1; then
  echo "!! O comando 'claude' nao foi encontrado."
  echo "   Instale o Claude Code antes: https://claude.com/claude-code"
  exit 1
fi

PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ]; then
  echo "!! Python 3 nao encontrado. Instale em https://python.org e rode de novo."
  exit 1
fi
echo "==> Python: $($PY --version 2>&1)"
if ! $PY -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 9) else 1)' 2>/dev/null; then
  echo "!! O Metodo VSL precisa de Python 3.9 ou mais novo."
  echo "   Atualize em https://python.org e rode de novo."
  exit 1
fi

if [ ! -f "$DIR/plugins/metodo-vsl/skills/vsl/SKILL.md" ]; then
  echo "!! A pasta esta incompleta: nao achei plugins/metodo-vsl/skills/vsl/SKILL.md"
  echo "   Baixe ou descompacte de novo e rode este instalador de dentro dela."
  exit 1
fi

# 2) avisa se a pasta esta num lugar volatil
case "$DIR" in
  *[Dd]ownloads*|/tmp/*|/private/tmp/*)
    echo ""
    echo "!! ATENCAO: esta pasta esta em Downloads ou numa pasta temporaria."
    echo "   O Claude Code guarda o CAMINHO dela, nao uma copia."
    echo "   Se voce apagar ou mover esta pasta depois, as skills param de funcionar."
    echo "   Recomendado: mova para Documentos e rode este instalador de la."
    echo ""
    # Sem terminal interativo (a IA rodando isto, por exemplo) nao da para
    # perguntar: avisa e segue, em vez de travar esperando uma resposta que
    # nunca vem.
    if [ -t 0 ]; then
      printf "   Continuar mesmo assim? [s/N] "
      read -r resp
      case "$resp" in
        s|S|y|Y) ;;
        *) echo "   Cancelado. Mova a pasta e rode de novo."; exit 1 ;;
      esac
    else
      echo "   (sem terminal interativo: seguindo assim mesmo)"
    fi
    ;;
esac

# 3) registra e instala
echo "==> Registrando o marketplace..."
claude plugin marketplace add "$DIR"

echo "==> Instalando o plugin..."
claude plugin install metodo-vsl@keeps-vsl

# 4) confere que o script responde
echo ""
if "$PY" "$DIR/plugins/metodo-vsl/scripts/vsl.py" ajuda >/dev/null 2>&1; then
  echo "==> Script do metodo: respondendo"
else
  echo "!! O script do metodo nao rodou. Teste na mao:"
  echo "     $PY \"$DIR/plugins/metodo-vsl/scripts/vsl.py\" ajuda"
fi

echo ""
echo "======================================================================"
echo " Pronto."
echo ""
echo " 1. FECHE e ABRA o Claude Code (as skills so aparecem na sessao seguinte)"
echo " 2. Abra o Claude Code na pasta do seu cliente ou projeto e peca em"
echo "    portugues mesmo, por exemplo:"
echo ""
echo "      vamos comecar uma VSL para a oferta X, do expert Fulano"
echo "      cadastra esta transcricao como concorrente e faz o raio-x"
echo "      onde esta o projeto?"
echo ""
echo " 3. NAO mova nem apague esta pasta:"
echo "      $DIR"
echo "======================================================================"
