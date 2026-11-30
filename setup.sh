#!/usr/bin/env bash
set -euo pipefail

# Garante execução a partir da pasta raiz do projeto
cd "$(dirname "$0")"

echo "==> Verificando ambiente Python no WSL/Linux..."

if ! command -v python3 >/dev/null 2>&1; then
    echo "==> Python 3 não encontrado. Instalando via apt..."
    sudo apt-get update
    sudo apt-get install -y python3 python3-venv python3-pip
fi

# No Ubuntu/WSL recém-instalado, o pacote python3-venv às vezes não vem por padrão
if ! python3 -m venv --help >/dev/null 2>&1 || ! python3 -c "import ensurepip" >/dev/null 2>&1; then
    echo "==> Instalando suporte a ambiente virtual (python3-venv)..."
    PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    sudo apt-get update
    sudo apt-get install -y "python${PY_VER}-venv" python3-venv
fi

if [ ! -d ".venv" ]; then
    echo "==> Criando ambiente virtual (.venv)..."
    python3 -m venv .venv
fi

echo "==> Instalando bibliotecas confiáveis (SymPy, Rich, Pytest)..."
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install -r requirements.txt

echo "==> Executando testes rápidos de verificação..."
.venv/bin/pytest -q

echo ""
echo "✅ Projeto pronto para uso!"
echo "   Para iniciar o programa interativo: ./run.sh"
echo "   Para rodar os exemplos de docs/   : ./run.sh --exemplos"
