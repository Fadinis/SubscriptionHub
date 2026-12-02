import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Dark Mode Premium palette matching SubscriptionHub UI
BG = RGBColor(18, 18, 20)          # #121214
CARD = RGBColor(29, 29, 34)        # #1D1D22
CARD_ALT = RGBColor(42, 42, 48)    # #2A2A30
INDIGO = RGBColor(99, 102, 241)    # #6366F1
INDIGO_DARK = RGBColor(79, 70, 229)
GREEN = RGBColor(16, 185, 129)     # #10B981
RED = RGBColor(239, 68, 68)        # #EF4444
AMBER = RGBColor(245, 158, 11)     # #F59E0B
WHITE = RGBColor(255, 255, 255)
MUTED = RGBColor(156, 163, 175)    # #9CA3AF
BORDER = RGBColor(63, 63, 70)      # #3F3F46

FONT_NAME = "Segoe UI"


def set_slide_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, tag, title, page_num):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = INDIGO
    bar.line.fill.background()

    # Tag pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(0.28), Inches(2.8), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = CARD_ALT
    pill.line.color.rgb = INDIGO
    pill.line.width = Pt(1)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = tag.upper()
    r.font.name = FONT_NAME
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = INDIGO

    # Title
    tbox = slide.shapes.add_textbox(Inches(0.6), Inches(0.68), Inches(11.6), Inches(0.65))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = 0
    tp = ttf.paragraphs[0]
    tr = tp.add_run()
    tr.text = title
    tr.font.name = FONT_NAME
    tr.font.size = Pt(26)
    tr.font.bold = True
    tr.font.color.rgb = WHITE

    # Footer
    fbox = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(10.5), Inches(0.3))
    fp = fbox.text_frame.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Subscription Hub  |  Práticas de Arquitetura e Engenharia de Software (PAES)  |  Sprints 01–09"
    fr.font.name = FONT_NAME
    fr.font.size = Pt(10)
    fr.font.color.rgb = MUTED

    pbox = slide.shapes.add_textbox(Inches(11.8), Inches(7.05), Inches(0.95), Inches(0.3))
    pp = pbox.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pr = pp.add_run()
    pr.text = f"{page_num} / 12"
    pr.font.name = FONT_NAME
    pr.font.size = Pt(10)
    pr.font.bold = True
    pr.font.color.rgb = INDIGO


def add_card(slide, left, top, width, height, title, bullets, accent_color=INDIGO, title_size=15, body_size=12.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD
    card.line.color.rgb = BORDER
    card.line.width = Pt(1.2)

    # Top colored strip on card
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.05), Inches(top), Inches(width - 0.1), Inches(0.07))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.18), Inches(width - 0.4), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = FONT_NAME
    r0.font.size = Pt(title_size)
    r0.font.bold = True
    r0.font.color.rgb = WHITE
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(5)
        if isinstance(b, tuple):
            lead, rest = b
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(body_size)
            r1.font.bold = True
            r1.font.color.rgb = accent_color if accent_color != CARD_ALT else WHITE

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_NAME
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = RGBColor(229, 231, 235)
        else:
            r = p.add_run()
            r.text = "• " + b
            r.font.name = FONT_NAME
            r.font.size = Pt(body_size)
            r.font.color.rgb = RGBColor(229, 231, 235)


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def build_presentation(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — CAPA
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1)

    # Decorative side bar
    side = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    side.fill.solid()
    side.fill.fore_color.rgb = INDIGO
    side.line.fill.background()

    # Logo badge "SH"
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.15), Inches(1.1), Inches(1.1))
    badge.fill.solid()
    badge.fill.fore_color.rgb = INDIGO
    badge.line.color.rgb = BORDER
    badge.line.width = Pt(2)
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = "SH"
    br.font.name = FONT_NAME
    br.font.size = Pt(34)
    br.font.bold = True
    br.font.color.rgb = WHITE

    t1 = s1.shapes.add_textbox(Inches(0.9), Inches(2.5), Inches(11.2), Inches(1.2))
    tf1 = t1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    r = p.add_run()
    r.text = "Subscription Hub"
    r.font.name = FONT_NAME
    r.font.size = Pt(46)
    r.font.bold = True
    r.font.color.rgb = WHITE

    p2 = tf1.add_paragraph()
    r2 = p2.add_run()
    r2.text = "Da Concepção Monolítica à Arquitetura de Microsserviços na Nuvem com CI/CD"
    r2.font.name = FONT_NAME
    r2.font.size = Pt(21)
    r2.font.color.rgb = INDIGO

    # Info card on cover
    add_card(
        s1, 0.9, 4.3, 11.4, 2.25,
        "Defesa Técnica do Projeto — Sprints 01 a 09",
        [
            ("Disciplina:", "Práticas de Arquitetura e Engenharia de Software (PAES) — 6º Semestre"),
            ("Equipe:", "Eduardo Fadini (User Service, Arquitetura, CI/CD & Nuvem)  •  Fabrício Filho (Subscription Service)  •  Yago Santos (Notification Service)"),
            ("Aplicação no Ar:", "https://subscriptionhub-web.onrender.com  |  Repositório: https://github.com/Fadinis/SubscriptionHub"),
            ("Gestão Ágil:", "Projeto EDS no Jira (9 Sprints concluídas com rastreabilidade completa de commits e PRs)")
        ],
        accent_color=GREEN, title_size=16, body_size=13
    )
    set_notes(s1, """ROTEIRO DE FALA — SLIDE 1 (CAPA):
"Boa noite, professor. Hoje vou apresentar a trajetória completa do Subscription Hub, desde a concepção dos requisitos na Sprint 1 até a entrega final em nuvem com CI/CD, PostgreSQL e front-end Web na Sprint 9.
Eu sou o Eduardo Fadini e, além de ter atuado como responsável pelo User Service e pela definição arquitetural na Sprint 7, liderei toda a esteira de CI/CD com GitHub Actions, containerização Docker, persistência em PostgreSQL e publicação no Render.com nas Sprints 8 e 9." """)

    # =========================================================================
    # SLIDE 2 — PROBLEMA E VISÃO DO PRODUTO
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2)
    add_header(s2, "Contexto e Propósito", "O Problema de Negócio e a Solução Subscription Hub", 2)

    add_card(s2, 0.6, 1.55, 5.9, 2.55, "O Problema Real", [
        ("Proliferação de assinaturas:", "Usuários acumulam streamings, SaaS, jogos e nuvem com cobranças mensais, trimestrais e anuais."),
        ("Falta de previsibilidade:", "Cobranças surpresa por esquecimento da data de renovação."),
        ("Visão fragmentada:", "Dificuldade para saber quanto se gasta por categoria e qual o custo mensal equivalente.")
    ], accent_color=RED, title_size=16, body_size=13)

    add_card(s2, 6.8, 1.55, 5.9, 2.55, "A Solução Entregue", [
        ("Painel Centralizado:", "KPIs imediatos de gasto total, quantidade ativa e próximo vencimento."),
        ("Alertas Inteligentes:", "Varredura com janela configurável de dias de antecedência, evitando duplicação."),
        ("Relatórios Financeiros:", "Cálculo de custo mensal equivalente por periodicidade e exportação em CSV/PDF.")
    ], accent_color=GREEN, title_size=16, body_size=13)

    add_card(s2, 0.6, 4.35, 12.1, 2.35, "Domínios de Negócio Identificados desde o Início", [
        ("Identidade & Acesso:", "Cadastro com e-mail único, autenticação segura com SHA-256 e isolamento de sessão por usuário."),
        ("Gestão de Assinaturas:", "CRUD completo (criar, editar, cancelar preservando histórico, excluir, renovar avançando ciclo conforme periodicidade)."),
        ("Notificações & Relatórios:", "Geração de alertas antes do vencimento, marcação como lida e consolidação financeira por categoria.")
    ], accent_color=INDIGO, title_size=16, body_size=13)

    set_notes(s2, """ROTEIRO DE FALA — SLIDE 2:
"O Subscription Hub nasceu para resolver um problema prático: o descontrole sobre assinaturas recorrentes (Netflix, Spotify, Xbox Gamepass, Google AI Pro, cursos etc.).
O sistema centraliza todas as assinaturas do usuário, calcula o próximo vencimento, dispara alertas preventivos com antecedência configurável e gera relatórios financeiros proporcionais — convertendo planos anuais ou trimestrais para custo mensal equivalente e permitindo exportar em CSV e PDF." """)

    # =========================================================================
    # SLIDE 3 — LINHA DO TEMPO (SPRINTS 1 A 9)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3)
    add_header(s3, "Evolução do Projeto", "Jornada Completa: Da Engenharia de Requisitos à Nuvem (Sprints 1–9)", 3)

    sprints = [
        ("Sprints 1–3", "Requisitos & UML", "Viabilidade, elicitação, SRS v1.0 e diagramas de Caso de Uso, Classes, Atividades e Sequência (EDS-1 a EDS-25).", INDIGO),
        ("Sprints 4–6", "Monólito Java Swing", "Arquitetura MVC, POO, Sockets, SHA-256, CSV, UI Dark Mode Premium, exportação CSV/PDF e casos de teste (EDS-26 a EDS-44).", AMBER),
        ("Sprint 7", "Microsserviços REST", "Decomposição em 3 serviços independentes + 1 projetado, API REST JSON, comunicação inter-serviços e 12 testes JUnit 5 + Mockito.", GREEN),
        ("Sprints 8–9", "CI/CD, Web & Cloud", "GitHub Actions, Docker multi-stage não-root, Render.com, PostgreSQL JDBC, Front-end Web idêntico ao Swing e 16 testes unitários.", INDIGO),
    ]
    x_positions = [0.6, 3.7, 6.8, 9.9]
    for i, (sp, ttl, desc, col) in enumerate(sprints):
        add_card(s3, x_positions[i], 1.65, 2.85, 3.35, f"{sp}\n{ttl}", [desc], accent_color=col, title_size=15, body_size=12.5)

    add_card(s3, 0.6, 5.25, 12.1, 1.45, "Por que essa evolução gradual fez sentido?", [
        ("1. Validação precoce do domínio:", "As Sprints 1–6 amadureceram regras de negócio e UX antes de distribuir o sistema em rede."),
        ("2. Transição limpa na Sprint 7–9:", "Os Bounded Contexts já definidos na modelagem viraram microsserviços independentes com CI/CD e banco relacional.")
    ], accent_color=GREEN, title_size=14, body_size=12.5)

    set_notes(s3, """ROTEIRO DE FALA — SLIDE 3:
"Esta linha do tempo resume toda a disciplina.
Nas Sprints 1 a 3, fizemos a base de Engenharia de Software: levantamento de requisitos, viabilidade, SRS e modelagem UML completa.
Nas Sprints 4 a 6, construímos o sistema monolítico funcional em Java com arquitetura MVC, interface gráfica Dark Mode em Swing, persistência em CSV, hash SHA-256 e validação com casos de teste.
Na Sprint 7, quebramos esse monólito em microsserviços independentes com APIs REST e testes unitários com JUnit 5 e Mockito.
Por fim, nas Sprints 8 e 9, automatizamos tudo com GitHub Actions, containerizamos em Docker, publicamos no Render.com, criamos um Front-end Web fiel ao Swing e colocamos persistência definitiva em PostgreSQL." """)

    # =========================================================================
    # SLIDE 4 — BASE MONOLÍTICA (SPRINTS 1–6)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4)
    add_header(s4, "Sprints 1 a 6", "Fundação: Engenharia de Requisitos, UML e Monólito Java Swing", 4)

    add_card(s4, 0.6, 1.55, 5.9, 5.1, "Arquitetura MVC Original (src/)", [
        ("Camada Model:", "Usuario, Administrador, Assinatura, Categoria, Periodicidade, Alerta, RelatorioFinanceiro e LogAcao."),
        ("Camada Controller:", "ControladorUsuario, ControladorAssinatura, ControladorAlerta e ControladorRelatorio."),
        ("Camada Network & Persistência:", "PersistenceManager (CSV em usuarios.csv, assinaturas.csv, logs_sistema.txt) e ServidorSocket multi-thread."),
        ("Camada View (Java Swing):", "TelaLogin, PainelUI, TelaAssinatura e RelatorioUI com tema Dark Mode Premium.")
    ], accent_color=AMBER, title_size=16, body_size=12.5)

    add_card(s4, 6.8, 1.55, 5.9, 5.1, "Qualidade e Limitações que Motivaram a Sprint 7", [
        ("O que funcionou muito bem:", "Regras de negócio claras, hash SHA-256 no login, auditoria e UX validada com casos de teste CT-001 a CT-004."),
        ("Gargalo 1 — Acoplamento:", "Toda a equipe alterava o mesmo projeto monolítico e os mesmos arquivos CSV."),
        ("Gargalo 2 — Execução Local:", "Dependência de desktop Java Swing (.bat) impedia acesso via navegador ou integração externa."),
        ("Gargalo 3 — Escalabilidade & Falhas:", "Uma falha na geração de relatórios ou alertas compartilhava o mesmo processo do login e das assinaturas.")
    ], accent_color=INDIGO, title_size=16, body_size=12.5)

    set_notes(s4, """ROTEIRO DE FALA — SLIDE 4:
"Olhando rapidamente para o monólito das Sprints 1 a 6: construímos uma aplicação MVC bem organizada em Java Swing — inclusive o visual Dark Mode que usamos hoje na Web nasceu nessa fase.
Porém, conforme o projeto cresceu, ficaram claras três limitações: acoplamento de código entre os membros da equipe, persistência acoplada em arquivos CSV locais e execução presa ao desktop. Foi exatamente isso que justificou a migração arquitetural na Sprint 7." """)

    # =========================================================================
    # SLIDE 5 — SPRINT 7: ARQUITETURA DE MICROSSERVIÇOS
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5)
    add_header(s5, "Sprint 7 — Arquitetura", "Decomposição em Microsserviços (DDD & Database-per-Service)", 5)

    diag1 = r"C:\Users\User\Desktop\SubscriptionHub\docs\arquitetura_diagram.png"
    if os.path.exists(diag1):
        s5.shapes.add_picture(diag1, Inches(0.55), Inches(1.45), width=Inches(7.35))

    add_card(s5, 8.1, 1.45, 4.65, 5.35, "Decisões Arquiteturais", [
        ("Critério DDD (Bounded Contexts):", "Separação por contexto de negócio (Identidade, Assinaturas, Alertas e Relatórios), nunca 1 serviço por tabela."),
        ("3 Serviços Implementados:", "User Service (8081 — Eduardo), Subscription Service (8082 — Fabrício) e Notification Service (8083 — Yago)."),
        ("Projetados para o Futuro:", "API Gateway (8080) e Reporting Service (8084) previstos no diagrama."),
        ("Database-per-Service:", "Nenhum serviço lê arquivo ou tabela de outro; toda troca ocorre estritamente via API REST JSON.")
    ], accent_color=INDIGO, title_size=15, body_size=12)

    set_notes(s5, """ROTEIRO DE FALA — SLIDE 5:
"Na Sprint 7, aplicamos o conceito de Bounded Contexts do Domain-Driven Design e o Princípio da Responsabilidade Única para dividir o sistema em 4 microsserviços de domínio mais um API Gateway.
Implementamos os 3 serviços centrais como aplicações Java independentes usando HttpServer nativo e Jackson:
- Eu fiquei responsável pelo User Service na porta 8081 (cadastro, login e consulta por ID).
- O Fabrício implementou o Subscription Service na porta 8082.
- O Yago implementou o Notification Service na porta 8083.
E adotamos estritamente o padrão Database-per-Service: nenhum serviço acessa diretamente os dados de outro; tudo passa pela interface REST." """)

    # =========================================================================
    # SLIDE 6 — COMUNICAÇÃO REST E RESILIÊNCIA
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6)
    add_header(s6, "Sprint 7 — Integração", "Comunicação REST Síncrona entre Microsserviços e Resiliência", 6)

    add_card(s6, 0.6, 1.55, 5.9, 3.25, "Fluxo 1: Subscription → User Service", [
        ("Gatilho:", "POST /api/subscriptions recebe usuarioId e dados da assinatura."),
        ("Chamada REST:", "UserClient dispara GET /api/users/{id} para o User Service."),
        ("200 OK → 201 Created:", "Usuário validado; assinatura é persistida como ATIVA."),
        ("404 → 422 Unprocessable Entity:", "Impede cadastro de assinatura órfã se usuário não existir."),
        ("Falha de rede → 503 Unavailable:", "Captura IOException/timeout sem corromper dados locais.")
    ], accent_color=RED, title_size=15.5, body_size=12.5)

    add_card(s6, 6.8, 1.55, 5.9, 3.25, "Fluxo 2: Notification → Subscription Service", [
        ("Gatilho:", "POST /api/notifications/check com usuarioId e diasAntecedencia."),
        ("Chamada REST:", "SubscriptionClient consulta GET /api/subscriptions/user/{id}."),
        ("Regra Temporal:", "Identifica assinaturas ATIVAS vencendo dentro da janela e gera alertas não duplicados."),
        ("Resiliência (Contrato & Rede):", "Timeout configurável (30s na nuvem) e FAIL_ON_UNKNOWN_PROPERTIES = false para tolerar evolução de campos JSON.")
    ], accent_color=GREEN, title_size=15.5, body_size=12.5)

    add_card(s6, 0.6, 5.05, 12.1, 1.65, "Contratos HTTP Bem Definidos (JSON UTF-8)", [
        ("Códigos HTTP Semânticos:", "200 OK, 201 Created, 204 No Content (OPTIONS CORS), 400 Bad Request (validação), 401 Unauthorized (login), 404 Not Found, 409 Conflict (e-mail duplicado), 422 e 503."),
        ("CRUD Completo:", "Evoluído na Sprint 8 para suportar edição (PUT /api/subscriptions/{id}), renovação (/renew) e exclusão (DELETE) consumidos pelo Front-end Web.")
    ], accent_color=INDIGO, title_size=14.5, body_size=12)

    set_notes(s6, """ROTEIRO DE FALA — SLIDE 6:
"Aqui estão os dois fluxos reais de comunicação REST síncrona entre nossos serviços:
Primeiro, quando o usuário cadastra uma assinatura no Subscription Service, o UserClient consulta o meu User Service via GET /api/users/{id}. Se existir, salva e retorna 201. Se não existir, rejeita com 422 Unprocessable Entity. Se o User Service estiver fora do ar, retorna 503 Service Unavailable sem gravar dados inconsistentes.
Segundo, o Notification Service consulta o Subscription Service para calcular assinaturas prestes a vencer. Inclusive, durante o primeiro teste em produção na Sprint 8, identificamos um erro de desserialização de campos extras no SubscriptionDto (categoria e periodicidade), corrigimos com FAIL_ON_UNKNOWN_PROPERTIES = false e o nosso próprio pipeline de CI/CD reimplantou a correção automaticamente." """)

    # =========================================================================
    # SLIDE 7 — TESTES UNITÁRIOS AUTOMATIZADOS
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7)
    add_header(s7, "Qualidade & Automação", "Testes Unitários Isolados com JUnit 5 e Mockito (12 → 16 Casos)", 7)

    add_card(s7, 0.6, 1.55, 3.85, 3.7, "User Service (4 testes)", [
        ("UT-US-01:", "Cadastro válido gera ID e chama save() 1x."),
        ("UT-US-02:", "E-mail duplicado lança IllegalArgumentException e nunca salva."),
        ("UT-US-03:", "Login com credenciais corretas retorna usuário."),
        ("UT-US-04:", "Login com senha incorreta retorna Optional.empty().")
    ], accent_color=INDIGO, title_size=15, body_size=12)

    add_card(s7, 4.75, 1.55, 3.85, 3.7, "Subscription Service (7 testes)", [
        ("UT-SS-01 a 04 (Sprint 7):", "Cadastro válido com UserClient mockado, rejeição valor <= 0, usuário inexistente (mock 404) e cancelamento."),
        ("UT-SS-05 a 07 (Sprint 9):", "Atualização de dados, renovação anual (+1 ano e status ATIVA) e exceção ao excluir ID inexistente.")
    ], accent_color=GREEN, title_size=15, body_size=12)

    add_card(s7, 8.9, 1.55, 3.85, 3.7, "Notification Service (5 testes)", [
        ("UT-NS-01 e 02:", "Gera alerta dentro da janela e lista vazia fora da janela."),
        ("UT-NS-03 e 04:", "Rejeita dias negativos e trata falha de rede do SubscriptionClient mockado."),
        ("UT-NS-05 (Sprint 9):", "Garante que não duplica alerta não lido já existente.")
    ], accent_color=AMBER, title_size=15, body_size=12)

    add_card(s7, 0.6, 5.45, 12.15, 1.25, "Isolamento Real & Execução Multiplataforma", [
        ("Zero dependência externa:", "Todos os repositórios e clientes HTTP são simulados com Mockito — os testes rodam em menos de 1 segundo no Windows (scripts/run-tests.bat) e no Ubuntu do GitHub Actions (scripts/run-tests.sh).")
    ], accent_color=INDIGO, title_size=14, body_size=12.5)

    set_notes(s7, """ROTEIRO DE FALA — SLIDE 7:
"Para garantir as regras de negócio sem depender de banco de dados ou rede ativa, implementamos testes unitários automatizados com JUnit 5 e Mockito.
Na Sprint 7, entregamos os 12 testes mínimos exigidos — sendo que eu implementei os 4 testes do User Service validando cadastro, bloqueio de e-mail duplicado e autenticação.
Na Sprint 9, ampliamos para 16 testes unitários cobrindo os novos endpoints de edição, renovação, exclusão e a regra de não duplicação de alertas. E todos os 16 testes rodam automaticamente a cada push no GitHub Actions." """)

    # =========================================================================
    # SLIDE 8 — SPRINT 8: CI/CD NO GITHUB ACTIONS + RENDER
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8)
    add_header(s8, "Sprint 8 — DevOps & Cloud", "Pipeline CI/CD (GitHub Actions) e Infraestrutura no Render.com", 8)

    diag2 = r"C:\Users\User\Desktop\SubscriptionHub\docs\cicd_diagram.png"
    if os.path.exists(diag2):
        s8.shapes.add_picture(diag2, Inches(0.55), Inches(1.48), width=Inches(7.35))

    add_card(s8, 8.1, 1.48, 4.65, 5.3, "Como Funciona Nossa Esteira", [
        ("CI — Job 1 (build-and-test):", "Usa actions/checkout@v5 e setup-java@v5 (Temurin 21) no Ubuntu e executa os 16 testes unitários."),
        ("CI — Job 2 (docker-validation):", "Matriz paralela que valida o docker build dos 3 Dockerfiles antes de qualquer deploy."),
        ("CD — Job 3 (deploy-render):", "Só roda em push na main e apenas se os dois jobs de CI passarem! Dispara Deploy Hooks via GitHub Secrets."),
        ("Infra as Code (render.yaml):", "Declara Front-end Static, 3 Web Services Docker, PostgreSQL Free, healthchecks e variáveis inter-serviços.")
    ], accent_color=GREEN, title_size=15, body_size=12)

    set_notes(s8, """ROTEIRO DE FALA — SLIDE 8:
"Na Sprint 8, levamos o sistema para a nuvem com entrega contínua real.
No arquivo .github/workflows/ci-cd.yml, configuramos 3 etapas encadeadas:
Primeiro, o CI compila o Java 21 no Linux e executa os 16 testes unitários. Se um único teste falhar, o pipeline trava ali.
Segundo, validamos em paralelo o build das 3 imagens Docker independentes.
Terceiro, se tudo passou e o código está na branch main, o job de CD aciona os Deploy Hooks secretos do Render.com — desativamos o auto-deploy direto do Render justamente para provar que quem controla a subida para produção é a esteira do GitHub Actions." """)

    # =========================================================================
    # SLIDE 9 — FRONT-END WEB & DADOS REAIS
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9)
    add_header(s9, "Sprint 8–9 — Experiência Web", "Front-end Web Dark Mode Idêntico ao Swing & Dados Migrados", 9)

    add_card(s9, 0.6, 1.55, 5.9, 5.1, "Interface Web (subscriptionhub-web.onrender.com)", [
        ("Visual Idêntico ao Swing:", "Mesma paleta (#121214, #1D1D22, Indigo #6366F1, Esmeralda #10B981), Sidebar com avatar SH, 3 KPIs e tabela interativa."),
        ("Integração Total com os 3 Serviços:", "Login/Cadastro no User Service, CRUD + Renovação no Subscription Service e alertas em tempo real do Notification Service."),
        ("Relatórios Financeiros:", "Cálculo de custo mensal equivalente, filtro por mês/ano e exportação real em CSV (UTF-8 BOM) e PDF."),
        ("Resiliência de Sessão:", "Valida GET /api/users/{id} ao abrir o painel e realiza pré-aquecimento automático dos containers na tela de login.")
    ], accent_color=INDIGO, title_size=15.5, body_size=12.5)

    add_card(s9, 6.8, 1.55, 5.9, 5.1, "Migração dos Dados Reais (.csv → JSON → PostgreSQL)", [
        ("Origem Histórica:", "Os dados das Sprints 1–6 estavam em usuarios.csv e assinaturas.csv no projeto monolítico."),
        ("Migração Limpa:", "Consolidados em users.json (com senhas em SHA-256) e subscriptions.json (5 assinaturas reais do usuário Bill Laelil + usuários de teste)."),
        ("Credencial Migrada:", "Login admin / senha 123456 carrega imediatamente Alura Pro, Netflix, Xbox Gamepass, Google AI PRO e Spotify."),
        ("Alertas Reais:", "As datas próximas disparam automaticamente 2 alertas de vencimento reais no painel ao entrar.")
    ], accent_color=GREEN, title_size=15.5, body_size=12.5)

    set_notes(s9, """ROTEIRO DE FALA — SLIDE 9:
"Como o front-end original em Swing rodava apenas em janela desktop local, criamos na Sprint 8 um Front-end Web em HTML, CSS e JavaScript puro replicando fielmente o layout Dark Mode do Swing e publicamos como Static Site gratuito no Render.
Também migramos os dados reais que usávamos nas sprints anteriores em CSV para os microsserviços — incluindo o usuário Bill Laelil (login admin) e suas 5 assinaturas reais — habilitando CORS e os endpoints de edição, renovação e exclusão." """)

    # =========================================================================
    # SLIDE 10 — SPRINT 9: HARDENING E POSTGRESQL
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10)
    add_header(s10, "Sprint 9 — Evolução Técnica", "Segurança, Persistência PostgreSQL e Hardening sem Mudar Regras", 10)

    add_card(s10, 0.6, 1.55, 5.9, 2.45, "Persistência Definitiva em PostgreSQL", [
        ("Driver JDBC Oficial:", "postgresql-42.7.5.jar integrado sem frameworks pesados."),
        ("Isolamento Lógico:", "Tabelas dedicadas sh_users, sh_subscriptions e sh_notifications com seed automático na primeira execução."),
        ("Fallback Inteligente:", "Usa PostgreSQL quando DATABASE_URL existe (Render) e JSON localmente sem configuração extra.")
    ], accent_color=INDIGO, title_size=15, body_size=12)

    add_card(s10, 6.8, 1.55, 5.9, 2.45, "Segurança & Hardening de Produção", [
        ("Senhas com SHA-256:", "UserService grava apenas hashes e mantém compatibilidade na autenticação."),
        ("CORS Restrito:", "CORS_ALLOWED_ORIGIN travado para https://subscriptionhub-web.onrender.com em produção."),
        ("Containers Não-Root:", "Dockerfiles executam como appuser com -XX:MaxRAMPercentage=75.0 (ideal para 512 MB do Render Free).")
    ], accent_color=GREEN, title_size=15, body_size=12)

    add_card(s10, 0.6, 4.25, 12.1, 2.4, "Confiabilidade e Correções Pós-Deploy", [
        ("Deduplicação de Alertas:", "NotificationService verifica alertas não lidos antes de salvar, impedindo duplicatas ao atualizar a página."),
        ("Fuso Horário UTC Padronizado:", "TimeZone UTC explícito em controllers, clients e repositórios evita deslocamento de ±1 dia entre PC e servidor."),
        ("Actions Atualizadas (v5):", "Migração para actions/checkout@v5 e actions/setup-java@v5 eliminando warnings de Node 20.")
    ], accent_color=AMBER, title_size=15, body_size=12.5)

    set_notes(s10, """ROTEIRO DE FALA — SLIDE 10:
"Na Sprint 9 fizemos uma auditoria técnica completa para elevar o projeto a nível de produção sem alterar nenhuma regra de negócio:
1. Como o plano gratuito do Render tem disco efêmero, adicionamos um banco PostgreSQL via JDBC puro com tabelas isoladas por serviço e fallback automático para JSON no ambiente local.
2. Endurecemos a segurança aplicando SHA-256 nas senhas, restringindo o CORS apenas ao nosso domínio Web no Render e rodando os containers Docker como usuário não-root com limite de memória JVM.
3. Corrigimos duplicação de alertas no NotificationService e padronizamos datas em UTC." """)

    # =========================================================================
    # SLIDE 11 — GESTÃO ÁGIL NO JIRA E GIT
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11)
    add_header(s11, "Governança e Rastreabilidade", "Gestão Ágil no Jira (Projeto EDS) + Fluxo Git", 11)

    add_card(s11, 0.6, 1.55, 5.9, 5.1, "9 Sprints Planejadas e Concluídas no Jira", [
        ("Sprints 1–6 (EDS-1 a EDS-44):", "Requisitos, UML, Implementação MVC e Testes de Validação."),
        ("Sprint 7 (EDS-47 a EDS-58):", "Divisão clara entre Eduardo (User + Arquitetura), Fabrício (Subscription) e Yago (Notification), com links dos PRs nos comentários."),
        ("Sprint 8 (EDS-59 a EDS-62):", "CI/CD GitHub Actions, Docker, Render.com, Front-end Web e relatório em Word (.docx)."),
        ("Sprint 9 (EDS-63 a EDS-66):", "Segurança SHA-256, PostgreSQL, Hardening e 16 testes unitários — todas encerradas como Concluído.")
    ], accent_color=INDIGO, title_size=15.5, body_size=12.5)

    add_card(s11, 6.8, 1.55, 5.9, 5.1, "Rastreabilidade Git ↔ Jira", [
        ("Branches por Feature / Serviço:", "feature/user-service, feature/subscription-service, feature/notification-service e feature/ci-cd-render."),
        ("Pull Requests Revisados:", "PRs #1, #2, #3 e #4 integrados na branch main."),
        ("Commits Padronizados:", "Todos prefixados com o identificador da tarefa (SH-101..110, SH-201..204, SH-301..304)."),
        ("Artefatos Versionados:", "Diagramas, coleções Postman, documentos Word (arquitetura.docx, sprint_08_entrega.docx) e esta apresentação.")
    ], accent_color=GREEN, title_size=15.5, body_size=12.5)

    set_notes(s11, """ROTEIRO DE FALA — SLIDE 11:
"Todo o ciclo de vida foi acompanhado no Jira (projeto EDS) ao longo de 9 Sprints fechadas.
Cada tarefa tem descrição, critérios de aceitação, responsável, status atualizado e referência direta aos commits e Pull Requests no GitHub — garantindo rastreabilidade ponta a ponta entre gestão e código." """)

    # =========================================================================
    # SLIDE 12 — DEMONSTRAÇÃO AO VIVO & PERGUNTAS
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s12)
    add_header(s12, "Encerramento & Demo", "Demonstração ao Vivo e Pontos-Chave para Defesa", 12)

    add_card(s12, 0.6, 1.55, 5.9, 5.1, "Roteiro Rápido de Demo Ao Vivo (3 minutos)", [
        ("1. Abrir Site no Render:", "https://subscriptionhub-web.onrender.com e mostrar os 3 serviços online."),
        ("2. Login com Dados Migrados:", "Entrar com admin / 123456 (Bill Laelil) — mostrar 5 assinaturas + 2 alertas de vencimento."),
        ("3. Testar CRUD + Renovação:", "Criar uma assinatura (Subscription chama User Service na nuvem) ou renovar e mostrar persistência no PostgreSQL."),
        ("4. Mostrar GitHub Actions & Jira:", "Exibir Run verde com 16 testes + quadro EDS com as 9 Sprints concluídas.")
    ], accent_color=GREEN, title_size=15.5, body_size=12.5)

    add_card(s12, 6.8, 1.55, 5.9, 5.1, "Resumo dos Resultados Alcançados", [
        ("Arquitetura:", "3 microsserviços independentes + APIs REST + banco PostgreSQL isolado por tabela."),
        ("Qualidade:", "16 testes unitários (JUnit 5 + Mockito) rodando em < 1s no CI."),
        ("DevOps:", "GitHub Actions (Actions v5) automatizando testes, Docker build e deploy contínuo no Render."),
        ("Produto Completo:", "Do Swing desktop para um site Web Dark Mode acessível de qualquer navegador.")
    ], accent_color=INDIGO, title_size=15.5, body_size=12.5)

    set_notes(s12, """ROTEIRO DE FALA — SLIDE 12 (ENCERRAMENTO E RESPOSTAS PARA PERGUNTAS):
"Para finalizar, posso mostrar o sistema funcionando agora ao vivo em https://subscriptionhub-web.onrender.com.

DICAS PARA PERGUNTAS DO PROFESSOR (Q&A):
1) 'Por que não usaram 3 bancos PostgreSQL separados?'
-> No plano gratuito do Render há limite de 1 instância PostgreSQL por conta. Para respeitar o Database-per-Service na prática sem custo, isolamos em tabelas independentes por serviço (sh_users, sh_subscriptions, sh_notifications) e nenhum serviço faz JOIN ou acessa a tabela de outro — toda integração segue via REST.
2) 'Como garantem que os testes unitários não dependem do banco ou de rede?'
-> Os repositórios e clientes HTTP são injetados por construtor e simulados com Mockito nas classes *Test.java.
3) 'Por que o primeiro acesso no Render pode demorar 30 segundos?'
-> O plano Free faz spin-down após 15 min de inatividade; já parametrizamos HTTP_TIMEOUT_SECONDS=30 e adicionamos warm-up automático ao abrir a tela de login." """)

    prs.save(output_path)
    print(f"Apresentacao salva com sucesso em: {output_path}")


if __name__ == "__main__":
    out = r"C:\Users\User\Desktop\SubscriptionHub\docs\SubscriptionHub_Apresentacao_Final.pptx"
    build_presentation(out)
