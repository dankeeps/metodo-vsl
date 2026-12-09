#!/usr/bin/env bash
# Diz o que esta instalado e o que falta. Nao instala nada.
# Saida em tabela para a IA (ou o aluno) ler de uma vez.

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN="$DIR/plugins/metodo-vsl"
FALTA_ESSENCIAL=0

ok()    { printf "  \033[32mOK\033[0m    %-22s %s\n" "$1" "$2"; }
falta() { printf "  \033[31mFALTA\033[0m %-22s %s\n" "$1" "$2"; FALTA_ESSENCIAL=$((FALTA_ESSENCIAL+1)); }

PY=$(command -v python3 || command -v python || true)

echo ""
echo "======================================================================"
echo " Metodo VSL — verificacao"
echo " Pasta: $DIR"
echo "======================================================================"
echo ""
echo "ESSENCIAL (sem isto nada roda)"

C=$(command -v claude) && ok "Claude Code" "$C" || falta "Claude Code" "instale em claude.com/claude-code"

if [ -n "$PY" ]; then
  V=$($PY -c 'import sys;print("%d.%d"%sys.version_info[:2])' 2>/dev/null)
  MIN=$($PY -c 'import sys;print(1 if sys.version_info[:2]>=(3,9) else 0)' 2>/dev/null)
  if [ "$MIN" = "1" ]; then ok "Python $V" "$PY"; else falta "Python $V" "precisa ser 3.9 ou mais novo"; fi
else
  falta "Python 3" "instale em python.org"
fi

if command -v claude >/dev/null 2>&1 && claude plugin list 2>/dev/null | grep -q "metodo-vsl"; then
  ok "Plugin metodo-vsl" "instalado"
else
  falta "Plugin metodo-vsl" "rode: claude plugin install metodo-vsl@keeps-vsl"
fi

echo ""
echo "ARQUIVOS DO METODO"

N=0
for s in vsl vsl-raio-x vsl-mercado vsl-tese vsl-outline vsl-escrita vsl-revisao; do
  [ -f "$PLUGIN/skills/$s/SKILL.md" ] && N=$((N+1))
done
if [ "$N" -eq 7 ]; then ok "Skills" "7 de 7"; else falta "Skills" "$N de 7: a pasta esta incompleta, baixe de novo"; fi

if [ -n "$PY" ] && "$PY" "$PLUGIN/scripts/vsl.py" ajuda >/dev/null 2>&1; then
  ok "Script vsl.py" "respondendo"
else
  falta "Script vsl.py" "nao rodou: $PY \"$PLUGIN/scripts/vsl.py\" ajuda"
fi

if [ -f "$PLUGIN/hooks/hooks.json" ] && [ -f "$PLUGIN/scripts/guarda.py" ]; then
  ok "Trava da transcricao" "hooks/hooks.json"
else
  falta "Trava da transcricao" "faltam hooks/hooks.json ou scripts/guarda.py"
fi

M=0
for f in raio-x mercado expert tese argumentos outline bloco; do
  [ -f "$PLUGIN/modelos/$f.md" ] && M=$((M+1))
done
if [ "$M" -eq 7 ]; then ok "Modelos" "7 de 7"; else falta "Modelos" "$M de 7: a pasta esta incompleta"; fi

if [ -f "$PLUGIN/referencias/regras.md" ] && [ -f "$PLUGIN/referencias/exemplos/raio-x-exemplo.md" ] \
   && [ -f "$PLUGIN/referencias/exemplos/tese-exemplo.md" ]; then
  ok "Referencias" "regras e exemplos"
else
  falta "Referencias" "faltam arquivos em plugins/metodo-vsl/referencias"
fi

echo ""
echo "======================================================================"
if [ "$FALTA_ESSENCIAL" -eq 0 ]; then
  echo " Tudo pronto."
  echo " Lembre o aluno de FECHAR e ABRIR o Claude Code."
else
  echo " $FALTA_ESSENCIAL item(ns) faltando. Resolva os marcados como FALTA acima."
fi
echo "======================================================================"
echo ""
exit 0
