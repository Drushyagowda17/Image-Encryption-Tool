const API = "http://localhost:5000/api";

const state = { file: null, method: "xor", mode: "encrypt", blob: null };

const $  = id => document.getElementById(id);
const el = {
  dropZone:     $("dropZone"),
  fileInput:    $("fileInput"),
  previewWrap:  $("previewWrap"),
  previewImg:   $("previewImg"),
  previewMeta:  $("previewMeta"),
  clearBtn:     $("clearBtn"),
  keyInput:     $("keyInput"),
  randomKeyBtn: $("randomKeyBtn"),
  processBtn:   $("processBtn"),
  btnLabel:     $("btnLabel"),
  spinner:      $("spinner"),
  outputPanel:  $("outputPanel"),
  outputImg:    $("outputImg"),
  infoTable:    $("infoTable"),
  downloadBtn:  $("downloadBtn"),
  useAsInputBtn:$("useAsInputBtn"),
  errorBar:     $("errorBar"),
  statusDot:    $("statusDot"),
};

async function ping() {
  try {
    const r = await fetch(`${API}/health`, { signal: AbortSignal.timeout(2500) });
    el.statusDot.className = r.ok ? "status-dot online" : "status-dot offline";
    el.statusDot.title = r.ok ? "API Online" : "API Error";
  } catch {
    el.statusDot.className = "status-dot offline";
    el.statusDot.title = "API Offline — run: python run.py";
  }
}

ping();
setInterval(ping, 8000);

function loadFile(file) {
  if (!file?.type.startsWith("image/")) { showErr("Only image files supported."); return; }
  if (file.size > 10 * 1024 * 1024)    { showErr("Max file size is 10MB."); return; }

  state.file = file;
  clearErr();

  el.previewImg.src = URL.createObjectURL(file);
  el.previewMeta.innerHTML =
    `<div><span>Name &nbsp;</span>${file.name}</div>` +
    `<div><span>Size &nbsp;</span>${(file.size/1024).toFixed(1)} KB</div>` +
    `<div><span>Type &nbsp;</span>${file.type}</div>`;

  el.dropZone.classList.add("hidden");
  el.previewWrap.classList.remove("hidden");
  el.outputPanel.classList.add("hidden");
  el.processBtn.disabled = false;
}

el.dropZone.addEventListener("click", () => el.fileInput.click());
el.fileInput.addEventListener("change", e => loadFile(e.target.files[0]));

el.dropZone.addEventListener("dragover",  e => { e.preventDefault(); el.dropZone.classList.add("drag-over"); });
el.dropZone.addEventListener("dragleave", ()  => el.dropZone.classList.remove("drag-over"));
el.dropZone.addEventListener("drop", e => {
  e.preventDefault();
  el.dropZone.classList.remove("drag-over");
  loadFile(e.dataTransfer.files[0]);
});

el.clearBtn.addEventListener("click", () => {
  state.file = null; state.blob = null;
  el.fileInput.value = "";
  el.dropZone.classList.remove("hidden");
  el.previewWrap.classList.add("hidden");
  el.outputPanel.classList.add("hidden");
  el.processBtn.disabled = true;
  clearErr();
});

document.querySelectorAll(".method-card").forEach(c => c.addEventListener("click", () => {
  document.querySelectorAll(".method-card").forEach(x => x.classList.remove("active"));
  c.classList.add("active");
  state.method = c.dataset.method;
}));

document.querySelectorAll(".mode-btn").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".mode-btn").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  state.mode = b.dataset.mode;
  el.btnLabel.textContent = state.mode === "encrypt" ? "Encrypt Image" : "Decrypt Image";
}));

el.randomKeyBtn.addEventListener("click", () => {
  el.keyInput.value = Math.floor(Math.random() * 9999999);
});

el.processBtn.addEventListener("click", async () => {
  if (!state.file) return;
  const key = parseInt(el.keyInput.value);
  if (isNaN(key)) { showErr("Enter a valid integer key."); return; }

  setLoading(true);
  clearErr();

  try {
    const form = new FormData();
    form.append("file",   state.file);
    form.append("key",    key);
    form.append("method", state.method);
    form.append("mode",   state.mode);

    const res  = await fetch(`${API}/process`, { method: "POST", body: form });
    const data = await res.json();

    if (!res.ok || !data.success) { showErr(data.error || "Processing failed."); return; }

    const bytes = Uint8Array.from(atob(data.image), c => c.charCodeAt(0));
    state.blob  = new Blob([bytes], { type: "image/png" });

    el.outputImg.src = URL.createObjectURL(state.blob);
    renderInfo(data.info);
    el.outputPanel.classList.remove("hidden");
    el.outputPanel.scrollIntoView({ behavior: "smooth" });

  } catch {
    showErr("Cannot reach API. Make sure you ran: python run.py");
  } finally {
    setLoading(false);
  }
});
el.downloadBtn.addEventListener("click", () => {
  if (!state.blob) return;
  const a = Object.assign(document.createElement("a"), {
    href:     URL.createObjectURL(state.blob),
    download: `cryptpix_${state.mode}_${state.method}_${Date.now()}.png`,
  });
  a.click();
});

el.useAsInputBtn.addEventListener("click", () => {
  if (!state.blob) return;
  loadFile(new File([state.blob], "cryptpix_output.png", { type: "image/png" }));
  el.outputPanel.classList.add("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
});

function setLoading(on) {
  el.processBtn.disabled = on;
  el.btnLabel.textContent = on
    ? (state.mode === "encrypt" ? "Encrypting…" : "Decrypting…")
    : (state.mode === "encrypt" ? "Encrypt Image" : "Decrypt Image");
  el.spinner.classList.toggle("hidden", !on);
}

function renderInfo(info) {
  const rows = [
    ["Method",     info.method],
    ["Mode",       info.mode.toUpperCase()],
    ["Key",        info.key],
    ["Dimensions", info.dimensions],
    ["Input",      `${info.original_size_kb} KB`],
    ["Output",     `${info.output_size_kb} KB`],
  ];
  el.infoTable.innerHTML = rows.map(([k, v]) =>
    `<div class="info-row"><span class="info-key">${k}</span><span class="info-val">${v}</span></div>`
  ).join("");
}

function showErr(msg) { el.errorBar.textContent = `ERROR — ${msg}`; el.errorBar.classList.remove("hidden"); }
function clearErr()   { el.errorBar.classList.add("hidden"); }
