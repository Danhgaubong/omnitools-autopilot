// OmniTools Autopilot — 6 Timeless Client-Side Utility Engines (EN + VI)
// Zero Server Cost • Zero External API Dependency • Works Forever

import { renderQrToCanvas } from "./qr-pure.js";

const I18N = {
  en: {
    dropImg: "Click or drag & drop images here (JPG, PNG, WebP)",
    targetKb: "Target Max Size (KB)",
    outFormat: "Output Format",
    compressBtn: "Process & Download Now",
    addPdfBtn: "Convert All Images to PDF",
    origSize: "Original Size",
    newSize: "Output Size",
    savedPct: "Saved",
    downloadReady: "Download File",
    copied: "Copied to clipboard!",
    copyBtn: "Copy Result",
    qrDownload: "Download QR PNG",
    calcBtn: "Calculate Now"
  },
  vi: {
    dropImg: "Bấm chọn hoặc kéo thả ảnh vào đây (JPG, PNG, WebP)",
    targetKb: "Dung lượng tối đa mong muốn (KB)",
    outFormat: "Định dạng xuất ra",
    compressBtn: "Xử Lý & Tải Xuống Ngay",
    addPdfBtn: "Gộp Tất Cả Ảnh Thành File PDF",
    origSize: "Dung lượng gốc",
    newSize: "Dung lượng mới",
    savedPct: "Đã giảm",
    downloadReady: "Tải File Kết Quả",
    copied: "Đã sao chép!",
    copyBtn: "Sao chép kết quả",
    qrDownload: "Tải Ảnh Mã QR (.PNG)",
    calcBtn: "Tính Toán Ngay"
  }
};

// ============================================================================
// 1. EXACT-KB BINARY SEARCH IMAGE COMPRESSOR & CONVERTER
// ============================================================================
async function compressImageToTargetKb(img, targetKb, mimeType) {
  const targetBytes = targetKb * 1024;
  const canvas = document.createElement("canvas");
  let w = img.naturalWidth || img.width;
  let h = img.naturalHeight || img.height;
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d");

  const draw = (cw, ch) => {
    canvas.width = cw;
    canvas.height = ch;
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, cw, ch);
    ctx.drawImage(img, 0, 0, cw, ch);
  };
  draw(w, h);

  const toBlobPromise = (q) =>
    new Promise((res) => canvas.toBlob((b) => res(b), mimeType, q));

  if (mimeType === "image/png") {
    let blob = await toBlobPromise(1);
    let scale = 0.9;
    while (blob.size > targetBytes && scale > 0.25) {
      draw(Math.round(w * scale), Math.round(h * scale));
      blob = await toBlobPromise(1);
      scale -= 0.12;
    }
    return blob;
  }

  // Binary search quality 0.12 .. 0.95, downscaling if needed
  let bestBlob = await toBlobPromise(0.92);
  if (bestBlob.size <= targetBytes) return bestBlob;

  for (let scale of [1.0, 0.82, 0.65, 0.5, 0.36]) {
    if (scale < 1.0) draw(Math.max(120, Math.round(w * scale)), Math.max(120, Math.round(h * scale)));
    let lo = 0.12;
    let hi = 0.92;
    for (let iter = 0; iter < 6; iter++) {
      const mid = (lo + hi) / 2;
      const candidate = await toBlobPromise(mid);
      if (candidate.size <= targetBytes) {
        bestBlob = candidate;
        lo = mid;
      } else {
        hi = mid;
      }
    }
    if (bestBlob.size <= targetBytes) return bestBlob;
  }
  return await toBlobPromise(0.12);
}

function mountImageEngine(root, cfg, t) {
  const defaultKb = cfg.targetKb || 200;
  const defaultMime = cfg.mime || "image/jpeg";
  root.innerHTML = `
    <div class="drop-area" id="imgDrop">
      <input type="file" id="imgInput" accept="image/*" style="display:none" />
      <div style="font-size:2rem;margin-bottom:6px">🖼️</div>
      <strong style="font-size:1.02rem">${t.dropImg}</strong>
    </div>
    <div class="controls-grid">
      <div class="field">
        <label>${t.targetKb}</label>
        <input type="number" id="targetKbInp" value="${defaultKb}" min="10" max="10240" />
      </div>
      <div class="field">
        <label>${t.outFormat}</label>
        <select id="mimeSel">
          <option value="image/jpeg" ${defaultMime === "image/jpeg" ? "selected" : ""}>JPG / JPEG</option>
          <option value="image/webp" ${defaultMime === "image/webp" ? "selected" : ""}>WebP</option>
          <option value="image/png" ${defaultMime === "image/png" ? "selected" : ""}>PNG</option>
        </select>
      </div>
    </div>
    <div id="imgResult" class="result-panel" style="display:none"></div>
  `;

  let currentFile = null;
  let currentImg = null;

  const runProcess = async () => {
    if (!currentImg || !currentFile) return;
    const kb = Math.max(10, Number(document.getElementById("targetKbInp").value) || 200);
    const mime = document.getElementById("mimeSel").value;
    const ext = mime === "image/webp" ? "webp" : mime === "image/png" ? "png" : "jpg";
    const outBlob = await compressImageToTargetKb(currentImg, kb, mime);
    const url = URL.createObjectURL(outBlob);
    const saved = Math.max(0, (1 - outBlob.size / currentFile.size) * 100).toFixed(1);
    const baseName = currentFile.name.replace(/\.[^.]+$/, "");

    const resEl = document.getElementById("imgResult");
    resEl.style.display = "block";
    resEl.innerHTML = `
      <div class="stat-cards">
        <div class="stat-card"><span>${t.origSize}</span><strong>${(currentFile.size / 1024).toFixed(1)} KB</strong></div>
        <div class="stat-card"><span>${t.newSize}</span><strong style="color:#34d399">${(outBlob.size / 1024).toFixed(1)} KB</strong></div>
        <div class="stat-card"><span>${t.savedPct}</span><strong>-${saved}%</strong></div>
      </div>
      <div style="margin-top:16px">
        <a class="btn" href="${url}" download="${baseName}-optimized.${ext}">⬇️ ${t.downloadReady} (.${ext.toUpperCase()})</a>
      </div>
    `;
  };

  const loadFile = (file) => {
    if (!file || !file.type.startsWith("image/")) return;
    currentFile = file;
    const reader = new FileReader();
    reader.onload = () => {
      const im = new Image();
      im.onload = () => {
        currentImg = im;
        runProcess();
      };
      im.src = reader.result;
    };
    reader.readAsDataURL(file);
  };

  const drop = document.getElementById("imgDrop");
  const inp = document.getElementById("imgInput");
  drop.addEventListener("click", () => inp.click());
  drop.addEventListener("dragover", (e) => e.preventDefault());
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    loadFile(e.dataTransfer.files[0]);
  });
  inp.addEventListener("change", (e) => loadFile(e.target.files[0]));
  document.getElementById("targetKbInp").addEventListener("change", runProcess);
  document.getElementById("mimeSel").addEventListener("change", runProcess);
}

// ============================================================================
// 2. PURE BINARY IMAGES-TO-PDF ISO-32000 GENERATOR (ZERO DEPENDENCIES)
// ============================================================================
function buildPdfFromJpegs(pages) {
  // pages: Array<{ width, height, jpegBytes: Uint8Array }>
  const enc = new TextEncoder();
  const chunks = [];
  const offsets = [0];
  let byteLen = 0;

  const pushStr = (s) => {
    const b = enc.encode(s);
    chunks.push(b);
    byteLen += b.length;
  };
  const pushBytes = (b) => {
    chunks.push(b);
    byteLen += b.length;
  };
  const startObj = (id) => {
    offsets[id] = byteLen;
    pushStr(`${id} 0 obj\n`);
  };

  pushStr("%PDF-1.4\n%\xFF\xFF\xFF\xFF\n");
  startObj(1);
  pushStr("<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");

  const pageObjIds = pages.map((_, idx) => 3 + idx * 3);
  startObj(2);
  pushStr(`<< /Type /Pages /Kids [${pageObjIds.map((id) => `${id} 0 R`).join(" ")}] /Count ${pages.length} >>\nendobj\n`);

  pages.forEach((p, idx) => {
    const pageId = 3 + idx * 3;
    const imgId = pageId + 1;
    const contentId = pageId + 2;

    // Fit onto A4 portrait 595 x 842 pt with 24pt margin
    const maxW = 547;
    const maxH = 794;
    const scale = Math.min(maxW / p.width, maxH / p.height);
    const dw = (p.width * scale).toFixed(2);
    const dh = (p.height * scale).toFixed(2);
    const dx = ((595 - p.width * scale) / 2).toFixed(2);
    const dy = ((842 - p.height * scale) / 2).toFixed(2);

    startObj(pageId);
    pushStr(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /Im0 ${imgId} 0 R >> >> /Contents ${contentId} 0 R >>\nendobj\n`);

    startObj(imgId);
    pushStr(`<< /Type /XObject /Subtype /Image /Width ${p.width} /Height ${p.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${p.jpegBytes.length} >>\nstream\n`);
    pushBytes(p.jpegBytes);
    pushStr("\nendstream\nendobj\n");

    const drawCmd = `q ${dw} 0 0 ${dh} ${dx} ${dy} cm /Im0 Do Q\n`;
    startObj(contentId);
    pushStr(`<< /Length ${drawCmd.length} >>\nstream\n${drawCmd}endstream\nendobj\n`);
  });

  const xrefOffset = byteLen;
  const totalObjs = offsets.length;
  pushStr(`xref\n0 ${totalObjs}\n0000000000 65535 f \n`);
  for (let i = 1; i < totalObjs; i++) {
    pushStr(`${String(offsets[i]).padStart(10, "0")} 00000 n \n`);
  }
  pushStr(`trailer\n<< /Size ${totalObjs} /Root 1 0 R >>\nstartxref\n${xrefOffset}\n%%EOF`);

  return new Blob(chunks, { type: "application/pdf" });
}

function mountPdfEngine(root, _cfg, t) {
  root.innerHTML = `
    <div class="drop-area" id="pdfDrop">
      <input type="file" id="pdfInput" accept="image/*" multiple style="display:none" />
      <div style="font-size:2rem;margin-bottom:6px">📄</div>
      <strong style="font-size:1.02rem">${t.dropImg}</strong>
    </div>
    <div id="pdfStatus" class="result-panel" style="display:none"></div>
  `;

  const handleFiles = async (fileList) => {
    const files = Array.from(fileList || []).filter((f) => f.type.startsWith("image/"));
    if (!files.length) return;
    const pages = [];

    for (const f of files) {
      const dataUrl = await new Promise((r) => {
        const fr = new FileReader();
        fr.onload = () => r(fr.result);
        fr.readAsDataURL(f);
      });
      const img = await new Promise((r) => {
        const im = new Image();
        im.onload = () => r(im);
        im.src = dataUrl;
      });
      const c = document.createElement("canvas");
      const maxDim = 1800;
      const sc = Math.min(1, maxDim / Math.max(img.width, img.height));
      c.width = Math.round(img.width * sc);
      c.height = Math.round(img.height * sc);
      const ctx = c.getContext("2d");
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.drawImage(img, 0, 0, c.width, c.height);
      const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.88));
      pages.push({
        width: c.width,
        height: c.height,
        jpegBytes: new Uint8Array(await blob.arrayBuffer())
      });
    }

    const pdfBlob = buildPdfFromJpegs(pages);
    const url = URL.createObjectURL(pdfBlob);
    const st = document.getElementById("pdfStatus");
    st.style.display = "block";
    st.innerHTML = `
      <p style="margin-bottom:12px">✓ PDF (${pages.length} pages • ${(pdfBlob.size / 1024).toFixed(1)} KB)</p>
      <a class="btn" href="${url}" download="omnitools-document-${pages.length}p.pdf">⬇️ ${t.downloadReady} (.PDF)</a>
    `;
  };

  const drop = document.getElementById("pdfDrop");
  const inp = document.getElementById("pdfInput");
  drop.addEventListener("click", () => inp.click());
  drop.addEventListener("dragover", (e) => e.preventDefault());
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    handleFiles(e.dataTransfer.files);
  });
  inp.addEventListener("change", (e) => handleFiles(e.target.files));
}

// ============================================================================
// 3. PURE OFFLINE QR CODE GENERATOR (URL / WIFI / TEXT / VCARD)
// ============================================================================
function mountQrEngine(root, cfg, t, lang) {
  const isWifi = cfg.mode === "wifi";
  root.innerHTML = isWifi
    ? `
      <div class="controls-grid">
        <div class="field"><label>WiFi Name (SSID)</label><input id="qrSsid" value="MyCoffeeShop_5G" /></div>
        <div class="field"><label>Password</label><input id="qrPass" value="welcome2027" /></div>
        <div class="field"><label>Security</label><select id="qrEnc"><option value="WPA">WPA/WPA2/WPA3</option><option value="WEP">WEP</option><option value="nopass">Open (No Password)</option></select></div>
      </div>
      <div class="result-panel" style="text-align:center">
        <canvas id="qrCanvas" style="border-radius:10px;max-width:260px"></canvas>
        <div style="margin-top:14px"><button class="btn" id="dlQrBtn">⬇️ ${t.qrDownload}</button></div>
      </div>
    `
    : `
      <div class="field">
        <label>${lang === "vi" ? "Nhập đường link URL, Văn bản, Số điện thoại hoặc Email" : "Enter Website URL, Text, Phone or Email"}</label>
        <input id="qrText" value="${cfg.defaultText || "https://example.com"}" />
      </div>
      <div class="result-panel" style="text-align:center">
        <canvas id="qrCanvas" style="border-radius:10px;max-width:260px"></canvas>
        <div style="margin-top:14px"><button class="btn" id="dlQrBtn">⬇️ ${t.qrDownload}</button></div>
      </div>
    `;

  const update = () => {
    const payload = isWifi
      ? `WIFI:T:${document.getElementById("qrEnc").value};S:${document.getElementById("qrSsid").value};P:${document.getElementById("qrPass").value};;`
      : document.getElementById("qrText").value || "https://example.com";
    try {
      renderQrToCanvas(document.getElementById("qrCanvas"), payload.slice(0, 220), 300);
    } catch {
      // ignore overflow
    }
  };

  root.querySelectorAll("input, select").forEach((el) => el.addEventListener("input", update));
  document.getElementById("dlQrBtn").addEventListener("click", () => {
    const u = document.getElementById("qrCanvas").toDataURL("image/png");
    const a = document.createElement("a");
    a.href = u;
    a.download = "qrcode-omnitools.png";
    a.click();
  });
  update();
}

// ============================================================================
// 4. EVERGREEN FINANCIAL & MATH CALCULATOR ENGINE
// ============================================================================
function mountFinanceEngine(root, cfg, _t, lang) {
  const mode = cfg.mode || "compound";
  const fmt = (n) => Math.round(n).toLocaleString(lang === "vi" ? "vi-VN" : "en-US");

  if (mode === "loan") {
    root.innerHTML = `
      <div class="controls-grid">
        <div class="field"><label>${lang === "vi" ? "Số tiền vay" : "Loan Principal"}</label><input type="number" id="fPrin" value="${lang === "vi" ? 500000000 : 50000}" /></div>
        <div class="field"><label>${lang === "vi" ? "Lãi suất năm (%)" : "Annual Interest Rate (%)"}</label><input type="number" id="fRate" value="8.5" step="0.1" /></div>
        <div class="field"><label>${lang === "vi" ? "Thời hạn vay (Tháng)" : "Loan Term (Months)"}</label><input type="number" id="fMonths" value="60" /></div>
      </div>
      <div class="result-panel" id="finOut"></div>
    `;
    const calc = () => {
      const P = Math.max(0, Number(document.getElementById("fPrin").value) || 0);
      const r = Math.max(0, Number(document.getElementById("fRate").value) || 0) / 100 / 12;
      const n = Math.max(1, Number(document.getElementById("fMonths").value) || 1);
      const monthly = r === 0 ? P / n : (P * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1);
      const totalPay = monthly * n;
      const totalInt = totalPay - P;
      document.getElementById("finOut").innerHTML = `
        <div class="stat-cards">
          <div class="stat-card"><span>${lang === "vi" ? "Trả góp mỗi tháng" : "Monthly Payment"}</span><strong>${fmt(monthly)}</strong></div>
          <div class="stat-card"><span>${lang === "vi" ? "Tổng tiền lãi" : "Total Interest"}</span><strong style="color:#f59e0b">${fmt(totalInt)}</strong></div>
          <div class="stat-card"><span>${lang === "vi" ? "Tổng gốc + lãi" : "Total Repayment"}</span><strong>${fmt(totalPay)}</strong></div>
        </div>
      `;
    };
    root.querySelectorAll("input").forEach((i) => i.addEventListener("input", calc));
    calc();
    return;
  }

  if (mode === "percentage" || mode === "vat") {
    const defPct = cfg.defaultPct || (mode === "vat" ? 10 : 20);
    root.innerHTML = `
      <div class="controls-grid">
        <div class="field"><label>${lang === "vi" ? "Số tiền / Giá trị gốc" : "Base Amount / Value"}</label><input type="number" id="fBase" value="${lang === "vi" ? 1000000 : 250}" /></div>
        <div class="field"><label>${lang === "vi" ? "Tỷ lệ phần trăm (%)" : "Percentage (%)"}</label><input type="number" id="fPct" value="${defPct}" step="0.5" /></div>
      </div>
      <div class="result-panel" id="finOut"></div>
    `;
    const calc = () => {
      const b = Number(document.getElementById("fBase").value) || 0;
      const p = Number(document.getElementById("fPct").value) || 0;
      const delta = (b * p) / 100;
      document.getElementById("finOut").innerHTML = `
        <div class="stat-cards">
          <div class="stat-card"><span>${p}% ${lang === "vi" ? "của số gốc" : "of Base"}</span><strong>${fmt(delta)}</strong></div>
          <div class="stat-card"><span>${lang === "vi" ? "Sau khi CỘNG (+)" : "After Adding (+)"}</span><strong style="color:#34d399">${fmt(b + delta)}</strong></div>
          <div class="stat-card"><span>${lang === "vi" ? "Sau khi GIẢM (-)" : "After Discount (-)"}</span><strong style="color:#f59e0b">${fmt(b - delta)}</strong></div>
        </div>
      `;
    };
    root.querySelectorAll("input").forEach((i) => i.addEventListener("input", calc));
    calc();
    return;
  }

  // Compound Interest Default
  root.innerHTML = `
    <div class="controls-grid">
      <div class="field"><label>${lang === "vi" ? "Vốn ban đầu" : "Initial Investment"}</label><input type="number" id="cInit" value="${lang === "vi" ? 50000000 : 5000}" /></div>
      <div class="field"><label>${lang === "vi" ? "Góp thêm mỗi tháng" : "Monthly Contribution"}</label><input type="number" id="cMonth" value="${lang === "vi" ? 5000000 : 500}" /></div>
      <div class="field"><label>${lang === "vi" ? "Lãi suất năm (%)" : "Annual Return (%)"}</label><input type="number" id="cRate" value="10" step="0.5" /></div>
      <div class="field"><label>${lang === "vi" ? "Số năm tích lũy" : "Years"}</label><input type="number" id="cYears" value="${cfg.years || 10}" /></div>
    </div>
    <div class="result-panel" id="finOut"></div>
  `;
  const calc = () => {
    const init = Number(document.getElementById("cInit").value) || 0;
    const pm = Number(document.getElementById("cMonth").value) || 0;
    const r = (Number(document.getElementById("cRate").value) || 0) / 100 / 12;
    const months = Math.max(1, (Number(document.getElementById("cYears").value) || 1) * 12);
    let balance = init;
    for (let m = 0; m < months; m++) balance = balance * (1 + r) + pm;
    const principal = init + pm * months;
    document.getElementById("finOut").innerHTML = `
      <div class="stat-cards">
        <div class="stat-card"><span>${lang === "vi" ? "Tổng vốn tự đóng" : "Total Principal"}</span><strong>${fmt(principal)}</strong></div>
        <div class="stat-card"><span>${lang === "vi" ? "Tiền lãi kép sinh ra" : "Compound Interest Earned"}</span><strong style="color:#34d399">+${fmt(balance - principal)}</strong></div>
        <div class="stat-card"><span>${lang === "vi" ? "Tổng tài sản nhận về" : "Final Balance"}</span><strong>${fmt(balance)}</strong></div>
      </div>
    `;
  };
  root.querySelectorAll("input").forEach((i) => i.addEventListener("input", calc));
  calc();
}

// ============================================================================
// 5. TEXT & CONTENT ANALYZER / TRANSFORMER
// ============================================================================
function mountTextEngine(root, cfg, t, lang) {
  root.innerHTML = `
    <textarea id="txtIn" rows="7" placeholder="${lang === "vi" ? "Dán hoặc gõ văn bản của bạn vào đây..." : "Type or paste your text here..."}"></textarea>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
      <button class="btn btn-secondary" data-act="upper">UPPERCASE</button>
      <button class="btn btn-secondary" data-act="lower">lowercase</button>
      <button class="btn btn-secondary" data-act="slug">url-slug</button>
      <button class="btn btn-secondary" data-act="dedup">${lang === "vi" ? "Xoá dòng trùng" : "Remove Duplicate Lines"}</button>
      <button class="btn" id="copyTxtBtn">📋 ${t.copyBtn}</button>
    </div>
    <div class="stat-cards" id="txtStats"></div>
  `;

  const ta = document.getElementById("txtIn");
  const update = () => {
    const val = ta.value;
    const words = val.trim() ? val.trim().split(/\s+/).length : 0;
    const chars = val.length;
    const lines = val ? val.split(/\r?\n/).length : 0;
    const mins = Math.max(1, Math.ceil(words / 200));
    document.getElementById("txtStats").innerHTML = `
      <div class="stat-card"><span>${lang === "vi" ? "Số từ" : "Words"}</span><strong>${words}</strong></div>
      <div class="stat-card"><span>${lang === "vi" ? "Ký tự" : "Characters"}</span><strong>${chars}</strong></div>
      <div class="stat-card"><span>${lang === "vi" ? "Số dòng" : "Lines"}</span><strong>${lines}</strong></div>
      <div class="stat-card"><span>${lang === "vi" ? "Thời gian đọc" : "Reading Time"}</span><strong>~${mins} min</strong></div>
    `;
  };

  root.querySelectorAll("button[data-act]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const act = btn.dataset.act;
      if (act === "upper") ta.value = ta.value.toUpperCase();
      if (act === "lower") ta.value = ta.value.toLowerCase();
      if (act === "slug") {
        ta.value = ta.value
          .normalize("NFD")
          .replace(/[\u0300-\u036f]/g, "")
          .toLowerCase()
          .replace(/[^a-z0-9]+/g, "-")
          .replace(/^-|-$/g, "");
      }
      if (act === "dedup") {
        ta.value = [...new Set(ta.value.split(/\r?\n/))].join("\n");
      }
      update();
    });
  });

  document.getElementById("copyTxtBtn").addEventListener("click", () => {
    navigator.clipboard.writeText(ta.value);
  });

  if (cfg.defaultTransform) {
    ta.value = lang === "vi" ? "Công cụ xử lý văn bản trực tuyến miễn phí bảo mật 100%" : "Instant privacy-first online text utility tool";
  }
  ta.addEventListener("input", update);
  update();
}

// ============================================================================
// 6. DEVELOPER, SECURITY & DATA CONVERTER ENGINE
// ============================================================================
function mountDevEngine(root, cfg, t, lang) {
  const mode = cfg.mode || "password";

  if (mode === "password" || mode === "uuid") {
    const isUuid = mode === "uuid";
    root.innerHTML = `
      <div class="controls-grid">
        <div class="field">
          <label>${isUuid ? (lang === "vi" ? "Số lượng mã UUID v4" : "UUID Count") : (lang === "vi" ? "Độ dài mật khẩu" : "Password Length")}</label>
          <input type="number" id="genLen" value="${cfg.length || (isUuid ? 10 : 20)}" min="4" max="64" />
        </div>
      </div>
      <button class="btn" id="regenBtn">⚡ ${lang === "vi" ? "Tạo Mới Ngẫu Nhiên Chuẩn Mã Hóa" : "Generate Cryptographically Secure"}</button>
      <button class="btn btn-secondary" id="copyGenBtn" style="margin-left:8px">📋 ${t.copyBtn}</button>
      <div class="result-panel"><pre id="genOut" style="white-space:pre-wrap;word-break:break-all;font-family:monospace;font-size:1.05rem;color:#34d399"></pre></div>
    `;
    const run = () => {
      const n = Math.min(64, Math.max(4, Number(document.getElementById("genLen").value) || 16));
      if (isUuid) {
        const list = Array.from({ length: n }, () => crypto.randomUUID());
        document.getElementById("genOut").textContent = list.join("\n");
      } else {
        const chars = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789!@#$%^&*()-_=+";
        const buf = new Uint32Array(n);
        crypto.getRandomValues(buf);
        document.getElementById("genOut").textContent = Array.from(buf, (x) => chars[x % chars.length]).join("");
      }
    };
    document.getElementById("regenBtn").addEventListener("click", run);
    document.getElementById("genLen").addEventListener("input", run);
    document.getElementById("copyGenBtn").addEventListener("click", () => {
      navigator.clipboard.writeText(document.getElementById("genOut").textContent);
    });
    run();
    return;
  }

  // JSON / Base64 / CSV-JSON
  const sample =
    mode === "csv"
      ? "name,role,salary\nAlice,Engineer,95000\nBob,Designer,82000"
      : mode === "base64"
      ? "OmniTools 100% Privacy-First Browser Engine"
      : '{"project":"OmniTools","cost":0,"timeless":true}';

  root.innerHTML = `
    <textarea id="devIn" rows="6">${sample}</textarea>
    <div style="display:flex;gap:8px;margin:12px 0;flex-wrap:wrap">
      <button class="btn" id="runDevBtn">⚡ ${lang === "vi" ? "Chuyển Đổi / Định Dạng" : "Transform / Format"}</button>
      <button class="btn btn-secondary" id="copyDevBtn">📋 ${t.copyBtn}</button>
    </div>
    <textarea id="devOut" rows="7" readonly style="font-family:monospace;color:#38bdf8"></textarea>
  `;

  const transform = () => {
    const raw = document.getElementById("devIn").value;
    const out = document.getElementById("devOut");
    try {
      if (mode === "base64") {
        out.value = btoa(unescape(encodeURIComponent(raw)));
      } else if (mode === "base64-decode") {
        out.value = decodeURIComponent(escape(atob(raw.trim())));
      } else if (mode === "csv") {
        const lines = raw.trim().split(/\r?\n/);
        const headers = lines[0].split(",").map((h) => h.trim());
        const arr = lines.slice(1).map((line) => {
          const vals = line.split(",");
          return Object.fromEntries(headers.map((h, i) => [h, (vals[i] || "").trim()]));
        });
        out.value = JSON.stringify(arr, null, 2);
      } else {
        out.value = JSON.stringify(JSON.parse(raw), null, 2);
      }
    } catch (e) {
      out.value = "Error: " + e.message;
    }
  };
  document.getElementById("runDevBtn").addEventListener("click", transform);
  document.getElementById("devIn").addEventListener("input", transform);
  document.getElementById("copyDevBtn").addEventListener("click", () => {
    navigator.clipboard.writeText(document.getElementById("devOut").value);
  });
  transform();
}

// ============================================================================
// BOOTSTRAPPER
// ============================================================================
document.addEventListener("DOMContentLoaded", () => {
  const root = document.getElementById("toolMount");
  if (!root) return;
  const cfg = window.TOOL_CONFIG || { engine: "image-compress" };
  const lang = document.documentElement.lang === "vi" ? "vi" : "en";
  const t = I18N[lang];

  if (cfg.engine === "image-compress") mountImageEngine(root, cfg, t, lang);
  else if (cfg.engine === "image-to-pdf") mountPdfEngine(root, cfg, t, lang);
  else if (cfg.engine === "qr-generator") mountQrEngine(root, cfg, t, lang);
  else if (cfg.engine === "finance-calc") mountFinanceEngine(root, cfg, t, lang);
  else if (cfg.engine === "text-analyzer") mountTextEngine(root, cfg, t, lang);
  else mountDevEngine(root, cfg, t, lang);
});
