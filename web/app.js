const ENVIRONMENTS = {
  cloud: {
    label: "☁️ Render Cloud",
    user: "https://subscriptionhub-user-service.onrender.com",
    subscription: "https://subscriptionhub-subscription-service.onrender.com",
    notification: "https://subscriptionhub-notification-service.onrender.com"
  },
  local: {
    label: "💻 Localhost",
    user: "http://localhost:8081",
    subscription: "http://localhost:8082",
    notification: "http://localhost:8083"
  }
};

const state = {
  env: localStorage.getItem("sh_env") || "cloud",
  user: JSON.parse(localStorage.getItem("sh_user") || "null"),
  subscriptions: [],
  alerts: [],
  selectedSubId: null,
  registerMode: false,
  lastReport: null
};

const $ = (id) => document.getElementById(id);

function apiBase(service) {
  return ENVIRONMENTS[state.env][service];
}

function showToast(msg) {
  const toast = $("toast");
  toast.textContent = msg;
  toast.classList.remove("hidden");
  setTimeout(() => toast.classList.add("hidden"), 3500);
}

function formatBRL(val) {
  return "R$ " + Number(val || 0).toFixed(2).replace(".", ",");
}

function formatDateBR(isoOrTimestamp) {
  if (!isoOrTimestamp) return "N/A";
  const d = new Date(isoOrTimestamp);
  if (Number.isNaN(d.getTime())) return String(isoOrTimestamp);
  const dd = String(d.getUTCDate()).padStart(2, "0");
  const mm = String(d.getUTCMonth() + 1).padStart(2, "0");
  const yyyy = d.getUTCFullYear();
  return `${dd}/${mm}/${yyyy}`;
}

function toInputDate(isoOrTimestamp) {
  if (!isoOrTimestamp) {
    const d = new Date();
    d.setDate(d.getDate() + 30);
    return d.toISOString().slice(0, 10);
  }
  if (typeof isoOrTimestamp === "string" && /^\d{4}-\d{2}-\d{2}/.test(isoOrTimestamp)) {
    return isoOrTimestamp.slice(0, 10);
  }
  const d = new Date(isoOrTimestamp);
  return d.toISOString().slice(0, 10);
}

async function apiFetch(url, options = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 50000);
  try {
    const resp = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {})
      },
      signal: controller.signal
    });
    const text = await resp.text();
    let data = null;
    try { data = text ? JSON.parse(text) : null; } catch { data = { raw: text }; }
    if (!resp.ok) {
      throw new Error((data && (data.error || data.mensagem)) || `Erro HTTP ${resp.status}`);
    }
    return data;
  } finally {
    clearTimeout(timeout);
  }
}

// ==================== PRÉ-AQUECIMENTO DOS SERVIÇOS ====================
async function warmupServices() {
  const dot = $("cloud-status-dot");
  const txt = $("cloud-status-text");
  dot.classList.remove("online");
  txt.textContent = "Conectando aos microsserviços...";
  try {
    await Promise.all([
      fetch(`${apiBase("user")}/api/users/health`),
      fetch(`${apiBase("subscription")}/api/subscriptions/health`),
      fetch(`${apiBase("notification")}/api/notifications/health`)
    ]);
    dot.classList.add("online");
    txt.textContent = "3 microsserviços online";
  } catch {
    txt.textContent = "Acordando containers na nuvem...";
  }
}

// ==================== LOGIN & CADASTRO ====================
function setAuthFeedback(msg, isSuccess = false) {
  const box = $("auth-feedback");
  if (!msg) {
    box.classList.add("hidden");
    return;
  }
  box.textContent = msg;
  box.classList.toggle("success", isSuccess);
  box.classList.remove("hidden");
}

function toggleAuthMode() {
  state.registerMode = !state.registerMode;
  setAuthFeedback(null);
  $("auth-nome").value = "";
  $("auth-email").value = "";
  $("auth-senha").value = "";

  if (state.registerMode) {
    $("group-nome").classList.remove("hidden");
    $("login-subtitle").textContent = "Preencha os dados abaixo para se registrar";
    $("btn-auth-submit").textContent = "Criar Nova Conta";
    $("btn-toggle-auth").textContent = "Já possui uma conta? Faça login aqui";
  } else {
    $("group-nome").classList.add("hidden");
    $("login-subtitle").textContent = "Gerencie suas assinaturas em um só lugar";
    $("btn-auth-submit").textContent = "Entrar na Plataforma";
    $("btn-toggle-auth").textContent = "Ainda não tem conta? Crie uma aqui";
  }
}

async function handleAuthSubmit(e) {
  e.preventDefault();
  setAuthFeedback(null);
  const nome = $("auth-nome").value.trim();
  const email = $("auth-email").value.trim();
  const senha = $("auth-senha").value;

  if (!email || !senha || (state.registerMode && !nome)) {
    setAuthFeedback("Preencha todos os campos obrigatórios.");
    return;
  }

  const btn = $("btn-auth-submit");
  const prevText = btn.textContent;
  btn.disabled = true;
  btn.textContent = "Conectando (pode levar ~30s se estiver hibernando)...";

  try {
    if (state.registerMode) {
      await apiFetch(`${apiBase("user")}/api/users`, {
        method: "POST",
        body: JSON.stringify({ nome, email, senha })
      });
      toggleAuthMode();
      setAuthFeedback("Conta criada com sucesso! Você já pode efetuar seu login.", true);
    } else {
      const res = await apiFetch(`${apiBase("user")}/api/users/login`, {
        method: "POST",
        body: JSON.stringify({ email, senha })
      });
      state.user = res.usuario;
      localStorage.setItem("sh_user", JSON.stringify(state.user));
      await enterDashboard();
    }
  } catch (err) {
    setAuthFeedback(err.message || "Falha ao autenticar.");
  } finally {
    btn.disabled = false;
    btn.textContent = state.registerMode ? "Criar Nova Conta" : "Entrar na Plataforma";
  }
}

// ==================== DASHBOARD ====================
async function enterDashboard() {
  try {
    await apiFetch(`${apiBase("user")}/api/users/${state.user.id}`);
  } catch (err) {
    if (String(err.message || "").toLowerCase().includes("nao encontrado")) {
      state.user = null;
      state.selectedSubId = null;
      localStorage.removeItem("sh_user");
      $("dashboard-screen").classList.add("hidden");
      $("login-screen").classList.remove("hidden");
      setAuthFeedback("Sessão expirada ou usuário não encontrado. Faça login novamente.");
      return;
    }
  }

  $("login-screen").classList.add("hidden");
  $("dashboard-screen").classList.remove("hidden");

  const firstName = (state.user.nome || "Usuário").split(" ")[0];
  $("user-greeting").textContent = `Olá, ${firstName}!`;
  $("user-email-label").textContent = state.user.email;
  $("dashboard-env-badge").textContent = ENVIRONMENTS[state.env].label;

  await refreshSubscriptions();
  await checkAndLoadAlerts(false);
}

async function refreshSubscriptions() {
  try {
    const subs = await apiFetch(`${apiBase("subscription")}/api/subscriptions/user/${state.user.id}`);
    state.subscriptions = Array.isArray(subs) ? subs : [];
    renderKPIs();
    populateCategoryFilter();
    renderSubscriptionsTable();
  } catch (err) {
    showToast("Erro ao carregar assinaturas: " + err.message);
  }
}

function isAtiva(sub) {
  return (sub.status || "").toUpperCase() === "ATIVA" || (sub.status || "").toUpperCase() === "ATIVO";
}

function renderKPIs() {
  let total = 0;
  let ativas = 0;
  let nextDate = null;
  let nextName = "";

  for (const s of state.subscriptions) {
    if (isAtiva(s)) {
      total += Number(s.valor || 0);
      ativas++;
      if (s.dataVencimento) {
        const d = new Date(s.dataVencimento);
        if (!Number.isNaN(d.getTime()) && (!nextDate || d < nextDate)) {
          nextDate = d;
          nextName = s.nomeServico;
        }
      }
    }
  }

  $("kpi-total").textContent = formatBRL(total);
  $("kpi-ativas").textContent = String(ativas);
  $("kpi-proximo").textContent = nextDate ? `${nextName} (${formatDateBR(nextDate)})` : "Nenhum";
}

function populateCategoryFilter() {
  const select = $("filter-categoria");
  const current = select.value || "Todas";
  const cats = new Set(["Todas"]);
  for (const s of state.subscriptions) {
    if (s.categoria) cats.add(s.categoria);
  }
  select.innerHTML = "";
  for (const c of cats) {
    const opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    select.appendChild(opt);
  }
  select.value = cats.has(current) ? current : "Todas";
}

function renderSubscriptionsTable() {
  const filter = $("filter-categoria").value || "Todas";
  const tbody = $("subs-tbody");
  tbody.innerHTML = "";

  const rows = state.subscriptions.filter(
    (s) => filter === "Todas" || (s.categoria || "").toLowerCase() === filter.toLowerCase()
  );

  if (rows.length === 0) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td colspan="7" style="color: var(--muted); padding: 24px;">Nenhuma assinatura encontrada.</td>`;
    tbody.appendChild(tr);
    return;
  }

  for (const s of rows) {
    const tr = document.createElement("tr");
    if (s.id === state.selectedSubId) tr.classList.add("selected");
    const statusLabel = s.status || "ATIVA";
    const statusClass = isAtiva(s) ? "status-ativa" : "status-inativa";

    tr.innerHTML = `
      <td>${s.id}</td>
      <td class="text-left">${escapeHtml(s.nomeServico)}</td>
      <td>${formatBRL(s.valor)}</td>
      <td>${formatDateBR(s.dataVencimento)}</td>
      <td>${escapeHtml(s.categoria || "Sem Categoria")}</td>
      <td>${escapeHtml(s.periodicidade || "MENSAL")}</td>
      <td class="${statusClass}">${escapeHtml(statusLabel)}</td>
    `;
    tr.addEventListener("click", () => {
      state.selectedSubId = s.id;
      renderSubscriptionsTable();
    });
    tbody.appendChild(tr);
  }
}

function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

// ==================== ALERTAS (Notification Service) ====================
async function checkAndLoadAlerts(showFeedback = true) {
  try {
    await apiFetch(`${apiBase("notification")}/api/notifications/check`, {
      method: "POST",
      body: JSON.stringify({ usuarioId: state.user.id, diasAntecedencia: 10 })
    });
    const list = await apiFetch(`${apiBase("notification")}/api/notifications/user/${state.user.id}`);
    state.alerts = (Array.isArray(list) ? list : []).filter((a) => !a.lida);
    renderAlerts();
    if (showFeedback) {
      showToast(state.alerts.length > 0
        ? `${state.alerts.length} alerta(s) ativo(s) encontrado(s).`
        : "Nenhum vencimento próximo nos próximos 10 dias.");
    }
  } catch (err) {
    if (showFeedback) showToast("Erro ao verificar alertas: " + err.message);
  }
}

function renderAlerts() {
  const sec = $("alerts-section");
  const list = $("alerts-list");
  list.innerHTML = "";
  if (state.alerts.length === 0) {
    sec.classList.add("hidden");
    return;
  }
  sec.classList.remove("hidden");
  for (const a of state.alerts) {
    const card = document.createElement("div");
    card.className = "alert-card";
    card.innerHTML = `<span>${escapeHtml(a.mensagem)}</span>`;
    const btn = document.createElement("button");
    btn.className = "alert-close";
    btn.textContent = "✕";
    btn.title = "Marcar como lida";
    btn.addEventListener("click", async () => {
      try {
        await apiFetch(`${apiBase("notification")}/api/notifications/${a.id}/read`, { method: "PUT" });
        state.alerts = state.alerts.filter((x) => x.id !== a.id);
        renderAlerts();
      } catch (err) {
        showToast("Erro ao dispensar alerta: " + err.message);
      }
    });
    card.appendChild(btn);
    list.appendChild(card);
  }
}

// ==================== CRUD ASSINATURAS ====================
function getSelectedSubscription() {
  return state.subscriptions.find((s) => s.id === state.selectedSubId) || null;
}

function openSubModal(sub = null) {
  $("sub-feedback").classList.add("hidden");
  $("group-nova-categoria").classList.add("hidden");
  $("sub-nova-categoria").value = "";

  if (sub) {
    $("modal-sub-title").textContent = "Editar Assinatura";
    $("sub-id").value = sub.id;
    $("sub-nome").value = sub.nomeServico;
    $("sub-valor").value = sub.valor;
    $("sub-vencimento").value = toInputDate(sub.dataVencimento);
    ensureCategoryOption(sub.categoria);
    $("sub-categoria").value = sub.categoria || "Streaming";
    $("sub-periodicidade").value = sub.periodicidade || "MENSAL";
    $("sub-status").value = isAtiva(sub) ? "ATIVA" : (sub.status || "ATIVA").toUpperCase();
  } else {
    $("modal-sub-title").textContent = "Nova Assinatura";
    $("sub-id").value = "";
    $("sub-nome").value = "";
    $("sub-valor").value = "";
    $("sub-vencimento").value = toInputDate(null);
    $("sub-categoria").value = "Streaming";
    $("sub-periodicidade").value = "MENSAL";
    $("sub-status").value = "ATIVA";
  }

  $("modal-sub").classList.remove("hidden");
}

function ensureCategoryOption(cat) {
  if (!cat) return;
  const sel = $("sub-categoria");
  const exists = Array.from(sel.options).some((o) => o.value === cat);
  if (!exists) {
    const opt = document.createElement("option");
    opt.value = cat;
    opt.textContent = cat;
    sel.insertBefore(opt, sel.lastElementChild);
  }
}

async function handleSaveSubscription(e) {
  e.preventDefault();
  const feedback = $("sub-feedback");
  feedback.classList.add("hidden");

  const id = $("sub-id").value;
  let categoria = $("sub-categoria").value;
  if (categoria === "__NOVA__") {
    categoria = $("sub-nova-categoria").value.trim();
    if (!categoria) {
      feedback.textContent = "Informe o nome da nova categoria.";
      feedback.classList.remove("hidden");
      return;
    }
    ensureCategoryOption(categoria);
  }

  const payload = {
    usuarioId: state.user.id,
    nomeServico: $("sub-nome").value.trim(),
    valor: parseFloat($("sub-valor").value),
    dataVencimento: $("sub-vencimento").value,
    categoria,
    periodicidade: $("sub-periodicidade").value,
    status: $("sub-status").value
  };

  try {
    if (id) {
      await apiFetch(`${apiBase("subscription")}/api/subscriptions/${id}`, {
        method: "PUT",
        body: JSON.stringify(payload)
      });
      showToast("Assinatura atualizada com sucesso!");
    } else {
      await apiFetch(`${apiBase("subscription")}/api/subscriptions`, {
        method: "POST",
        body: JSON.stringify(payload)
      });
      showToast("Assinatura cadastrada com sucesso!");
    }
    $("modal-sub").classList.add("hidden");
    await refreshSubscriptions();
  } catch (err) {
    feedback.textContent = err.message;
    feedback.classList.remove("hidden");
  }
}

async function handleDeleteSubscription() {
  const sub = getSelectedSubscription();
  if (!sub) {
    showToast("Selecione uma assinatura na tabela para excluir.");
    return;
  }
  if (!confirm(`Deseja realmente excluir a assinatura '${sub.nomeServico}'?`)) return;
  try {
    await apiFetch(`${apiBase("subscription")}/api/subscriptions/${sub.id}`, { method: "DELETE" });
    state.selectedSubId = null;
    showToast("Assinatura excluída com sucesso!");
    await refreshSubscriptions();
  } catch (err) {
    showToast("Erro ao excluir: " + err.message);
  }
}

async function handleRenewSubscription() {
  const sub = getSelectedSubscription();
  if (!sub) {
    showToast("Selecione uma assinatura na tabela para confirmar a renovação.");
    return;
  }
  try {
    await apiFetch(`${apiBase("subscription")}/api/subscriptions/${sub.id}/renew`, { method: "PUT" });
    showToast(`Renovação de '${sub.nomeServico}' confirmada!`);
    await refreshSubscriptions();
  } catch (err) {
    showToast("Erro ao renovar: " + err.message);
  }
}

// ==================== RELATÓRIOS FINANCEIROS ====================
function initReportModal() {
  const selMes = $("rep-mes");
  selMes.innerHTML = "";
  for (let m = 1; m <= 12; m++) {
    const opt = document.createElement("option");
    opt.value = m;
    opt.textContent = m;
    selMes.appendChild(opt);
  }
  const now = new Date();
  selMes.value = now.getMonth() + 1;
  $("rep-ano").value = now.getFullYear();
  generateReport();
  $("modal-report").classList.remove("hidden");
}

function monthlyEquivalent(sub) {
  const v = Number(sub.valor || 0);
  switch ((sub.periodicidade || "MENSAL").toUpperCase()) {
    case "ANUAL": return v / 12;
    case "SEMESTRAL": return v / 6;
    case "TRIMESTRAL": return v / 3;
    default: return v;
  }
}

function generateReport() {
  const mes = parseInt($("rep-mes").value, 10);
  const ano = parseInt($("rep-ano").value, 10);
  const ativas = state.subscriptions.filter(isAtiva);

  let totalMes = 0;
  let custoMensal = 0;
  const porCategoria = {};

  for (const s of ativas) {
    const eq = monthlyEquivalent(s);
    custoMensal += eq;

    const d = s.dataVencimento ? new Date(s.dataVencimento) : null;
    if (d && (d.getUTCMonth() + 1) === mes && d.getUTCFullYear() === ano) {
      totalMes += Number(s.valor || 0);
    }

    const cat = s.categoria || "Sem Categoria";
    porCategoria[cat] = (porCategoria[cat] || 0) + eq;
  }

  $("rep-total-mes").textContent = formatBRL(totalMes);
  $("rep-custo-mensal").textContent = formatBRL(custoMensal);
  $("rep-status").textContent = `Relatório gerado com sucesso (${String(mes).padStart(2, "0")}/${ano}).`;

  const catContainer = $("rep-categorias");
  catContainer.innerHTML = "";
  const entries = Object.entries(porCategoria).sort((a, b) => b[1] - a[1]);
  if (entries.length === 0) {
    catContainer.innerHTML = `<div class="cat-row"><span>Nenhuma assinatura ativa</span><span>R$ 0,00</span></div>`;
  } else {
    for (const [cat, val] of entries) {
      const row = document.createElement("div");
      row.className = "cat-row";
      const pct = custoMensal > 0 ? ((val / custoMensal) * 100).toFixed(1) : "0.0";
      row.innerHTML = `<span>${escapeHtml(cat)} (${pct}%)</span><strong>${formatBRL(val)}/mês</strong>`;
      catContainer.appendChild(row);
    }
  }

  $("rep-comparacao").textContent = totalMes > custoMensal
    ? `Mês com vencimentos concentrados (+${formatBRL(totalMes - custoMensal)} acima da média mensal).`
    : `Dentro da média mensal planejada (${formatBRL(custoMensal)}/mês).`;

  state.lastReport = { mes, ano, totalMes, custoMensal, entries };
}

function exportReportCSV() {
  if (!state.lastReport) generateReport();
  const { mes, ano, totalMes, custoMensal, entries } = state.lastReport;
  const lines = [
    "Subscription Hub - Relatorio Financeiro",
    `Periodo;${String(mes).padStart(2, "0")}/${ano}`,
    `Total Gasto no Mes;${totalMes.toFixed(2)}`,
    `Custo Mensal Planejado;${custoMensal.toFixed(2)}`,
    "",
    "Categoria;Custo Mensal Equivalente",
    ...entries.map(([c, v]) => `${c};${v.toFixed(2)}`)
  ];
  const blob = new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `relatorio_${mes}_${ano}.csv`;
  a.click();
  showToast("Relatório CSV exportado!");
}

function exportReportPDF() {
  if (!state.lastReport) generateReport();
  const { mes, ano, totalMes, custoMensal, entries } = state.lastReport;
  const win = window.open("", "_blank");
  win.document.write(`
    <html><head><title>Relatório Subscription Hub</title>
    <style>body{font-family:Segoe UI,sans-serif;padding:30px;} table{width:100%;border-collapse:collapse;margin-top:16px;}
    th,td{border:1px solid #ccc;padding:8px;text-align:left;} th{background:#f3f4f6;}</style></head>
    <body>
      <h1>Subscription Hub — Relatório Financeiro (${String(mes).padStart(2, "0")}/${ano})</h1>
      <p><strong>Usuário:</strong> ${escapeHtml(state.user.nome)} (${escapeHtml(state.user.email)})</p>
      <p><strong>Total Gasto no Mês:</strong> ${formatBRL(totalMes)} | <strong>Custo Mensal Planejado:</strong> ${formatBRL(custoMensal)}</p>
      <table><tr><th>Categoria</th><th>Custo Mensal Equivalente</th></tr>
      ${entries.map(([c, v]) => `<tr><td>${escapeHtml(c)}</td><td>${formatBRL(v)}</td></tr>`).join("")}
      </table>
      <script>window.print();</script>
    </body></html>
  `);
  win.document.close();
}

// ==================== EVENT LISTENERS ====================
document.addEventListener("DOMContentLoaded", () => {
  $("env-select").value = state.env;
  $("env-select").addEventListener("change", (e) => {
    state.env = e.target.value;
    localStorage.setItem("sh_env", state.env);
    warmupServices();
  });

  $("btn-toggle-auth").addEventListener("click", toggleAuthMode);
  $("auth-form").addEventListener("submit", handleAuthSubmit);
  $("btn-logout").addEventListener("click", () => {
    state.user = null;
    state.selectedSubId = null;
    localStorage.removeItem("sh_user");
    $("dashboard-screen").classList.add("hidden");
    $("login-screen").classList.remove("hidden");
  });

  $("filter-categoria").addEventListener("change", renderSubscriptionsTable);
  $("btn-check-alerts").addEventListener("click", () => checkAndLoadAlerts(true));
  $("btn-add-sub").addEventListener("click", () => openSubModal(null));
  $("btn-edit-sub").addEventListener("click", () => {
    const sub = getSelectedSubscription();
    if (!sub) return showToast("Selecione uma assinatura na tabela para editar.");
    openSubModal(sub);
  });
  $("btn-delete-sub").addEventListener("click", handleDeleteSubscription);
  $("btn-renew-sub").addEventListener("click", handleRenewSubscription);

  $("sub-categoria").addEventListener("change", (e) => {
    $("group-nova-categoria").classList.toggle("hidden", e.target.value !== "__NOVA__");
  });
  $("sub-form").addEventListener("submit", handleSaveSubscription);
  $("btn-close-sub").addEventListener("click", () => $("modal-sub").classList.add("hidden"));

  $("btn-open-reports").addEventListener("click", initReportModal);
  $("btn-close-report").addEventListener("click", () => $("modal-report").classList.add("hidden"));
  $("btn-gerar-relatorio").addEventListener("click", generateReport);
  $("btn-export-csv").addEventListener("click", exportReportCSV);
  $("btn-export-pdf").addEventListener("click", exportReportPDF);

  warmupServices();
  if (state.user) {
    enterDashboard();
  }
});
