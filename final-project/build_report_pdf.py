# -*- coding: utf-8 -*-
"""Build the STATS 201 progress report PDF (ReportLab, English)."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak, KeepTogether)
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
OUT = ROOT / "STATS201_Progress_Report_Beijing_Flood.pdf"

styles = getSampleStyleSheet()
BODY = ParagraphStyle("Body", parent=styles["Normal"], fontName="Times-Roman",
                      fontSize=9.3, leading=12.5, spaceAfter=5, textColor=HexColor("#1a1a1a"),
                      alignment=4)
TITLE = ParagraphStyle("T", parent=styles["Title"], fontName="Times-Bold", fontSize=14,
                       leading=17, alignment=1, spaceAfter=8)
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Times-Bold", fontSize=12,
                    leading=15, spaceBefore=8, spaceAfter=4, textColor=HexColor("#111111"),
                    keepWithNext=1)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Times-BoldItalic", fontSize=10.5,
                    leading=13, spaceBefore=6, spaceAfter=3, textColor=HexColor("#333333"),
                    keepWithNext=1)
CAP = ParagraphStyle("Cap", parent=styles["Normal"], fontName="Times-Italic", fontSize=8,
                     leading=10.5, textColor=HexColor("#555555"), spaceBefore=3, spaceAfter=4)
META = ParagraphStyle("Meta", parent=BODY, fontSize=8.3, leading=10.6)
REF = ParagraphStyle("Ref", parent=BODY, fontSize=9.5, leading=13, leftIndent=18, firstLineIndent=-18)

def P(t, s=BODY): return Paragraph(t, s)
def fig(path, w=10.5*cm, h=10.5*cm):
    return Image(str(path), width=w, height=h)

story = []

# ---------- PAGE 1 ----------
story.append(P("Mapping and Evaluating Urban Flood Risk in Beijing:<br/>From Official Flood-Point Records to a Reproducible 1-km Grid Model", TITLE))
story.append(P("Guoyuan Gu, Keyue Li, Yuwen Zhou", ParagraphStyle("author", parent=META, alignment=1, fontSize=11, spaceAfter=8)))
story.append(P("Submitted to STATS 201 Introduction to Machine Learning for Social Science, instructed by Prof. Luyao (Sunshine) Zhang, Duke Kunshan University.", META))
story.append(Spacer(1, 6))
story.append(P("<b>Acknowledgements.</b> The authors thank the midterm workshop participants for feedback on the Shanghai pilot, which motivated the switch to official government records, and the course teaching team for guidance on spatial cross-validation design.", META))
story.append(P("<b>Team Contribution Statement.</b> G.G., K.L., and Y.Z. jointly formulated the research question (Conceptualization). K.L. collected and processed the geospatial data, built the grid features and models, ran the validation, and produced the figures (Data curation, Methodology, Software, Validation, Visualization). G.G. and Y.Z. collected news reports and the official flood-point records and drafted the report (Data curation, Writing). All authors interpreted the findings, revised the report, and approved the submission.", META))
story.append(P("<b>Academic Integrity Pledge.</b> \u201cWe affirm that we produced and verified this work, credited all sources and contributions, and followed the course requirements for academic integrity, AI use, and data use.\u201d", META))
story.append(P("<b>GitHub \u00b7 course organization.</b> https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/tree/main/final-project \u00b7 commit c4f7668", META))
story.append(P("<b>Hugging Face \u00b7 course organization.</b> https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final \u00b7 revision 29e351c", META))

story.append(P("1. Question and contribution", H1))
story.append(P("Research question and social science context", H2))
story.append(P("Which 1-km grid cells in Beijing are most prone to urban pluvial flooding during intense rainfall, and has the Beijing Water Authority's annual flood-point remediation program causally reduced re-flooding at treated sites?"))
story.append(P("The intended users are municipal flood-control planners allocating a limited remediation budget across thousands of candidate sites. Urban flooding is among the most damaging climate risks for Chinese megacities: the July 2012 \u201c7\u00b721\u201d storm killed 79 people in Beijing, and underpass flooding recurs every summer monsoon. Since 2022, the Beijing Water Authority has published flood-risk maps listing 139 typical historic flood points, 244 sunken underpasses, and 64 model-simulated risk points, but only as image files, never as reusable structured data."))
story.append(P("Closest work and contribution", H2))
story.append(P("The closest work is a recent PeerJ study mapping flood susceptibility in Beijing with machine learning on field-sampled points. Three gaps remain: labels come from sampling rather than government-confirmed records; predictions are not validated against any independent official benchmark; and no causal component evaluates remediation policy. This project contributes: (1) the first digitized, geocoded, openly reusable dataset of the official flood-point records (139/139 points geocoded, plus the independent 64-point simulated-risk list); (2) a 1-km grid model trained on open terrain, land-cover, road-network and underpass features with leave-one-district-out spatial cross-validation; (3) validation against the authority's simulation-based risk list, never used in training; (4) a staggered difference-in-differences design (Callaway\u2013Sant'Anna) for the causal effect of remediation."))
story.append(KeepTogether([fig(FIG / "risk_continuous_map_en.png", w=5.9*cm, h=5.9*cm),
    P("<b>Figure 1.</b> Predicted urban flood risk in Beijing (1-km grid, 18,187 cells; final GBM). Warmer = higher predicted probability of containing a government-confirmed flood point; power-law color stretch (gamma = 0.3). Data: Copernicus GLO-90 DEM, ESA WorldCover 2021, OpenStreetMap; labels: Beijing Water Authority flood-risk map (2022).", CAP)]))
story.append(PageBreak())

# ---------- PAGE 2 ----------
story.append(P("2. Data and measurement", H1))
story.append(P("Data source and unit", H2))
story.append(P("The observation unit is a 1 km \u00d7 1 km grid cell over the Beijing municipality (18,187 cells, UTM Zone 50N). Each record is one cell with 13 features and one binary label. Dataset revision: Hugging Face dataset revision 29e351c."))
tbl_data = [
    ["Data", "Source", "Resolution", "Derived variables"],
    ["District boundaries", "Public GeoJSON", "16 districts", "CV grouping"],
    ["Elevation, Copernicus GLO-90", "ESA/Copernicus", "90 m", "elev_mean, elev_min, elev_std, slope_mean"],
    ["Land cover, WorldCover 2021", "ESA", "10 m", "built_share, water_share, dist_water_mean/min"],
    ["Tunnels / underpasses", "OpenStreetMap", "2,973 ways", "dist_underpass_min, n_underpass"],
    ["Major roads (motorway\u2013secondary)", "OpenStreetMap", "34,115 ways", "dist_road_min, road_len_km"],
    ["139 historic flood points", "Beijing Water Authority, 2022 ed.", "points", "Label (y)"],
    ["64 simulated risk points", "Same source", "points", "Independent validation set"],
]
t = Table(tbl_data, colWidths=[4.4*cm, 4.6*cm, 2.6*cm, 4.9*cm])
t.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
    ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
    ("LEADING", (0, 0), (-1, -1), 11),
    ("LINEABOVE", (0, 0), (-1, 0), 1.5, HexColor("#000000")),
    ("LINEBELOW", (0, 0), (-1, 0), 0.75, HexColor("#000000")),
    ("LINEBELOW", (0, -1), (-1, -1), 1.5, HexColor("#000000")),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(t)
story.append(P("<b>Table 1.</b> Data sources, resolution, and derived grid variables.", CAP))
story.append(P("Measurement and evidence quality", H2))
story.append(P("The label measures a government-confirmed flood location, not every flood event. The 139 points were transcribed from the official high-resolution risk-map attachment and geocoded via Photon (139/139 matched; five bridges on district borders are assigned to the district containing most of the bridge). Cells containing a flood point are positives (91 cells), and the training pool is 17,692 cells."))
story.append(P("Validity check: the model is validated against the authority's own 64 simulation-based risk points, an entirely separate measurement process (hydrodynamic modeling rather than incident records). A meaningful coverage gap remains: the official list covers the central city, the sub-center, and the Huilongguan\u2013Tiantongyuan area; suburban districts carry no labels, so predictions there are extrapolations."))
story.append(P("For the causal component, treatment timing comes from the Water Authority's annual remediation reports (e.g., four listed points remediated in 2021, including the Fengyu and Fengtai West railway underpasses; 19 sites in Haidian in 2023). The outcome is whether a treated point disappears from subsequent official lists and incident reports."))
story.append(KeepTogether([fig(FIG / "risk_continuous_dots_en.png", w=9.5*cm, h=9.5*cm),
    P("<b>Figure 2.</b> The continuous predicted-risk surface overlaid with the 139 official historic flood points (open circles). The near-complete concentration of points inside the warm-colored cells of the central city is the direct visual check that the label and the features agree spatially.", CAP)]))
story.append(PageBreak())

# ---------- PAGE 3 ----------
story.append(P("3. Method and evaluation", H1))
story.append(P("Main empirical purpose and design", H2))
story.append(P("The primary purpose is prediction: rank 1-km cells by flood susceptibility to support remediation prioritization. A gradient-boosting classifier (GBM) is compared against a logistic-regression baseline on the same 13 features. Because positives are rare (0.5% prevalence), model selection uses PR-AUC; ROC-AUC is reported for reference. The critical assumption is that the official list represents the true spatial distribution of flood-prone locations; the independent validation below partially tests it."))
story.append(P("For the causal component, the design is staggered difference-in-differences (Callaway\u2013Sant'Anna 2021, csdid): treatment time is the year a listed point was remediated; not-yet-treated listed points form the comparison group; pre-trends are examined through the points' co-occurrence in earlier official lists. At this draft stage the causal component is a documented design with descriptive evidence; estimation waits on the systematic year-by-year treatment roster."))
story.append(P("Evaluation", H2))
story.append(P("Prediction uses leave-one-district-out cross-validation (LODO-CV, 10 usable folds): all cells of one district are held out each round. Random CV would overstate accuracy because neighboring cells share nearly identical features; LODO-CV tests spatial generalization, which is the claim a risk map actually makes. The convincing bar set in advance: held-out ROC-AUC clearly above the logistic baseline, and a statistically significant elevation of predicted risk at the 64 official validation points (Mann\u2013Whitney U, one-sided)."))
story.append(fig(FIG / "importance_shap_en.png", w=16.2*cm, h=7.6*cm))
story.append(P("<b>Figure 3.</b> (a) Permutation importance of the final GBM (mean drop in PR-AUC over 10 repeats): built-up share dominates (0.97), followed by major-road length (0.50), mean slope (0.50) and distance to the nearest underpass (0.22). (b)\u2013(e) Spatial distribution of per-cell SHAP contributions for the top four features (9-feature interpretation GBM; interventional probability-scale SHAP, additivity error &lt; 1e-7). Red raises and blue lowers predicted risk. The global ranking matches the mechanism of Beijing flooding (dense built-up cores, road corridors, sunken underpasses), while the SHAP maps show these effects are concentrated in the central city rather than uniform across space.", CAP))
story.append(PageBreak())

# ---------- PAGE 4 ----------
story.append(P("4. Initial findings and response to feedback", H1))
story.append(P("Initial finding and limits", H2))
story.append(P("Under LODO-CV, logistic regression reaches AUC 0.860 / PR-AUC 0.197; GBM reaches AUC 0.912 / PR-AUC 0.490 and is selected as the final model. The decisive evidence is external: at the 58 name-matched official simulation-based risk points (never used in training), mean predicted risk is 0.742 versus 0.001 in the background (Mann\u2013Whitney U, p = 3.79e-30). A model trained only on open features reproduces the spatial core of the authority's hydrodynamic judgment. High-risk cells concentrate in the six central districts and the Huilongguan\u2013Tiantongyuan corridor, matching the 139 historic points."))
story.append(P("Two limits matter practically. First, absolute probabilities should not be read literally at this prevalence; the supported claim is about ranking, so we report ranks and validation, not calibrated probabilities. Second, suburban cells are label-free, so suburban risk on the map is an extrapolation flagged for future measurement work."))
story.append(P("Progress and next revision", H2))
story.append(P("Workshop feedback on the Shanghai pilot flagged that media-compiled flood labels carry severe reporting bias. Response: the label source was replaced with the digitized official Beijing ledger, tripling usable positives and enabling the independent official validation; major-road features were then added, raising GBM AUC from 0.844 to 0.912 (verified in model_metrics.csv and the commit history)."))
story.append(P("Week 6 feedback question", H2))
story.append(P("The causal outcome is \u201cdisappearance from subsequent official lists,\u201d but monitoring intensity itself may change after remediation. For a DiD built on administrative-list turnover, what sensitivity analysis best addresses this measurement-error concern?"))
story.append(fig(FIG / "validation_evidence_en.png", w=15.5*cm, h=5.9*cm))
story.append(P("<b>Figure 4.</b> (a) Leave-one-district-out CV scores for the logistic baseline and the final GBM. (b) Distribution of predicted risk in background cells, cells containing the 139 historic flood points (training labels), and cells containing the 58 name-matched official simulated risk points (never used in training); the official risk cells sit almost four orders of magnitude above the background (Mann\u2013Whitney U, p = 3.79e-30).", CAP))
story.append(PageBreak())

# ---------- OUTSIDE MAIN PAPER ----------
story.append(P("References", H1))
refs = [
    "Beijing Water Authority (2022). <i>Beijing urban flood-risk map, 2022 edition</i> (139 historic flood points; 244 sunken underpasses; 64 simulated risk points). swj.beijing.gov.cn.",
    "Callaway, B., &amp; Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. <i>Journal of Econometrics, 225</i>(2), 200\u2013230.",
    "ESA WorldCover (2021). <i>10 m global land-cover map</i>. esa-worldcover.org.",
    "Copernicus GLO-90 digital elevation model. European Space Agency.",
    "OpenStreetMap contributors (2026). Roads and tunnels extract for Beijing. openstreetmap.org, ODbL.",
    "Tang, Y. (2026). A spatially interpretable machine learning framework for urban waterlogging risk mapping in Beijing. <i>PeerJ, 14</i>, e20977. https://doi.org/10.7717/peerj.20977.",
]
for r in refs:
    story.append(P(r, REF))

story.append(P("Disclaimer", H1))
story.append(P("This is a course project. Predictions are grid-level susceptibility rankings from open data and are not an engineering basis for flood-control decisions. No simulated or illustrative evidence is used; all reported numbers come from runs archived in the GitHub repository."))

story.append(P("Responsible AI and Open Science statement", H1))
story.append(P("<b>Responsible AI and data governance.</b> Project-specific risk: a public risk map can stigmatize neighborhoods flagged as high-risk (property values, insurance). Mitigation: we report grid-level rankings only, avoid address-level disclosure, and state the label's central-city coverage limit wherever the map is shown. All data are public; OSM data under ODbL; official lists are government-published information. No personal data are involved."))
story.append(P("<b>Open Science and reproducibility.</b> Code and data versions: GitHub commit c4f7668, Hugging Face dataset revision 29e351c. Rerun: pip install -r requirements.txt, then python build_grid_features.py &amp;&amp; python merge_osm_features_v1.py &amp;&amp; python merge_road_features.py &amp;&amp; python train_model.py reproduces data/model_metrics.csv and all figures; expected headline output is GBM AUC 0.912, PR-AUC 0.490, and validation p \u2248 4e-30."))
story.append(P("<b>GenAI Use Statement.</b> The authors used a generative AI assistant (Kimi, Moonshot AI) during this project for topic exploration, code drafting and debugging, figure generation, and language polishing. All AI-assisted outputs were reviewed, verified, and revised by the authors, who take full responsibility for the final content of this report."))
story.append(PageBreak())

story.append(P("Appendix A \u00b7 Project-specific cheat sheet", H1))
story.append(fig(FIG / "cheatsheet_en.png", w=16.2*cm, h=8.95*cm))
story.append(P("<b>Figure A1.</b> Question (which cells flood; does remediation work) \u2192 data and measurement (unit: 1-km cell; label: official flood point; features: DEM, WorldCover, OSM roads/underpasses) \u2192 method (GBM with logistic baseline; staggered DiD design) \u2192 evaluation (LODO-CV; PR-AUC as primary metric; independent official 64-point validation) \u2192 evidence (AUC 0.912; validation p = 3.79e-30) \u2192 revision (media labels replaced by the official ledger; road features added). Arrows show that validation failures feed back to measurement (label coverage) and features. Labeled assumption: the official list represents the true spatial distribution of flood-prone locations. Labeled comparison: logistic vs GBM; predicted vs official risk points.", CAP))
story.append(P("<b>Editable source.</b> https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/blob/main/final-project/docs/cheatsheet.drawio", META))
story.append(Spacer(1, 8))

story.append(P("Appendix B \u00b7 Future research roadmap", H1))
story.append(P("<b>What future researchers can build on.</b> The digitized official flood-point dataset (139 + 64 points, geocoded) is directly reusable. The boundary that motivates follow-up: official labels cover only the central city, so suburban risk is extrapolated."))
story.append(P("<b>Why this is the main method now.</b> The question is predictive ranking under rare positives, so GBM with PR-AUC-based selection fits the evidence the data can support. A causal claim about remediation needs a year-by-year treatment roster that is only partially available today."))
for item in [
    "<b>1. Data and measurement.</b> Add suburban labels via Water Authority district ledgers and 12345 citizen flood complaints. Check: overlap rate with the official list. <i>(proposed)</i>",
    "<b>2. Explanation.</b> Decompose why road and underpass features dominate by adding drainage-network density and imperviousness. Check: SHAP interaction analysis. <i>(proposed)</i>",
    "<b>3. Prediction.</b> Move to event-level prediction with hourly rainfall rasters (CMFD). Check: hold out one storm event as a temporal test. <i>(proposed)</i>",
    "<b>4. Causal inference.</b> Estimate remediation effects with staggered DiD, outcome = disappearance from subsequent official lists. Check: event-study pre-trends and placebo treatment years. <i>(proposed)</i>",
    "<b>5. Optimization.</b> Allocate a fixed remediation budget across cells by predicted risk \u00d7 population exposure. Check: rank correlation with the authority's actual remediation sequence. <i>(proposed)</i>",
    "<b>6. Frontier method.</b> Test a graph neural network over grid adjacency. Check: same LODO-CV protocol against GBM, looking for gains in suburban districts. <i>(proposed)</i>",
]:
    story.append(P(item))
story.append(P("<b>Return to the scientific advance cycle.</b> If errors cluster in suburban districts, improve measurement (direction 1), respecify features (direction 2), and re-run the same evaluation before any causal claim."))


def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFont("Times-Roman", 8)
    canvas.setFillColor(HexColor("#888888"))
    canvas.drawRightString(w - 2.5*cm, 1.2*cm, f"Page {doc.page}")
    canvas.drawString(2.5*cm, 1.2*cm, "STATS 201 Progress Report \u00b7 Gu, Li & Zhou")
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4, topMargin=2.2*cm, bottomMargin=2*cm,
                        leftMargin=2.5*cm, rightMargin=2.5*cm,
                        title="STATS 201 Progress Report: Urban Flood Risk in Beijing", author="Guoyuan Gu, Keyue Li, Yuwen Zhou")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("saved", OUT)
