// Pure Zero-Dependency ISO/IEC 18004 QR Code Matrix Generator (Versions 1-10, Byte Mode, ECC Level L)
// 100% Offline, Timeless — Works forever without any external QR API!

const EXP = new Uint8Array(512);
const LOG = new Uint8Array(256);
(() => {
  let x = 1;
  for (let i = 0; i < 255; i++) {
    EXP[i] = x;
    LOG[x] = i;
    x <<= 1;
    if (x & 0x100) x ^= 0x11d;
  }
  for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
})();

function gfMul(a, b) {
  return a === 0 || b === 0 ? 0 : EXP[LOG[a] + LOG[b]];
}

function rsGeneratorPoly(degree) {
  let poly = new Uint8Array([1]);
  for (let i = 0; i < degree; i++) {
    const next = new Uint8Array(poly.length + 1);
    const root = EXP[i];
    for (let j = 0; j < poly.length; j++) {
      next[j] ^= poly[j];
      next[j + 1] ^= gfMul(poly[j], root);
    }
    poly = next;
  }
  return poly;
}

function rsEncode(data, ecLen) {
  const gen = rsGeneratorPoly(ecLen);
  const rem = new Uint8Array(ecLen);
  for (let i = 0; i < data.length; i++) {
    const factor = data[i] ^ rem[0];
    rem.copyWithin(0, 1);
    rem[ecLen - 1] = 0;
    for (let j = 0; j < ecLen; j++) {
      rem[j] ^= gfMul(gen[j + 1], factor);
    }
  }
  return rem;
}

// ECC Level L parameters for Versions 1..10: [totalDataCodewords, ecCodewordsPerBlock, numBlocks1, dataPerBlock1, numBlocks2, dataPerBlock2, alignCenters]
const V_PARAMS = [
  null,
  [19, 7, 1, 19, 0, 0, []],
  [34, 10, 1, 34, 0, 0, [6, 18]],
  [55, 15, 1, 55, 0, 0, [6, 22]],
  [80, 20, 1, 80, 0, 0, [6, 26]],
  [108, 26, 1, 108, 0, 0, [6, 30]],
  [136, 18, 2, 68, 0, 0, [6, 34]],
  [156, 20, 2, 78, 0, 0, [6, 22, 38]],
  [194, 24, 2, 97, 0, 0, [6, 24, 42]],
  [232, 30, 2, 116, 0, 0, [6, 26, 46]],
  [274, 18, 2, 68, 2, 69, [6, 28, 50]]
];

export function encodeQrMatrix(text) {
  const bytes = new TextEncoder().encode(text);
  let ver = 1;
  while (ver <= 10) {
    const cap = V_PARAMS[ver][0] - (ver <= 9 ? 2 : 3);
    if (bytes.length <= cap) break;
    ver++;
  }
  if (ver > 10) throw new Error("Text too long for QR v1-10");

  const [totalData, ecLen, nb1, db1, nb2, db2, align] = V_PARAMS[ver];
  const bits = [];
  const pushBits = (val, len) => {
    for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1);
  };

  pushBits(0b0100, 4); // Byte mode
  pushBits(bytes.length, ver <= 9 ? 8 : 16);
  for (const b of bytes) pushBits(b, 8);

  const maxBits = totalData * 8;
  for (let i = 0; i < 4 && bits.length < maxBits; i++) bits.push(0);
  while (bits.length % 8 !== 0) bits.push(0);

  const dataCw = new Uint8Array(totalData);
  for (let i = 0; i < bits.length / 8; i++) {
    let v = 0;
    for (let j = 0; j < 8; j++) v = (v << 1) | bits[i * 8 + j];
    dataCw[i] = v;
  }
  let padIdx = bits.length / 8;
  let toggle = true;
  while (padIdx < totalData) {
    dataCw[padIdx++] = toggle ? 0xec : 0x11;
    toggle = !toggle;
  }

  // Split blocks & compute RS EC
  const dBlocks = [];
  const eBlocks = [];
  let ptr = 0;
  for (let i = 0; i < nb1; i++) {
    const blk = dataCw.slice(ptr, ptr + db1);
    ptr += db1;
    dBlocks.push(blk);
    eBlocks.push(rsEncode(blk, ecLen));
  }
  for (let i = 0; i < nb2; i++) {
    const blk = dataCw.slice(ptr, ptr + db2);
    ptr += db2;
    dBlocks.push(blk);
    eBlocks.push(rsEncode(blk, ecLen));
  }

  const finalCw = [];
  const maxDb = Math.max(db1, db2);
  for (let i = 0; i < maxDb; i++) {
    for (const b of dBlocks) if (i < b.length) finalCw.push(b[i]);
  }
  for (let i = 0; i < ecLen; i++) {
    for (const b of eBlocks) finalCw.push(b[i]);
  }

  const size = ver * 4 + 17;
  const mat = Array.from({ length: size }, () => new Int8Array(size));
  const isFunc = Array.from({ length: size }, () => new Uint8Array(size));

  const setFunc = (r, c, val) => {
    if (r >= 0 && r < size && c >= 0 && c < size) {
      mat[r][c] = val ? 1 : 0;
      isFunc[r][c] = 1;
    }
  };

  const drawFinder = (r, c) => {
    for (let dy = -1; dy <= 7; dy++) {
      for (let dx = -1; dx <= 7; dx++) {
        const inOuter = dx >= 0 && dx <= 6 && dy >= 0 && dy <= 6;
        const onBorder = dx === 0 || dx === 6 || dy === 0 || dy === 6;
        const inCore = dx >= 2 && dx <= 4 && dy >= 2 && dy <= 4;
        setFunc(r + dy, c + dx, inOuter && (onBorder || inCore));
      }
    }
  };

  drawFinder(0, 0);
  drawFinder(0, size - 7);
  drawFinder(size - 7, 0);

  for (let i = 8; i < size - 8; i++) {
    setFunc(6, i, i % 2 === 0);
    setFunc(i, 6, i % 2 === 0);
  }

  for (let ay of align) {
    for (let ax of align) {
      if ((ax === 6 && ay === 6) || (ax === 6 && ay === size - 7) || (ay === 6 && ax === size - 7)) continue;
      for (let dy = -2; dy <= 2; dy++) {
        for (let dx = -2; dx <= 2; dx++) {
          setFunc(ay + dy, ax + dx, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
        }
      }
    }
  }

  // Reserve format info & dark module
  for (let i = 0; i <= 8; i++) {
    if (i !== 6) {
      if (!isFunc[8][i]) setFunc(8, i, 0);
      if (!isFunc[i][8]) setFunc(i, 8, 0);
    }
    if (i < 8) {
      if (!isFunc[8][size - 1 - i]) setFunc(8, size - 1 - i, 0);
      if (!isFunc[size - 1 - i][8]) setFunc(size - 1 - i, 8, 0);
    }
  }
  setFunc(size - 8, 8, 1);

  // Version info for ver >= 7
  if (ver >= 7) {
    let rem = ver;
    for (let i = 0; i < 12; i++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1f25);
    const vBits = (ver << 12) | rem;
    for (let i = 0; i < 18; i++) {
      const bit = (vBits >>> i) & 1;
      const a = size - 11 + (i % 3);
      const b = Math.floor(i / 3);
      setFunc(b, a, bit);
      setFunc(a, b, bit);
    }
  }

  // Place data bits zigzag
  const stream = [];
  for (const cw of finalCw) {
    for (let i = 7; i >= 0; i--) stream.push((cw >>> i) & 1);
  }
  let bitIdx = 0;
  for (let right = size - 1; right >= 1; right -= 2) {
    if (right === 6) right = 5;
    for (let vert = 0; vert < size; vert++) {
      for (let j = 0; j < 2; j++) {
        const c = right - j;
        const upward = ((right + 1) & 2) === 0;
        const r = upward ? size - 1 - vert : vert;
        if (!isFunc[r][c]) {
          const bit = bitIdx < stream.length ? stream[bitIdx++] : 0;
          // Apply Mask 0: (r + c) % 2 === 0
          mat[r][c] = bit ^ ((r + c) % 2 === 0 ? 1 : 0);
        }
      }
    }
  }

  // Format bits for ECC Level L (01) + Mask 0 (000) -> data = 0b01000
  let fData = 0b01000;
  let fRem = fData;
  for (let i = 0; i < 10; i++) fRem = (fRem << 1) ^ ((fRem >>> 9) * 0x537);
  const formatBits = ((fData << 10) | fRem) ^ 0x5412;

  for (let i = 0; i <= 5; i++) mat[8][i] = (formatBits >>> (14 - i)) & 1;
  mat[8][7] = (formatBits >>> 8) & 1;
  mat[8][8] = (formatBits >>> 7) & 1;
  mat[7][8] = (formatBits >>> 6) & 1;
  for (let i = 9; i < 15; i++) mat[14 - i][8] = (formatBits >>> (14 - i)) & 1;

  for (let i = 0; i < 8; i++) mat[8][size - 1 - i] = (formatBits >>> i) & 1;
  for (let i = 8; i < 15; i++) mat[size - 15 + i][8] = (formatBits >>> i) & 1;

  return mat;
}

export function renderQrToCanvas(canvas, text, pxSize = 300) {
  const mat = encodeQrMatrix(text || "https://example.com");
  const quiet = 4;
  const totalModules = mat.length + quiet * 2;
  const scale = Math.max(4, Math.floor(pxSize / totalModules));
  const realPx = totalModules * scale;
  canvas.width = realPx;
  canvas.height = realPx;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, realPx, realPx);
  ctx.fillStyle = "#090d16";
  for (let r = 0; r < mat.length; r++) {
    for (let c = 0; c < mat.length; c++) {
      if (mat[r][c]) {
        ctx.fillRect((c + quiet) * scale, (r + quiet) * scale, scale, scale);
      }
    }
  }
}
