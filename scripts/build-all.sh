#!/usr/bin/env bash
set -euo pipefail

echo "================================================================================"
echo "  SUBSCRIPTION HUB - COMPILACAO DE TODOS OS MICROSSERVICOS E TESTES (LINUX)"
echo "================================================================================"

mkdir -p bin/mockito-extensions
echo "mock-maker-subclass" > bin/mockito-extensions/org.mockito.plugins.MockMaker

echo "[1/3] Mapeando arquivos fontes..."
find services scripts/src -name "*.java" > sources.txt

echo "[2/3] Compilando com javac (Java 21)..."
javac -encoding UTF-8 -cp "lib/*" -d bin @sources.txt
rm -f sources.txt

echo "[3/3] Compilacao concluida com SUCESSO!"
echo "================================================================================"
