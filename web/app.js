let currentCsvText = "";
let currentMeta = null;
let currentResult = null;
let pyodideInstance = null;
let pyodideReadyPromise = null;

const BASELINE_STUDY_RESULT = {
  meta: {
    filename: "PhysioNet Challenge 2019 (Estudo Base Completo)",
    id_col: "Patient_ID",
    time_col: "ICULOS",
    target_col: "SepsisLabel",
    resp_col: "Resp",
    n_features: 34,
  },
  audit: {
    enabled: true,
    n_rows: 1299870,
    n_patients: 39910,
    n_features: 34,
    positive_rows: 14079,
    positive_patients: 2506,
    prevalence_pct: 1.14,
    coverage: [
      { variable: "HR", coverage_pct: 90.2 },
      { variable: "O2Sat", coverage_pct: 87.0 },
      { variable: "MAP", coverage_pct: 87.5 },
      { variable: "Resp", coverage_pct: 84.6 },
      { variable: "Temp", coverage_pct: 33.8 },
      { variable: "Hgb", coverage_pct: 7.4 },
      { variable: "WBC", coverage_pct: 6.4 },
      { variable: "Lactate", coverage_pct: 2.7 },
    ],
  },
  profiles: {
    enabled: true,
    n_patients: 23216,
    n_variables: 16,
    n_components: 10,
    explained_variance_pct: 83.59,
    silhouette: 0.12,
    has_target: true,
    clusters: [
      { cluster: 0, name: "Perfil 1", count: 3038, positive_count: 110, positive_rate_pct: 3.62, medians: { Hgb: 12.3, Hct: 36.2 } },
      { cluster: 1, name: "Perfil 2", count: 3927, positive_count: 236, positive_rate_pct: 6.01, medians: { Hgb: 9.6, Hct: 28.9 } },
    ],
    points: [
      { pc1: -2.1, pc2: 0.7, cluster: 0 }, { pc1: -1.4, pc2: 0.2, cluster: 0 }, { pc1: -1.8, pc2: -0.5, cluster: 0 },
      { pc1: -0.9, pc2: 1.1, cluster: 0 }, { pc1: -2.4, pc2: -0.2, cluster: 0 }, { pc1: -1.1, pc2: -0.9, cluster: 0 },
      { pc1: -0.5, pc2: 0.4, cluster: 0 }, { pc1: -1.6, pc2: 1.3, cluster: 0 }, { pc1: -0.8, pc2: -0.3, cluster: 0 },
      { pc1: -2.0, pc2: -1.0, cluster: 0 }, { pc1: -1.3, pc2: 0.8, cluster: 0 }, { pc1: -0.6, pc2: -1.1, cluster: 0 },
      { pc1: 0.9, pc2: 0.3, cluster: 1 }, { pc1: 1.5, pc2: -0.4, cluster: 1 }, { pc1: 2.1, pc2: 0.8, cluster: 1 },
      { pc1: 1.2, pc2: 1.1, cluster: 1 }, { pc1: 1.8, pc2: -0.9, cluster: 1 }, { pc1: 2.4, pc2: 0.1, cluster: 1 },
      { pc1: 0.6, pc2: -0.6, cluster: 1 }, { pc1: 1.4, pc2: 0.6, cluster: 1 }, { pc1: 2.0, pc2: -1.2, cluster: 1 },
      { pc1: 1.1, pc2: -1.1, cluster: 1 }, { pc1: 2.6, pc2: 0.5, cluster: 1 }, { pc1: 0.8, pc2: 1.2, cluster: 1 },
    ],
    centroids: [
      { cluster: 0, pc1: -1.4, pc2: 0.1 },
      { cluster: 1, pc1: 1.5, pc2: 0.0 },
    ],
  },
  rules: {
    enabled: true,
    base_rate_pct: 4.97,
    n_discovery: 16251,
    n_confirmation: 6965,
    rules: [
      { antecedent: "EtCO2 medido + SaO2 medido (1º dia)", consequent: "Sepse posterior", rule_type: "Presença de exame", hits: 56, total: 364, confidence_pct: 15.38, lift: 3.1 },
      { antecedent: "Potássio tercil inferior + Leucócitos superior", consequent: "Sepse posterior", rule_type: "Valor fisiológico", hits: 51, total: 625, confidence_pct: 8.16, lift: 1.64 },
    ],
  },
  temporal: {
    enabled: true,
    resp_col: "Resp",
    n_pairs: 517,
    threshold: 19.58,
    case_hits: 180,
    ctrl_hits: 125,
    case_pct: 34.8,
    ctrl_pct: 24.2,
    diff_pp: 10.6,
    blocks: ["-12h a -9h", "-9h a -6h", "-6h a -3h", "-3h a 0h"],
    case_series: [19.4, 20.1, 20.6, 21.2],
    ctrl_series: [18.2, 18.3, 18.4, 18.6],
  },
  classification: {
    enabled: true,
    engine: "Protocolo original (PichuFV/sepse-na-uti)",
    mode_label: "Antecipação horária (1 a 6h antes da transição)",
    transition_mode: true,
    n_train: 250000,
    n_val: 181731,
    n_conf: 388644,
    conf_positive: 4420,
    baseline_ap: 0.0114,
    models: [
      { name: "Árvore de Decisão", threshold: 0.8207, precision: 5.14, recall: 11.31, specificity: 97.6, f1: 0.0707, auroc: 0.6753, ap: 0.0268, tp: 500, fp: 9227, fn: 3920, tn: 374997, transitions_hit: 99, transitions_total: 787, transitions_pct: 12.6 },
      { name: "Random Forest", threshold: 0.578, precision: 6.64, recall: 10.36, specificity: 98.32, f1: 0.081, auroc: 0.7413, ap: 0.0375, tp: 458, fp: 6436, fn: 3962, tn: 377788, transitions_hit: 119, transitions_total: 787, transitions_pct: 15.1 },
      { name: "XGBoost", threshold: 0.7306, precision: 6.1, recall: 18.35, specificity: 96.75, f1: 0.0915, auroc: 0.7411, ap: 0.0416, tp: 811, fp: 12487, fn: 3609, tn: 371737, transitions_hit: 201, transitions_total: 787, transitions_pct: 25.5 },
    ],
    top_importance: [
      { feature: "Lactate", importance_pct: 8.7 },
      { feature: "FiO2", importance_pct: 5.8 },
      { feature: "Phosphate", importance_pct: 5.6 },
      { feature: "PaCO2", importance_pct: 4.9 },
    ],
    measurement_vs_physiology: {
      enabled: true,
      ap_measurement_only: 0.036,
      ap_physiology_only: 0.024,
    },
  },
};

function esc(str) {
  return String(str ?? "").replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
}

function fmtNum(n) {
  return Number(n).toLocaleString("pt-BR");
}

function switchView(viewId) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById("view-" + viewId).classList.add("active");
  const btn = document.querySelector(`.nav-btn[data-view="${viewId}"]`);
  if (btn) btn.classList.add("active");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function setStatus(msg, isError = false) {
  const el = document.getElementById("analyzer-status");
  if (!msg) {
    el.className = "status-bar";
    el.textContent = "";
    return;
  }
  el.className = isError ? "status-bar visible error" : "status-bar visible";
  el.textContent = msg;
}

function detectSep(text) {
  const head = text.split(/\r?\n/).slice(0, 5).join("\n");
  const semi = (head.match(/;/g) || []).length;
  const comma = (head.match(/,/g) || []).length;
  return semi > comma ? ";" : ",";
}

function splitCsvLine(line, sep) {
  const out = [];
  let cur = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') {
      inQuotes = !inQuotes;
    } else if (ch === sep && !inQuotes) {
      out.push(cur.trim());
      cur = "";
    } else {
      cur += ch;
    }
  }
  out.push(cur.trim());
  return out;
}

function parseCsvPreview(text) {
  const sep = detectSep(text);
  const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
  if (lines.length < 2) throw new Error("O CSV precisa ter cabeçalho e ao menos uma linha de dados.");
  const columns = splitCsvLine(lines[0], sep);
  const preview = lines.slice(1, 6).map((line) => {
    const vals = splitCsvLine(line, sep);
    const obj = {};
    columns.forEach((c, i) => {
      obj[c] = vals[i] ?? "";
    });
    return obj;
  });

  let idCol = "";
  let timeCol = "";
  let targetCol = "";
  let respCol = "";

  for (const c of columns) {
    const cl = c.toLowerCase();
    if (!idCol && /(patient_id|patientid|subject_id|id_paciente|internacao|hadm_id)/.test(cl)) idCol = c;
    if (!timeCol && /(iculos|hour|hora|tempo|time_step|offset)/.test(cl)) timeCol = c;
    if (!targetCol && /(sepsislabel|sepsis|sepse|outcome|target|label|desfecho|mortality|obito)/.test(cl)) targetCol = c;
    if (!respCol && /^(resp|fr|resprate|respiratory_rate|freq_resp)$/.test(cl)) respCol = c;
  }

  const numericCols = columns.filter((c) => {
    if (c === idCol || c === timeCol || c === targetCol) return false;
    // Check sample rows or header plausibility
    const vals = lines.slice(1, 40).map((l) => splitCsvLine(l, sep)[columns.indexOf(c)]);
    const nonEmpty = vals.filter((v) => v !== undefined && v !== "");
    if (nonEmpty.length === 0) return true;
    return nonEmpty.some((v) => !Number.isNaN(Number(v.replace(",", "."))));
  });

  return {
    sep,
    nRows: lines.length - 1,
    columns,
    numericCols,
    suggested: { idCol, timeCol, targetCol, respCol },
    preview,
  };
}

function populateMappingUI(filename, meta) {
  currentMeta = { ...meta, filename };
  document.getElementById("file-summary").textContent =
    `${filename} · ${fmtNum(meta.nRows)} linhas · ${meta.columns.length} colunas (separador "${meta.sep}")`;
  document.getElementById("mapping-badge").textContent = "Pronto para executar";
  document.getElementById("mapping-badge").className = "tag ok";

  const previewWrap = document.getElementById("preview-wrap");
  const table = document.getElementById("preview-table");
  const showCols = meta.columns.slice(0, 10);
  table.innerHTML =
    `<thead><tr>${showCols.map((c) => `<th>${esc(c)}</th>`).join("")}${meta.columns.length > 10 ? "<th>…</th>" : ""}</tr></thead>` +
    `<tbody>${meta.preview.map((row) => `<tr>${showCols.map((c) => `<td>${esc(row[c])}</td>`).join("")}${meta.columns.length > 10 ? "<td>…</td>" : ""}</tr>`).join("")}</tbody>`;
  previewWrap.style.display = "block";

  const fillSelect = (id, allowEmpty, emptyLabel, selectedVal) => {
    const sel = document.getElementById(id);
    const opts = [];
    if (allowEmpty) opts.push(`<option value="">${esc(emptyLabel)}</option>`);
    meta.columns.forEach((c) => {
      const s = c === selectedVal ? " selected" : "";
      opts.push(`<option value="${esc(c)}"${s}>${esc(c)}</option>`);
    });
    sel.innerHTML = opts.join("");
  };

  fillSelect("map-id", true, "Nenhum (1 linha por registro)", meta.suggested.idCol);
  fillSelect("map-time", true, "Sem coluna de tempo", meta.suggested.timeCol);
  fillSelect("map-target", true, "Sem desfecho (apenas auditoria e perfis)", meta.suggested.targetCol);
  fillSelect("map-resp", true, "Nenhuma / não aplicável", meta.suggested.respCol);

  const chipsWrap = document.getElementById("feature-chips");
  chipsWrap.innerHTML = meta.numericCols
    .map((c) => `<button type="button" class="chip on" data-col="${esc(c)}" onclick="this.classList.toggle('on'); updateModulesPreview();">${esc(c)}</button>`)
    .join("");

  document.getElementById("run-btn").disabled = false;
  updateModulesPreview();
}

function updateModulesPreview() {
  const hasId = Boolean(document.getElementById("map-id").value);
  const hasTime = Boolean(document.getElementById("map-time").value);
  const hasTarget = Boolean(document.getElementById("map-target").value);
  const hasResp = Boolean(document.getElementById("map-resp").value);
  const nFeat = document.querySelectorAll("#feature-chips .chip.on").length;

  const mods = [
    { label: "Auditoria", ok: nFeat >= 1 },
    { label: "PCA + K-means", ok: nFeat >= 2 },
    { label: "Regras de associação", ok: hasTarget && nFeat >= 1 },
    { label: "Padrão temporal (FR 3x3h)", ok: hasId && hasTime && hasTarget && hasResp },
    { label: "Classificadores (DT / RF / Boosting)", ok: hasTarget && nFeat >= 1 },
  ];

  document.getElementById("modules-preview").innerHTML = mods
    .map((m) => `<span class="tag ${m.ok ? "ok" : "warn"}">${esc(m.label)}${m.ok ? "" : " (desativado)"}</span>`)
    .join("");
}

async function loadPreset(kind) {
  document.getElementById("btn-preset-physionet").classList.toggle("selected", kind === "physionet");
  document.getElementById("btn-preset-uci").classList.toggle("selected", kind === "uci");
  const file = kind === "physionet" ? "physionet_2019_amostra.csv" : "uci_sepsis_survival.csv";
  setStatus(`Carregando ${file}…`);
  try {
    const resp = await fetch(`data/${file}`);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    currentCsvText = await resp.text();
    const meta = parseCsvPreview(currentCsvText);
    populateMappingUI(file, meta);
    setStatus(`Base ${file} carregada. Revise o mapeamento abaixo e clique em Executar pipeline.`);
  } catch (err) {
    setStatus(`Não foi possível carregar ${file}: ${err.message}`, true);
  }
}

async function ensurePyodide() {
  if (pyodideInstance) return pyodideInstance;
  if (pyodideReadyPromise) return pyodideReadyPromise;

  pyodideReadyPromise = (async () => {
    setStatus("Inicializando Python no navegador (Pyodide · ~15s na primeira execução)…");
    await new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/pyodide/v0.27.5/full/pyodide.js";
      s.onload = resolve;
      s.onerror = () => reject(new Error("Falha ao carregar runtime Pyodide da CDN."));
      document.head.appendChild(s);
    });
    const py = await window.loadPyodide();
    setStatus("Carregando numpy, pandas e scikit-learn no navegador…");
    await py.loadPackage(["numpy", "pandas", "scikit-learn"]);
    const codeResp = await fetch("pipeline.py");
    if (!codeResp.ok) throw new Error("Falha ao carregar pipeline.py.");
    const pyCode = await codeResp.text();
    py.FS.writeFile("pipeline.py", pyCode);
    py.runPython("import pipeline");
    pyodideInstance = py;
    return py;
  })();

  return pyodideReadyPromise;
}

async function executePipeline() {
  if (!currentCsvText || !currentMeta) return;
  const btn = document.getElementById("run-btn");
  btn.disabled = true;

  const selectedFeatures = Array.from(document.querySelectorAll("#feature-chips .chip.on")).map((el) => el.dataset.col);
  const config = {
    filename: currentMeta.filename,
    id_col: document.getElementById("map-id").value || null,
    time_col: document.getElementById("map-time").value || null,
    target_col: document.getElementById("map-target").value || null,
    resp_col: document.getElementById("map-resp").value || null,
    feature_cols: selectedFeatures,
  };

  const engine = document.getElementById("engine-select").value;

  try {
    if (engine === "api") {
      const baseUrl = document.getElementById("api-url").value.replace(/\/$/, "");
      setStatus(`Enviando CSV para ${baseUrl}/analyze (XGBoost nativo)…`);
      const form = new FormData();
      form.append("file", new Blob([currentCsvText], { type: "text/csv" }), currentMeta.filename);
      form.append("config", JSON.stringify(config));
      const resp = await fetch(`${baseUrl}/analyze`, { method: "POST", body: form });
      if (!resp.ok) {
        const err = await resp.text();
        throw new Error(err || `HTTP ${resp.status}`);
      }
      currentResult = await resp.json();
    } else {
      const py = await ensurePyodide();
      setStatus("Executando auditoria, PCA/K-means, regras e classificadores no CSV…");
      py.globals.set("_csv_input", currentCsvText);
      py.globals.set("_cfg_input", JSON.stringify(config));
      const jsonStr = py.runPython("pipeline.run_pipeline(_csv_input, _cfg_input)");
      currentResult = JSON.parse(jsonStr);
    }

    setStatus("");
    renderResults(currentResult);
    switchView("results");
  } catch (err) {
    setStatus(`Erro na execução: ${err.message}`, true);
  } finally {
    btn.disabled = false;
  }
}

function renderResults(res) {
  currentResult = res;
  document.getElementById("res-title").textContent = res.meta.filename || "Resultado da análise";
  document.getElementById("res-subtitle").textContent = res.classification?.engine
    ? `Execução: ${res.classification.engine}`
    : "Análise concluída";

  const badges = [
    `<span class="tag ok">${fmtNum(res.audit.n_patients)} registros/pacientes</span>`,
    `<span class="tag">${fmtNum(res.audit.n_rows)} linhas</span>`,
    `<span class="tag">${res.audit.n_features} variáveis numéricas</span>`,
  ];
  if (res.meta.target_col) {
    badges.push(`<span class="tag warn">Prevalência (${esc(res.meta.target_col)}): ${res.audit.prevalence_pct}%</span>`);
  }
  document.getElementById("res-badges").innerHTML = badges.join("");

  renderAuditBlock(res.audit);
  renderProfilesBlock(res.profiles);
  renderRulesBlock(res.rules);
  renderTemporalBlock(res.temporal);
  renderClassificationBlock(res.classification);
}

function renderAuditBlock(audit) {
  const el = document.getElementById("block-audit");
  const bars = audit.coverage
    .map((item) => {
      const warm = item.coverage_pct < 25 ? " warm" : "";
      return `<div class="bar-row"><span>${esc(item.variable)}</span><div class="bar-track"><div class="bar-fill${warm}" style="width:${item.coverage_pct}%"></div></div><strong class="mono">${item.coverage_pct}%</strong></div>`;
    })
    .join("");

  el.innerHTML = `
    <div class="block-head">
      <div>
        <span class="mono" style="font-size:12px; color:var(--muted);">Bloco 1 · Auditoria de dados</span>
        <h3>Cobertura e disponibilidade das variáveis</h3>
      </div>
      <span class="tag ok">Concluído</span>
    </div>
    <div class="grid-2" style="align-items:start;">
      <div class="chart-box">
        <strong style="display:block; font-size:13.5px; margin-bottom:12px;">Preenchimento por variável (% não ausente)</strong>
        ${bars}
      </div>
      <div class="stack">
        <div class="grid-2">
          <div class="panel" style="padding:16px;">
            <span class="stat-num">${fmtNum(audit.n_patients)}</span>
            <span class="stat-desc">Pacientes / registros únicos</span>
          </div>
          <div class="panel" style="padding:16px;">
            <span class="stat-num warm">${fmtNum(audit.positive_patients)}</span>
            <span class="stat-desc">Registros com alvo positivo</span>
          </div>
        </div>
        <div class="note-box">
          Variáveis abaixo de 25% de preenchimento (em laranja) costumam ser exames laboratoriais pedidos sob suspeita clínica. O pipeline preserva indicadores de ausência em vez de descartar linhas.
        </div>
      </div>
    </div>
  `;
}

function renderProfilesBlock(prof) {
  const el = document.getElementById("block-profiles");
  if (!prof.enabled) {
    el.innerHTML = `
      <div class="block-head"><div><span class="mono" style="font-size:12px; color:var(--muted);">Bloco 2 · PCA + K-means</span><h3>Perfis fisiológicos</h3></div><span class="tag warn">Não executado</span></div>
      <p style="margin:0; color:var(--ink-soft);">${esc(prof.reason)}</p>`;
    return;
  }

  const pts = prof.points || [];
  const xs = pts.map((p) => p.pc1);
  const ys = pts.map((p) => p.pc2);
  const minX = Math.min(...xs, -2), maxX = Math.max(...xs, 2);
  const minY = Math.min(...ys, -2), maxY = Math.max(...ys, 2);
  const sx = (v) => 46 + ((v - minX) / (maxX - minX || 1)) * 430;
  const sy = (v) => 210 - ((v - minY) / (maxY - minY || 1)) * 180;

  const dotsSvg = pts
    .map((p) => `<circle cx="${sx(p.pc1).toFixed(1)}" cy="${sy(p.pc2).toFixed(1)}" r="4.5" fill="${p.cluster === 0 ? "#087d76" : "#b7683c"}" fill-opacity="0.7" />`)
    .join("");
  const centsSvg = (prof.centroids || [])
    .map((c) => `<circle cx="${sx(c.pc1).toFixed(1)}" cy="${sy(c.pc2).toFixed(1)}" r="8" fill="${c.cluster === 0 ? "#087d76" : "#b7683c"}" stroke="#193a40" stroke-width="2" />`)
    .join("");

  const c0 = prof.clusters[0];
  const c1 = prof.clusters[1];
  const medStr = (c) => Object.entries(c.medians || {}).map(([k, v]) => `${esc(k)}: ${v}`).join(" · ");

  el.innerHTML = `
    <div class="block-head">
      <div>
        <span class="mono" style="font-size:12px; color:var(--muted);">Bloco 2 · PCA (${prof.n_components} PCs, ${prof.explained_variance_pct}% variância) + K-means (k=2)</span>
        <h3>Perfis fisiológicos sem uso do desfecho</h3>
      </div>
      <span class="tag">Silhueta ${prof.silhouette}</span>
    </div>
    <div class="grid-2">
      <div class="chart-box">
        <strong style="display:block; font-size:13.5px; margin-bottom:8px;">Projeção PC1 vs PC2 (amostra de pontos + centróides)</strong>
        <svg viewBox="0 0 510 245" aria-label="Dispersão PCA">
          <rect x="36" y="14" width="454" height="206" fill="#fffdf8" stroke="#d9ddd4" rx="4" />
          ${dotsSvg}
          ${centsSvg}
          <circle cx="52" cy="235" r="5" fill="#087d76" />
          <text x="62" y="239" font-size="11.5" fill="#193a40" font-family="IBM Plex Sans, sans-serif">Perfil 1 (${c0.positive_rate_pct}%)</text>
          <circle cx="205" cy="235" r="5" fill="#b7683c" />
          <text x="215" y="239" font-size="11.5" fill="#193a40" font-family="IBM Plex Sans, sans-serif">Perfil 2 (${c1.positive_rate_pct}%)</text>
        </svg>
      </div>
      <div class="stack">
        <div class="finding sage">
          <span class="finding-tag">${esc(c0.name)} · ${fmtNum(c0.count)} registros</span>
          <h3>${prof.has_target ? `${c0.positive_rate_pct}% com desfecho positivo (${fmtNum(c0.positive_count)})` : "Grupo 1"}</h3>
          <p class="mono" style="font-size:12.5px; margin:0;">Medianas: ${medStr(c0)}</p>
        </div>
        <div class="finding apricot">
          <span class="finding-tag">${esc(c1.name)} · ${fmtNum(c1.count)} registros</span>
          <h3>${prof.has_target ? `${c1.positive_rate_pct}% com desfecho positivo (${fmtNum(c1.positive_count)})` : "Grupo 2"}</h3>
          <p class="mono" style="font-size:12.5px; margin:0;">Medianas: ${medStr(c1)}</p>
        </div>
      </div>
    </div>
  `;
}

function renderRulesBlock(rules) {
  const el = document.getElementById("block-rules");
  if (!rules.enabled || !rules.rules || rules.rules.length === 0) {
    el.innerHTML = `
      <div class="block-head"><div><span class="mono" style="font-size:12px; color:var(--muted);">Bloco 3 · Regras de associação</span><h3>Combinações associadas ao desfecho</h3></div><span class="tag warn">Não executado</span></div>
      <p style="margin:0; color:var(--ink-soft);">${esc(rules.reason || "Sem regras acima do suporte mínimo.")}</p>`;
    return;
  }

  const maxLift = Math.max(...rules.rules.map((r) => r.lift), 1.5);
  const rows = rules.rules
    .map((r) => {
      const w = Math.min(100, Math.round((r.lift / maxLift) * 100));
      return `
        <tr>
          <td><strong>${esc(r.antecedent)}</strong></td>
          <td>${esc(r.consequent)}</td>
          <td><span class="tag ${r.rule_type.includes("Presença") ? "ok" : ""}">${esc(r.rule_type)}</span></td>
          <td class="mono">${r.hits} / ${r.total}</td>
          <td class="mono"><strong>${r.confidence_pct}%</strong></td>
          <td class="mono">
            <span class="lift-wrap">
              <span class="lift-track"><span class="lift-fill" style="width:${w}%"></span></span>
              <strong>${r.lift}x</strong>
            </span>
          </td>
        </tr>`;
    })
    .join("");

  el.innerHTML = `
    <div class="block-head">
      <div>
        <span class="mono" style="font-size:12px; color:var(--muted);">Bloco 3 · Regras congeladas na descoberta e testadas na confirmação</span>
        <h3>Combinações associadas ao desfecho positivo</h3>
      </div>
      <span class="tag ok">Taxa base confirmação: ${rules.base_rate_pct}%</span>
    </div>
    <div class="table-wrap" style="margin:0;">
      <table>
        <thead><tr><th>Antecedente</th><th>Consequente</th><th>Tipo</th><th>Ocorrências</th><th>Confiança</th><th>Lift</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  `;
}

function renderTemporalBlock(temp) {
  const el = document.getElementById("block-temporal");
  if (!temp.enabled) {
    el.innerHTML = `
      <div class="block-head"><div><span class="mono" style="font-size:12px; color:var(--muted);">Bloco 4 · Padrão temporal respiratório</span><h3>Análise pré-evento em blocos de 3 horas</h3></div><span class="tag warn">Oculto neste CSV</span></div>
      <p style="margin:0; color:var(--ink-soft);">${esc(temp.reason)}</p>`;
    return;
  }

  const allY = [...temp.case_series, ...temp.ctrl_series, temp.threshold];
  const minY = Math.min(...allY) - 1.5;
  const maxY = Math.max(...allY) + 1.5;
  const sy = (v) => 176 - ((v - minY) / (maxY - minY || 1)) * 140;
  const xs = [100, 210, 320, 430];
  const ptsCase = temp.case_series.map((v, i) => `${xs[i]},${sy(v).toFixed(1)}`).join(" ");
  const ptsCtrl = temp.ctrl_series.map((v, i) => `${xs[i]},${sy(v).toFixed(1)}`).join(" ");
  const yThr = sy(temp.threshold).toFixed(1);

  el.innerHTML = `
    <div class="block-head">
      <div>
        <span class="mono" style="font-size:12px; color:var(--muted);">Bloco 4 · Série temporal (${esc(temp.resp_col)}) · ${temp.n_pairs} pares</span>
        <h3>Padrão respiratório nas 12 horas anteriores à transição</h3>
      </div>
      <span class="tag warn">Diferença: ${temp.diff_pp >= 0 ? "+" : ""}${temp.diff_pp} p.p.</span>
    </div>
    <div class="grid-2" style="align-items:center;">
      <div class="chart-box">
        <strong style="display:block; font-size:13.5px; margin-bottom:8px;">Mediana de ${esc(temp.resp_col)} por bloco de 3 horas</strong>
        <svg viewBox="0 0 510 218" aria-label="Trajetória respiratória 3x3h">
          <rect x="44" y="16" width="446" height="164" fill="#fffdf8" stroke="#d9ddd4" rx="4" />
          <line x1="44" y1="${yThr}" x2="490" y2="${yThr}" stroke="#617171" stroke-dasharray="4 4" />
          <text x="336" y="${Number(yThr) - 6}" font-size="11" fill="#617171" font-family="IBM Plex Mono, monospace">Limiar: ${temp.threshold}</text>
          <polyline fill="none" stroke="#6c8da1" stroke-width="2.5" points="${ptsCtrl}" />
          ${temp.ctrl_series.map((v, i) => `<circle cx="${xs[i]}" cy="${sy(v).toFixed(1)}" r="4" fill="#6c8da1" />`).join("")}
          <polyline fill="none" stroke="#b7683c" stroke-width="3" points="${ptsCase}" />
          ${temp.case_series.map((v, i) => `<circle cx="${xs[i]}" cy="${sy(v).toFixed(1)}" r="4.5" fill="#b7683c" />`).join("")}
          ${temp.blocks.map((b, i) => `<text x="${xs[i] - 26}" y="196" font-size="11" fill="#193a40" font-family="IBM Plex Mono, monospace">${esc(b)}</text>`).join("")}
          <line x1="56" y1="211" x2="76" y2="211" stroke="#b7683c" stroke-width="3" />
          <text x="82" y="215" font-size="11.5" fill="#193a40" font-family="IBM Plex Sans, sans-serif">Casos (${temp.case_pct}%)</text>
          <line x1="216" y1="211" x2="236" y2="211" stroke="#6c8da1" stroke-width="2.5" />
          <text x="242" y="215" font-size="11.5" fill="#193a40" font-family="IBM Plex Sans, sans-serif">Controles pareados (${temp.ctrl_pct}%)</text>
        </svg>
      </div>
      <div class="stack">
        <div class="panel" style="padding:18px;">
          <span class="stat-num warm">${temp.case_pct}% vs ${temp.ctrl_pct}%</span>
          <span class="stat-desc">Pacientes com 3 blocos seguidos acima de ${temp.threshold} (${temp.case_hits}/${temp.n_pairs} casos contra ${temp.ctrl_hits}/${temp.n_pairs} controles)</span>
        </div>
        <div class="note-box">
          Este módulo avalia se a elevação respiratória sustentada apareceu antes da mudança do rótulo em comparação a internações sem sepse até o mesmo horário.
        </div>
      </div>
    </div>
  `;
}

function renderClassificationBlock(clf) {
  const el = document.getElementById("block-classification");
  if (!clf.enabled) {
    el.innerHTML = `
      <div class="block-head"><div><span class="mono" style="font-size:12px; color:var(--muted);">Bloco 5 · Classificadores</span><h3>Comparação de modelos</h3></div><span class="tag warn">Não executado</span></div>
      <p style="margin:0; color:var(--ink-soft);">${esc(clf.reason)}</p>`;
    return;
  }

  const maxAp = Math.max(...clf.models.map((m) => m.ap), clf.baseline_ap, 0.05);
  const colors = ["#6c8da1", "#087d76", "#b7683c"];
  const apBars = clf.models
    .map((m, i) => {
      const h = Math.max(6, Math.round((m.ap / maxAp) * 110));
      const x = 66 + i * 60;
      const y = 172 - h;
      return `
        <rect x="${x}" y="${y}" width="38" height="${h}" fill="${colors[i]}" rx="3" />
        <text x="${x - 2}" y="${y - 6}" font-size="10.5" font-weight="600" fill="#193a40" font-family="IBM Plex Mono, monospace">${m.ap.toFixed(4)}</text>
        <text x="${x + 4}" y="190" font-size="10.5" fill="#617171" font-family="IBM Plex Sans, sans-serif">${i === 0 ? "Árvore" : i === 1 ? "RF" : "Boost"}</text>`;
    })
    .join("");

  const aucBars = clf.models
    .map((m, i) => {
      const h = Math.max(6, Math.round(m.auroc * 120));
      const x = 290 + i * 60;
      const y = 172 - h;
      return `
        <rect x="${x}" y="${y}" width="38" height="${h}" fill="${colors[i]}" rx="3" />
        <text x="${x}" y="${y - 6}" font-size="10.5" font-weight="600" fill="#193a40" font-family="IBM Plex Mono, monospace">${m.auroc.toFixed(3)}</text>
        <text x="${x + 4}" y="190" font-size="10.5" fill="#617171" font-family="IBM Plex Sans, sans-serif">${i === 0 ? "Árvore" : i === 1 ? "RF" : "Boost"}</text>`;
    })
    .join("");

  const baseY = (172 - (clf.baseline_ap / maxAp) * 110).toFixed(1);

  const maxImp = Math.max(...(clf.top_importance || []).map((x) => x.importance_pct), 10);
  const impBars = (clf.top_importance || [])
    .slice(0, 6)
    .map((x, idx) => {
      const w = Math.min(100, Math.round((x.importance_pct / maxImp) * 100));
      return `<div class="bar-row"><span>${esc(x.feature)}</span><div class="bar-track"><div class="bar-fill${idx === 0 ? " warm" : ""}" style="width:${w}%"></div></div><strong class="mono">${x.importance_pct}%</strong></div>`;
    })
    .join("");

  const mvp = clf.measurement_vs_physiology;
  const mvpHtml = mvp && mvp.enabled
    ? `<div class="note-box"><strong>Medição vs Fisiologia (AP na confirmação):</strong> apenas presença de exames = <span class="mono">${mvp.ap_measurement_only}</span> vs apenas valores fisiológicos = <span class="mono">${mvp.ap_physiology_only}</span>.</div>`
    : `<div class="note-box">Sem variação relevante de ausências neste CSV para comparar presença de exames contra valores fisiológicos.</div>`;

  const rows = clf.models
    .map((m) => `
      <tr>
        <td><strong>${esc(m.name)}</strong></td>
        <td class="mono">${m.threshold}</td>
        <td class="mono">${m.precision}%</td>
        <td class="mono">${m.recall}%</td>
        <td class="mono">${m.specificity}%</td>
        <td class="mono">${m.f1}</td>
        <td class="mono">${m.auroc}</td>
        <td class="mono"><strong>${m.ap}</strong></td>
        <td class="mono">${m.transitions_total ? `${m.transitions_hit}/${m.transitions_total} (${m.transitions_pct}%)` : fmtNum(m.tp)}</td>
        <td class="mono">${fmtNum(m.fp)}</td>
      </tr>`)
    .join("");

  el.innerHTML = `
    <div class="block-head">
      <div>
        <span class="mono" style="font-size:12px; color:var(--muted);">Bloco 5 · ${esc(clf.mode_label)} · ${fmtNum(clf.n_conf)} registros na confirmação</span>
        <h3>Árvore de Decisão, Random Forest e Boosting</h3>
      </div>
      <span class="tag ok">Referência AP: ${clf.baseline_ap}</span>
    </div>

    <div class="grid-2" style="margin-bottom:16px;">
      <div class="chart-box">
        <strong style="display:block; font-size:13.5px; margin-bottom:8px;">Precisão Média (AP) e AUROC na confirmação</strong>
        <svg viewBox="0 0 500 205" aria-label="Métricas dos classificadores">
          <rect x="34" y="16" width="446" height="158" fill="#fffdf8" stroke="#d9ddd4" rx="4" />
          <text x="58" y="34" font-size="11.5" font-weight="600" fill="#193a40" font-family="IBM Plex Sans, sans-serif">AP (ref. ${clf.baseline_ap})</text>
          <text x="290" y="34" font-size="11.5" font-weight="600" fill="#193a40" font-family="IBM Plex Sans, sans-serif">AUROC</text>
          <line x1="50" y1="${baseY}" x2="246" y2="${baseY}" stroke="#193a40" stroke-dasharray="3 3" />
          <line x1="264" y1="26" x2="264" y2="168" stroke="#d9ddd4" />
          ${apBars}
          ${aucBars}
        </svg>
      </div>

      <div class="chart-box">
        <strong style="display:block; font-size:13.5px; margin-bottom:12px;">Principais famílias de variáveis no modelo</strong>
        ${impBars || '<span style="font-size:13px; color:var(--muted);">Importância indisponível neste ajuste.</span>'}
        ${mvpHtml}
      </div>
    </div>

    <div class="table-wrap" style="margin:0;">
      <table>
        <thead>
          <tr>
            <th>Classificador</th><th>Limiar</th><th>Precisão</th><th>Sensib.</th><th>Especif.</th><th>F1</th><th>AUROC</th><th>AP</th><th>${clf.transition_mode ? "Transições" : "VP"}</th><th>Falsos positivos</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  `;
}

function filterBlocks(target, btn) {
  document.querySelectorAll(".subnav-btn").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");
  ["audit", "profiles", "rules", "temporal", "classification"].forEach((id) => {
    const el = document.getElementById("block-" + id);
    el.classList.toggle("hidden", target !== "all" && target !== id);
  });
}

function loadStudyBaselineResults() {
  renderResults(BASELINE_STUDY_RESULT);
  switchView("results");
}

function exportResultJson() {
  if (!currentResult) return;
  const blob = new Blob([JSON.stringify(currentResult, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "resultado_sepse_uti.json";
  a.click();
  URL.revokeObjectURL(url);
}

function downloadTemplateCsv() {
  const sample = [
    "Patient_ID,ICULOS,HR,O2Sat,Temp,MAP,Resp,Lactate,Hgb,WBC,SepsisLabel",
    "P001,1,78,99,36.7,76,16,,12.4,8.2,0",
    "P001,2,84,98,,74,18,1.3,,,0",
    "P001,3,96,96,37.9,68,22,2.4,11.1,13.8,1",
    "P002,1,70,100,36.5,82,15,,13.2,7.1,0",
    "P002,2,72,99,,80,15,,,,0",
  ].join("\n");
  const blob = new Blob([sample], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "modelo_sepse_uti.csv";
  a.click();
  URL.revokeObjectURL(url);
}

function setupEvents() {
  const dz = document.getElementById("dropzone");
  const inp = document.getElementById("csv-file-input");

  dz.addEventListener("click", () => inp.click());
  dz.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inp.click();
    }
  });
  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  });
  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    if (e.dataTransfer.files[0]) handleLocalFile(e.dataTransfer.files[0]);
  });
  inp.addEventListener("change", (e) => {
    if (e.target.files[0]) handleLocalFile(e.target.files[0]);
  });

  ["map-id", "map-time", "map-target", "map-resp"].forEach((id) => {
    document.getElementById(id).addEventListener("change", updateModulesPreview);
  });

  document.getElementById("engine-select").addEventListener("change", (e) => {
    document.getElementById("api-url-wrap").style.display = e.target.value === "api" ? "block" : "none";
  });

  renderResults(BASELINE_STUDY_RESULT);

  const params = new URLSearchParams(window.location.search);
  const v = params.get("view");
  if (v && ["overview", "analyzer", "results"].includes(v)) {
    switchView(v);
  }
}

function handleLocalFile(file) {
  document.getElementById("btn-preset-physionet").classList.remove("selected");
  document.getElementById("btn-preset-uci").classList.remove("selected");
  const reader = new FileReader();
  reader.onload = () => {
    try {
      currentCsvText = String(reader.result || "");
      const meta = parseCsvPreview(currentCsvText);
      populateMappingUI(file.name, meta);
      setStatus(`Arquivo ${file.name} pronto. Confira as colunas mapeadas e clique em Executar.`);
    } catch (err) {
      setStatus(`Erro ao ler ${file.name}: ${err.message}`, true);
    }
  };
  reader.readAsText(file, "UTF-8");
}

document.addEventListener("DOMContentLoaded", setupEvents);
