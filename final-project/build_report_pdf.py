# -*- coding: utf-8 -*-
"""Build the revised STATS 201 Beijing flood report from Gu's revised content."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak, KeepTogether)

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
OUT = ROOT / "STATS201_Beijing_Flood_Report_Updated.pdf"
GITHUB = "https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/tree/main/final-project"
HF = "https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final"
GIT_COMMIT = "f3dca35ae5549dd85bd88787b1ad857a16962d35"
HF_REVISION = "be755a297b5489e87c2d47702add8728b4e7bc92"

styles = getSampleStyleSheet()
BODY = ParagraphStyle("Body", parent=styles["Normal"], fontName="Times-Roman",
                      fontSize=8.35, leading=10.2, spaceAfter=4,
                      textColor=HexColor("#1a1a1a"), alignment=4)
TITLE = ParagraphStyle("T", parent=styles["Title"], fontName="Times-Bold",
                       fontSize=13, leading=15.5, alignment=1, spaceAfter=6)
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Times-Bold",
                    fontSize=11.5, leading=13.5, spaceBefore=6, spaceAfter=3,
                    textColor=HexColor("#111111"), keepWithNext=1)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Times-BoldItalic",
                    fontSize=9.7, leading=11.5, spaceBefore=4, spaceAfter=2,
                    textColor=HexColor("#333333"), keepWithNext=1)
CAP = ParagraphStyle("Cap", parent=styles["Normal"], fontName="Times-Italic",
                     fontSize=7.3, leading=9.0, textColor=HexColor("#555555"),
                     spaceBefore=2, spaceAfter=3)
META = ParagraphStyle("Meta", parent=BODY, fontSize=7.25, leading=8.7, spaceAfter=3)
REF = ParagraphStyle("Ref", parent=BODY, fontSize=8.0, leading=9.9,
                     spaceAfter=2, leftIndent=16, firstLineIndent=-16)
TABLE = ParagraphStyle("Table", parent=BODY, fontSize=7.4, leading=9.1,
                       spaceAfter=0, alignment=0)
TABLE_HEAD = ParagraphStyle("TableHead", parent=TABLE, fontName="Times-Bold")
ROADMAP = ParagraphStyle("Roadmap", parent=BODY, fontSize=7.0, leading=8.6,
                         spaceAfter=0, alignment=0)
ROADMAP_HEAD = ParagraphStyle("RoadmapHead", parent=ROADMAP, fontName="Times-Bold")


def P(text, style=BODY):
    return Paragraph(text, style)


def fig(path, w=10.5*cm, h=10.5*cm):
    return Image(str(path), width=w, height=h)


def link(label, url):
    return f'<a href="{url}" color="#1a1a1a">{label}</a>'


def three_line(table):
    table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.5, HexColor("#000000")),
        ("LINEBELOW", (0, 0), (-1, 0), 0.75, HexColor("#000000")),
        ("LINEBELOW", (0, -1), (-1, -1), 1.5, HexColor("#000000")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return table


story = []

# Page 1
story.append(P("Mapping and Evaluating Urban Flood Risk in Beijing<br/>From Official Flood-Point Records to a Reproducible 1-km Grid Model", TITLE))
story.append(P("Guoyuan Gu, Keyue Li, and Yuwen Zhou", ParagraphStyle("Author", parent=META, alignment=1, fontSize=11, spaceAfter=8)))
story.append(P("STATS 201 Introduction to Machine Learning for Social Science, Prof. Luyao (Sunshine) Zhang, Duke Kunshan University.", META))
story.append(Spacer(1, 5))
story.append(P("<b>Acknowledgements.</b> The authors thank the midterm workshop participants for feedback on the Shanghai pilot, which motivated the switch to official government records, and the course teaching team for guidance on spatial cross-validation design.", META))
story.append(P("<b>Team Contribution Statement.</b> G.G., K.L., and Y.Z. jointly formulated the research question (Conceptualization). K.L. collected and processed the geospatial data, built the grid features and models, ran the validation, and produced the figures (Data curation, Methodology, Software, Validation, Visualization). G.G. and Y.Z. collected news reports and the official flood-point records and drafted the report (Data curation, Writing). All authors interpreted the findings, revised the report, and approved the submission.", META))
story.append(P("<b>Academic Integrity Pledge.</b> Each author affirms: “I have neither given nor received any unacknowledged aid on this project.” Guoyuan Gu, 2026-12-06; Keyue Li, 2026-12-06; Yuwen Zhou, 2026-12-06.", META))
story.append(P(f"<b>GitHub course repository.</b> {link(GITHUB, GITHUB)} · commit {GIT_COMMIT[:7]}", META))
story.append(P(f"<b>Hugging Face course dataset.</b> {link(HF, HF)} · revision {HF_REVISION[:7]}", META))

story.append(P("1. Question and contribution", H1))
story.append(P("Research question and social science context", H2))
story.append(P("The July 2012 Beijing rainstorm caused 79 deaths (Zhang et al., 2013). Subsequent research identified urban roads and densely populated areas as particularly susceptible to waterlogging (Yan et al., 2024). For municipal flood-control planners working with limited budgets, this raises two practical questions about where to prioritize inspections and drainage improvements and whether completed remediation has reduced repeat flooding."))
story.append(P("<b>Research question.</b> Which 1-km grid cells in Beijing are most susceptible to pluvial flooding caused by heavy rainfall? As a follow-up, has the Beijing Water Authority’s annual flood-point remediation program reduced documented re-flooding at treated sites?"))
story.append(P("Closest work and contribution", H2))
story.append(P("Research in Beijing shows that machine learning can identify flood-prone locations even when historical records are sparse. Zhao et al. (2019) improved prediction by incorporating unlabeled locations. Yan et al. (2024) found that combining models improved predictive performance, and Wang et al. (2024) showed that the importance of drainage-related predictors varied by site. These three studies evaluated their models using random splits of labeled locations. Tang (2026) used municipal flood records and accounted for spatial dependence through geographically blocked validation."))
story.append(P("We build on this work by geocoding 139 official historical flood points into a reusable 1-km grid dataset, holding out entire districts to test whether the rankings transfer geographically, and checking agreement with a separate set of flood-prone locations identified by the Water Authority’s simulations (Beijing Water Authority, 2022). To investigate whether remediation reduces repeat flooding, we propose a staggered difference-in-differences analysis comparing remediated sites with sites awaiting treatment once annual treatment records and comparable follow-up observations are available."))
story.append(KeepTogether([fig(FIG / "risk_continuous_map_en.png", w=5.7*cm, h=5.7*cm),
    P("<b>Figure 1.</b> Beijing’s predicted flood susceptibility. Warmer colors indicate higher GBM ranking scores across 18,187 1-km cells (power-law color scale, γ = 0.3). Sources: Copernicus GLO-90 (European Space Agency, 2026), ESA WorldCover 2021 (Zanaga et al., 2022), OpenStreetMap contributors (2026), and Beijing Water Authority (2022).", CAP)]))
story.append(PageBreak())

# Page 2
story.append(P("2. Data and measurement", H1))
story.append(P("Data source and unit", H2))
story.append(P(f"The observation unit is a 1 km × 1 km grid cell over the Beijing municipality (18,187 cells, UTM Zone 50N). Each record includes 13 predictors and a binary label. The processed grid file includes the <font face='Courier'>y</font> label. The Hugging Face dataset is pinned at revision {HF_REVISION[:7]}."))
rows = [
    ["Data", "Source", "Resolution or scope", "Example derived variables"],
    ["District boundaries", "DataV.GeoAtlas (2026)", "16 districts", "Cross-validation grouping"],
    ["Elevation", "Copernicus GLO-90 (European Space Agency, 2026)", "90 m DSM", "Mean, minimum and SD of elevation; mean slope"],
    ["Land cover", "ESA WorldCover 2021 v200 (Zanaga et al., 2022)", "10 m", "Built-up and water shares; distance to water"],
    ["Tunnels and underpasses", "OpenStreetMap contributors (2026)", "2,973 ways", "Nearest underpass distance; underpass count"],
    ["Major roads", "OpenStreetMap contributors (2026)", "34,115 ways", "Nearest road distance; major-road length"],
    ["139 historical flood points", "Beijing Water Authority (2022)", "Point locations, 2011–2021", "Binary cell label"],
    ["64 simulated-risk points", "Beijing Water Authority (2022)", "Point locations", "Separate validation inventory"],
]
table = Table([[P(c, TABLE_HEAD if i == 0 else TABLE) for c in row] for i, row in enumerate(rows)],
              colWidths=[3.1*cm, 5.0*cm, 3.2*cm, 5.2*cm], repeatRows=1)
story.append(three_line(table))
story.append(P("<b>Table 1.</b> Data sources, resolution or scope, and example derived variables. OpenStreetMap attributes and licensing follow the ODbL notice; district boundaries come from the exact Beijing response at geo.datav.aliyun.com/areas_v3/bound/110000_full.json.", CAP))
story.append(P("Measurement and evidence quality", H2))
story.append(P("The label identifies a grid cell containing a flood location documented by the Beijing Water Authority (2022), whose 2022 inventory covers historical points recorded during 2011–2021. We transcribed all 139 historic points and geocoded them using Photon (Komoot, 2026); all 139 were matched. We assigned five bridges on district borders to the district containing most of each bridge. The points fell in 91 positive cells within a training pool of 17,692 cells."))
story.append(P("The 2022 inventory primarily covers the central city, the sub-center, and the Huilongguan–Tiantongyuan area; the Authority cautions that it is not a complete risk inventory (Beijing Water Authority, 2022). Rankings in suburban areas without historical labels are therefore extrapolations. For a comparison based on a separate measurement process, we use the Authority’s hydrodynamic simulation inventory. Of the 64 listed locations, 58 were name-matched for validation."))
story.append(P("Annual remediation reporting documents activity at sites including the Fengyu and Fengtai West railway underpasses, but does not provide a complete annual treatment roster (Haidian District People’s Government, 2021). A separate official gazette reports 19 waterlogging sites treated in Haidian in 2023 (Haidian District People’s Government, 2024). These examples are descriptive and are not used as causal estimates."))
story.append(P("On 4 December 2026, we submitted a government-information request to the Beijing Water Authority for annual flood-point records, remediation dates and status, and available geographic identifiers. Application portal: <a href='https://swj.beijing.gov.cn/zwgk/zfxxgk/ysqgk/' color='#1a1a1a'>https://swj.beijing.gov.cn/zwgk/zfxxgk/ysqgk/</a>; query number: <b>Y26047901</b>. No requested records have been received; the causal analysis remains proposed.", ParagraphStyle("ApplicationLeft", parent=BODY, alignment=0)))
story.append(KeepTogether([fig(FIG / "risk_continuous_dots_en.png", w=7.6*cm, h=7.6*cm),
    P("<b>Figure 2.</b> Recorded flood points overlaid on the GBM susceptibility map. Open circles mark the 139 historical points used to construct training labels. The overlay shows in-sample spatial agreement. Sources: study grid features and Beijing Water Authority (2022).", CAP)]))
story.append(PageBreak())

# Page 3
story.append(P("3. Method and evaluation", H1))
story.append(P("Main empirical purpose and design", H2))
story.append(P("Our primary purpose is to rank Beijing’s 1-km grid cells by their susceptibility to pluvial flooding during intense rainfall, helping municipal planners prioritize sites for further assessment and remediation. We use a supervised binary classification design with 13 predictors describing terrain, land cover, major roads, and underpasses. A cell is labeled positive if it contains at least one flood point documented by the Beijing Water Authority (2022). Because the official inventory primarily covers urban areas, we interpret model scores as relative susceptibility rankings based on the available records."))
story.append(P("Our main model is a tree-based gradient boosting machine (GBM). It builds an ensemble one tree at a time, fitting each new tree to the negative gradient of the current model’s classification loss (Friedman, 2001). Tree splits allow GBM to learn nonlinear thresholds and interactions directly from the data (Natekin & Knoll, 2013). For example, a high share of built-up land may be more predictive of flooding in flatter cells, where runoff can accumulate. We use logistic regression as a baseline with the same predictors and district-level splits. Because only about 0.5% of training cells contain a recorded flood point, we use PR-AUC for model selection and report ROC-AUC as a complementary metric."))
story.append(P("For the remediation question, we propose a staggered difference-in-differences design (Callaway & Sant’Anna, 2021). Once the requested multi-year records are available, we will construct a site-year panel, define treatment cohort <i>g</i> by completion year, and estimate group-time effects ATT(<i>g,t</i>) using not-yet-treated sites as controls. The primary outcome is documented repeat flooding; official-list turnover is secondary because publication practices may change. We will inspect event-study pre-trends, test placebo treatment years, and assess spillovers to nearby untreated sites. No causal effect has yet been estimated."))
story.append(P("Evaluation", H2))
story.append(P("We use leave-one-district-out cross-validation (LODO-CV), holding out every cell in one district per round across 10 usable folds. This tests geographic transfer and limits the influence of nearby cells with similar features on test results. The evaluation looks for higher held-out performance than logistic regression and checks whether the 58 matched official simulated-risk points receive higher scores than background cells using a one-sided Mann–Whitney U test. The simulation inventory was held apart from training."))
story.append(fig(FIG / "importance_shap_en.png", w=16.2*cm, h=7.6*cm))
story.append(P("<b>Figure 3.</b> GBM feature importance and spatial contributions. (a) Permutation importance over 10 repeats, measured by mean drop in PR-AUC. Built-up share ranks first (0.97), followed by major-road length and mean slope (0.50 each) and distance to the nearest underpass (0.22). (b–e) Interventional SHAP maps for a separate nine-feature interpretation GBM, with additivity error below 0.0000001. Red raises the model score and blue lowers it. Contributions are concentrated in the central city.", CAP))
story.append(PageBreak())

# Page 4
story.append(P("4. Initial findings and response to feedback", H1))
story.append(P("Initial findings and limits", H2))
story.append(P("Under LODO-CV, logistic regression achieved ROC-AUC 0.860 and PR-AUC 0.197. The GBM achieved ROC-AUC 0.912 and PR-AUC 0.490 and was selected as the final model. The mean model score at matched official simulated-risk locations was 0.742, compared with 0.001 for the background (one-sided Mann–Whitney U, p = 3.79 × 10<super>-30</super>). Of the 64 listed simulation points, 58 were name-matched. Figure 4 displays 38 distinct simulated-risk grid cells."))
story.append(P("Higher-ranked cells concentrate in the six central districts and the Huilongguan–Tiantongyuan corridor, where many historical flood points occur. The analysis supports relative rankings across locations covered by the records. Suburban rankings rely on extrapolation, and model scores have not been calibrated as absolute flood probabilities."))
story.append(P("Relevance to the UN Sustainable Development Goals", H2))
story.append(P("The results speak directly to SDG 11 (Sustainable Cities and Communities), target 11.5: by 2030, significantly reduce the number of deaths and the number of people affected, and substantially decrease direct economic losses, caused by disasters, including water-related disasters. A reproducible and spatially validated susceptibility ranking gives municipal drainage agencies a defensible basis for prioritizing inspection and remediation where historical losses concentrate, and the proposed staggered difference-in-differences evaluation would then measure whether treated sites show reduced recurrence, turning a static risk description into an instrument for tracking target 11.5. The stakeholder is the Beijing Water Authority and district drainage agencies; the measurable indicator is the recurrence rate at treated sites; the trade-off is that prioritizing well-documented central districts may under-serve under-labeled suburbs, which is why measurement improvement leads our roadmap."))
story.append(P("Progress and next revision", H2))
story.append(P("Workshop feedback on the Shanghai pilot identified reporting bias in media-compiled labels. We switched to the digitized official Beijing inventory, tripling usable positives and enabling comparison with the official simulation inventory. Adding major-road features raised the GBM ROC-AUC from 0.844 to 0.912, as recorded in model_metrics.csv and the repository history. We also added the binary label to the processed grid table and pinned the public code and data revisions reported on page 1."))
story.append(P("Week 6 feedback question", H2))
story.append(P("Can documented repeat incidents serve as the primary outcome once comparable follow-up records are available? We plan to compare those results with official-list turnover as a secondary outcome because monitoring or publication practices may change after remediation. The submitted information request is intended to supply the multi-year treatment and outcome records needed for that comparison."))
story.append(P("Author reflections", H2))
story.append(P("<b>Keyue Li.</b> The measurement-before-modeling pathway changed my decision to digitize, geocode and checksum every source before any training; without that step the label errors would have been invisible. The artifact I carry forward is the manifest-based reproducible pipeline, for future collaborators and reviewers who need to verify results independently. <b>Guoyuan Gu.</b> Peer review changed how I write the roadmap: feedback that our draft mixed observed results with plans led me to separate observed evidence from proposed analysis explicitly. The artifact I carry forward is the structured roadmap format (question, data, evaluation check), for thesis and grant proposal writing. <b>Yuwen Zhou.</b> Preparing the exhibition poster taught me that a map is a claim that needs a unit, a source and a stated limit; the artifact I carry forward is the one-checkable-finding poster discipline, for presenting technical results to non-specialist audiences.", REF))
story.append(fig(FIG / "validation_evidence_en.png", w=15.5*cm, h=5.9*cm))
story.append(P("<b>Figure 4.</b> Held-out model performance and validation-score distributions. (a) LODO-CV scores for logistic regression and the final GBM. (b) Model-score distributions for the 18,096 background cells and 91 historical-positive cells shown, and 38 distinct cells containing matched official simulated-risk points. Sources: authors’ model outputs and Beijing Water Authority (2022).", CAP))
story.append(PageBreak())

# References and statements
story.append(P("References", H1))
refs = [
    ("Baker, A., Callaway, B., Cunningham, S., Goodman-Bacon, A., & Sant’Anna, P. H. C. (2026). Difference-in-differences designs: A practitioner’s guide. <i>Journal of Economic Literature, 64</i>(2), 498–557. ", "https://doi.org/10.1257/jel.20251650"),
    ("Beijing Water Authority. (2022, July 7). <i>Notice on publishing the 2022 Beijing urban waterlogging risk map</i> [In Chinese]. ", "https://swj.beijing.gov.cn/swdt/tzgg/202207/t20220707_2766190.html"),
    ("Bista, A., Paus, K. A. H., & Seifert-Dähnn, I. (2025). Multi-objective optimization of nature-based solutions in urban stormwater management: A scoping review. <i>Environmental Modelling & Software, 194</i>, 106659. ", "https://doi.org/10.1016/j.envsoft.2025.106659"),
    ("Callaway, B., & Sant’Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. <i>Journal of Econometrics, 225</i>(2), 200–230. ", "https://doi.org/10.1016/j.jeconom.2020.12.001"),
    ("Chowdhury, S. T., Yasmin, F., Tanni, M. M. P., Rahman, M., Sarwar, H., & Tin, T. T. (2026). A systematic review of flood prediction (2018–2025): Flood categories, input features, and machine learning, deep learning and hybrid approaches. <i>Watershed Ecology and the Environment, 8</i>, 185–207. ", "https://doi.org/10.1016/j.wsee.2026.03.002"),
    ("DataV.GeoAtlas. (2026). <i>Beijing municipality and district boundaries</i> [GeoJSON; code 110000_full]. Retrieved November 2026, from ", "https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json"),
    ("European Space Agency. (2026). <i>Copernicus DEM GLO-90</i> [Digital surface model]. ", "https://doi.org/10.5270/ESA-c5d3d65"),
    ("Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. <i>The Annals of Statistics, 29</i>(5), 1189–1232. ", "https://doi.org/10.1214/aos/1013203451"),
    ("Haidian District People’s Government. (2021, April 19). <i>Water affairs system advances remediation of major urban waterlogging sites</i> [In Chinese]. ", "http://hdzx.bjhd.gov.cn/2019/zxyx/szxw/202104/t20210419_4462250.shtml?type=computer"),
    ("Haidian District People’s Government. (2024). <i>Haidian District government gazette</i> (No. 1; 2023 work report) [In Chinese]. ", "https://zyk.bjhd.gov.cn/jbdt/auto10489_51767/zfgb/202406/P020240613573170329957.pdf"),
    ("Komoot. (2026). <i>Photon</i> [Geocoding service]. Retrieved November 2026, from ", "https://photon.komoot.io/"),
    ("M, Y., & S, S. (2026). A comprehensive survey on clustering algorithms: Concepts, taxonomy with nature-inspired meta-heuristic approaches and performance metrics. <i>Humanities and Social Sciences Communications</i>. ", "https://doi.org/10.1057/s41599-026-08506-z"),
    ("Miao, X., Morton, O., Bousfield, C. G., Werden, L. K., Thomas, S. M., Crowther, T. W., Ryan, C. M., & Edwards, D. P. (2026). Restoration-driven positive and negative leakage in sub-Saharan Africa. <i>Nature Sustainability</i>. ", "https://doi.org/10.1038/s41893-026-01936-2"),
    ("Natekin, A., & Knoll, A. (2013). Gradient boosting machines, a tutorial. <i>Frontiers in Neurorobotics, 7</i>, Article 21. ", "https://doi.org/10.3389/fnbot.2013.00021"),
    ("OpenStreetMap contributors. (2026). <i>OpenStreetMap copyright and license</i> [ODbL data; Beijing roads and tunnels extract retrieved November 2026]. ", "https://www.openstreetmap.org/copyright"),
    ("Tang, Y. (2026). A spatially interpretable machine learning framework for urban waterlogging risk mapping in Beijing. <i>PeerJ, 14</i>, e20977. ", "https://doi.org/10.7717/peerj.20977"),
    ("Wang, Z., Lyu, H., & Zhang, C. (2024). Urban pluvial flood susceptibility mapping based on a novel explainable machine learning model with synchronous enhancement of fitting capability and explainability. <i>Journal of Hydrology, 642</i>, 131903. ", "https://doi.org/10.1016/j.jhydrol.2024.131903"),
    ("Yan, M., Yang, J., Ni, X., Liu, K., Wang, Y., & Xu, F. (2024). Urban waterlogging susceptibility assessment based on hybrid ensemble machine learning models: A case study in the metropolitan area in Beijing, China. <i>Journal of Hydrology, 630</i>, 130695. ", "https://doi.org/10.1016/j.jhydrol.2024.130695"),
    ("Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., Wevers, J., Cartus, O., Santoro, M., Fritz, S., Lesiv, M., Herold, M., Tsendbazar, N.-E., Xu, P., Ramoino, F., & Arino, O. (2022). <i>ESA WorldCover 10 m 2021 v200</i> [Data set]. Zenodo. ", "https://doi.org/10.5281/zenodo.7254221"),
    ("Zhang, D.-L., Lin, Y., Zhao, P., Yu, X., Wang, S., Kang, H., & Ding, Y. (2013). The Beijing extreme rainfall of 21 July 2012: ‘Right results’ but for wrong reasons. <i>Geophysical Research Letters, 40</i>(7), 1426–1431. ", "https://doi.org/10.1002/grl.50304"),
    ("Zhao, G., Pang, B., Xu, Z., Peng, D., & Xu, L. (2019). Assessment of urban flood susceptibility using semi-supervised machine learning model. <i>Science of the Total Environment, 659</i>, 940–949. ", "https://doi.org/10.1016/j.scitotenv.2018.12.217"),
]
for text, url in refs:
    story.append(P(text + link(url, url), REF))

story.append(P("Responsible AI and open science", H1))
story.append(P("<b>Scope.</b> This course project reports grid-level susceptibility rankings for research and prioritization. Engineering decisions require site-specific assessment. The official simulated-risk locations serve as a separate evaluation benchmark."))
story.append(P("<b>Data governance.</b> A public map can stigmatize neighborhoods classified as high susceptibility. We report grid-level results, avoid address-level disclosure, and identify coverage gaps. Inputs are public, and OpenStreetMap data are available under the Open Database License. The study uses no personal data. The application query number is reported for reproducibility; the query password is excluded from the report and public repositories."))
story.append(P(f"<b>Open science and reproducibility.</b> Repository commit {GIT_COMMIT[:7]} and dataset revision {HF_REVISION[:7]} are linked on page 1. After installing requirements.txt, run geocode_139.py, build_grid_features.py, dist_water.py, pull_osm_tunnels.py, merge_osm_features_v1.py, pull_osm_roads.py, merge_road_features.py, add_labels.py, and train_model.py in that order. The training script checks for stale labels. Expected results in data/model_metrics.csv are GBM ROC-AUC 0.912, PR-AUC 0.490, and validation p ≈ 4 × 10<super>-30</super>."))
story.append(P("<b>GenAI Use Statement.</b> The project team used Kimi (Moonshot AI) for topic exploration, code drafting and debugging, figure generation, language polishing, source verification, and report integration. ChatGPT assisted with revisions to the research context and methods, the Appendix B roadmap, and report integration and formatting. The authors are responsible for verifying the sources, analyses, and final text."))
story.append(PageBreak())

# Appendix A
story.append(P("Appendix A · Project-specific cheat sheet", H1))
story.append(fig(FIG / "cheatsheet_en.png", w=16.2*cm, h=8.95*cm))
story.append(P("<b>Figure A1.</b> Project method map. The map links the research questions, measurement, methods, evaluation, evidence, and revision cycle. The 2022 simulation inventory listed 64 locations, 58 of which were matched for evaluation. Spatial inference is limited by coverage in the historical inventory."))
story.append(P(f"<b>Editable source.</b> {link('Open the original Appendix A draw.io source in GitHub', 'https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/blob/main/final-project/docs/cheatsheet.drawio')}", META))
story.append(Spacer(1, 8))
story.append(P("Observed evidence versus proposed analysis", H2))
story.append(P("The observed results are the digitized inventories, processed grid features and labels, model-performance estimates, and independent simulation-inventory validation. The government-information request has been submitted but no multi-year records have been received. Accordingly, all treatment-effect estimates, storm-level prediction, optimization, spillover, and frontier-method analyses in Appendix B remain proposed."))
story.append(PageBreak())

# Appendix B
story.append(P("Appendix B · Future research roadmap", H1))
story.append(P("<b>Current basis.</b> The reusable basis contains 139 geocoded historical flood points, 64 simulated-risk locations, and an 18,187-cell grid. GBM ranks susceptibility against logistic regression using PR-AUC. Historical reports primarily cover the central city and selected urban areas. The directions below extend Gu’s revised roadmap; none is presented as completed evidence."))
roadmap_rows = [
    ["Direction", "Research purpose and design", "Data and method", "Evaluation and source"],
    ["1 · Data and measurement", "Build a geocoded inventory from district Water Authority ledgers and available 12345 reports. Which incidents recur, and where is reporting incomplete?", "Match incidents by location and date, record reporting coverage, and manually verify a sample across districts.", "Check overlap with the official list; omit districts and test coverage sensitivity."],
    ["2 · Explanation", "Identify recurring terrain and infrastructure profiles and where they are concentrated.", "Terrain, built-up share, roads, underpasses and drainage indicators. Standardize, run PCA, then cluster cells with k-means (M & S, 2026).", "Omit individual districts and check whether similar profiles emerge."],
    ["3 · Prediction", "Predict documented flooding during an unseen storm using inputs available at forecast issuance.", "Cell-storm panel with static features X and storm rainfall R. Train storm-level GBM and logistic regression (Chowdhury et al., 2026).", "Hold out entire later storms; compare PR-AUC and recall at a fixed alert budget."],
    ["4 · Causal inference", "Does documented re-flooding decline after remediation? Estimate ATT(g,t) for sites completed in cohort g and observed in year t.", "Requested site-year incidents, completion dates, rainfall, baseline severity and reporting coverage. Use Callaway–Sant’Anna DiD with not-yet-treated controls (Baker et al., 2026).", "Check pre-trends and placebo dates; use official-list disappearance as secondary. Test buffers and exclude controls exposed to completed projects."],
    ["5 · Optimization", "Which feasible projects most reduce population exposure under a fixed annual budget?", "Candidate projects, costs, exposed population and modeled benefits. Solve binary integer optimization and update each budget round (Bista et al., 2025).", "Compare with GBM ranking under the same budget; vary costs and benefits."],
    ["6 · Frontier method", "Test whether flooding falls or rises near completed projects, and whether graph models improve geographic transfer.", "Compare cells around completed projects with cells around comparable awaiting sites. Miao et al. (2026) is a spatial-leakage methodological analogy, not flood evidence.", "Check pre-trends, vary buffers and exclude exposed controls. Benchmark a graph neural network under the same LODO-CV protocol."],
]
roadmap_table = Table([[P(c, ROADMAP_HEAD if i == 0 else ROADMAP) for c in row] for i, row in enumerate(roadmap_rows)],
                      colWidths=[2.6*cm, 4.5*cm, 5.0*cm, 4.4*cm], repeatRows=1)
story.append(three_line(roadmap_table))
story.append(Spacer(1, 7))
story.append(P("<b>Immediate causal trigger.</b> If the Beijing Water Authority provides usable multi-year records, the next step is to construct the site-year panel, harmonize geographic identifiers, document monitoring coverage, and then estimate the proposed DiD. If records are incomplete or noncomparable, the team will report that limitation rather than infer treatment effects from isolated remediation examples."))
story.append(P("<b>Return to the scientific advance cycle.</b> Improve sparse reporting coverage, revise drainage or rainfall features where errors persist, and repeat held-out evaluation before any causal or optimization claim."))
story.append(PageBreak())

# Appendix C
story.append(P("Appendix C · Peer evaluations and major revisions", H1))
story.append(P("<b>Review we gave.</b> At the five-team roundtable (2 December 2026) we reviewed four peer projects. Suggestions we offered: to the robot plan-ranking project, collect pre-execution diagnostics so ranking errors can be attributed to planning rather than execution; to the abusive-language detection project, add subgroup-specific model evaluation; to the digital-skill-premium project, document reproducible data cleaning, source tracking and duplication detection. We recorded each project’s question, method and data on the roundtable sheet and noted citation directions in both directions (class-only records)."))
story.append(P("<b>Review we received and our responses.</b> The roundtable sheet identified Tang (2026) as our closest paper, with XGBoost and SHAP, and suggested independently verifying all geocoded points; peers named our leave-one-district-out spatial validation as a method they could cite. Our self-review sheet the same day marked two items as needing revision: the uncited July 2012 fatality claim on page 1, and undocumented random seeds in train_model.py. Instructor feedback after the progress report requested full data reproducibility with source citations, an explicit frontier-method comparison, and contact with the Beijing government for time-series outcome data."))
story.append(P("<b>Decisions and changes.</b> (1) July 2012 claim: adopted; the claim is now cited (Zhang et al., 2013, page 1). Check: page 1 sentence and reference list. (2) Random seeds: adopted; random_state=0 is now set for the GBM and permutation importance in train_model.py. (3) Closest-paper suggestion: adopted; Tang (2026) is now discussed on page 1 and cited. (4) Independent geocode verification: partially adopted; per-point geocoding evidence images (t139_g*.png) are retained in the repository, and a full blind audit is deferred to Appendix B direction 1 because label coverage, not coordinate error, is the binding limitation. (5) Reproducibility feedback: adopted; binary labels were added to the processed grid table, every source file and checksum is listed in data_manifest.csv, and pinned GitHub and Hugging Face revisions are reported on page 1. (6) Frontier feedback: adopted; the frontier component is now a specific adaptation of Miao et al. (2026). (7) Time-series feedback: adopted; the government-information request was filed on 4 December 2026 (query number Y26047901, page 2)."))
story.append(P("<b>Major revisions across parts.</b> Data and measurement: source citations rebuilt and verified, labels added to the processed table, provenance and gaps documented (page 2). Methods and results: no change to models or metrics; random seeds documented. Statements: GenAI use statement added; honor pledge made per-author. Page 4: SDG 11.5 relevance and per-author reflections added. Appendices: B made testable with evaluation checks; C and D added. Code and dataset: pinned revisions on page 1. Teaching unit and poster: added to the repository. Question, baseline choice and headline results were reviewed and retained because both the roundtable and the self-review found the logistic-versus-GBM comparison credible."))
story.append(PageBreak())

# Appendix D
story.append(P("Appendix D · Poster links", H1))
story.append(P(f"<b>A0 poster PDF (featured in the GitHub README).</b> {link('https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/blob/main/final-project/Team3_Beijing_Flood_A0.pdf', 'https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/blob/main/final-project/Team3_Beijing_Flood_A0.pdf')}"))
story.append(P(f"<b>Editable team design (Canva).</b> {link('https://www.canva.com/design/DAHc33wmpjI/V3VTdn0BO1YahZcJLCohqw/edit', 'https://www.canva.com/design/DAHc33wmpjI/V3VTdn0BO1YahZcJLCohqw/edit')}"))


def footer(canvas, doc):
    canvas.saveState()
    w, _ = A4
    canvas.setFont("Times-Roman", 8)
    canvas.setFillColor(HexColor("#888888"))
    canvas.drawRightString(w - 2.5*cm, 1.2*cm, f"Page {doc.page}")
    canvas.drawString(2.5*cm, 1.2*cm, "STATS 201 Report | Gu, Li & Zhou")
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, topMargin=2.2*cm,
                        bottomMargin=2*cm, leftMargin=2.5*cm, rightMargin=2.5*cm,
                        title="Mapping and Evaluating Urban Flood Risk in Beijing",
                        author="Guoyuan Gu, Keyue Li, Yuwen Zhou")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("saved", OUT)
