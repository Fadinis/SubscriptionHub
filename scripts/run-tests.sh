#!/usr/bin/env bash
set -euo pipefail

echo "================================================================================"
echo "  SUBSCRIPTION HUB - EXECUTOR DE TESTES UNITARIOS AUTOMATIZADOS (JUNIT 5)"
echo "================================================================================"

bash scripts/build-all.sh

echo ""
echo "Executando testes unitarios automatizados..."
echo ""

java \
  -Dfile.encoding=UTF-8 \
  -javaagent:lib/byte-buddy-agent-1.15.11.jar \
  -XX:+EnableDynamicAgentLoading \
  -cp "bin:lib/*" \
  com.subscriptionhub.test.TestRunner

echo "[SUCESSO] Todos os 16 testes unitarios foram executados e APROVADOS!"
