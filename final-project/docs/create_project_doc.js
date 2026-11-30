import fs from "node:fs";
import path from "node:path";
import {
  AlignmentType, Document, Footer, Header, HeadingLevel, ImageRun,
  ImportedXmlComponent, Packer, PageNumber, Paragraph, ShadingType,
  Table, TableCell, TableRow, TextRun, WidthType, convertInchesToTwip,
} from "docx";

const outputPath = process.argv[2];
if (!outputPath) throw new Error("Usage: node create_project_doc.js /abs/output.docx");
const outputDir = path.dirname(outputPath);
const figDir = path.join(outputDir, "figures"); // beijing_flood/figures

const T = String.raw;
const palette = { dark: "1F3A52", primary: "2E5984", light: "7A8CA0", fill: "EDF2F7", border: "C9D4DF" };

const font = { ascii: "Times New Roman", hAnsi: "Times New Roman", cs: "Times New Roman", eastAsia: "SimSun" };
const run = (text, options = {}) => new TextRun({ text, font, size: 22, ...options });
const para = (children, options = {}) =>
  new Paragraph({ spacing: { after: 140, line: 280 }, ...options, children: Array.isArray(children) ? children : [children] });
const body = (text, options = {}) => para(run(text), { indent: { firstLine: convertInchesToTwip(0.33) }, ...options });
const bullet = (text) => para(run(text), { indent: { left: convertInchesToTwip(0.4), hanging: convertInchesToTwip(0.2) }, numbering: { reference: "bullets", level: 0 } });
const h1 = (text) => para(run(text, { bold: true, size: 30, color: palette.dark }), { heading: HeadingLevel.HEADING_1, spacing: { before: 280, after: 120 } });
const h2 = (text) => para(run(text, { bold: true, size: 25, color: palette.primary }), { heading: HeadingLevel.HEADING_2, spacing: { before: 200, after: 100 } });
const cap = (text) => para(run(text, { italics: true, size: 18, color: palette.light }), { spacing: { after: 220 } });
const cell = (text, options = {}) => new TableCell({
  children: [para(run(text, { size: 19 }))],
  margins: { top: 80, bottom: 80, left: 100, right: 100 },
  ...options,
});
const hcell = (text, widths, i) => cell(text, {
  shading: { type: ShadingType.CLEAR, fill: palette.fill },
  width: { size: widths[i], type: WidthType.DXA },
});

const xmlEscape = (v) => String(v).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const toc = (entries) => {
  const cached = entries.map(({ title, level, page }) => {
    const indent = Math.max(0, level - 1) * 360;
    return `<w:p><w:pPr><w:pStyle w:val="TOC${level}"/><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9000"/></w:tabs><w:ind w:left="${indent}"/></w:pPr><w:r><w:t>${xmlEscape(title)}</w:t></w:r><w:r><w:tab/></w:r><w:r><w:t>${page}</w:t></w:r></w:p>`;
  }).join("");
  return ImportedXmlComponent.fromXmlString(`<w:sdt xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:sdtPr><w:alias w:val="Contents"/></w:sdtPr><w:sdtContent><w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText><w:fldChar w:fldCharType="separate"/></w:r></w:p>${cached}<w:p><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:sdtContent></w:sdt>`).root[0];
};

const mkTable = (headers, rows, widths) => new Table({
  width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
  columnWidths: widths,
  rows: [
    new TableRow({ children: headers.map((t, i) => hcell(t, widths, i)) }),
    ...rows.map((r) => new TableRow({ children: r.map((t, i) => cell(t, { width: { size: widths[i], type: WidthType.DXA } })) })),
  ],
});

const fig = (name, widthPx, heightPx, alt) => {
  const f = path.join(figDir, name);
  return para(new ImageRun({ type: "png", data: fs.readFileSync(f), transformation: { width: widthPx, height: heightPx } }), { alignment: AlignmentType.CENTER });
};

const tocEntries = [];
const track = (title, level, page) => tocEntries.push({ title, level, page });

const children = [];

// ---- Title ----
children.push(para(run("Mapping and Evaluating Urban Flood Risk in Beijing", { bold: true, size: 36, color: palette.dark }), { heading: HeadingLevel.TITLE, alignment: AlignmentType.CENTER, spacing: { after: 80 } }));
children.push(para(run("Project Documentation (STATS 201, Fall 2026)", { size: 24, color: palette.primary }), { alignment: AlignmentType.CENTER, spacing: { after: 40 } }));
children.push(para(run("Guoyuan Gu · Keyue Li · Yuwen Zhou", { size: 22 }), { alignment: AlignmentType.CENTER, spacing: { after: 40 } }));
children.push(para(run("GitHub: github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall (final-project) · HuggingFace: datasets/DKU-STATS201-Autumn2026/Keyue_final (revision 29e351c)", { size: 18, color: palette.light }), { alignment: AlignmentType.CENTER, spacing: { after: 200 } }));

// ---- TOC ----
children.push(h1("Contents"));
children.push(para(run("Right-click the table of contents and choose Update Field to refresh page numbers.", { italics: true, size: 18, color: palette.light })));

// ---- Sections (content built, TOC tracked manually) ----
const bodyStart = tocEntries.length;
const S = (title, level, estPage) => { track(title, level, estPage); children.push((level === 1 ? h1 : h2)(title)); };
const P = (t) => children.push(body(t));
const B = (t) => children.push(bullet(t));

S("1. Project Overview", 1, 2);
P("Research question: which 1-km grid cells in Beijing are most prone to urban pluvial flooding during intense rainfall, and has the Beijing Water Authority's annual flood-point remediation program causally reduced re-flooding at treated sites?");
P("The prediction component is complete: a gradient-boosting classifier ranks all 18,187 grid cells by flood susceptibility and is validated against an independent official benchmark. The causal component (staggered difference-in-differences, Callaway and Sant'Anna 2021) is documented as a design with descriptive evidence; estimation waits on a systematic year-by-year treatment roster.");
P("Contribution: (1) the first digitized, geocoded, openly reusable dataset of the Water Authority's official flood-point records; (2) a 1-km grid model with leave-one-district-out spatial cross-validation; (3) external validation against the authority's simulation-based risk list; (4) a causal design for remediation evaluation.");

S("2. Data", 1, 2);
S("2.1 Sources", 2, 2);
children.push(mkTable(
  ["Data", "Source", "Resolution", "Derived variables"],
  [
    ["District boundaries (16)", "Public GeoJSON", "District", "LODO-CV grouping"],
    ["Copernicus GLO-90 DEM", "ESA/Copernicus", "90 m", "elev_mean, elev_min, elev_std, slope_mean"],
    ["ESA WorldCover 2021", "ESA", "10 m", "built_share, water_share, dist_water_mean, dist_water_min"],
    ["Tunnels / underpasses", "OpenStreetMap", "2,973 ways", "dist_underpass_min, n_underpass"],
    ["Major roads (motorway-secondary)", "OpenStreetMap", "34,115 ways", "dist_road_min, road_len_km"],
    ["139 historic flood points", "Beijing Water Authority, 2022 ed.", "Points", "Label (y)"],
    ["64 simulated risk points", "Same source", "Points", "Independent validation set"],
  ],
  [2200, 2300, 1500, 3000],
));
cap("Table 1. Data sources and derived grid variables.");
S("2.2 Labels and measurement", 2, 3);
P("The 139 official flood points were transcribed from the Water Authority's high-resolution risk-map attachment and geocoded via Photon (139/139 matched; five border bridges assigned to the district containing most of the bridge). Points fall in 91 positive cells; the training pool is 17,692 cells after removing a 1-km buffer around positives. The label measures government-confirmed flood locations, not every flood event. Coverage is limited to the central city, the sub-center, and the Huilongguan-Tiantongyuan corridor; suburban districts carry no labels, so predictions there are extrapolations.");
S("2.3 Published dataset", 2, 3);
P("The dataset (point tables, grid features, district boundaries, model metrics) is published on Hugging Face at DKU-STATS201-Autumn2026/Keyue_final, revision 29e351c, with a dataset card describing licenses (ODbL for OSM-derived features) and reuse conditions.");

S("3. Pipeline", 1, 3);
S("3.1 Script chain", 2, 3);
children.push(mkTable(
  ["Script", "Step", "Output"],
  [
    ["build_grid_features.py", "Rasterize DEM and WorldCover onto the 1-km grid", "grid_features_base.csv"],
    ["dist_water.py", "Water-distance features", "grid_features_v2.csv"],
    ["pull_osm_roads.py / merge_osm_features_v1.py / merge_road_features.py", "OSM underpass and major-road features", "grid_features_v3.csv"],
    ["geocode_139.py", "Geocode official flood points (Photon)", "beijing_139_geocoded.csv"],
    ["train_model.py", "GBM vs logistic, LODO-CV", "model_metrics.csv"],
    ["make_page3_figure.py, make_validation_figure.py, ...", "Figures for the report", "figures/*.png"],
    ["build_report_pdf.py", "Assemble the 6-page progress-report PDF", "STATS201_Progress_Report_Beijing_Flood.pdf"],
  ],
  [3300, 3400, 2300],
));
cap("Table 2. Reproduction chain; all outputs are committed to the repository.");
S("3.2 Model", 2, 3);
P("Gradient-boosting classifier (scikit-learn GBM) against a logistic-regression baseline, identical 13 features. Because positives are rare (0.5% prevalence), model selection uses PR-AUC; ROC-AUC is reported for reference. Hyperparameters were fixed before evaluation and are in train_model.py.");

S("4. Evaluation and Results", 1, 4);
S("4.1 Leave-one-district-out cross-validation", 2, 4);
P("LODO-CV (10 usable folds) holds out all cells of one district per round. Random CV would overstate accuracy because neighboring cells share nearly identical features; LODO-CV tests the spatial generalization that a risk map actually claims.");
children.push(mkTable(
  ["Model", "ROC-AUC", "PR-AUC", "Selected"],
  [
    ["Logistic regression", "0.860", "0.197", "Baseline"],
    ["GBM, terrain+landcover only", "0.844", "0.355", "Intermediate (before road features)"],
    ["GBM, full 13 features", "0.912", "0.490", "Final model"],
  ],
  [3000, 1600, 1600, 2800],
));
cap("Table 3. LODO-CV scores. Adding major-road features raised AUC from 0.844 to 0.912.");
S("4.2 External validation", 2, 4);
P("At the 58 name-matched official simulation-based risk points (never used in training), mean predicted risk is 0.742 versus 0.001 in background cells (Mann-Whitney U, p = 3.79e-30). A model trained only on open features reproduces the spatial core of the authority's hydrodynamic judgment.");
children.push(fig("validation_evidence_en.png", 480, 184, "Validation evidence"));
cap("Figure 1. (a) LODO-CV scores; (b) predicted-risk distribution for background, training-label, and official validation cells.");
S("4.3 Interpretation", 2, 4);
P("Permutation importance (drop in PR-AUC over 10 repeats): built-up share 0.97, major-road length 0.50, mean slope 0.50, distance to nearest underpass 0.22. SHAP values (interventional, probability scale, 9-feature interpretation model with collinear features removed; additivity error < 1e-7) confirm these effects concentrate in the central city rather than being uniform across space. The ranking matches the mechanism of Beijing flooding: dense built-up cores, road corridors, and sunken underpasses.");
children.push(fig("importance_shap_en.png", 520, 245, "Feature importance and SHAP maps"));
cap("Figure 2. (a) Permutation importance; (b)-(e) per-cell SHAP contributions for the top four features.");
S("4.4 Risk surface", 2, 5);
children.push(fig("risk_continuous_dots_en.png", 300, 300, "Predicted risk map"));
cap("Figure 3. Continuous predicted-risk surface with the 139 official historic flood points overlaid (open circles).");

S("5. Limits", 1, 5);
B("Absolute probabilities should not be read literally at 0.5% prevalence; the supported claim is ranking, so we report ranks and validation, not calibrated probabilities.");
B("Suburban cells are label-free; the suburban risk surface is an extrapolation flagged for future measurement work.");
B("The label records government-confirmed flood points, not all flood events; monitoring intensity may vary across districts.");
B("The causal component is a documented design, not an estimate; treatment timing is only partially available.");

S("6. Responsible AI", 1, 5);
P("A public risk map can stigmatize neighborhoods flagged as high-risk (property values, insurance). Mitigation: grid-level rankings only, no address-level disclosure, and the label's central-city coverage limit is stated wherever the map is shown. All data are public; OSM under ODbL; official lists are government-published information; no personal data involved. GenAI (Kimi) was used for exploration, code drafting, and polishing; all outputs verified by the authors.");

S("7. Reproducibility", 1, 6);
P("pip install -r requirements.txt, then run the script chain in Table 2. Expected headline output: GBM AUC 0.912, PR-AUC 0.490, validation p approximately 4e-30. Code snapshot: GitHub commit c4f7668 in final-project/; data revision 29e351c on Hugging Face.");

S("8. Frontier Technology Roadmap", 1, 6);
S("8.1 Spatial graph neural networks", 2, 6);
P("Represent the 1-km grid as a graph (nodes = cells, edges = adjacency) and run message passing so each cell's risk aggregates its neighbors' features. This relaxes the independence assumption of tabular GBM and is the most direct route to improving suburban extrapolation, where neighbor signals replace missing labels. GAT variants can additionally learn directionality (upstream vs downstream influence). Candidate baselines: GCN, GraphSAGE, and physics-informed edge weights as in DUALFloodGNN (IJCAI 2026). Check: same LODO-CV protocol, looking for gains in suburban held-out folds.");
S("8.2 Physics-informed deep learning", 2, 6);
P("Encode physical priors (water flows downhill, mass conservation) into the model as structural constraints or loss terms rather than relying only on correlation learned from labels. Neural-operator approaches (e.g., FloodCast-style deep neural operators) report zero-shot generalization to ungauged areas, which is exactly the suburban setting of this project. Check: hold out one suburban district and compare against GBM under LODO-CV.");
S("8.3 Conditional diffusion models", 2, 7);
P("Flood nowcasting as conditional generation: a physics-guided denoising diffusion model generates ensembles of plausible inundation fields conditioned on forecast rainfall, replacing a single point prediction with a distribution and quantified uncertainty. Cost: heavy training and sequential sampling; needs process-level labels (inundation dynamics), so this remains a documented design rather than an implementation target for this course project. Reference: physics-guided conditional DDPM (arXiv 2026).");
S("8.4 AI-assisted label expansion", 2, 7);
P("Google's Groundsource methodology (2026) used Gemini to identify 2.6 million historical flood events from decades of public reports. The same idea applies to Beijing news archives and the 12345 citizen hotline, and is fully aligned with the digitization workflow already built for the official 139 points. Check: overlap rate between newly extracted points and the official list.");

S("9. References", 1, 7);
const refs = [
  "Beijing Water Authority (2022). Beijing urban flood-risk map, 2022 edition. swj.beijing.gov.cn.",
  "Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. Journal of Econometrics, 225(2), 200-230.",
  "Tang, Y. (2026). A spatially interpretable machine learning framework for urban waterlogging risk mapping in Beijing. PeerJ, 14, e20977.",
  "Acosta, C. M. M. V. V. H., et al. (2026). DUALFloodGNN: Physics-informed graph neural network for operational flood modeling. IJCAI 2026, 6408-6416.",
  "Physics-guided conditional denoising diffusion probabilistic model for flood forecasting (2026). arXiv:2611.31212.",
  "Copernicus GLO-90 DEM; ESA WorldCover 2021; OpenStreetMap contributors (2026), ODbL.",
];
for (const r of refs) children.push(para(run(r, { size: 20 }), { indent: { left: convertInchesToTwip(0.33), hanging: convertInchesToTwip(0.33) } }));

children.splice(6, 0, toc(tocEntries));

const doc = new Document({
  features: { updateFields: true },
  numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: "bullet", text: "\u2022", alignment: "left", style: { paragraph: { indent: { left: convertInchesToTwip(0.4), hanging: convertInchesToTwip(0.2) } } } }] }] },
  sections: [{
    properties: { page: { margin: { top: 1300, bottom: 1300, left: 1300, right: 1300 } } },
    headers: { default: new Header({ children: [para(run("Beijing Urban Flood Risk · Project Documentation", { size: 18, color: palette.light }), { alignment: AlignmentType.CENTER })] }) },
    footers: { default: new Footer({ children: [para(new TextRun({ children: [PageNumber.CURRENT] }), { alignment: AlignmentType.CENTER })] }) },
    children,
  }],
});

fs.writeFileSync(outputPath, await Packer.toBuffer(doc));
console.log("written", outputPath);
