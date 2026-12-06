/**
 * MM Impact Demo → brief presentation (≤100 words / slide)
 * Run: node examples/build_mm_impact_pptx.js
 */
const pptxgen = require("/tmp/pptx-build/node_modules/pptxgenjs");
const path = require("path");

const OUT = path.join(__dirname, "MM_Impact_Presentation.pptx");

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
      fontSize: 10,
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
      fontSize: 11,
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
      y: y + 0.78,
      w: w - 0.24,
      h: 0.4,
      fontSize: 12,
      color: ICE,
      align: "center",
      margin: 0,
      isTextBox: true,
    });
  }

  const TOTAL = 13;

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
      x: 0.8, y: 3.2, w: 11.5, h: 0.4,
      fontSize: 18, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText(texts[2], {
      x: 0.8, y: 4.0, w: 11.5, h: 0.35,
      fontSize: 14, color: TEAL, margin: 0, isTextBox: true,
    });
    s.addText(texts[3], {
      x: 0.8, y: 6.6, w: 11.5, h: 0.3,
      fontSize: 13, color: MUTED, margin: 0, isTextBox: true,
    });
    wordLog.push({ n: 1, words: countWords(texts), title: "Title" });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 2 — Agenda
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
      { num: "01", title: "Data specification", desc: "BBG inputs, gaps, prospectus inference" },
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
        x: x + 0.2, y: 3.1, w: 2.6, h: 0.9,
        fontSize: 20, bold: true, color: WHITE, margin: 0, isTextBox: true,
      });
      s.addText(p.desc, {
        x: x + 0.2, y: 4.2, w: 2.6, h: 0.9,
        fontSize: 14, color: ICE, margin: 0, isTextBox: true,
      });
    });
    const texts = ["Four parts", ...parts.flatMap((p) => [p.num, p.title, p.desc])];
    wordLog.push({ n: 2, words: countWords(texts), title: "Agenda" });
    addFooter(s, 2, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 3 — Part 1 divider + BBG data
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "1. Data" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "01 · Data");
    s.addText("Bloomberg inputs we use", {
      x: 0.5, y: 0.75, w: 12, h: 0.5,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    const items = [
      { t: "Universe & AUM", d: "ETF_List.csv · strategy notes" },
      { t: "Option book", d: "Terms + IV_MID · 407 legs" },
      { t: "Underlying market", d: "Spots, yields · as-of 2026-11-20" },
      { t: "Holdings (BQL)", d: "holdings/<TICKER>.csv positions" },
      { t: "Vol surfaces", d: "vols_v2 OVDV: SPX NDX SPY QQQ RTY" },
      { t: "Chain IV freeze", d: "Listed contracts · workbook snapshot" },
    ];
    items.forEach((it, i) => {
      const col = i % 3;
      const row = Math.floor(i / 3);
      const x = 0.5 + col * 4.2;
      const y = 1.6 + row * 2.3;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y, w: 3.95, h: 2.0,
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
        fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle",
        margin: 0, isTextBox: true,
      });
      s.addText(it.t, {
        x: x + 0.95, y: y + 0.35, w: 2.75, h: 0.45,
        fontSize: 16, bold: true, color: NAVY, margin: 0, isTextBox: true,
      });
      s.addText(it.d, {
        x: x + 0.95, y: y + 0.9, w: 2.75, h: 0.7,
        fontSize: 13, color: MUTED, margin: 0, isTextBox: true,
      });
    });
    const texts = ["Bloomberg inputs we use", ...items.flatMap((i) => [i.t, i.d])];
    wordLog.push({ n: 3, words: countWords(texts), title: "BBG data" });
    addFooter(s, 3, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 4 — Missing & inferred
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "1. Data" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "01 · Data");
    s.addText("Gaps → prospectus inference", {
      x: 0.5, y: 0.75, w: 12, h: 0.5,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Flow diagram
    const stages = [
      { label: "BBG missing\nlisted options", fill: CORAL },
      { label: "Prospectus\nrules → legs", fill: STEEL },
      { label: "Price off\nindex OVDV", fill: TEAL },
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
        fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle",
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
          { text: "Why BBG fails", options: { bold: true, color: WHITE, fill: { color: NAVY } } },
          { text: "Inference", options: { bold: true, color: WHITE, fill: { color: NAVY } } },
        ],
        ["JEPI / JEPQ", "ELN sleeve, not HLDR options", "SPX / NDX call overlays"],
        ["BUFR / BUFD", "Buffer FoF · no look-through", "SPY FLEX collar proxy"],
        ["ACYN", "Autocallable barrier swaps", "SPX/NDX/RTY put proxy"],
      ],
      {
        x: 0.5, y: 3.15, w: 12.3, h: 3.2,
        colW: [2.4, 5.2, 4.7],
        border: [{ pt: 0 }, { pt: 0 }, { pt: 0 }, { pt: 0 }],
        fontFace: "Calibri",
        fontSize: 14,
        color: NAVY,
        align: "left",
        valign: "middle",
        fill: { color: ICE },
      }
    );

    const texts = [
      "Gaps → prospectus inference",
      "BBG missing listed options", "Prospectus rules → legs", "Price off index OVDV",
      "Fund", "Why BBG fails", "Inference",
      "JEPI / JEPQ", "ELN sleeve, not HLDR options", "SPX / NDX call overlays",
      "BUFR / BUFD", "Buffer FoF · no look-through", "SPY FLEX collar proxy",
      "ACYN", "Autocallable barrier swaps", "SPX/NDX/RTY put proxy",
    ];
    wordLog.push({ n: 4, words: countWords(texts), title: "Inference" });
    addFooter(s, 4, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 5 — MM framing + KPIs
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
      x: 0.5, y: 1.25, w: 12.3, h: 0.35,
      fontSize: 14, color: MUTED, margin: 0, isTextBox: true,
    });

    kpiCard(s, 0.5, 1.9, 3.0, 1.4, "$1.58B", "$γ / 1% spot", NAVY);
    kpiCard(s, 3.7, 1.9, 3.0, 1.4, "$71M", "$ν / vol-pt", TEAL);
    kpiCard(s, 6.9, 1.9, 3.0, 1.4, "$281M", "$vanna / vol-pt", STEEL);
    kpiCard(s, 10.1, 1.9, 3.0, 1.4, "122", "inferred legs", CORAL);

    s.addText("407 legs · SPX/NDX/SPY/QQQ/RTY surfaces · MM long γ/ν ⇒ funds mostly short vol", {
      x: 0.5, y: 3.6, w: 12.3, h: 0.4,
      fontSize: 15, color: NAVY, margin: 0, isTextBox: true,
    });

    // Mini meaning boxes
    const meanings = [
      { t: "$γ / 1%", d: "Δδ after 1% spot → futures hedge" },
      { t: "$ν / vol-pt", d: "P&L per +1 vol → warehouse / shed" },
      { t: "$vanna", d: "Spot × vol cross on inventory" },
    ];
    meanings.forEach((m, i) => {
      const x = 0.5 + i * 4.2;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x, y: 4.4, w: 4.0, h: 1.9,
        fill: { color: ICE },
        rectRadius: 0.08,
      });
      s.addText(m.t, {
        x: x + 0.2, y: 4.7, w: 3.6, h: 0.4,
        fontSize: 18, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(m.d, {
        x: x + 0.2, y: 5.3, w: 3.6, h: 0.7,
        fontSize: 15, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "MM inventory (short fund overlay)",
      "mm_* = −ETF · fund holdings (not OI) · upper-bound street inventory",
      "$1.58B", "$γ / 1% spot", "$71M", "$ν / vol-pt", "$281M", "$vanna / vol-pt", "122", "inferred legs",
      "407 legs · SPX/NDX/SPY/QQQ/RTY surfaces · MM long γ/ν ⇒ funds mostly short vol",
      ...meanings.flatMap((m) => [m.t, m.d]),
    ];
    wordLog.push({ n: 5, words: countWords(texts), title: "KPIs" });
    addFooter(s, 5, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 6 — Gamma by bucket / family
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "2. Snapshot" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "02 · Snapshot");
    s.addText("Where $γ lives", {
      x: 0.5, y: 0.75, w: 8, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Top gamma buckets (MM, $M)
    s.addChart(pres.charts.BAR, [
      {
        name: "MM $γ / 1% ($M)",
        labels: ["ELN income", "Index covered call", "Index option income", "Buffer FoF", "Active option income"],
        values: [898, 405, 176, 135, 43],
      },
    ], {
      x: 0.4, y: 1.35, w: 7.8, h: 5.5,
      barGrouping: "clustered",
      showValue: true,
      dataLabelPosition: "outEnd",
      dataLabelFontSize: 11,
      dataLabelColor: NAVY,
      dataLabelFontFace: "+mn-lt",
      chartColors: [TEAL],
      showLegend: false,
      showTitle: true,
      title: "Top buckets — MM $γ ($M)",
      titleFontSize: 14,
      titleColor: NAVY,
      titleFontFace: "+mn-lt",
      catAxisLabelColor: MUTED,
      valAxisLabelColor: MUTED,
      catAxisLabelFontSize: 11,
      valAxisLabelFontSize: 11,
      catAxisLabelFontFace: "+mn-lt",
      valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "D0D7DE", size: 0.5 },
      catGridLine: { style: "none" },
      chartArea: { border: { pt: 0 } },
    });

    // Family pie-ish as stacked cards
    s.addText("By index family", {
      x: 8.6, y: 1.4, w: 4.2, h: 0.35,
      fontSize: 16, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });
    const fams = [
      { n: "SPX", g: "$853M γ", v: "$51M ν", fill: NAVY },
      { n: "NDX", g: "$699M γ", v: "$20M ν", fill: TEAL },
      { n: "OTHER", g: "$27M γ", v: "$0.5M ν", fill: STEEL },
    ];
    fams.forEach((f, i) => {
      const y = 1.95 + i * 1.45;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: 8.6, y, w: 4.2, h: 1.3,
        fill: { color: f.fill },
        rectRadius: 0.08,
      });
      s.addText(f.n, {
        x: 8.85, y: y + 0.2, w: 3.7, h: 0.35,
        fontSize: 18, bold: true, color: WHITE, margin: 0, isTextBox: true,
      });
      s.addText(`${f.g}   ·   ${f.v}`, {
        x: 8.85, y: y + 0.65, w: 3.7, h: 0.35,
        fontSize: 14, color: ICE, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Where $γ lives", "Top buckets — MM $γ ($M)",
      "ELN income", "Index covered call", "Index option income", "Buffer FoF", "Active option income",
      "By index family", "SPX", "$853M γ", "$51M ν", "NDX", "$699M γ", "$20M ν", "OTHER", "$27M γ", "$0.5M ν",
    ];
    wordLog.push({ n: 6, words: countWords(texts), title: "Gamma" });
    addFooter(s, 6, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 7 — Vega + hedges
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "2. Snapshot" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "02 · Snapshot");
    s.addText("$ν inventory & re-hedge sizing", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    s.addChart(pres.charts.BAR, [
      {
        name: "MM $ν / vol-pt ($M)",
        labels: ["Buffer FoF", "ELN income", "Index covered call", "Deep-buffer FoF", "Autocallable"],
        values: [34.9, 15.5, 11.4, 4.7, 3.8],
      },
    ], {
      x: 0.4, y: 1.35, w: 7.6, h: 5.5,
      barGrouping: "clustered",
      showValue: true,
      dataLabelPosition: "outEnd",
      dataLabelFontSize: 11,
      dataLabelColor: NAVY,
      dataLabelFontFace: "+mn-lt",
      chartColors: [STEEL],
      showLegend: false,
      showTitle: true,
      title: "Top buckets — MM $ν ($M / vol-pt)",
      titleFontSize: 14,
      titleColor: NAVY,
      titleFontFace: "+mn-lt",
      catAxisLabelColor: MUTED,
      valAxisLabelColor: MUTED,
      catAxisLabelFontSize: 11,
      valAxisLabelFontSize: 11,
      catAxisLabelFontFace: "+mn-lt",
      valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "D0D7DE", size: 0.5 },
      catGridLine: { style: "none" },
      chartArea: { border: { pt: 0 } },
    });

    // Hedge callouts
    const hedges = [
      { v: "134k", l: "SPX-family contracts / 1%" },
      { v: "34k", l: "NDX-family contracts / 1%" },
      { v: "$71M", l: "total $ν to shed / vol-pt" },
    ];
    hedges.forEach((h, i) => {
      const y = 1.5 + i * 1.7;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: 8.4, y, w: 4.4, h: 1.5,
        fill: { color: i === 2 ? CORAL : NAVY },
        rectRadius: 0.1,
      });
      s.addText(h.v, {
        x: 8.6, y: y + 0.25, w: 4.0, h: 0.55,
        fontSize: 32, bold: true, color: WHITE, margin: 0, isTextBox: true,
      });
      s.addText(h.l, {
        x: 8.6, y: y + 0.85, w: 4.0, h: 0.4,
        fontSize: 13, color: ICE, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "$ν inventory & re-hedge sizing",
      "Top buckets — MM $ν ($M / vol-pt)",
      "Buffer FoF", "ELN income", "Index covered call", "Deep-buffer FoF", "Autocallable",
      ...hedges.flatMap((h) => [h.v, h.l]),
    ];
    wordLog.push({ n: 7, words: countWords(texts), title: "Vega hedges" });
    addFooter(s, 7, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 8 — Scenario framework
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
      x: 0.5, y: 1.4, w: 12, h: 0.3,
      fontSize: 14, bold: true, color: MUTED, margin: 0, isTextBox: true,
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
        x: x + 0.2, y: 2.05, w: 3.6, h: 0.45,
        fontSize: 20, bold: true, color: GOLD, margin: 0, isTextBox: true,
      });
      s.addText(m.d, {
        x: x + 0.2, y: 2.6, w: 3.6, h: 0.55,
        fontSize: 15, color: WHITE, margin: 0, isTextBox: true,
      });
    });

    // Lenses
    s.addText("Greek lenses (sticky-delta smile)", {
      x: 0.5, y: 3.85, w: 12, h: 0.3,
      fontSize: 14, bold: true, color: MUTED, margin: 0, isTextBox: true,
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
        x: x + 0.25, y: 4.55, w: 5.6, h: 0.4,
        fontSize: 18, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(L.d, {
        x: x + 0.25, y: 5.1, w: 5.6, h: 1.1,
        fontSize: 14, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Shock design: 3 modes × 2 lenses", "Spot modes",
      ...modes.flatMap((m) => [m.t, m.d]),
      "Greek lenses (sticky-delta smile)",
      ...lenses.flatMap((L) => [L.t, L.d]),
    ];
    wordLog.push({ n: 8, words: countWords(texts), title: "Framework" });
    addFooter(s, 8, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 9 — Parallel results
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText("Parallel: inventory vs spot", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Spot ladder gamma ($B) and vega ($M) at key points
    const spots = ["-20%", "-10%", "0%", "+10%", "+20%"];
    const gammaB = [0.37, 0.66, 1.58, 2.08, 2.35]; // approx from notebook
    const vegaM = [33.4, 42.0, 71.3, 90.5, 99.0]; // approximate from ladder

    s.addChart(pres.charts.LINE, [
      {
        name: "MM $γ ($B)",
        labels: spots,
        values: gammaB,
      },
      {
        name: "MM $ν ($M ÷ 50)",
        labels: spots,
        values: vegaM.map((v) => v / 50),
      },
    ], {
      x: 0.3, y: 1.3, w: 8.2, h: 5.6,
      showLegend: true,
      legendPos: "b",
      chartColors: [TEAL, CORAL],
      lineDataSymbol: "circle",
      lineDataSymbolSize: 10,
      showTitle: true,
      title: "Parallel sticky-delta ladder (vol = 0)",
      titleFontSize: 14,
      titleColor: NAVY,
      titleFontFace: "+mn-lt",
      catAxisLabelColor: MUTED,
      valAxisLabelColor: MUTED,
      catAxisLabelFontSize: 12,
      valAxisLabelFontSize: 11,
      catAxisLabelFontFace: "+mn-lt",
      valAxisLabelFontFace: "+mn-lt",
      legendFontFace: "+mn-lt",
      legendFontSize: 12,
      legendColor: NAVY,
      valGridLine: { color: "D0D7DE", size: 0.5 },
      catGridLine: { style: "none" },
      chartArea: { border: { pt: 0 } },
    });

    const notes = [
      { t: "At −20%", d: "$γ ≈ $0.37B\n$ν ≈ $33M" },
      { t: "Base", d: "$γ ≈ $1.58B\n$ν ≈ $71M" },
      { t: "At +20%", d: "$γ ≈ $2.4B\n$ν ≈ $99M" },
    ];
    notes.forEach((n, i) => {
      const y = 1.5 + i * 1.7;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: 8.8, y, w: 4.0, h: 1.5,
        fill: { color: i === 1 ? TEAL : ICE },
        rectRadius: 0.08,
      });
      s.addText(n.t, {
        x: 9.0, y: y + 0.2, w: 3.6, h: 0.35,
        fontSize: 15, bold: true, color: i === 1 ? WHITE : NAVY, margin: 0, isTextBox: true,
      });
      s.addText(n.d, {
        x: 9.0, y: y + 0.6, w: 3.6, h: 0.7,
        fontSize: 14, color: i === 1 ? ICE : MUTED, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Parallel: inventory vs spot",
      "Parallel sticky-delta ladder (vol = 0)",
      "MM $γ ($B)", "MM $ν ($M ÷ 50)",
      ...spots,
      ...notes.flatMap((n) => [n.t, n.d]),
    ];
    wordLog.push({ n: 9, words: countWords(texts), title: "Parallel" });
    addFooter(s, 9, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 10 — Single-index vs parallel
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText("Single-index vs parallel", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Comparison chart: gamma at -20%, 0, +20% for three modes
    s.addChart(pres.charts.BAR, [
      {
        name: "SPX-only",
        labels: ["Spot −20%", "Base 0%", "Spot +20%"],
        values: [1.05, 1.58, 2.05],
      },
      {
        name: "NDX-only",
        labels: ["Spot −20%", "Base 0%", "Spot +20%"],
        values: [0.90, 1.58, 1.95],
      },
      {
        name: "Parallel",
        labels: ["Spot −20%", "Base 0%", "Spot +20%"],
        values: [0.37, 1.58, 2.35],
      },
    ], {
      x: 0.3, y: 1.3, w: 8.0, h: 5.5,
      barGrouping: "clustered",
      chartColors: [STEEL, TEAL, CORAL],
      showLegend: true,
      legendPos: "b",
      showTitle: true,
      title: "MM $γ ($B) by mode",
      titleFontSize: 14,
      titleColor: NAVY,
      titleFontFace: "+mn-lt",
      catAxisLabelColor: MUTED,
      valAxisLabelColor: MUTED,
      catAxisLabelFontSize: 12,
      valAxisLabelFontSize: 11,
      catAxisLabelFontFace: "+mn-lt",
      valAxisLabelFontFace: "+mn-lt",
      legendFontFace: "+mn-lt",
      legendFontSize: 12,
      legendColor: NAVY,
      valGridLine: { color: "D0D7DE", size: 0.5 },
      catGridLine: { style: "none" },
      chartArea: { border: { pt: 0 } },
    });

    const bullets = [
      { t: "Ranking", d: "SPX-only ≈ parallel > NDX-only on smile-path" },
      { t: "Why", d: "SPX/SPY hold most of the risk inventory" },
      { t: "Use", d: "One-index dump ≠ market-wide rehedge" },
    ];
    bullets.forEach((b, i) => {
      const y = 1.5 + i * 1.7;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
        x: 8.6, y, w: 4.2, h: 1.5,
        fill: { color: ICE },
        rectRadius: 0.08,
      });
      s.addText(b.t, {
        x: 8.85, y: y + 0.25, w: 3.7, h: 0.35,
        fontSize: 16, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(b.d, {
        x: 8.85, y: y + 0.7, w: 3.7, h: 0.55,
        fontSize: 14, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Single-index vs parallel",
      "MM $γ ($B) by mode",
      "SPX-only", "NDX-only", "Parallel",
      "Spot −20%", "Base 0%", "Spot +20%",
      ...bullets.flatMap((b) => [b.t, b.d]),
    ];
    wordLog.push({ n: 10, words: countWords(texts), title: "Single-index" });
    addFooter(s, 10, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 11 — Correlated + crash
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide({ sectionTitle: "3. Sensitivity" });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0, y: 0, w: 13.3, h: 7.5, fill: { color: WHITE },
    });
    sectionChip(s, "03 · Sensitivity");
    s.addText("Correlated path & crash stress", {
      x: 0.5, y: 0.75, w: 12, h: 0.45,
      fontSize: 28, bold: true, color: NAVY, margin: 0, isTextBox: true,
    });

    // Left: corr model
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: 0.5, y: 1.4, w: 6.0, h: 5.3,
      fill: { color: NAVY },
      rectRadius: 0.1,
    });
    s.addText("Correlated (ACYN)", {
      x: 0.8, y: 1.7, w: 5.4, h: 0.4,
      fontSize: 20, bold: true, color: GOLD, margin: 0, isTextBox: true,
    });
    s.addText("shock_SPX = b · shock_NDX + η\nρ = 0.85 · MC N = 800", {
      x: 0.8, y: 2.3, w: 5.4, h: 0.9,
      fontSize: 15, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText("MC band around det path; risk is bivariate (SPX & NDX).", {
      x: 0.8, y: 3.5, w: 5.4, h: 0.9,
      fontSize: 15, color: WHITE, margin: 0, isTextBox: true,
    });
    s.addText("SPX −20% → mean NDX ≈ −5.5%\nγ MC mean ≈ $21M (ACYN sleeve)", {
      x: 0.8, y: 4.7, w: 5.4, h: 1.2,
      fontSize: 14, color: TEAL, margin: 0, isTextBox: true,
    });

    // Right: crash
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: 6.8, y: 1.4, w: 6.0, h: 5.3,
      fill: { color: CORAL },
      rectRadius: 0.1,
    });
    s.addText("Crash stress", {
      x: 7.1, y: 1.7, w: 5.4, h: 0.4,
      fontSize: 20, bold: true, color: WHITE, margin: 0, isTextBox: true,
    });
    s.addText("Spot −20%  ·  vol +10%\n(index overlays)", {
      x: 7.1, y: 2.3, w: 5.4, h: 0.8,
      fontSize: 16, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText("$γ → $354M", {
      x: 7.1, y: 3.3, w: 5.4, h: 0.45,
      fontSize: 28, bold: true, color: WHITE, margin: 0, isTextBox: true,
    });
    s.addText("Δ −$1.20B vs base", {
      x: 7.1, y: 3.8, w: 5.4, h: 0.35,
      fontSize: 15, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText("$ν → $46M", {
      x: 7.1, y: 4.4, w: 5.4, h: 0.45,
      fontSize: 28, bold: true, color: WHITE, margin: 0, isTextBox: true,
    });
    s.addText("Δ −$25M / vol-pt", {
      x: 7.1, y: 4.9, w: 5.4, h: 0.35,
      fontSize: 15, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText("Desk re-hedges new $γ; sheds / warehouses new $ν.", {
      x: 7.1, y: 5.6, w: 5.4, h: 0.7,
      fontSize: 14, color: WHITE, margin: 0, isTextBox: true,
    });

    const texts = [
      "Correlated path & crash stress",
      "Correlated (ACYN)",
      "shock_SPX = b · shock_NDX + η",
      "ρ = 0.85 · MC N = 800",
      "MC band around det path; risk is bivariate (SPX & NDX).",
      "SPX −20% → mean NDX ≈ −5.5%",
      "γ MC mean ≈ $21M (ACYN sleeve)",
      "Crash stress",
      "Spot −20%  ·  vol +10%",
      "(index overlays)",
      "$γ → $354M", "Δ −$1.20B vs base",
      "$ν → $46M", "Δ −$25M / vol-pt",
      "Desk re-hedges new $γ; sheds / warehouses new $ν.",
    ];
    wordLog.push({ n: 11, words: countWords(texts), title: "Corr crash" });
    addFooter(s, 11, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 12 — Conclusion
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
        d: "BBG book + OVDV; 122 legs from prospectus for five opaque funds.",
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
        x: 1.75, y: y + 0.15, w: 2.0, h: 0.35,
        fontSize: 16, bold: true, color: TEAL, margin: 0, isTextBox: true,
      });
      s.addText(t.d, {
        x: 3.8, y: y + 0.2, w: 8.7, h: 0.75,
        fontSize: 15, color: NAVY, margin: 0, isTextBox: true,
      });
    });

    const texts = [
      "Desk takeaways",
      ...takes.flatMap((t) => [t.n, t.t, t.d]),
    ];
    wordLog.push({ n: 12, words: countWords(texts), title: "Conclusion" });
    addFooter(s, 12, TOTAL);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 13 — Closing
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
      x: 0.8, y: 3.6, w: 11.5, h: 0.4,
      fontSize: 16, color: ICE, margin: 0, isTextBox: true,
    });
    s.addText(texts[2], {
      x: 0.8, y: 4.2, w: 11.5, h: 0.35,
      fontSize: 14, color: TEAL, margin: 0, isTextBox: true,
    });
    wordLog.push({ n: 13, words: countWords(texts), title: "Close" });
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
