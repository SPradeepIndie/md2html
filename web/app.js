// Author: Sanjaya Pradeep | Client script for md2html Studio web interface
const mdInput = document.getElementById("md-input");
const filenameLabel = document.getElementById("filename-label");
const previewFrame = document.getElementById("preview-frame");
const htmlOutput = document.getElementById("html-output");
const tokensBody = document.getElementById("tokens-body");
const astOutput = document.getElementById("ast-output");
const diagOutput = document.getElementById("diag-output");
const statTokens = document.getElementById("stat-tokens");
const statBlocks = document.getElementById("stat-blocks");
const statWarnings = document.getElementById("stat-warnings");
const statEngine = document.getElementById("stat-engine");

let currentFileName = "demo.md";
let latestHtml = "";
let debounceTimer = null;

function setActiveTab(name) {
  document.querySelectorAll(".tab").forEach((btn) => {
    const active = btn.dataset.tab === name;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-selected", String(active));
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("active", panel.id === `panel-${name}`);
  });
}

document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => setActiveTab(btn.dataset.tab));
});

function renderTokens(tokens) {
  tokensBody.textContent = "";
  tokens.forEach((tok, idx) => {
    const tr = document.createElement("tr");
    const valStr = typeof tok.value === "string" ? JSON.stringify(tok.value) : JSON.stringify(tok.value);
    const cells = [
      String(idx + 1),
      `${tok.line}:${tok.column}`,
      tok.type,
      valStr,
    ];
    cells.forEach((txt, colIdx) => {
      const td = document.createElement("td");
      td.textContent = txt;
      if (colIdx >= 1) td.className = "mono";
      tr.appendChild(td);
    });
    tokensBody.appendChild(tr);
  });
}

function renderDiagnostics(warnings) {
  diagOutput.textContent = "";
  if (!warnings.length) {
    const ok = document.createElement("div");
    ok.className = "diag-ok";
    ok.textContent = "No lexer, parser, or code-generation warnings.";
    diagOutput.appendChild(ok);
    return;
  }
  warnings.forEach((w) => {
    const div = document.createElement("div");
    div.className = "diag-item";
    const loc = w.line ? `Line ${w.line}, Col ${w.column}` : "Document";
    const strong = document.createElement("strong");
    strong.textContent = `[${w.stage}] ${loc}: `;
    div.appendChild(strong);
    div.appendChild(document.createTextNode(w.message));
    diagOutput.appendChild(div);
  });
}

async function convertNow() {
  statEngine.textContent = "Compiling…";
  statEngine.className = "ok";
  try {
    const title = currentFileName.replace(/\.(md|markdown|txt)$/i, "") || "Markdown Document";
    const res = await fetch("/api/convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ markdown: mdInput.value, title }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Conversion failed");

    latestHtml = data.html;
    previewFrame.srcdoc = data.html;
    htmlOutput.textContent = data.html;
    astOutput.textContent = data.astTree;
    renderTokens(data.tokens);
    renderDiagnostics(data.warnings);

    statTokens.textContent = `${data.stats.tokenCount} tokens`;
    statBlocks.textContent = `${data.stats.blockCount} blocks`;
    statWarnings.textContent = `${data.stats.warningCount} warning${data.stats.warningCount === 1 ? "" : "s"}`;
    statEngine.textContent = "PLY synced";
    statEngine.className = "ok";
  } catch (err) {
    statEngine.textContent = err.message;
    statEngine.className = "err";
  }
}

mdInput.addEventListener("input", () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(convertNow, 180);
});

async function loadSample(endpoint) {
  const res = await fetch(endpoint);
  const data = await res.json();
  currentFileName = data.name;
  filenameLabel.textContent = currentFileName;
  mdInput.value = data.markdown;
  await convertNow();
}

document.getElementById("btn-demo").addEventListener("click", () => {
  loadSample("/api/samples/demo");
  setActiveTab("preview");
});

document.getElementById("btn-warn").addEventListener("click", () => {
  loadSample("/api/samples/warnings");
  setActiveTab("diagnostics");
});

document.getElementById("file-input").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  currentFileName = file.name;
  filenameLabel.textContent = currentFileName;
  mdInput.value = await file.text();
  await convertNow();
  e.target.value = "";
});

document.getElementById("btn-copy").addEventListener("click", async () => {
  if (!latestHtml) return;
  await navigator.clipboard.writeText(latestHtml);
  statEngine.textContent = "HTML copied";
  setTimeout(() => { statEngine.textContent = "PLY synced"; }, 1400);
});

document.getElementById("btn-download").addEventListener("click", () => {
  if (!latestHtml) return;
  const outName = currentFileName.replace(/\.(md|markdown|txt)$/i, "") + ".html";
  const blob = new Blob([latestHtml], { type: "text/html;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = outName;
  a.click();
  URL.revokeObjectURL(url);
});

loadSample("/api/samples/demo");
