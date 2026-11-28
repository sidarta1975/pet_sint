#!/usr/bin/env bash
# Único caminho de commit (AGENTS §5; ARQUITETURA §2.1; briefs 001 e 030).
# Uso:
#   scripts/entregar.sh <NNN>
#       Lê o manifesto do relatório docs/docs/doc_<NNN>_*.md, roda o gate, confere que
#       não há arquivo fora do manifesto e faz dois commits: o do código e o dos
#       documentos (brief 030). Com uma espécie só, um commit, sem sufixo.
#   scripts/entregar.sh --documentos "<texto do commit>"
#       Commita todas as mudanças pendentes, desde que todas sejam documentos.
# Documento é todo arquivo em docs/ e todo .md na raiz. instrucoes/ é código: entra no
# congelamento das rodadas. Depois dos commits, envia o ramo atual, se houver remoto.
set -euo pipefail

falhar() {
    echo "entregar.sh: $*" >&2
    exit 1
}

eh_documento() {
    case "$1" in
    docs/*) return 0 ;;
    */*) return 1 ;;
    *.md) return 0 ;;
    *) return 1 ;;
    esac
}

raiz="$(git rev-parse --show-toplevel)" || falhar "não estou dentro de um repositório git"
cd "$raiz"

rodar_gate() {
    if ! "$raiz/scripts/verificar.sh"; then
        falhar "gate vermelho (scripts/verificar.sh falhou); nada foi commitado"
    fi
}

enviar() {
    if [[ -n "$(git remote)" ]]; then
        local espera=2 tentativa
        for tentativa in 1 2 3 4; do
            if git push -u origin HEAD; then
                echo "entregar.sh: ramo enviado."
                return 0
            fi
            if [[ $tentativa -lt 4 ]]; then
                echo "entregar.sh: envio falhou (tentativa $tentativa de 4); nova tentativa em ${espera}s." >&2
                sleep "$espera"
                espera=$((espera * 2))
            fi
        done
        falhar "o commit foi feito, mas o envio falhou depois de 4 tentativas"
    fi
    echo "entregar.sh: repositório sem remoto; nada enviado."
}

arquivo_texto="$(mktemp)"
trap 'rm -f "$arquivo_texto"' EXIT

commitar() {
    # $1: texto do commit. Os arquivos já estão no índice.
    printf '%s\n' "$1" >"$arquivo_texto"
    git commit -q -F "$arquivo_texto"
    echo "entregar.sh: commit $(git rev-parse --short HEAD) feito."
}

# --- modo só de documentos (brief 030) ---------------------------------------------

if [[ "${1:-}" == "--documentos" ]]; then
    texto="${2:-}"
    [[ $# -eq 2 && -n "${texto//[[:space:]]/}" ]] ||
        falhar "uso: scripts/entregar.sh --documentos \"<texto do commit>\""
    mudados=()
    nao_documentos=()
    while IFS= read -r -d '' entrada; do
        estado="${entrada:0:2}"
        caminho="${entrada:3}"
        mudados+=("$caminho")
        eh_documento "$caminho" || nao_documentos+=("$caminho")
        if [[ "$estado" == R* || "$estado" == C* ]]; then
            IFS= read -r -d '' origem || true
            mudados+=("$origem")
            eh_documento "$origem" || nao_documentos+=("$origem")
        fi
    done < <(git status --porcelain=v1 -z --untracked-files=all)
    [[ ${#mudados[@]} -gt 0 ]] || falhar "nenhuma mudança pendente"
    if [[ ${#nao_documentos[@]} -gt 0 ]]; then
        printf 'entregar.sh: mudança que não é documento (só sai por brief): %s\n' \
            "${nao_documentos[@]}" >&2
        exit 1
    fi
    rodar_gate
    for caminho in "${mudados[@]}"; do
        if [[ -e "$caminho" ]]; then
            git add -- "$caminho"
        else
            git rm -q --cached -- "$caminho"
        fi
    done
    commitar "$texto"
    enviar
    exit 0
fi

# --- modo do brief --------------------------------------------------------------------

numero="${1:-}"
[[ "$numero" =~ ^[0-9]{3}$ ]] || falhar "uso: scripts/entregar.sh <NNN> (número do brief com três dígitos) ou --documentos \"<texto>\""

shopt -s nullglob
relatorios=(docs/docs/doc_"${numero}"_*.md)
shopt -u nullglob
[[ ${#relatorios[@]} -eq 1 ]] ||
    falhar "é preciso exatamente um relatório docs/docs/doc_${numero}_*.md (achei ${#relatorios[@]})"
relatorio="${relatorios[0]}"

# Manifesto: o primeiro bloco cercado por três crases depois da linha
# "- Lista de arquivos para `git add` e texto do commit:".
manifesto="$(awk '
    index($0, "- Lista de arquivos para `git add` e texto do commit:") == 1 { achou = 1; next }
    achou && !dentro && /^[[:space:]]*```/ { dentro = 1; next }
    dentro && /^[[:space:]]*```/ { exit }
    dentro { print }
' "$relatorio")"

arquivos=()
remover=()
texto_commit=""
na_lista=1
while IFS= read -r linha || [[ -n "$linha" ]]; do
    if [[ $na_lista -eq 1 ]]; then
        if [[ -z "${linha//[[:space:]]/}" ]]; then
            na_lista=0
            continue
        fi
        if [[ "$linha" == remover:* ]]; then
            caminho="${linha#remover:}"
            caminho="${caminho#"${caminho%%[![:space:]]*}"}"
            remover+=("$caminho")
        else
            arquivos+=("$linha")
        fi
    else
        texto_commit+="$linha"$'\n'
    fi
done <<<"$manifesto"

# Tira linhas em branco do começo e do fim do texto do commit.
texto_commit="$(printf '%s' "$texto_commit" | sed -e '/./,$!d')"
[[ ${#arquivos[@]} -gt 0 || ${#remover[@]} -gt 0 ]] || falhar "manifesto sem arquivos em $relatorio"
[[ -n "${texto_commit//[[:space:]]/}" ]] || falhar "manifesto sem texto de commit em $relatorio"

# Mudanças pendentes no repositório (alteradas, novas, removidas).
declare -A mudados=()
while IFS= read -r -d '' entrada; do
    estado="${entrada:0:2}"
    caminho="${entrada:3}"
    mudados["$caminho"]=1
    if [[ "$estado" == R* || "$estado" == C* ]]; then
        IFS= read -r -d '' origem || true
        mudados["$origem"]=1
    fi
done < <(git status --porcelain=v1 -z --untracked-files=all)

declare -A no_manifesto=()
for caminho in "${arquivos[@]}"; do
    [[ -n "${mudados[$caminho]:-}" ]] || falhar "caminho do manifesto sem mudança: $caminho"
    no_manifesto["$caminho"]=1
done
for caminho in "${remover[@]}"; do
    git ls-files --error-unmatch -- "$caminho" >/dev/null 2>&1 ||
        falhar "remover: $caminho não é arquivo rastreado"
    no_manifesto["$caminho"]=1
done

# O gate precisa estar verde antes de qualquer add.
rodar_gate

# Depois do gate, nenhum arquivo alterado ou novo fora do manifesto.
fora=()
while IFS= read -r -d '' entrada; do
    estado="${entrada:0:2}"
    caminho="${entrada:3}"
    [[ -n "${no_manifesto[$caminho]:-}" ]] || fora+=("$caminho")
    if [[ "$estado" == R* || "$estado" == C* ]]; then
        IFS= read -r -d '' origem || true
        [[ -n "${no_manifesto[$origem]:-}" ]] || fora+=("$origem")
    fi
done < <(git status --porcelain=v1 -z --untracked-files=all)
if [[ ${#fora[@]} -gt 0 ]]; then
    printf 'entregar.sh: arquivo alterado ou novo fora do manifesto: %s\n' "${fora[@]}" >&2
    exit 1
fi

# Brief 030: o código e os documentos saem em commits separados.
codigo_add=()
codigo_rm=()
docs_add=()
docs_rm=()
for caminho in "${arquivos[@]}"; do
    if eh_documento "$caminho"; then docs_add+=("$caminho"); else codigo_add+=("$caminho"); fi
done
for caminho in "${remover[@]}"; do
    if eh_documento "$caminho"; then docs_rm+=("$caminho"); else codigo_rm+=("$caminho"); fi
done
tem_codigo=$((${#codigo_add[@]} + ${#codigo_rm[@]}))
tem_docs=$((${#docs_add[@]} + ${#docs_rm[@]}))

titulo="${texto_commit%%$'\n'*}"
resto=""
[[ "$texto_commit" == *$'\n'* ]] && resto="${texto_commit#*$'\n'}"

texto_com() {
    # $1: sufixo do título, ou vazio.
    if [[ -z "$1" ]]; then
        printf '%s' "$texto_commit"
    elif [[ -n "$resto" ]]; then
        printf '%s (%s)\n%s' "$titulo" "$1" "$resto"
    else
        printf '%s (%s)' "$titulo" "$1"
    fi
}

sufixo_codigo=""
sufixo_docs=""
if [[ $tem_codigo -gt 0 && $tem_docs -gt 0 ]]; then
    sufixo_codigo="código"
    sufixo_docs="documentos"
fi

if [[ $tem_codigo -gt 0 ]]; then
    for caminho in ${codigo_add[@]+"${codigo_add[@]}"}; do git add -- "$caminho"; done
    for caminho in ${codigo_rm[@]+"${codigo_rm[@]}"}; do git rm -q -- "$caminho"; done
    commitar "$(texto_com "$sufixo_codigo")"
fi
if [[ $tem_docs -gt 0 ]]; then
    for caminho in ${docs_add[@]+"${docs_add[@]}"}; do git add -- "$caminho"; done
    for caminho in ${docs_rm[@]+"${docs_rm[@]}"}; do git rm -q -- "$caminho"; done
    commitar "$(texto_com "$sufixo_docs")"
fi
echo "entregar.sh: ${#arquivos[@]} arquivo(s) e ${#remover[@]} remoção(ões) entregues."

enviar
