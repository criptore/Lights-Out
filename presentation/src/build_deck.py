"""Build the Lights Out oral deck (PPTX). Usage: build_deck.py REPO ASSETS OUT.pptx"""
import sys
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

REPO, A, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FIG = f"{REPO}/figures"
C = {k: RGBColor.from_string(v) for k, v in dict(
    dark="1E1A2E", card="3A3358", txt="F4F1FA", yel="F2C14E", cream="F3E9D2",
    red="E2574C", lav="B7A6E0", muted="A9A1C4", white="FFFFFF").items()}
FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
TOTAL = 20
THEMES = {1: "1 · Problem & data · Erik", 2: "2 · Method · Thierry",
          3: "3 · Classifier & Ida · Thomas", 4: "4 · Regression & conclusion · Josh"}


def rich(p, text, size, color, bold=False):
    """**x** = bold yellow, ##x## = bold red."""
    import re
    for part in re.split(r"(\*\*.+?\*\*|##.+?##)", text):
        if not part:
            continue
        r = p.add_run()
        if part.startswith("**"):
            r.text, col, b = part[2:-2], C["yel"], True
        elif part.startswith("##"):
            r.text, col, b = part[2:-2], C["red"], True
        else:
            r.text, col, b = part, color, bold
        r.font.size, r.font.color.rgb, r.font.bold, r.font.name = Pt(size), col, b, FONT


def text(s, x, y, w, h, lines, size=18, color="txt", bold=False, bullet=False, align="l",
         anchor="t", space=6):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(lines, str):
        lines = [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.space_after = Pt(space)
        if bullet:
            rich(p, "●  ", size * 0.7, C["yel"])
        rich(p, ln, size, C[color], bold)
    return tb


def box(s, x, y, w, h, fill="card", radius=0.06, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = C[fill]
    if line:
        sh.line.color.rgb = C[line]
        sh.line.width = Pt(1.5)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def pic(s, path, x, y, w=None, h=None):
    """Place a picture inside the box (x, y, w, h), keeping its ratio, centred."""
    iw, ih = Image.open(path).size
    if w and h:
        sc = min(w / iw, h / ih)
        pw, ph = iw * sc, ih * sc
        x, y = x + (w - pw) / 2, y + (h - ph) / 2
    elif w:
        pw, ph = w, w * ih / iw
    else:
        pw, ph = h * iw / ih, h
    return s.shapes.add_picture(path, Inches(x), Inches(y), Inches(pw), Inches(ph))


def figure(s, path, x, y, w, h, pad=0.12):
    box(s, x, y, w, h, fill="white", radius=0.03)
    pic(s, path, x + pad, y + pad, w - 2 * pad, h - 2 * pad)


def icon(s, name, x, y, d=0.62):
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = C["yel"]
    c.line.fill.background()
    c.shadow.inherit = False
    pic(s, f"{A}/ic_{name}.png", x + d * 0.22, y + d * 0.22, d * 0.56, d * 0.56)


def stat(s, x, y, w, big, caption, color="yel", size=40, cap=15):
    text(s, x, y, w, 0.75, big, size=size, color=color, bold=True)
    text(s, x, y + size / 72 + 0.12, w, 1.0, caption, size=cap, color="txt")


def pill(s, x, y, w, h, label, size=15, fill="cream", color="dark"):
    box(s, x, y, w, h, fill=fill, radius=0.2)
    text(s, x + 0.2, y, w - 0.4, h, label, size=size, color=color, bold=True, anchor="m")


def new(title, theme=None, bg="CONTENT", notes=""):
    s = prs.slides.add_slide(BLANK)
    s.shapes.add_picture(f"{A}/{bg}-image-1.png", 0, 0, prs.slide_width, prs.slide_height)
    n = len(prs.slides)
    if title:
        text(s, 0.6, 0.38, 9.4, 0.8, title, size=34, bold=True, anchor="m")
    if theme:
        box(s, 10.15, 0.55, 2.6, 0.42, fill="card", radius=0.5, line="yel")
        text(s, 10.15, 0.55, 2.6, 0.42, THEMES[theme], size=12, color="yel", bold=True, align="c", anchor="m")
    if 1 < n < TOTAL:
        text(s, 0.6, 7.0, 6, 0.3, "LIGHTS OUT · ITE351 AI & Applications", size=10, color="muted")
        text(s, 12.0, 7.0, 0.75, 0.3, f"{n} / {TOTAL}", size=10, color="muted", align="r")
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


# 1. Title -------------------------------------------------------------------------------------
s = new(None, bg="TITLE", notes="Erik opens: team, then the two questions.")
text(s, 0.6, 1.0, 8, 1.3, "Lights Out", size=66, bold=True)
text(s, 0.6, 2.35, 7.6, 1.0, "Predicting storm-driven power outages and recovery across U.S. counties",
     size=24)
pill(s, 0.6, 3.45, 6.0, 0.5, "ITE351 AI & Applications  ·  Hanyang University  ·  Fall 2026", size=15)
team = [("Joshua Hoorpah", "Computer Science / Engineering · ECE"),
        ("Thierry Rosano", "Computer Science / Engineering · ECE"),
        ("Erik Walter Nihlen", "Industrial Engineering · Linköping University"),
        ("Thomas Lhuillier Bettin", "Computer Science / Engineering · ECE")]
for i, (name, dept) in enumerate(team):
    x, y = 0.6 + (i % 2) * 4.3, 4.2 + (i // 2) * 0.72
    text(s, x, y, 4.2, 0.35, name, size=16, bold=True)
    text(s, x, y + 0.32, 4.2, 0.3, dept, size=12, color="cream" if "Industrial" in dept else "muted")

# 2. Roadmap -----------------------------------------------------------------------------------
s = new("Our talk in four parts", notes=(
    "Erik: four parts of about two and a half minutes. I start with the problem and the data, Thierry explains "
    "how we built and tested the models, Thomas presents the classifier results and Hurricane Ida, and Josh "
    "covers the restoration time and concludes."))
parts = [("1", "Problem, data and night light", "Erik", "Why outages matter, the two questions, the dataset, "
          "the two targets, can satellites alone see a blackout?", "bolt"),
         ("2", "Method and test protocol", "Thierry", "Features known in time, split by storm, baselines, "
          "five models, checks and reproducibility", "scissors"),
         ("3", "Classifier results and Hurricane Ida", "Thomas", "How well we predict a major outage, how "
          "sure we are, where it fails, one real storm", "plug"),
         ("4", "Restoration time and conclusion", "Josh", "How long until the power is back, an 80% range, "
          "what we learned, limits and next steps", "hourglass")]
for i, (num, ttl, who, desc, ic) in enumerate(parts):
    x = 0.6 + i * 3.08
    box(s, x, 1.6, 2.9, 4.6)
    icon(s, ic, x + 0.3, 1.9)
    text(s, x + 2.0, 1.85, 0.6, 0.7, num, size=36, color="muted", bold=True, align="r")
    text(s, x + 0.3, 2.8, 2.35, 0.95, ttl, size=19, color="yel", bold=True)
    text(s, x + 0.3, 3.8, 2.35, 1.6, desc, size=14)
    pill(s, x + 0.3, 5.5, 2.3, 0.42, who, size=14)
text(s, 0.6, 6.4, 12, 0.4, "Two questions per county and per storm, always tested on storms the model never saw.",
     size=15, color="muted")

# ===== Theme 1: Erik ==========================================================================
s = new("When the storm hits, who goes dark?", 1, notes=(
    "Erik: motivation. Utilities must send crews and generators before they know the damage. Unit: one county "
    "(about 3,000 in the U.S.) during one storm. Two questions: major outage (more than 10% of customers out at "
    "the peak, classification) and hours until 90% are back (regression)."))
text(s, 0.6, 1.6, 5.4, 2.8, [
    "Falling trees and wind break power lines: millions of homes can lose electricity in a few hours",
    "The damage is very uneven: some counties are back in hours, others wait for weeks",
    "Utilities and emergency services must send crews and generators **before** they know the full damage"],
    size=18, bullet=True, space=12)
pill(s, 0.6, 4.75, 5.4, 0.55, "Unit of prediction: one county during one storm", size=16)
for k, (num, q, d, ic) in enumerate([
        ("01", "Will the county have a major outage?", "More than 10% of its customers without power at the "
         "peak. A yes/no question: **classification**.", "bolt"),
        ("02", "How long until the power is back?", "Hours from the peak until 90% of customers are "
         "reconnected. A number: **regression**.", "hourglass")]):
    y = 1.55 + k * 2.4
    box(s, 6.6, y, 6.1, 2.15)
    icon(s, ic, 6.9, y + 0.3, 0.7)
    text(s, 7.85, y + 0.3, 4.6, 0.7, f"{num}  {q}", size=19, color="yel", bold=True, anchor="m")
    text(s, 7.85, y + 1.1, 4.6, 0.9, d, size=15)

s = new("The data: two views of the same blackout", 1, notes=(
    "Erik: Storm Blackout and Restoration v1.2 by Heimdall Research, CC BY 4.0. 672 FEMA-declared storms. "
    "Utility records come from DOE EAGLE-I, from 1 Nov. 2014, so no outage data before. Satellite: NASA Black "
    "Marble. In this dataset an empty cell is never a zero: each column says why it is empty."))
for i, (n, c) in enumerate([("672", "FEMA-declared storms, 2012 to 2026"), ("51,493", "storm × county rows"),
                            ("9,989", "rows with a known major-outage label"),
                            ("7,297", "rows with a known restoration time")]):
    stat(s, 0.6 + i * 3.1, 1.45, 2.9, n, c, size=38)
for k, (ttl, d, ic) in enumerate([
        ("What utilities reported", "DOE EAGLE-I records (from late 2014): customers out at the peak, share of "
         "customers out, hours until 50% and 90% are restored.", "plug"),
        ("What satellites saw", "NASA Black Marble (VIIRS) night light: how bright each county was before and "
         "after the storm. A county that suddenly goes dark may have lost power.", "sat")]):
    x = 0.6 + k * 6.2
    box(s, x, 3.15, 5.95, 2.35)
    icon(s, ic, x + 0.3, 3.4, 0.7)
    text(s, x + 1.2, 3.4, 4.5, 0.7, ttl, size=19, color="yel", bold=True, anchor="m")
    text(s, x + 0.3, 4.3, 5.35, 1.1, d, size=15)
text(s, 0.6, 5.75, 12, 0.4, "An empty cell is never a zero: each column has a *_reason column that says why it is "
     "empty (no utility record, feed stopped, not restored in time...)", size=15)
text(s, 0.6, 6.4, 12, 0.3, "Storm Blackout and Restoration v1.2, Heimdall Research (Kaggle / Zenodo), CC BY 4.0",
     size=11, color="muted")

s = new("Two very skewed targets", 1, notes=(
    "Erik: target 1, share of customers out at the peak, median 0.098, 49.6% major outages, so balanced classes. "
    "Target 2, median 30 h but up to 1,009 h, hence the log. 1,165 counties were still not restored at the end of "
    "the 45-day window: their time is unknown, Josh comes back to them at the end."))
figure(s, f"{FIG}/peak_share_out.png", 0.6, 1.45, 7.6, 2.6)
figure(s, f"{FIG}/hours_to_90pct.png", 0.6, 4.2, 7.6, 2.6)
for k, (n, c, col) in enumerate([
        ("49.6%", "of counties have a major outage: two balanced classes", "yel"),
        ("30 h", "median time to 90% restored, but up to 1,009 h: we model log(1 + hours)", "yel"),
        ("1,165", "counties not restored within 45 days: their true time is unknown (censored)", "red")]):
    stat(s, 8.7, 1.5 + k * 1.75, 4.0, n, c, color=col, size=36)

s = new("Can satellites alone see a blackout?", 1, notes=(
    "Erik: the dataset asks it directly. The authors measured how well night light alone separates counties with "
    "and without an outage: AUC 0.52 to 0.57, barely above a coin flip. We find the same, 0.56 on our training "
    "storms and 0.60 on the test storms. Clouds hide most nights, generators switch lights back on, damaged "
    "buildings stay dark. That is why our models use tabular features, not just the satellite."))
box(s, 0.6, 1.45, 7.7, 5.2)
pic(s, f"{A}/chart_nightlight.png", 0.75, 1.55, 7.4, 5.0)
box(s, 8.6, 1.45, 4.1, 5.2)
text(s, 8.9, 1.7, 3.6, 0.5, "Why the signal is weak", size=19, color="yel", bold=True)
text(s, 8.9, 2.35, 3.6, 2.8, [
    "**Clouds:** 15,103 county rows are cloud-obscured",
    "**Generators** switch lights back on before the grid",
    "**Damaged buildings** stay dark after the power is back"], size=16, bullet=True, space=10)
text(s, 8.9, 5.0, 3.6, 1.5, "So night light alone is not enough: we predict from what is known about the storm "
     "and the county.", size=15, color="cream")

# ===== Theme 2: Thierry =======================================================================
s = new("Only use what is known in time", 2, notes=(
    "Thierry: a prediction is useless if it relies on information that only exists afterwards. The classifier "
    "only uses what is known when the storm hits. For the regression, setup B adds the outage size at its peak: "
    "allowed, because the restoration time is counted from the peak. We leave out on purpose the columns that "
    "contain part of the answer (data leakage)."))
rows = [("Storm type, state", "before the storm"), ("Year, month", "before the storm"),
        ("County size (log customers)", "before the storm"), ("Night light before the storm", "before the storm"),
        ("Inside the NHC 34-knot wind radius", "when the storm hits"),
        ("Customers out at the peak (count, share)", "at the peak, regression setup B only")]
box(s, 0.6, 1.45, 7.6, 5.2)
text(s, 0.9, 1.65, 4.2, 0.4, "Feature", size=15, color="muted", bold=True)
text(s, 5.0, 1.65, 3.0, 0.4, "Known", size=15, color="muted", bold=True)
for i, (f, k) in enumerate(rows):
    y = 2.2 + i * 0.72
    text(s, 0.9, y, 4.1, 0.6, f, size=17, anchor="m")
    text(s, 5.0, y, 3.0, 0.6, k, size=15, color="red" if "peak" in k else ("yel" if "hits" in k else "lav"),
         bold=True, anchor="m")
box(s, 8.5, 1.45, 4.2, 5.2)
icon(s, "filter", 8.8, 1.7, 0.7)
text(s, 9.7, 1.7, 2.9, 0.7, "Left out: data leakage", size=19, color="yel", bold=True, anchor="m")
text(s, 8.8, 2.6, 3.7, 2.4, [
    "Customer-hours out", "Hours to 50% restored", "Night-light drop after the storm",
    "They already contain part of the answer"], size=16, bullet=True, space=8)
text(s, 8.8, 5.25, 3.7, 1.2, "Preprocessing sits inside a scikit-learn Pipeline, learned on the training folds "
     "only.", size=14, color="cream")

s = new("An honest test: split by storm", 2, notes=(
    "Thierry: counties of the same storm share the weather, the date and the utility. If some are in training "
    "and others in test, the model recognises the storm and looks better than it is. So 20% of the storms are "
    "kept aside and used only once at the very end; model choice uses 5 folds where a storm is never split. A "
    "random split would give AUC 0.79 instead of 0.70, and R² 0.25 instead of 0.19."))
box(s, 0.6, 1.55, 2.6, 1.6)
text(s, 0.6, 1.55, 2.6, 1.6, ["462 storms", "9,989 counties"], size=20, bold=True, align="c", anchor="m", space=2)
arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.35), Inches(2.1), Inches(0.7), Inches(0.5))
arr.fill.solid(); arr.fill.fore_color.rgb = C["yel"]; arr.line.fill.background()
box(s, 4.2, 1.35, 5.3, 2.0)
text(s, 4.45, 1.45, 4.9, 0.45, "80% of storms: model choice and tuning", size=16, color="yel", bold=True)
for f in range(5):
    box(s, 4.45 + f * 0.98, 2.05, 0.88, 0.85, fill="dark", radius=0.1, line="lav")
    text(s, 4.45 + f * 0.98, 2.05, 0.88, 0.85, f"fold {f + 1}", size=13, align="c", anchor="m")
text(s, 4.45, 2.95, 4.9, 0.4, "GroupKFold: a storm is never in two folds", size=13, color="muted")
box(s, 9.7, 1.35, 3.0, 2.0, fill="cream")
text(s, 9.9, 1.45, 2.6, 0.45, "20% of storms", size=16, color="dark", bold=True)
text(s, 9.9, 1.95, 2.6, 1.3, "Final test: 93 storms, used only once, at the very end", size=15, color="dark")
pill(s, 0.6, 3.75, 12.1, 0.6, "Why?  Counties of the same storm share the weather, the date and the utility: "
     "with a random split the model just recognises the storm", size=15)
for k, (ttl, honest, rnd) in enumerate([("Classifier, ROC AUC", "0.70", "0.79"),
                                        ("Regression, R² on log(hours)", "0.19", "0.25")]):
    x = 0.6 + k * 6.2
    box(s, x, 4.6, 5.9, 2.0)
    text(s, x + 0.3, 4.75, 5.3, 0.4, ttl, size=16, color="muted", bold=True)
    stat(s, x + 0.3, 5.15, 2.6, honest, "split by storm (what we report)", size=36, cap=14)
    stat(s, x + 3.0, 5.15, 2.7, rnd, "random split: looks better than it is", color="red", size=36, cap=14)

s = new("Baselines first, then five models", 2, notes=(
    "Thierry: before any model, simple rules show what good means: a constant, the storm-type average, night "
    "light alone. Then five classic scikit-learn models from the simplest to the strongest on tables. The two "
    "tree ensembles get a small grid search on the storm folds. Checks: without the year the test AUC is still "
    "0.678; trained up to 2022 and tested on 2023 onward, 0.675. Everything runs on a laptop with seed 0."))
cols = [("scale", "Baselines", ["Constant (majority class / mean)", "Storm-type lookup table",
                                "Night light only (no training)", "Peak-size table (regression)"]),
        ("flask", "Five models", ["Logistic / ridge regression", "Naive Bayes / k-NN (k = 25)",
                                  "Decision tree", "Random forest", "Gradient boosting"]),
        ("table", "Tuning and checks", ["Small GridSearchCV on the storm folds",
                                        "Without the year: test AUC 0.678",
                                        "Train ≤ 2022, test 2023+: AUC 0.675"]),
        ("retrain", "Reproducible", ["Seed 0 everywhere, locked requirements",
                                     "3 frozen models checked by SHA-256",
                                     "Trains in under a second on a CPU"])]
for i, (ic, ttl, items) in enumerate(cols):
    x = 0.6 + i * 3.08
    box(s, x, 1.5, 2.9, 5.1)
    icon(s, ic, x + 0.3, 1.75, 0.7)
    text(s, x + 0.3, 2.6, 2.4, 0.5, ttl, size=19, color="yel", bold=True)
    text(s, x + 0.3, 3.2, 2.45, 3.3, items, size=15, bullet=True, space=8)

# ===== Theme 3: Thomas ========================================================================
s = new("Major outage: models beat the simple rules", 3, notes=(
    "Thomas: in cross-validation every model beats the simple rules except Naive Bayes. Random forest is the "
    "best at 0.72, just ahead of logistic regression and gradient boosting. Night light alone stays at 0.56 and "
    "the storm-type table at 0.61."))
box(s, 0.6, 1.45, 8.1, 5.2)
pic(s, f"{A}/chart_cv_auc.png", 0.75, 1.55, 7.8, 5.0)
for k, (n, c, col) in enumerate([("0.72", "random forest, the best model (± 0.03 across the 5 folds)", "yel"),
                                 ("0.61", "storm-type lookup table", "lav"),
                                 ("0.56", "night light alone: barely above a coin flip (0.5)", "red")]):
    stat(s, 9.1, 1.6 + k * 1.7, 3.6, n, c, color=col, size=38)

s = new("On 93 storms it never saw: AUC 0.71", 3, notes=(
    "Thomas: the tuned random forest scores 0.707 on the test storms, close to cross-validation, so no over-tuning. "
    "Resampling the 93 test storms 2,000 times gives 0.65 to 0.76: even the low end beats night light and the "
    "storm-type table. Resampling counties one by one would be too narrow. The probabilities are well calibrated: "
    "a predicted 0.6 means about 60% of such counties had a major outage."))
figure(s, f"{FIG}/classifier_calibration.png", 0.6, 1.45, 8.2, 3.05)
stat(s, 0.6, 4.75, 2.4, "0.707", "test AUC (cross-validation 0.72)", size=38)
stat(s, 3.35, 4.75, 2.75, "0.65 – 0.76", "95% interval, bootstrap over the test storms", size=38)
stat(s, 6.5, 4.75, 2.3, "0.049", "calibration error: probabilities mean what they say", size=38)
box(s, 9.2, 1.45, 3.5, 5.2)
text(s, 9.5, 1.7, 3.0, 0.5, "Two checks", size=19, color="yel", bold=True)
text(s, 9.5, 2.35, 3.0, 4.2, [
    "**Bootstrap by storm**, not by county: counties of one storm are right or wrong together",
    "Even the low end (0.65) beats night light and the storm-type table",
    "**Brier score** 0.219 against 0.250 for a constant guess"], size=15, bullet=True, space=10)

s = new("Useful as a ranking: where to send crews first", 3, notes=(
    "Thomas: at threshold 0.5 the model finds 71% of the major outages, 673 of 951, with 383 false alarms. As a "
    "ranking, the 10% riskiest counties really had a major outage 72% of the time, against 48% at random. The "
    "threshold is a cost choice: going to 0.4 finds 133 more outages for 239 more false alarms, worth it if a "
    "missed outage costs more than about 1.8 false alarms."))
figure(s, f"{FIG}/classifier_test.png", 0.6, 1.45, 7.0, 3.2)
box(s, 0.6, 4.85, 7.0, 1.8)
text(s, 0.85, 4.95, 6.6, 0.4, "Threshold = a cost choice", size=16, color="yel", bold=True)
for j, hdr in enumerate(["Threshold", "Outages found", "False alarms"]):
    text(s, 0.85 + j * 2.2, 5.4, 2.1, 0.35, hdr, size=13, color="muted", bold=True)
for i, (t, f, fa) in enumerate([("0.5", "673 of 951 (71%)", "383"), ("0.4", "806 of 951 (85%)", "622")]):
    for j, v in enumerate([t, f, fa]):
        text(s, 0.85 + j * 2.2, 5.78 + i * 0.4, 2.1, 0.35, v, size=15, bold=(j == 0))
box(s, 7.9, 1.45, 4.8, 5.2)
text(s, 8.2, 1.7, 4.2, 0.5, "Top 10% riskiest counties", size=19, color="yel", bold=True)
stat(s, 8.2, 2.35, 4.2, "72%", "really had a major outage", size=54)
stat(s, 8.2, 4.05, 4.2, "48%", "if you pick counties at random", color="lav", size=40)
text(s, 8.2, 5.55, 4.2, 1.0, "Interval 0.61 to 0.79 by bootstrap: about 1.5 times better than chance",
     size=14, color="cream")

s = new("Where it fails: floods and snow", 3, notes=(
    "Thomas: errors come by whole storms. The median recall per storm is 0.88, but 8 test storms have a recall of "
    "zero, and 7 of them are floods. Only 34% of flood counties have a major outage and we have no rainfall data, "
    "so the model learns 'not major' for floods. The year is the top feature, partly because early EAGLE-I years "
    "are under-reported; without it the test AUC is still 0.68."))
box(s, 0.6, 1.45, 7.4, 5.2)
pic(s, f"{A}/chart_recall_kind.png", 0.8, 1.6, 7.0, 4.9)
box(s, 8.3, 1.45, 4.4, 5.2)
text(s, 8.6, 1.7, 3.9, 4.8, [
    "**Errors come by whole storms:** median recall per storm 0.88, but 8 storms have 0",
    "##7 of those 8 are floods.## Only 34% of flood counties have a major outage, so the model learns \"not major\"",
    "**The year matters**, partly because early EAGLE-I data is incomplete. Without it: AUC 0.68. On 2023+ "
    "storms: 0.68, so retrain each season"], size=16, space=16)

s = new("Case study: Hurricane Ida (2021)", 3, notes=(
    "Thomas: Ida is a test storm the model never saw: 193 counties in 7 states, 78 major outages. Inside the "
    "34-knot wind radius it finds all 33 major outages; outside it finds none of the 45. Its answer is in practice "
    "'inside or outside the wind radius': the lowest risk inside is 0.58, the highest outside 0.45. It misses the "
    "strong winds beyond the radius and the remnant floods in Pennsylvania, New Jersey and New York."))
figure(s, f"{FIG}/ida_case_study_map.png", 0.6, 1.45, 5.6, 5.2, pad=0.1)
box(s, 6.5, 1.45, 3.0, 1.75)
stat(s, 6.75, 1.6, 2.6, "33 / 33", "major outages found inside the 34-knot wind radius", size=34, cap=14)
box(s, 9.7, 1.45, 3.0, 1.75)
stat(s, 9.95, 1.6, 2.6, "0 / 45", "found outside it, in LA, MS and the flooded North-East", color="red",
     size=34, cap=14)
text(s, 6.5, 3.5, 6.2, 3.2, [
    "**A test storm the model never saw:** 193 counties in 7 states, 78 major outages",
    "**Its answer is in practice \"inside or outside the wind radius\":** no threshold changes anything for Ida",
    "**It misses the strong winds beyond the radius and the remnant floods** in PA, NJ and NY. Only wind speed "
    "or rainfall data could catch them"], size=16, space=12)

s = new("What the satellite saw", 3, notes=(
    "Thomas: NASA Black Marble before (23 Aug.) and after (3 Sept.) landfall. New Orleans and Houma are mostly "
    "dark. Baton Rouge looks normal again, yet 69% of its customers were out at the peak: half were back after "
    "78 h, against 157 h in New Orleans and 261 h in Houma. The satellite only sees outages still going on that "
    "night, and clouds hide the nights in between."))
s.shapes.add_picture(f"{FIG}/ida_night_lights.png", Inches(1.0), Inches(1.35), Inches(11.3),
                     Inches(11.3 * 643 / 1637))
pill(s, 1.0, 6.0, 11.3, 0.75, "Baton Rouge looks normal on 3 Sept., yet 69% of its customers were out at the peak: "
     "half were back after 78 h (157 h in New Orleans, 261 h in Houma)", size=15)

# ===== Theme 4: Josh ==========================================================================
s = new("Restoration time: much harder to predict", 4, notes=(
    "Josh: Thanks, Thomas. So the classifier tells us where the power goes out. My part is the second question: "
    "once it is out, how long until it comes back? Then I will wrap up.\n\n"
    "We predict the hours until 90% of the customers are back, counted from the peak. These times go from half an "
    "hour to a thousand hours, so we predict the logarithm, and an error becomes relative.\n\n"
    "Setup A, only what is known when the storm hits: R squared 0.05 on new storms, almost the same as always "
    "predicting the average. Setup B adds how many customers are out at the peak, which the utility knows when "
    "the repairs start: gradient boosting reaches 0.21, with a median error of 16 hours against 22 for the "
    "average. On the right plot, setup B spreads its predictions more but still over-predicts short restorations "
    "and under-predicts long ones. The size of the outage does almost all the work; what is missing is storm "
    "intensity, network damage, crews and blocked roads."))
figure(s, f"{FIG}/regression_test.png", 0.6, 1.45, 8.2, 3.4)
stat(s, 0.6, 5.1, 2.6, "R² 0.05", "A: storm-time features only, almost no better than the average", color="red",
     size=34, cap=14)
stat(s, 3.4, 5.1, 2.6, "R² 0.21", "B: adding the size of the outage at its peak", size=34, cap=14)
stat(s, 6.2, 5.1, 2.6, "16 h", "median error of B, against 22 h for always predicting the mean", size=34, cap=14)
box(s, 9.1, 1.45, 3.6, 5.2)
text(s, 9.4, 1.7, 3.0, 0.5, "What the model relies on", size=19, color="yel", bold=True)
text(s, 9.4, 2.4, 3.05, 4.2, [
    "**Share and number** of customers out at the peak: by far",
    "Storm type, year, wind radius, night light: almost nothing",
    "##Missing:## storm intensity, network damage, available crews, blocked roads"], size=16, bullet=True,
    space=12)

s = new("A range instead of a single number", 4, notes=(
    "Josh: since a single number is not very reliable, we also give a range. Our 80% interval goes from about a "
    "quarter to four times the prediction: for 30 hours predicted, between 6 and 116 hours. It comes from the "
    "10th and 90th percentiles of the out-of-fold errors on the training storms. On storms the model never saw, it "
    "contained 78% of the true times, but only 69% for floods.\n\n"
    "And remember the 1,165 counties from Erik's part, still not restored after 45 days. We left them out, so our "
    "model describes restorations that finished within that window."))
box(s, 0.6, 1.45, 6.0, 2.55)
text(s, 0.9, 1.65, 5.4, 0.45, "80% prediction interval", size=19, color="yel", bold=True)
text(s, 0.9, 2.15, 5.4, 0.4, "Example: the model predicts 30 hours", size=15, color="muted")
bar = box(s, 1.0, 2.85, 5.2, 0.32, fill="lav", radius=0.5)
mk = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(2.05), Inches(2.76), Inches(0.5), Inches(0.5))
mk.fill.solid(); mk.fill.fore_color.rgb = C["yel"]; mk.line.fill.background(); mk.shadow.inherit = False
text(s, 0.8, 3.3, 1.5, 0.5, "6 h", size=22, bold=True)
text(s, 1.65, 3.3, 1.3, 0.5, "30 h", size=22, color="yel", bold=True, align="c")
text(s, 4.9, 3.3, 1.5, 0.5, "116 h", size=22, bold=True, align="r")
stat(s, 0.6, 4.3, 2.9, "× 0.23 – 3.8", "the range around any prediction", size=32, cap=14)
stat(s, 3.6, 4.3, 3.0, "78%", "of true times inside it on unseen storms (target 80%)", size=32, cap=14)
box(s, 0.6, 5.65, 6.0, 1.0, fill="card")
text(s, 0.85, 5.65, 5.6, 1.0, "##1,165 counties## never restored within 45 days are left out: the model describes "
     "restorations that finished in the window", size=14, anchor="m")
box(s, 6.9, 1.45, 5.8, 5.2)
text(s, 7.2, 1.65, 5.2, 0.45, "Coverage on the 90 test storms", size=19, color="yel", bold=True)
pic(s, f"{A}/chart_coverage.png", 7.05, 2.15, 5.5, 4.4)

s = new("What we learned", 4, notes=(
    "Josh: to conclude. Whether a county loses power can be predicted, moderately: an AUC of 0.71 on new storms, "
    "far above satellite night light alone. How long it lasts is much harder. And split by storm, or the scores "
    "lie: a random split makes every score look better than it really is.\n\n"
    "Our main limit is that we have no data on how violent the storm was: no wind speed, no rainfall. That is "
    "exactly why we miss floods and most of Ida."))
box(s, 0.6, 1.45, 7.0, 4.6)
text(s, 0.9, 1.65, 6.4, 0.5, "What we found", size=20, color="yel", bold=True)
text(s, 0.9, 2.3, 6.4, 3.7, [
    "**Major outages:** predictable, but only moderately (AUC 0.71 on new storms, 0.65 to 0.76)",
    "**Restoration time:** much harder. The peak size helps (R² 0.21), with an 80% range of ×0.23 to ×3.8",
    "**Night light alone** is not a reliable outage detector (AUC 0.56 to 0.60)",
    "**Split by storm**, or the scores lie (0.79 instead of 0.70)"], size=17, space=12)
box(s, 7.9, 1.45, 4.8, 4.6)
text(s, 8.2, 1.65, 4.2, 0.5, "Main limits", size=20, color="red", bold=True)
text(s, 8.2, 2.3, 4.2, 3.7, [
    "##No storm intensity:## no wind speed, rainfall or network damage, hence floods and most of Ida",
    "Restorations longer than 45 days are censored",
    "One test split of about 90 storms; early EAGLE-I years under-reported"], size=16, bullet=True, space=12)

s = new("What comes next", 4, notes=(
    "Josh: so next, three steps. First, storm intensity from NOAA's HURDAT2 database, wind speed and pressure, "
    "joined on the storm ids. Second, survival analysis, to use the counties that were never restored as 'at least "
    "this long' instead of dropping them. Third, retrain every season, with the decision threshold set from the "
    "cost of a missed outage."))
for i, (ic, ttl, d) in enumerate([
        ("wind", "Storm intensity", "NOAA HURDAT2 maximum wind and minimum pressure, joined on the storm ids. "
         "First target: storms like Ida and the floods"),
        ("hourglass", "Survival analysis", "Cox models or random survival forests use the 1,165 censored counties "
         "as \"at least this long\" instead of dropping them"),
        ("retrain", "Retrain every season", "The data drifts (2023+ storms have more major outages). Set the "
         "threshold from the cost of a missed outage")]):
    x = 0.6 + i * 4.1
    box(s, x, 1.6, 3.85, 4.4)
    icon(s, ic, x + 0.35, 1.95, 0.85)
    text(s, x + 2.6, 1.9, 0.9, 0.9, f"0{i + 1}", size=34, color="muted", bold=True, align="r")
    text(s, x + 0.35, 3.05, 3.2, 0.5, ttl, size=21, color="yel", bold=True)
    text(s, x + 0.35, 3.7, 3.2, 2.2, d, size=16)

s = new(None, bg="TITLE", notes="Josh: thank you. All our code and results are on GitHub, at the address on the "
        "slide. We are happy to take your questions.")
text(s, 0.6, 1.9, 8, 1.3, "Thank you!", size=66, bold=True)
text(s, 0.6, 3.2, 8, 0.6, "Questions?", size=26)
pic(s, f"{A}/ic_github.png", 0.6, 4.15, 0.45, 0.45)
text(s, 1.2, 4.15, 6, 0.45, "github.com/criptore/Lights-Out", size=18, color="yel", bold=True, anchor="m")
text(s, 0.6, 4.95, 9, 0.4, "Joshua Hoorpah  ·  Thierry Rosano  ·  Erik Walter Nihlen  ·  Thomas Lhuillier Bettin",
     size=15, color="muted")

assert len(prs.slides) == TOTAL, len(prs.slides)
prs.save(OUT)
print("saved", OUT)
