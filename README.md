# 🚀 Subscription Hub — Arquitetura de Microsserviços
**Disciplina:** Práticas de Arquitetura e Engenharia de Software (PAES) — 6º Semestre  
**Sprint 07:** Arquitetura, Implementação e Testes de Microsserviços  
**Sprint 08:** CI/CD com GitHub Actions e Deploy em Nuvem no Render.com  

---

## 📌 Visão Geral do Projeto

O **Subscription Hub** é um sistema para gestão financeira e controle de assinaturas recorrentes (streamings, softwares SaaS, academias, planos recorrentes). 

Nesta Sprint 07, o projeto evoluiu para uma **Arquitetura de Microsserviços**, com separação clara de responsabilidades, persistência isolada por serviço (*Database-per-Service*), comunicação síncrona via APIs REST e testes unitários automatizados com **JUnit 5 + Mockito**.

---

## 🏗️ Microsserviços Implementados

| Microsserviço | Porta | Responsabilidade | Base de Dados |
| :--- | :---: | :--- | :--- |
| **User Service** | `8081` | Gerenciamento de contas, autenticação e perfil do usuário | `services/user-service/data/users.json` |
| **Subscription Service** | `8082` | CRUD de assinaturas e validação de usuário via REST com o MS-1 | `services/subscription-service/data/subscriptions.json` |
| **Notification Service** | `8083` | Regras de alerta de vencimento com consulta via REST ao MS-2 | `services/notification-service/data/notifications.json` |

---

## 📂 Organização do Repositório

```text
SubscriptionHub/
├── bin/                        # Bytecodes Java compilados
├── lib/                        # Dependências oficiais (JUnit 5, Mockito, Jackson, ByteBuddy)
├── services/
│   ├── user-service/           # MS-1: Gestão de Usuários e Login (Porta 8081)
│   ├── subscription-service/   # MS-2: Gestão de Assinaturas (Porta 8082)
│   └── notification-service/   # MS-3: Alertas e Vencimentos (Porta 8083)
├── scripts/
│   ├── build-all.bat           # Compilação unificada de todos os serviços e testes
│   ├── run-tests.bat           # Executa os 12 testes unitários automatizados (JUnit 5)
│   ├── start-all.bat           # Inicializa os 3 microsserviços em janelas independentes
│   ├── start-user-service.bat
│   ├── start-subscription-service.bat
│   ├── start-notification-service.bat
│   └── test-apis.bat           # Bateria de testes de integração com curl
├── docs/
│   ├── arquitetura.md          # Diagrama completo, contexto e justificativas técnicas
│   ├── apis.md                 # Especificação detalhada de endpoints, payloads e responses
│   ├── evidencias_testes.md    # Logs de execução dos testes unitários e APIs REST
│   └── guia_equipe_git_jira.md # Guia de trabalho em equipe com Git Flow e Jira
├── PLANO_SPRINT_07.md          # Plano formal de execução da Sprint 07
└── README.md                   # Este arquivo
```

---

## ⚡ Como Executar o Projeto (Guia Rápido)

### Pré-requisitos
- **Java JDK 21** ou superior instalado e configurado no `PATH`.

### 1. Compilar o Projeto
Abra o prompt de comando ou terminal na raiz do projeto e execute:
```cmd
scripts\build-all.bat
```

---

### 2. Executar os Testes Unitários Automatizados (12 Casos de Teste)
Para rodar os testes unitários com **JUnit 5** e **Mockito**:
```cmd
scripts\run-tests.bat
```
> **Resultado:** Execução automatizada dos 12 testes cobrindo regras de negócio, validações de valores negativos, e-mails duplicados, mocks de clientes REST e tolerância a falhas.

---

### 3. Inicializar os 3 Microsserviços
Para iniciar os 3 microsserviços simultaneamente em terminais separados:
```cmd
scripts\start-all.bat
```
Ou individualmente:
- User Service: `scripts\start-user-service.bat` (Porta `8081`)
- Subscription Service: `scripts\start-subscription-service.bat` (Porta `8082`)
- Notification Service: `scripts\start-notification-service.bat` (Porta `8083`)

---

### 4. Executar os Testes das APIs REST e Integração
Com os três serviços em execução, execute o script demonstrativo:
```cmd
scripts\test-apis.bat
```
O script testará:
1. Healthcheck dos 3 serviços (`200 OK`).
2. Consulta de usuário (`200 OK`).
3. Cadastro de usuário com validação de formato (`201 Created`).
4. Autenticação e rejeição por senha inválida (`401 Unauthorized`).
5. **Comunicação REST Inter-serviços (MS-2 -> MS-1):** Cadastro de assinatura com validação síncrona do usuário.
6. **Tratamento de erro de integração:** Rejeição ao tentar cadastrar para usuário inexistente (`422 Unprocessable Entity`).
7. **Rejeição por regra de negócio:** Assinatura com valor <= 0 (`400 Bad Request`).
8. **Comunicação REST Inter-serviços (MS-3 -> MS-2):** Disparo de verificação de vencimentos gerando alertas.
9. Cancelamento de assinatura ativa (`200 OK`).

---

## ☁️ Sprint 08 — CI/CD (GitHub Actions) e Deploy no Render.com

Os três microsserviços estão implantados de forma independente na nuvem (**Render.com**) com entrega contínua automatizada pelo **GitHub Actions** ([`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml)) e infraestrutura declarada em [`render.yaml`](render.yaml).

### URLs Públicas em Produção (Render.com)
| Serviço | URL Base | Finalidade |
| :--- | :--- | :--- |
| **Front-end Web (Dark Mode)** | `https://subscriptionhub-web.onrender.com` | Interface Web completa (Login, Dashboard, CRUD, Alertas e Relatórios) |
| **User Service (MS-1)** | `https://subscriptionhub-user-service.onrender.com` | Autenticação e gestão de usuários (`/api/users/health`) |
| **Subscription Service (MS-2)** | `https://subscriptionhub-subscription-service.onrender.com` | CRUD e renovação de assinaturas (`/api/subscriptions/health`) |
| **Notification Service (MS-3)** | `https://subscriptionhub-notification-service.onrender.com` | Alertas de vencimento (`/api/notifications/health`) |

> **Nota sobre o plano gratuito do Render:** Serviços inativos entram em hibernação após 15 minutos; a primeira requisição após inatividade pode levar ~30–50 segundos para acordar o container.

### Como funciona a Esteira CI/CD
1. **CI (`build-and-test`):** Em todo `push` ou `pull_request` para `main`, o GitHub Actions compila o projeto Java 21 no Ubuntu (`scripts/build-all.sh`) e executa os **12 testes unitários** (`scripts/run-tests.sh`).
2. **CI (`docker-validation`):** Valida o build das 3 imagens Docker (`services/*/Dockerfile`).
3. **CD (`deploy-render`):** Somente em `push` aprovado na `main` (após CI verde), o pipeline aciona os **Deploy Hooks** do Render via GitHub Secrets (`RENDER_HOOK_USER`, `RENDER_HOOK_SUBSCRIPTION`, `RENDER_HOOK_NOTIFICATION`).

### Exemplos de Requisições na Nuvem (`curl`)
```bash
# 1. Healthchecks
curl https://subscriptionhub-user-service.onrender.com/api/users/health
curl https://subscriptionhub-subscription-service.onrender.com/api/subscriptions/health
curl https://subscriptionhub-notification-service.onrender.com/api/notifications/health

# 2. Comunicação inter-serviços na nuvem (Subscription -> User)
curl -X POST https://subscriptionhub-subscription-service.onrender.com/api/subscriptions \
  -H "Content-Type: application/json" \
  -d '{"usuarioId":1,"nomeServico":"Netflix Cloud","valor":55.90,"periodicidade":"MENSAL","categoria":"Streaming"}'

# 3. Verificação de vencimentos na nuvem (Notification -> Subscription)
curl -X POST https://subscriptionhub-notification-service.onrender.com/api/notifications/check \
  -H "Content-Type: application/json" \
  -d '{"usuarioId":1,"diasAntecedencia":30}'
```

---

## 📖 Documentação Detalhada
- 🏛️ [Arquitetura e Justificativa Técnica](docs/arquitetura.md)
- 📡 [Contratos das APIs REST](docs/apis.md)
- 🧪 [Evidências dos Testes Unitários e REST](docs/evidencias_testes.md)
- ☁️ [Evidências de CI/CD e Deploy no Render (Sprint 08)](docs/evidencias_ci_cd.md)
- 👥 [Guia de Trabalho em Equipe no Git e Jira](docs/guia_equipe_git_jira.md)
- 📋 [Plano de Execução da Sprint 07](PLANO_SPRINT_07.md)

