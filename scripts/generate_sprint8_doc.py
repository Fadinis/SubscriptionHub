import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def generate_cicd_diagram(output_path):
    fig, ax = plt.subplots(figsize=(12, 6.2), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis('off')
    fig.patch.set_facecolor('#F8F9FA')
    ax.set_facecolor('#F8F9FA')

    ax.text(6, 5.8, "Subscription Hub — Esteira CI/CD (GitHub Actions + Render.com)",
            ha='center', va='center', fontsize=14, fontweight='bold', color='#1A365D')

    # Git / GitHub box
    git_box = patches.FancyBboxPatch((0.4, 3.3), 2.3, 1.8, boxstyle="round,pad=0.08",
                                     edgecolor="#4A5568", facecolor="#EDF2F7", lw=1.8)
    ax.add_patch(git_box)
    ax.text(1.55, 4.7, "GitHub Repository", ha='center', va='center', fontsize=10, fontweight='bold', color='#1A202C')
    ax.text(1.55, 4.1, "Push / Pull Request\npara branch main\n\n(Fadinis/SubscriptionHub)",
            ha='center', va='center', fontsize=8.5, color='#4A5568')

    # CI container
    ci_box = patches.FancyBboxPatch((3.2, 2.9), 4.2, 2.5, boxstyle="round,pad=0.1",
                                    edgecolor="#3182CE", facecolor="#EBF8FF", lw=2)
    ax.add_patch(ci_box)
    ax.text(5.3, 5.15, "GITHUB ACTIONS — INTEGRACAO CONTINUA (CI)", ha='center', va='center',
            fontsize=9, fontweight='bold', color='#2B6CB0')

    j1 = patches.FancyBboxPatch((3.45, 4.15), 3.7, 0.75, boxstyle="round,pad=0.06",
                                edgecolor="#2B6CB0", facecolor="#FFFFFF", lw=1.3)
    ax.add_patch(j1)
    ax.text(5.3, 4.52, "Job 1: build-and-test (Ubuntu + Java 21)\nscripts/run-tests.sh (12 testes JUnit 5 + Mockito)",
            ha='center', va='center', fontsize=8.2, fontweight='bold', color='#2C5282')

    j2 = patches.FancyBboxPatch((3.45, 3.15), 3.7, 0.75, boxstyle="round,pad=0.06",
                                edgecolor="#2B6CB0", facecolor="#FFFFFF", lw=1.3)
    ax.add_patch(j2)
    ax.text(5.3, 3.52, "Job 2: docker-validation (Matrix 3x)\nBuild Dockerfiles: User, Subscription, Notification",
            ha='center', va='center', fontsize=8.2, fontweight='bold', color='#2C5282')

    # CD box
    cd_box = patches.FancyBboxPatch((7.9, 3.3), 3.7, 1.8, boxstyle="round,pad=0.08",
                                    edgecolor="#38A169", facecolor="#F0FFF4", lw=2)
    ax.add_patch(cd_box)
    ax.text(9.75, 4.7, "GITHUB ACTIONS — CD", ha='center', va='center', fontsize=10, fontweight='bold', color='#22543D')
    ax.text(9.75, 4.05, "Job 3: deploy-render\n(Apenas push na main apos CI verde)\nDispara Deploy Hooks via GitHub Secrets",
            ha='center', va='center', fontsize=8.2, color='#276749')

    # Arrows top row
    ax.annotate('', xy=(3.2, 4.3), xytext=(2.7, 4.3), arrowprops=dict(arrowstyle="->", color="#2D3748", lw=2))
    ax.annotate('', xy=(7.9, 4.2), xytext=(7.4, 4.2), arrowprops=dict(arrowstyle="->", color="#2F855A", lw=2))

    # Render Cloud Container
    cloud_box = patches.FancyBboxPatch((0.4, 0.4), 11.2, 2.1, boxstyle="round,pad=0.1",
                                       edgecolor="#805AD5", facecolor="#FAF5FF", lw=1.8)
    ax.add_patch(cloud_box)
    ax.text(6.0, 2.25, "NUVEM RENDER.COM (3 WEB SERVICES DOCKER INDEPENDENTES - PORTA DINAMICA $PORT)",
            ha='center', va='center', fontsize=9, fontweight='bold', color='#553C9A')

    # 3 Render services
    s1 = patches.FancyBboxPatch((0.7, 0.65), 3.2, 1.3, boxstyle="round,pad=0.06",
                                edgecolor="#6B46C1", facecolor="#FFFFFF", lw=1.5)
    ax.add_patch(s1)
    ax.text(2.3, 1.55, "User Service (MS-1)", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#44337A')
    ax.text(2.3, 1.05, "subscriptionhub-user-service.onrender.com\nHealth: /api/users/health",
            ha='center', va='center', fontsize=7.5, color='#553C9A')

    s2 = patches.FancyBboxPatch((4.4, 0.65), 3.2, 1.3, boxstyle="round,pad=0.06",
                                edgecolor="#6B46C1", facecolor="#FFFFFF", lw=1.5)
    ax.add_patch(s2)
    ax.text(6.0, 1.55, "Subscription Service (MS-2)", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#44337A')
    ax.text(6.0, 1.05, "subscriptionhub-subscription-service.onrender.com\nHealth: /api/subscriptions/health",
            ha='center', va='center', fontsize=7.5, color='#553C9A')

    s3 = patches.FancyBboxPatch((8.1, 0.65), 3.2, 1.3, boxstyle="round,pad=0.06",
                                edgecolor="#6B46C1", facecolor="#FFFFFF", lw=1.5)
    ax.add_patch(s3)
    ax.text(9.7, 1.55, "Notification Service (MS-3)", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#44337A')
    ax.text(9.7, 1.05, "subscriptionhub-notification-service.onrender.com\nHealth: /api/notifications/health",
            ha='center', va='center', fontsize=7.5, color='#553C9A')

    # Arrows CD -> Cloud & inter-service
    ax.annotate('', xy=(9.7, 2.5), xytext=(9.75, 3.3), arrowprops=dict(arrowstyle="->", color="#6B46C1", lw=2))
    ax.annotate('', xy=(3.9, 1.3), xytext=(4.4, 1.3), arrowprops=dict(arrowstyle="->", color="#E53E3E", lw=1.8))
    ax.annotate('', xy=(7.6, 1.3), xytext=(8.1, 1.3), arrowprops=dict(arrowstyle="->", color="#38A169", lw=1.8))

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()


def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/></w:tcMar>'
    )
    tcPr.append(tcMar)


def add_styled_table(doc, headers, rows, col_widths):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    all_rows = [headers] + rows
    for row_idx, row_data in enumerate(all_rows):
        is_header = (row_idx == 0)
        row = table.rows[row_idx]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

        for col_idx, val in enumerate(row_data):
            cell = row.cells[col_idx]
            cell.width = col_widths[col_idx]
            cell.text = val
            set_cell_margins(cell)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_before = Pt(0)
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    run.font.name = "Calibri"
                    if is_header:
                        run.font.bold = True
                        run.font.size = Pt(9.5)
                        run.font.color.rgb = RGBColor(255, 255, 255)
                    else:
                        run.font.size = Pt(8.5)
            if is_header:
                set_cell_background(cell, "1A365D")
            else:
                set_cell_background(cell, "F7FAFC" if row_idx % 2 == 1 else "EDF2F7")
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def create_docx(diagram_path, output_docx):
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    title_p = doc.add_paragraph()
    r = title_p.add_run("Relatório de Entrega — Sprint 08")
    r.font.name = "Calibri"
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = RGBColor(26, 54, 93)
    title_p.paragraph_format.space_after = Pt(2)

    sub_p = doc.add_paragraph()
    rs = sub_p.add_run("CI/CD com GitHub Actions e Deploy em Nuvem no Render.com")
    rs.font.name = "Calibri"
    rs.font.size = Pt(14)
    rs.font.bold = True
    rs.font.color.rgb = RGBColor(74, 85, 104)

    meta_p = doc.add_paragraph()
    meta_p.paragraph_format.space_after = Pt(14)
    for label, val in [
        ("Projeto: ", "Subscription Hub\n"),
        ("Disciplina: ", "Práticas de Arquitetura e Engenharia de Software (PAES)\n"),
        ("Responsável: ", "Eduardo Fadini\n"),
        ("Repositório GitHub: ", "https://github.com/Fadinis/SubscriptionHub\n"),
        ("Quadro Jira (Sprint 8): ", "https://aluno-team-d4ym0fzv.atlassian.net/jira/software/projects/EDS/boards/34"),
    ]:
        rl = meta_p.add_run(label)
        rl.font.bold = True
        meta_p.add_run(val)

    doc.add_heading("1. Visão Geral da Solução CI/CD e Nuvem", level=1)
    doc.add_paragraph(
        "Na Sprint 08, os três microsserviços do Subscription Hub (User Service, Subscription Service e Notification Service) "
        "foram adaptados para execução em containers Docker no Linux, integrados a uma esteira de Integração Contínua (CI) "
        "e Entrega Contínua (CD) no GitHub Actions e implantados na nuvem utilizando o Render.com."
    )

    if os.path.exists(diagram_path):
        doc.add_picture(diagram_path, width=Inches(6.8))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cr = cap.add_run("Figura 1 — Fluxo de CI/CD no GitHub Actions e Arquitetura em Produção no Render.com")
        cr.font.italic = True
        cr.font.size = Pt(9)
        cr.font.color.rgb = RGBColor(113, 128, 150)

    doc.add_heading("2. Adaptações Realizadas nos Microsserviços", level=1)
    for item in [
        ("Porta Dinâmica ($PORT): ", "Os três serviços leem a variável de ambiente PORT injetada pelo Render (10000), mantendo 8081/8082/8083 como fallback local."),
        ("Descoberta de Serviços por Variável de Ambiente: ", "Subscription Service lê USER_SERVICE_URL e Notification Service lê SUBSCRIPTION_SERVICE_URL, permitindo comunicação HTTPS entre os containers na nuvem."),
        ("Resiliência de Rede e Contrato JSON: ", "Timeout HTTP ajustado para 30s (HTTP_TIMEOUT_SECONDS) para tolerar cold starts do plano gratuito e configurado DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES = false nos clientes REST."),
        ("Scripts Linux e Dockerfiles Independentes: ", "Criados scripts/build-all.sh, scripts/run-tests.sh, .dockerignore, três Dockerfiles multi-stage (Java 21 Temurin) e o blueprint render.yaml."),
    ]:
        p = doc.add_paragraph(style='List Bullet')
        rb = p.add_run(item[0])
        rb.font.bold = True
        p.add_run(item[1])

    doc.add_heading("3. Pipeline GitHub Actions (.github/workflows/ci-cd.yml)", level=1)
    add_styled_table(
        doc,
        ["Job", "Gatilho", "O que executa", "Status Validado"],
        [
            ["CI - Build Java 21 e Testes Unitários", "push / pull_request (main)", "Compila no Ubuntu e executa os 12 testes JUnit 5 + Mockito (scripts/run-tests.sh)", "SUCCESS ✅"],
            ["CI - Validar Docker Build (3 serviços)", "Após testes passarem", "Executa docker build das 3 imagens independentes (user, subscription, notification)", "SUCCESS ✅"],
            ["CD - Deploy Automático no Render.com", "push na main (após CI verde)", "Dispara os 3 Deploy Hooks do Render via GitHub Secrets (HTTP 200 em todos)", "SUCCESS ✅"],
        ],
        [Inches(1.8), Inches(1.4), Inches(2.7), Inches(1.1)],
    )
    doc.add_paragraph("Link da aba Actions: https://github.com/Fadinis/SubscriptionHub/actions")
    doc.add_paragraph("Execução validada com deploy completo: https://github.com/Fadinis/SubscriptionHub/actions/runs/46802848419")

    doc.add_heading("4. Serviços Publicados no Render.com e Testes em Produção", level=1)
    add_styled_table(
        doc,
        ["Serviço", "URL Pública no Render.com", "Endpoint / Função", "Status"],
        [
            ["Front-end Web (Dark Mode)", "https://subscriptionhub-web.onrender.com", "Interface Web completa (Login, Dashboard, Relatórios)", "200 OK ✅"],
            ["User Service (MS-1)", "https://subscriptionhub-user-service.onrender.com", "GET /api/users/health", "200 OK ✅"],
            ["Subscription Service (MS-2)", "https://subscriptionhub-subscription-service.onrender.com", "GET /api/subscriptions/health", "200 OK ✅"],
            ["Notification Service (MS-3)", "https://subscriptionhub-notification-service.onrender.com", "GET /api/notifications/health", "200 OK ✅"],
        ],
        [Inches(1.6), Inches(2.7), Inches(1.8), Inches(0.9)],
    )

    doc.add_heading("4.1. Evidências de Comunicação REST na Nuvem", level=2)
    add_styled_table(
        doc,
        ["Cenário Testado", "Requisição", "HTTP", "Resposta Observada"],
        [
            ["Healthcheck User Service", "GET /api/users/health", "200", '{"port":10000,"service":"user-service","status":"UP"}'],
            ["Consulta de Usuário", "GET /api/users/1", "200", '{"id":1,"nome":"Joao Silva","email":"joao@email.com"}'],
            ["Integração Subscription -> User (Sucesso)", "POST /api/subscriptions (usuarioId: 1)", "201", '{"id":3,"usuarioId":1,"nomeServico":"Cloud Deploy Check",...}'],
            ["Integração Subscription -> User (Erro)", "POST /api/subscriptions (usuarioId: 9999)", "422", '{"error":"Usuario nao encontrado no User Service para o ID: 9999"}'],
            ["Integração Notification -> Subscription", "POST /api/notifications/check", "200", '{"mensagem":"Verificacao concluida com sucesso","alertas":[],"totalGerados":0}'],
        ],
        [Inches(1.8), Inches(2.0), Inches(0.6), Inches(2.6)],
    )

    note = doc.add_paragraph()
    rn = note.add_run("Nota sobre o plano gratuito do Render.com: ")
    rn.font.bold = True
    note.add_run(
        "Serviços inativos por 15 minutos entram em hibernação (spin-down). "
        "A primeira requisição após inatividade pode levar de 30 a 50 segundos para inicialização automática."
    )

    doc.add_heading("5. Gestão no Jira (Sprint 08 — Concluída)", level=1)
    add_styled_table(
        doc,
        ["Chave", "Tarefa", "Responsável", "Status"],
        [
            ["EDS-59", "SH-201: Adaptação dos Microsserviços para Cloud e Scripts Linux", "Eduardo Fadini", "Concluído ✅"],
            ["EDS-60", "SH-202: Containerização Docker e Blueprint Render (render.yaml)", "Eduardo Fadini", "Concluído ✅"],
            ["EDS-61", "SH-203: Pipeline CI/CD Automatizado no GitHub Actions", "Eduardo Fadini", "Concluído ✅"],
            ["EDS-62", "SH-204: Deploy no Render.com, Testes na Nuvem e Documentação", "Eduardo Fadini", "Concluído ✅"],
        ],
        [Inches(0.9), Inches(3.6), Inches(1.4), Inches(1.1)],
    )

    doc.save(output_docx)
    print(f"Documento gerado com sucesso: {output_docx}")


if __name__ == "__main__":
    diagram = r"C:\Users\User\Desktop\SubscriptionHub\docs\cicd_diagram.png"
    docx_out = r"C:\Users\User\Desktop\SubscriptionHub\docs\sprint_08_entrega.docx"
    generate_cicd_diagram(diagram)
    create_docx(diagram, docx_out)
