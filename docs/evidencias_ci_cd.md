# ☁️ Evidências de CI/CD e Deploy em Nuvem — Sprint 08
## Subscription Hub — GitHub Actions & Render.com

Este documento registra a configuração, arquitetura de entrega contínua (CI/CD) e os testes realizados nos três microsserviços implantados na nuvem do **Render.com**.

---

## 1. Serviços Implantados no Render.com

| Microsserviço | Porta Interna (Render) | URL Pública | Healthcheck |
| :--- | :---: | :--- | :--- |
| **User Service (MS-1)** | `10000` (via `$PORT`) | `https://subscriptionhub-user-service.onrender.com` | `GET /api/users/health` |
| **Subscription Service (MS-2)** | `10000` (via `$PORT`) | `https://subscriptionhub-subscription-service.onrender.com` | `GET /api/subscriptions/health` |
| **Notification Service (MS-3)** | `10000` (via `$PORT`) | `https://subscriptionhub-notification-service.onrender.com` | `GET /api/notifications/health` |

### Variáveis de Ambiente Configuradas na Nuvem
- `PORT`: injetada dinamicamente pelo Render (`10000`).
- `USER_SERVICE_URL` *(no Subscription Service)*: `https://subscriptionhub-user-service.onrender.com`
- `SUBSCRIPTION_SERVICE_URL` *(no Notification Service)*: `https://subscriptionhub-subscription-service.onrender.com`
- `HTTP_TIMEOUT_SECONDS`: `30` (para suportar eventuais *cold starts* do plano gratuito).

---

## 2. Esteira de CI/CD (GitHub Actions)

Arquivo do workflow: `.github/workflows/ci-cd.yml`

1. **Job `build-and-test` (CI):**
   - Executa em `ubuntu-latest` com Java 21 (Eclipse Temurin).
   - Roda `bash scripts/run-tests.sh`, compilando todos os serviços e validando os **12 testes unitários (JUnit 5 + Mockito)**.
2. **Job `docker-validation` (CI):**
   - Executa em matriz paralela para `user-service`, `subscription-service` e `notification-service`.
   - Valida o `docker build` de cada `Dockerfile` independente.
3. **Job `deploy-render` (CD):**
   - Executa somente em `push` para `main` após aprovação dos dois jobs de CI.
   - Dispara os Deploy Hooks do Render configurados nos GitHub Secrets (`RENDER_HOOK_USER`, `RENDER_HOOK_SUBSCRIPTION`, `RENDER_HOOK_NOTIFICATION`).

---

## 3. Evidências de Testes na Nuvem (Render.com)

### 3.1. Healthchecks dos 3 Microsserviços
- `GET https://subscriptionhub-user-service.onrender.com/api/users/health` $\rightarrow$ **`200 OK`**
  ```json
  {"port":10000,"service":"user-service","status":"UP"}
  ```
- `GET https://subscriptionhub-subscription-service.onrender.com/api/subscriptions/health` $\rightarrow$ **`200 OK`**
  ```json
  {"status":"UP","port":10000,"service":"subscription-service"}
  ```
- `GET https://subscriptionhub-notification-service.onrender.com/api/notifications/health` $\rightarrow$ **`200 OK`**
  ```json
  {"status":"UP","port":10000,"service":"notification-service"}
  ```

### 3.2. Comunicação REST Inter-serviços na Nuvem (Subscription $\rightarrow$ User)
- **Requisição:** `POST https://subscriptionhub-subscription-service.onrender.com/api/subscriptions`
- **Cenário de Sucesso (`usuarioId: 1`):** **`201 Created`**
  ```json
  {"id":3,"usuarioId":1,"nomeServico":"Cloud Deploy Check","valor":29.9,"dataVencimento":"2027-01-01","status":"ATIVA","categoria":"Cloud","periodicidade":"MENSAL"}
  ```
- **Cenário de Usuário Inexistente (`usuarioId: 9999`):** **`422 Unprocessable Entity`**
  ```json
  {"error":"Usuario nao encontrado no User Service para o ID: 9999"}
  ```

### 3.3. Correção Detectada nos Testes de Produção e Nova Entrega via CI/CD
Durante os primeiros testes de integração na nuvem entre **Notification Service $\rightarrow$ Subscription Service** (`POST /api/notifications/check`), identificou-se que o `SubscriptionDto` não possuía os campos `categoria` e `periodicidade` retornados pela API do Subscription Service, fazendo o Jackson lançar `UnrecognizedPropertyException` (tratada como `IOException` / `503`).

**Correção aplicada (`d4d6c44` — `SH-204`):**
- Configurado `DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES = false` em `SubscriptionClient` e `UserClient`, tornando os clientes REST resilientes à evolução de campos dos contratos JSON.
- Pipeline executado com **100% de sucesso** no GitHub Actions: [`actions/runs/46802848419`](https://github.com/Fadinis/SubscriptionHub/actions/runs/46802848419)
  - `CI - Build Java 21 e Testes Unitarios (12 casos)`: **success**
  - `CI - Validar Docker Build (user-service)`: **success**
  - `CI - Validar Docker Build (subscription-service)`: **success**
  - `CI - Validar Docker Build (notification-service)`: **success**
  - `CD - Deploy Automatico no Render.com`: **success** (`HTTP 200` nos 3 Deploy Hooks)

### 3.4. Comunicação REST Inter-serviços na Nuvem (Notification $\rightarrow$ Subscription) Após Redeploy Automático
- **Requisição:** `POST https://subscriptionhub-notification-service.onrender.com/api/notifications/check`
- **Corpo:** `{"usuarioId":1,"diasAntecedencia":30}`
- **Resposta:** **`200 OK`**
  ```json
  {"mensagem":"Verificacao concluida com sucesso","alertas":[],"totalGerados":0}
  ```

