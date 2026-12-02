# 🎤 Roteiro de Defesa Oral — Subscription Hub (Sprints 01 a 09)

Este guia acompanha a apresentação [`SubscriptionHub_Apresentacao_Final.pptx`](SubscriptionHub_Apresentacao_Final.pptx) e resume **o que falar em cada slide**, além das **respostas prontas para possíveis perguntas da banca/professor**.

---

## ⏱️ Tempo Estimado: 8 a 10 minutos (+ 3 min de demo)

### Slide 1 — Capa
> *"Boa noite, professor. Vou apresentar a evolução completa do projeto **Subscription Hub**, desde a concepção dos requisitos na Sprint 1 até a entrega final em nuvem com microsserviços, esteira de CI/CD, PostgreSQL e interface Web na Sprint 9. Eu sou o Eduardo Fadini e atuei como responsável pelo User Service, pela arquitetura na Sprint 7 e pela implementação do CI/CD, Docker, PostgreSQL e publicação na nuvem nas Sprints 8 e 9."*

### Slide 2 — O Problema e a Solução
> *"O Subscription Hub resolve o problema de descontrole financeiro sobre assinaturas recorrentes (streaming, jogos, SaaS, nuvem). O sistema centraliza todas as assinaturas, calcula o próximo vencimento, emite alertas antecipados e consolida relatórios de custo mensal proporcional (convertendo planos anuais e trimestrais para média mensal), com exportação em CSV e PDF."*

### Slide 3 — Jornada Completa (Sprints 1 a 9)
> *"Nossa evolução seguiu quatro grandes ciclos:*
> - *Sprints 1–3: Engenharia de Requisitos, estudo de viabilidade, SRS v1.0 e modelagem UML (Casos de Uso, Classes, Atividades e Sequência).*
> - *Sprints 4–6: Implementação do monólito em Java com MVC, interface Dark Mode em Swing, persistência CSV, hash SHA-256 e casos de teste.*
> - *Sprint 7: Transição arquitetural para microsserviços independentes com APIs REST e testes unitários com JUnit 5 e Mockito.*
> - *Sprints 8–9: CI/CD no GitHub Actions, Dockerfiles, deploy no Render.com, front-end Web idêntico ao Swing, persistência em PostgreSQL e hardening de segurança."*

### Slide 4 — Base Monolítica (Sprints 1 a 6)
> *"No monólito original (`src/`), estruturamos modelos, controladores, rede com sockets e interface gráfica Swing. Essa base validou as regras de negócio, mas trouxe três limitações: acoplamento de código entre os integrantes, persistência presa a CSV local e interface desktop que não rodava no navegador. Isso motivou a quebra em microsserviços na Sprint 7."*

### Slide 5 — Arquitetura de Microsserviços (Sprint 7)
> *"Aplicamos Bounded Contexts do DDD e Responsabilidade Única para dividir o sistema por contexto de negócio: User Service (porta 8081, sob minha responsabilidade), Subscription Service (porta 8082, Fabrício) e Notification Service (porta 8083, Yago), além do Reporting Service e API Gateway projetados para evolução futura. Seguimos o padrão Database-per-Service: nenhum serviço lê diretamente a base de outro."*

### Slide 6 — Comunicação REST Síncrona e Resiliência
> *"Implementamos duas comunicações REST síncronas principais:*
> 1. *No cadastro de assinatura (`POST /api/subscriptions`), o Subscription Service consulta o meu User Service (`GET /api/users/{id}`). Se existir, retorna `201 Created`; se não existir, barra com `422 Unprocessable Entity`; se o User Service estiver fora do ar, retorna `503 Service Unavailable` sem gravar dados órfãos.*
> 2. *O Notification Service consulta as assinaturas ativas no Subscription Service para gerar alertas. Inclusive, nos primeiros testes em produção, detectamos um erro de desserialização por campos extras no DTO (`categoria` e `periodicidade`), aplicamos `FAIL_ON_UNKNOWN_PROPERTIES = false` e o próprio CI/CD reimplantou a correção automaticamente."*

### Slide 7 — Testes Unitários (JUnit 5 + Mockito)
> *"Na Sprint 7 entregamos 12 testes unitários (4 por microsserviço) e na Sprint 9 expandimos para **16 testes unitários** (cobrindo edição, renovação, exclusão e não-duplicação de alertas). Todos usam Mockito para isolar repositórios e clientes HTTP, rodando em menos de 1 segundo tanto localmente quanto no Ubuntu do GitHub Actions."*

### Slide 8 — Esteira CI/CD e Nuvem (Sprint 8)
> *"No arquivo `.github/workflows/ci-cd.yml`, o GitHub Actions executa 3 etapas: (1) compila Java 21 e roda os 16 testes; (2) valida em paralelo o build dos 3 Dockerfiles; (3) só após tudo passar na `main`, dispara os Deploy Hooks secretos do Render. Desligamos o auto-deploy nativo do Render para garantir que o deploy em produção seja estritamente controlado pelo CI/CD."*

### Slide 9 — Front-end Web & Migração dos Dados Reais
> *"Para que o professor e qualquer usuário pudessem acessar o sistema pelo navegador sem rodar Java Swing local, criamos um Front-end Web em HTML/CSS/JS mantendo exatamente o layout Dark Mode do Swing, publicado em `https://subscriptionhub-web.onrender.com`. Migramos também os dados reais antigos dos arquivos CSV para os microsserviços (como o usuário `admin` / senha `123456` com suas 5 assinaturas reais)."*

### Slide 10 — Hardening e PostgreSQL (Sprint 9)
> *"Na Sprint 9 endurecemos a aplicação para produção sem alterar regras de negócio: adicionamos persistência definitiva em PostgreSQL via JDBC puro (`postgresql-42.7.5.jar`) com tabelas isoladas (`sh_users`, `sh_subscriptions`, `sh_notifications`) e fallback automático para JSON no desenvolvimento local; aplicamos SHA-256 nas senhas; restringimos o CORS à URL do front-end; rodamos os containers Docker com usuário não-root (`appuser`) e limite de memória JVM (`-XX:MaxRAMPercentage=75.0`); corrigimos deduplicação de alertas e padronizamos datas em UTC."*

### Slide 11 — Gestão no Jira e Rastreabilidade Git
> *"Todas as 9 Sprints foram planejadas e encerradas no Jira (projeto `EDS`), com cartões atribuídos, critérios de aceitação, PRs revisados na `main` e mensagens de commit prefixadas pelos IDs das tarefas (`SH-1xx`, `SH-2xx`, `SH-3xx`)."*

### Slide 12 — Roteiro de Demonstração Ao Vivo
1. Abrir **https://subscriptionhub-web.onrender.com** *(já inicia o warm-up dos containers)*.
2. Fazer login com **`admin`** / **`123456`** *(Bill Laelil)*.
3. Mostrar as **5 assinaturas migradas** (`Alura Pro`, `Netflix`, `Xbox Gamepass`, `Google AI PRO`, `Spotify`), os **KPIs** e os **2 alertas reais** no topo.
4. Criar uma assinatura nova ou clicar em **Confirmar Renovação** (mostrando a persistência no PostgreSQL).
5. Abrir **Relatórios Financeiros** e mostrar o cálculo proporcional + exportação CSV/PDF.
6. Mostrar a aba **Actions** no GitHub (`https://github.com/Fadinis/SubscriptionHub/actions`) e o quadro do **Jira**.

---

## 🛡️ Perguntas Difíceis que o Professor Pode Fazer (e como responder)

1. **"Por que vocês usaram um único banco PostgreSQL para os 3 microsserviços em vez de 3 bancos separados?"**
   - *Resposta:* "O plano gratuito do Render permite apenas **1 instância PostgreSQL por workspace**. Para respeitar o isolamento do padrão *Database-per-Service* dentro dessa restrição de nuvem gratuita, cada microsserviço possui sua própria tabela independente (`sh_users`, `sh_subscriptions`, `sh_notifications`), sem chaves estrangeiras cruzadas e sem nenhum `JOIN` entre serviços — toda comunicação continua sendo exclusivamente via API REST."

2. **"Por que os serviços demoram cerca de 30 segundos na primeira requisição se ficarem parados?"**
   - *Resposta:* "Os Web Services gratuitos do Render entram em hibernação (*spin-down*) após 15 minutos de inatividade. Para lidar com isso em produção, configuramos `HTTP_TIMEOUT_SECONDS=30` nos clientes HTTP Java entre microsserviços e implementamos um *warm-up* automático no front-end assim que a tela de login é aberta."

3. **"Como vocês garantem que um teste unitário não está batendo no PostgreSQL ou no outro microsserviço?"**
   - *Resposta:* "Todas as dependências externas (`Repository` e `Client` HTTP) são injetadas por construtor e substituídas por mocks do **Mockito** nas classes de teste. Além disso, o construtor dos repositórios usado para testes de arquivo não ativa o modo PostgreSQL."

4. **"Por que usaram `javac` + Docker multi-stage em vez de Spring Boot?"**
   - *Resposta:* "A equipe optou por Java 21 com `HttpServer` nativo do JDK e Jackson/JDBC puros para manter os containers extremamente leves (cabendo com folga nos 512 MB de RAM do plano gratuito do Render) e com inicialização em poucos milissegundos, evitando sobrecarga desnecessária de memória."

5. **"Se o código falhar nos testes no GitHub Actions, o site no Render atualiza mesmo assim?"**
   - *Resposta:* "Não. Desabilitamos o `autoDeploy` nativo do Render no `render.yaml` (`autoDeploy: false`) e configuramos o job `deploy-render` no GitHub Actions com `needs: [build-and-test, docker-validation]`. Ou seja, o Deploy Hook do Render só é chamado se todos os 16 testes unitários e os 3 builds Docker passarem na `main`."
