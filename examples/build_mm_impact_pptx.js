/**
 * MM Impact Demo → brief presentation (≤100 words / slide)
 * Run: node examples/build_mm_impact_pptx.js
 */
const pptxgen = require("/tmp/pptx-build/node_modules/pptxgenjs");
const path = require("path");

const OUT = path.join(__dirname, "Presentation.pptx");

const THEME = {
  name: "MM Risk Desk",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "0B1C2C",
    lt1: "FFFFFF",
    dk2: "1A3348",
    lt2: "E8EEF2",
    accent1: "0E7C7B",
    accent2: "C45C26",
    accent3: "2E5A88",
    accent4: "D4A017",
    accent5: "5C6B73",
    accent6: "8FA3B0",
    hlink: "0E7C7B",
    folHlink: "2E5A88",
  },
};

const NAVY = "0B1C2C";
const TEAL = "0E7C7B";
const CORAL = "C45C26";
const STEEL = "2E5A88";
const ICE = "E8EEF2";
const MUTED = "5C6B73";
const WHITE = "FFFFFF";
const GOLD = "D4A017";

function countWords(slideTexts) {
  return slideTexts
    .join(" ")
    .replace(/[^\w\s$%+./-]/g, " ")
    .split(/\s+/)
    .filter(Boolean).length;
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.3" × 7.5"
  pres.author = "Option-Embedded ETFs";
  pres.title = "MM Book Risk &amp; Index Shocks";
  pres.subject = "MM impact demo briefing";
  pres.theme = {
    headFontFace: THEME.headFontFace,
    bodyFontFace: THEME.bodyFontFace,
  };

  const wordLog = [];

  // Sections must exist before sectionTitle slides
  ["Opening", "1. Data", "2. Snapshot", "3. Sensitivity", "4. Conclusion"].forEach(
    (title) => pres.addSection({ title })
  );

  // ── helpers ──────────────────────────────────────────────────────────────
  function addFooter(slide, page, total) {
    slide.addText(`${page} / ${total}`, {
      x: 11.8,
      y: 7.15,
      w: 1.2,
      h: 0.25,
      fontSize: 12,
      color: MUTED,
      align: "right",
      margin: 0,
      isTextBox: true,
    });
  }

  function sectionChip(slide, label) {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: 0.5,
      y: 0.28,
      w: 2.1,
      h: 0.32,
      fill: { color: TEAL },
      rectRadius: 0.06,
    });
    slide.addText(label, {
      x: 0.5,
      y: 0.28,
      w: 2.1,
      h: 0.32,
      fontSize: 14,
      bold: true,
      color: WHITE,
      align: "center",
      valign: "middle",
      margin: 0,
      isTextBox: true,
    });
  }

  function kpiCard(slide, x, y, w, h, value, label, fill) {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x,
      y,
      w,
      h,
      fill: { color: fill },
      rectRadius: 0.08,
    });
    slide.addText(value, {
      x: x + 0.12,
      y: y + 0.18,
      w: w - 0.24,
      h: 0.55,
      fontSize: 26,
      bold: true,
      color: WHITE,
      align: "center",
      margin: 0,
      isTextBox: true,
    });
    slide.addText(label, {
      x: x + 0.12,
      y: y + 0.7,
      w: w - 0.24,
      h: 0.55,
      fontSize: 20,
      color: ICE,
      align: "center",
      margin: 0,
      isTextBox: true,
    });
  }

  const TOTAL = 20; // +1 intro before agenda

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 1 — Title
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "Opening" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5,
      fill: { color: NAVY },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 0.18, h: 7.5,
      fill: { color: TEAL },
    });
    const texts = [
      "MM Book Risk & Index Shocks",
      "Option-embedded ETF overlays · dealer short-inventory framing",
      "Valuation 2026-11-20 · surfaces vols_v2 · sticky-delta",
      "Columbia CBS · Derivatives (Zurack)",
    ];
    s.addText(texts[0], {
      x: 0.8, y: 2.2, w: 11.5, h: 0.9,
      fontSize: 40, bold: true, color: WHITE, margin: 0, isTextBox: true,
    });
    s.addText(texts[1], {
      x: 0.8, y: 3.2, w: 11.5, h: 0.45,
      fontSize: 22, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText(texts[2], {
      x: 0.8, y: 4.0, w: 11.5, h: 0.4,
      fontSize: 20, color: TEAL, margin: 0, isTextBox: true,
    });
    s.addText(texts[3], {
      x: 0.8, y: 6.55, w: 11.5, h: 0.35,
      fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
    });
    wordLog.push({ n: 1, words: countWords(texts), title: "Title" });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 2 — Project intro
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "Opening" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "Overview");
    s.addText("Why this project", {
      x: 0.5, y: 0.75, w: 12, h: 0.5,
      fontSize: 32, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    const bullets = [
      {
        h: "Question",
        d: "How much $γ and $ν sit in the largest option-embedded ETFs — and what does that mean for equity vol?",
      },
      {
        h: "Lens",
        d: "Frame dealers as short the fund overlay (mm_* = −ETF): upper-bound street inventory from holdings, not OI.",
      },
      {
        h: "Method",
        d: "Bloomberg holdings + surfaces → dollar Greeks → spot/vol shock scenarios (parallel, single-index, correlated).",
      },
    ];
    bullets.forEach((b, i) => {
      const y = 1.55 + i * 1.55;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: 0.5, y, w: 12.3, h: 1.35,
        fill: { color: ICE },
        rectRadius: 0.08,
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y, w: 0.14, h: 1.35,
        fill: { color: i === 0 ? TEAL : i === 1 ? CORAL : NAVY },
      });
      s.addText(b.h, {
        x: 0.9, y: y + 0.22, w: 2.2, h: 0.4,
        fontSize: 22, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(b.d, {
        x: 3.2, y: y + 0.22, w: 9.2, h: 0.95,
        fontSize: 20, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Why this project",
      ...bullets.flatMap((b) => [b.h, b.d]),
    ];
    wordLog.push({ n: 2, words: countWords(texts), title: "Intro" });
    addFooter(s, 2, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 3 — Agenda
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "Opening" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "Overview");
    s.addText("Four parts", {
      x: 0.5, y: 0.75, w: 12, h: 0.5,
      fontSize: 32, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    const parts = [
      { num: "01", title: "Data specification", desc: "BQL · OVDV · IVOL · gaps & inference" },
      { num: "02", title: "MM book snapshot", desc: "Dollar γ / ν inventory & hedges" },
      { num: "03", title: "Sensitivity analysis", desc: "Vol shifts & spot shocks · 3 scenarios" },
      { num: "04", title: "Conclusion", desc: "Desk takeaways in one page" },
    ];
    parts.forEach((p, i) => {
      const x = 0.5 + i * 3.15;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 2.0, w: 3.0, h: 3.6,
        fill: { color: i % 2 === 0 ? NAVY : TEAL },
        rectRadius: 0.1,
      });
      s.addText(p.num, {
        x: x + 0.2, y: 2.3, w: 2.6, h: 0.5,
        fontSize: 28, bold: true, color: GOLD, margin: 0, isTextBox: true,
      });
      s.addText(p.title, {
        x: x + 0.2, y: 3.05, w: 2.6, h: 0.95,
        fontSize: 22, bold: true, color: WHITE, margin: 0, isTextBox: true,
      });
      s.addText(p.desc, {
        x: x + 0.2, y: 4.15, w: 2.6, h: 1.1,
        fontSize: 20, color: ICE, margin: 0, isTextBox: true,
      });
    });
    const texts = ["Four parts", ...parts.flatMap((p) => [p.num, p.title, p.desc])];
    wordLog.push({ n: 3, words: countWords(texts), title: "Agenda" });
    addFooter(s, 3, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 4 — Part 1 divider + BBG data
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "1. Data" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "01 · Data");
    s.addText("Bloomberg functions we pulled", {
      x: 0.5, y: 0.75, w: 12, h: 0.5,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    s.addText("As-of 2026-11-20 · listed option-embedded ETF universe", {
      x: 0.5, y: 1.25, w: 12.3, h: 0.35,
      fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
    });

    const items = [
      { t: "BQL / HLDR", d: "Fund option positions & signed contracts" },
      { t: "DES / FLDS", d: "Strike, expiry, CP, multiplier, ID" },
      { t: "IVOL_MID", d: "BQL ivol(mid) on listed legs" },
      { t: "OVDV", d: "Smile grid: SPX NDX SPY QQQ RTY" },
      { t: "PX_LAST", d: "Underlying spots on valuation date" },
      { t: "DVD_YIELD", d: "Dividend yields (+ SPY/QQQ proxies)" },
    ];
    items.forEach((it, i) => {
      const col = i % 3;
      const row = Math.floor(i / 3);
      const x = 0.5 + col * 4.2;
      const y = 1.8 + row * 2.35;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y, w: 3.95, h: 2.1,
        fill: { color: ICE },
        rectRadius: 0.08,
      });
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: x + 0.2, y: y + 0.35, w: 0.55, h: 0.55,
        fill: { color: TEAL },
        rectRadius: 0.08,
      });
      s.addText(String(i + 1), {
        x: x + 0.2, y: y + 0.35, w: 0.55, h: 0.55,
        fontSize: 20, bold: true, color: WHITE, align: "center", valign: "middle",
        margin: 0, isTextBox: true,
      });
      s.addText(it.t, {
        x: x + 0.95, y: y + 0.3, w: 2.75, h: 0.55,
        fontSize: 22, bold: true, color: NAVY, margin: 0, isTextBox: true,
      });
      s.addText(it.d, {
        x: x + 0.95, y: y + 0.95, w: 2.75, h: 0.85,
        fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
      });
    });
    const texts = [
      "Bloomberg functions we pulled",
      "As-of 2026-11-20 · listed option-embedded ETF universe",
      ...items.flatMap((i) => [i.t, i.d]),
    ];
    wordLog.push({ n: 4, words: countWords(texts), title: "BBG data" });
    addFooter(s, 4, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 5 — Missing & inferred
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "1. Data" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "01 · Data");
    s.addText("Where BBG is blank → how we fill", {
      x: 0.5, y: 0.75, w: 12, h: 0.5,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Flow diagram
    const stages = [
      { label: "HLDR / IVOL\nblank or opaque", fill: CORAL },
      { label: "Prospectus /\nissuer look-through", fill: STEEL },
      { label: "Price legs\noff OVDV", fill: TEAL },
    ];
    stages.forEach((st, i) => {
      const x = 0.5 + i * 4.2;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 1.45, w: 3.6, h: 1.35,
        fill: { color: st.fill },
        rectRadius: 0.1,
      });
      s.addText(st.label, {
        x, y: 1.55, w: 3.6, h: 1.15,
        fontSize: 20, bold: true, color: WHITE, align: "center", valign: "middle",
        margin: 0, isTextBox: true,
      });
      if (i < 2) {
        s.addShape(pres.shapes.RIGHT_ARROW, {
          x: x + 3.65, y: 1.9, w: 0.45, h: 0.4,
          fill: { color: GOLD },
        });
      }
    });

    s.addTable(
      [
        [
          { text: "Fund", options: { bold: true, color: WHITE, fill: { color: NAVY } } },
          { text: "BBG gap", options: { bold: true, color: WHITE, fill: { color: NAVY } } },
          { text: "Fill method", options: { bold: true, color: WHITE, fill: { color: NAVY } } },
        ],
        ["JEPI / JEPQ", "ELN not in HLDR Options", "Infer calls · SPX/NDX OVDV"],
        ["BUFR / BUFD", "FoF — no option HLDR", "Issuer look-through · SPY OVDV"],
        ["ACYN", "Swaps, not listed opts", "Proxy puts · SPX/NDX/RTY OVDV"],
        ["FLEX blanks", "IVOL_MID often empty", "Interpolate SPY/QQQ OVDV"],
      ],
      {
        x: 0.5, y: 3.05, w: 12.3, h: 3.5,
        colW: [2.4, 4.8, 5.1],
        border: [{ pt: 0 }, { pt: 0 }, { pt: 0 }, { pt: 0 }],
        fontFace: "Calibri",
        fontSize: 20,
        color: NAVY,
        align: "left",
        valign: "middle",
        fill: { color: ICE },
      }
    );

    const texts = [
      "Where BBG is blank → how we fill",
      "HLDR / IVOL blank or opaque", "Prospectus / issuer look-through", "Price legs off OVDV",
      "Fund", "BBG gap", "Fill method",
      "JEPI / JEPQ", "ELN not in HLDR Options", "Infer calls · SPX/NDX OVDV",
      "BUFR / BUFD", "FoF — no option HLDR", "Issuer look-through · SPY OVDV",
      "ACYN", "Swaps, not listed opts", "Proxy puts · SPX/NDX/RTY OVDV",
      "FLEX blanks", "IVOL_MID often empty", "Interpolate SPY/QQQ OVDV",
    ];
    wordLog.push({ n: 5, words: countWords(texts), title: "Inference" });
    addFooter(s, 5, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 6 — MM framing + KPIs
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "2. Snapshot" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "02 · Snapshot");
    s.addText("MM inventory (short fund overlay)", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    s.addText("mm_* = −ETF · fund holdings (not OI) · upper-bound street inventory", {
      x: 0.5, y: 1.25, w: 12.3, h: 0.4,
      fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
    });

    // Three headline Greeks — evenly spaced
    kpiCard(s, 0.5, 1.85, 4.0, 1.55, "$1.58B", "$γ / 1% spot", NAVY);
    kpiCard(s, 4.65, 1.85, 4.0, 1.55, "$71M", "$ν / vol-pt", TEAL);
    kpiCard(s, 8.8, 1.85, 4.0, 1.55, "$281M", "$vanna / 1%×vol-pt", STEEL);

    // Meaning of each figure above (aligned columns)
    const meanings = [
      {
        fill: NAVY,
        t: "What $1.58B means",
        d: "After a 1% spot move, ~$1.58B of delta appears — re-hedge with ES / NQ / shares.",
      },
      {
        fill: TEAL,
        t: "What $71M means",
        d: "Book P&L moves ~$71M per +1 vol point — vol the desk must shed or warehouse.",
      },
      {
        fill: STEEL,
        t: "What $281M means",
        d: "Spot×vol cross: how $ν changes when spot moves (and $δ when vol moves).",
      },
    ];
    meanings.forEach((m, i) => {
      const x = 0.5 + i * 4.15;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 3.7, w: 4.0, h: 2.9,
        fill: { color: ICE },
        rectRadius: 0.08,
      });
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: x + 0.25, y: 3.95, w: 0.35, h: 0.35,
        fill: { color: m.fill },
        rectRadius: 0.06,
      });
      s.addText(m.t, {
        x: x + 0.75, y: 3.9, w: 3.0, h: 0.45,
        fontSize: 20, bold: true, color: NAVY, margin: 0, isTextBox: true,
      });
      s.addText(m.d, {
        x: x + 0.25, y: 4.55, w: 3.5, h: 1.8,
        fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "MM inventory (short fund overlay)",
      "mm_* = −ETF · fund holdings (not OI) · upper-bound street inventory",
      "$1.58B", "$γ / 1% spot", "$71M", "$ν / vol-pt", "$281M", "$vanna / 1%×vol-pt",
      ...meanings.flatMap((m) => [m.t, m.d]),
    ];
    wordLog.push({ n: 6, words: countWords(texts), title: "KPIs" });
    addFooter(s, 6, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 7 — Shock assumptions + sticky-delta (notebook)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText("Shock assumptions & sticky-Δ", {
      x: 0.5, y: 0.72, w: 12.3, h: 0.4,
      fontSize: 26, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    const knobs = [
      { t: "Spot", d: "±20% · 41 pts (~1%)" },
      { t: "Vol", d: "−2 → +10 pts · 13 steps" },
      { t: "Smile", d: "sticky-delta (slides w/ K/S)" },
      { t: "Crash", d: "spot −20% · vol +10" },
    ];
    knobs.forEach((k, i) => {
      const x = 0.5 + i * 3.2;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 1.2, w: 3.05, h: 1.15,
        fill: { color: i === 3 ? CORAL : NAVY },
        rectRadius: 0.08,
      });
      s.addText(k.t, {
        x: x + 0.15, y: 1.28, w: 2.75, h: 0.35,
        fontSize: 20, bold: true, color: GOLD, margin: 0, isTextBox: true,
      });
      s.addText(k.d, {
        x: x + 0.15, y: 1.68, w: 2.75, h: 0.52,
        fontSize: 20, color: WHITE, margin: 0, isTextBox: true,
      });
    });

    s.addImage({
      path: path.join(__dirname, "_pptx_assets", "sticky_delta.png"),
      x: 0.45, y: 2.55, w: 12.4, h: 4.5,
    });

    const texts = [
      "Shock assumptions & sticky-Δ",
      ...knobs.flatMap((k) => [k.t, k.d]),
    ];
    wordLog.push({ n: 7, words: countWords(texts), title: "Assumptions" });
    addFooter(s, 7, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 8 — Correlated shock scatter (notebook)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText("Correlated shocks — simulated (NDX, SPX) cloud", {
      x: 0.5, y: 0.75, w: 12.3, h: 0.4,
      fontSize: 26, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    s.addImage({
      path: path.join(__dirname, "_pptx_assets", "corr_scatter.png"),
      x: 0.9, y: 1.3, w: 11.5, h: 5.35,
    });
    s.addText("ρ≈0.85 · shock_SPX = b·shock_NDX + η · trunc-normal η · bounds ±20%", {
      x: 0.5, y: 6.75, w: 12.3, h: 0.35,
      fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
    });
    const texts = [
      "Correlated shocks — simulated (NDX, SPX) cloud",
      "ρ≈0.85 · shock_SPX = b·shock_NDX + η · trunc-normal η · bounds ±20%",
    ];
    wordLog.push({ n: 8, words: countWords(texts), title: "Corr scatter" });
    addFooter(s, 8, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 9 — Gamma by bucket / family (notebook figure)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "2. Snapshot" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "02 · Snapshot");
    s.addText("Where $γ lives", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    s.addImage({
      path: path.join(__dirname, "_pptx_assets", "mm_gamma_by_bucket_family.png"),
      x: 0.35, y: 1.35, w: 12.6, h: 5.5,
    });
    const texts = ["Where $γ lives"];
    wordLog.push({ n: 9, words: countWords(texts), title: "Gamma" });
    addFooter(s, 9, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 10 — Vega by bucket / family (notebook figure)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "2. Snapshot" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "02 · Snapshot");
    s.addText("Where $ν lives", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    s.addImage({
      path: path.join(__dirname, "_pptx_assets", "mm_vega_by_bucket_family.png"),
      x: 0.35, y: 1.35, w: 12.6, h: 5.5,
    });
    const texts = ["Where $ν lives"];
    wordLog.push({ n: 10, words: countWords(texts), title: "Vega" });
    addFooter(s, 10, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 11 — Scenario framework
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText("Shock design: 3 modes × 2 lenses", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Modes row
    s.addText("Spot modes", {
      x: 0.5, y: 1.35, w: 12, h: 0.35,
      fontSize: 20, bold: true, color: MUTED, margin: 0, isTextBox: true,
    });
    const modes = [
      { t: "Parallel", d: "Same % on SPX & NDX" },
      { t: "Single-index", d: "SPX-only or NDX-only" },
      { t: "Correlated", d: "ρ≈0.85 · ACYN-aware MC" },
    ];
    modes.forEach((m, i) => {
      const x = 0.5 + i * 4.2;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 1.8, w: 4.0, h: 1.7,
        fill: { color: NAVY },
        rectRadius: 0.1,
      });
      s.addText(m.t, {
        x: x + 0.2, y: 2.0, w: 3.6, h: 0.5,
        fontSize: 24, bold: true, color: GOLD, margin: 0, isTextBox: true,
      });
      s.addText(m.d, {
        x: x + 0.2, y: 2.55, w: 3.6, h: 0.65,
        fontSize: 20, color: WHITE, margin: 0, isTextBox: true,
      });
    });

    // Lenses
    s.addText("Greek lenses (sticky-delta smile)", {
      x: 0.5, y: 3.8, w: 12, h: 0.35,
      fontSize: 20, bold: true, color: MUTED, margin: 0, isTextBox: true,
    });
    const lenses = [
      { t: "Zomma / vomma", d: "Hold spot · bump vol (−2 → +10 pts)\n∂γ/∂σ and ∂ν/∂σ on inventory" },
      { t: "Vanna / speed", d: "Spot ladder ±20% · smile slides with K/S\nInventory path vs sticky-delta spot" },
    ];
    lenses.forEach((L, i) => {
      const x = 0.5 + i * 6.35;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 4.3, w: 6.1, h: 2.2,
        fill: { color: ICE },
        rectRadius: 0.1,
      });
      s.addText(L.t, {
        x: x + 0.25, y: 4.5, w: 5.6, h: 0.45,
        fontSize: 22, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(L.d, {
        x: x + 0.25, y: 5.05, w: 5.6, h: 1.2,
        fontSize: 20, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Shock design: 3 modes × 2 lenses", "Spot modes",
      ...modes.flatMap((m) => [m.t, m.d]),
      "Greek lenses (sticky-delta smile)",
      ...lenses.flatMap((L) => [L.t, L.d]),
    ];
    wordLog.push({ n: 11, words: countWords(texts), title: "Framework" });
    addFooter(s, 11, TOTAL);
  }

  // Helper: scenario slide with one full-width notebook figure
  function scenarioPlotSlide(page, title, imgName, caption) {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText(title, {
      x: 0.5, y: 0.75, w: 12.3, h: 0.4,
      fontSize: 26, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    // Preserve ~2.76 aspect: w=12.4 → h≈4.5
    s.addImage({
      path: path.join(__dirname, "_pptx_assets", imgName),
      x: 0.45, y: 1.25, w: 12.4, h: 4.5,
    });
    if (caption) {
      s.addText(caption, {
        x: 0.5, y: 5.95, w: 12.3, h: 0.85,
        fontSize: 20, color: MUTED, margin: 0, isTextBox: true,
      });
    }
    const texts = [title, caption || ""].filter(Boolean);
    wordLog.push({ n: page, words: countWords(texts), title: title.slice(0, 24) });
    addFooter(s, page, TOTAL);
  }

  // ── B1 Parallel (notebook cells 20, 23) ───────────────────────────────────
  scenarioPlotSlide(
    12,
    "B1 Parallel — inventory vs vol",
    "b1_vol.png",
    "Zomma / vomma: hold spot at −20% / 0 / +20%; bump only vol (−2 → +10 pts)."
  );
  scenarioPlotSlide(
    13,
    "B1 Parallel — inventory vs spot",
    "b1_spot.png",
    "Vanna / speed / smile-path: sticky-delta ladder, same % shock on SPX & NDX."
  );

  // ── B2 Single-index (notebook cells 27, 29) ───────────────────────────────
  scenarioPlotSlide(
    14,
    "B2 Single-index — inventory vs vol",
    "b2_vol_1.png",
    "Zomma / vomma under SPX-only vs NDX-only vs parallel at selloff / hump / rally."
  );
  scenarioPlotSlide(
    15,
    "B2 Single-index — inventory vs spot",
    "b2_spot.png",
    "SPX-only ≈ parallel > NDX-only — SPX/SPY dominate the inventory."
  );

  // ── B3 Correlated (notebook cells 37, 39; crash from appendix) ────────────────
  scenarioPlotSlide(
    16,
    "B3 Correlated — inventory vs vol",
    "b3_vol.png",
    "Zomma / vomma at corr states (SPX shock + mean NDX); bump only vol."
  );
  scenarioPlotSlide(
    17,
    "B3 Correlated — inventory vs SPX shock",
    "b3_spot_1.png",
    "ρ≈0.85 MC p10–p90 band. Crash −20% spot / +10 vol → $γ $354M (Δ −$1.2B), $ν $46M."
  );

  // ── B4 Spot × vol 3D surface (from scenarios_v2 grid; not notebook) ───────
  scenarioPlotSlide(
    18,
    "B4 Spot × vol — Δ inventory vs base (3D)",
    "b4_spot_vol_surface_3d.png",
    "Index overlays: Δ$γ ($B) / Δ$ν ($M) vs spot & vol. Crash (−20%, +10 vol) sits on the deep-blue corner."
  );

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 19 — Conclusion
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "4. Conclusion" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "04 · Conclusion");
    s.addText("Desk takeaways", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    const takes = [
      {
        n: "1",
        t: "Data",
        d: "BQL/HLDR + IVOL + OVDV; opaque funds filled via prospectus + OVDV.",
      },
      {
        n: "2",
        t: "Inventory",
        d: "MM short-overlay is long $γ / $ν — concentrated in ELN, covered-call, buffer on SPX/NDX.",
      },
      {
        n: "3",
        t: "Hedge",
        d: "~134k SPX-family & ~34k NDX contracts per 1%; $71M ν / vol-pt to shed.",
      },
      {
        n: "4",
        t: "Shocks",
        d: "Use parallel / single / corr; crash (−20%, +10 vol) cuts $γ by ~$1.2B.",
      },
    ];
    takes.forEach((t, i) => {
      const y = 1.4 + i * 1.3;
      s.addShape(pres.shapes.OVAL, {
        x: 0.55, y: y + 0.15, w: 0.7, h: 0.7,
        fill: { color: i === 3 ? CORAL : TEAL },
      });
      s.addText(t.n, {
        x: 0.55, y: y + 0.15, w: 0.7, h: 0.7,
        fontSize: 20, bold: true, color: WHITE, align: "center", valign: "middle",
        margin: 0, isTextBox: true,
      });
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: 1.5, y, w: 11.3, h: 1.15,
        fill: { color: ICE },
        rectRadius: 0.08,
      });
      s.addText(t.t, {
        x: 1.75, y: y + 0.15, w: 2.0, h: 0.4,
        fontSize: 20, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(t.d, {
        x: 3.8, y: y + 0.15, w: 8.7, h: 0.85,
        fontSize: 20, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Desk takeaways",
      ...takes.flatMap((t) => [t.n, t.t, t.d]),
    ];
    wordLog.push({ n: 19, words: countWords(texts), title: "Conclusion" });
    addFooter(s, 19, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 20 — Closing
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "4. Conclusion" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: NAVY },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 0.18, h: 7.5, fill: { color: TEAL },
    });
    const texts = [
      "Questions?",
      "Source: examples/mm_impact_demo.ipynb · data/sheets/scenarios_v2/",
      "Upper-bound framing: dealer short the fund overlay",
    ];
    s.addText(texts[0], {
      x: 0.8, y: 2.6, w: 11.5, h: 0.8,
      fontSize: 44, bold: true, color: WHITE, margin: 0, isTextBox: true,
    });
    s.addText(texts[1], {
      x: 0.8, y: 3.6, w: 11.5, h: 0.45,
      fontSize: 20, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText(texts[2], {
      x: 0.8, y: 4.2, w: 11.5, h: 0.4,
      fontSize: 20, color: TEAL, margin: 0, isTextBox: true,
    });
    wordLog.push({ n: 20, words: countWords(texts), title: "Close" });
  }

  await pres.writeFile({ fileName: OUT });

  // Apply theme colors into theme1.xml (needs NODE_PATH → pptxgenjs)
  try {
    const { applyTheme } = require("/Users/orangeao/.claude/skills/synced/a110a012-e927-4d34-8c02-d89e2ebc54e1_105a54fe-0245-434e-9259-6316ac01a970/pptx/scripts/apply_theme.js");
    await applyTheme(OUT, THEME);
  } catch (err) {
    console.warn("applyTheme skipped:", err.message);
  }

  console.log("Wrote", OUT);
  console.log("\nWord counts:");
  wordLog.forEach((w) => {
    const flag = w.words > 100 ? " ⚠ OVER" : " ✓";
    console.log(`  Slide ${w.n} (${w.title}): ${w.words} words${flag}`);
  });
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
