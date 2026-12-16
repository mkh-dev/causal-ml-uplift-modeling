<div align="center">

<img src="docs/assets/banner.svg" alt="Train, then target: from selection bias to uplift modeling" width="100%"/>

<br/>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![statsmodels](https://img.shields.io/badge/statsmodels-4051B5?style=flat-square)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white)
![Tests](https://img.shields.io/badge/tests-23%20passing-2E8B57?style=flat-square&logo=pytest&logoColor=white)
![Streamlit](https://img.shields.io/badge/demo-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

**Measure a causal effect without a randomized trial, then turn that effect into a profitable decision.**<br/>
Two public datasets · two real-world decisions · every estimator implemented from scratch, with no off-the-shelf causal library.

[Overview](#-overview) · [Live demo](#️-interactive-app) · [Key results](#-key-results) · [Team](#-team) · [Quick start](#-quick-start) · [Repository layout](#-repository-layout) · [Tests](#-tests) · [Deliverables](#-deliverables)

</div>

---

## 🎯 Overview

<img src="docs/assets/pipeline.svg" alt="The two parts of the project and their steps" width="100%"/>

| | **Part A: evaluating a public policy** | **Part B: deciding a marketing action** |
|---|---|---|
| **Question** | Did the NSW job-training program (1976-77) raise participants' earnings? | Which customers should receive the promotional e-mail? |
| **Data** | NSW randomized trial (445 people) + 15,992 CPS survey controls | 3-arm A/B test on 64,000 customers (Hillstrom, 2008) |
| **Challenge** | The naive comparison gets the sign wrong: selection bias must be removed | Target the customers the e-mail actually persuades, not those who would buy anyway |
| **Methods** | DAG · propensity score · g-computation · IPW · matching · AIPW · bootstrap · placebo test | SRM · CUPED · S/T/X/DR-learners · Qini curve · policy value |

> [!NOTE]
> Part A comes with **ground truth**: the randomized trial tells us the true effect, so we can check whether observational methods recover it — something that is almost never possible in a real-world project.

## 🖥️ Interactive app

<p align="center">
  <a href="https://causal-uplift.streamlit.app"><img src="https://static.streamlit.io/badges/streamlit_badge_black_white.svg" alt="Open the live app"/></a>
</p>

**🌐 Live demo: [causal-uplift.streamlit.app](https://causal-uplift.streamlit.app)** (English / French, light / dark mode)

<table>
  <tr>
    <td width="50%"><a href="https://causal-uplift.streamlit.app"><img src="docs/assets/app_accueil.jpg" alt="Home page: selection bias, animated"/></a><br/><sub><b>Overview</b>: selection bias, animated</sub></td>
    <td width="50%"><a href="https://causal-uplift.streamlit.app/partie_a"><img src="docs/assets/app_partie_a.jpg" alt="Part A: true effect, naive comparison and selection bias"/></a><br/><sub><b>Part A</b>: true effect, naive comparison, bias</sub></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://causal-uplift.streamlit.app/partie_b"><img src="docs/assets/app_partie_b.jpg" alt="Part B: Hillstrom's e-mail A/B test"/></a><br/><sub><b>Part B</b>: the e-mail A/B test</sub></td>
    <td width="50%"><a href="https://causal-uplift.streamlit.app/ciblage"><img src="docs/assets/app_ciblage.jpg" alt="Targeting simulator: who should get the e-mail"/></a><br/><sub><b>Targeting</b>: send-policy simulator</sub></td>
  </tr>
</table>

A **Streamlit** app walks through the whole project visually: the selection-bias trap, the A/B test, Qini curves, and a **decision simulator** where you set the value of a visit and the cost of an e-mail and watch the optimal policy update live.

| Page | Content |
|---|---|
| **Project overview** | Key figures computed live, the two questions, the approach |
| **Part A · The selection bias trap** | Treated vs. general population, naive = effect + bias decomposition, causal graph, forest plot of estimators, placebo test |
| **Part B · The e-mail A/B test** | Average effects with CIs, heterogeneity by customer profile, uplift predicted by the 4 meta-learners |
| **Part B · Who should get the e-mail?** | Qini curves and coefficients, decile calibration, send-policy simulator |

```bash
pip install -r app/requirements-app.txt
streamlit run app/app.py
```

On Windows with Anaconda, simply double-click `lancer_app.bat`. Every figure is computed live from `projet_causal.py`.

> [!NOTE]
> The app is a companion to the graded project (Streamlit and Plotly are not among the libraries allowed for the submission).

## 📊 Key results

| Result | Estimate | 95% CI |
|---|---|---|
| **A** · Effect in the randomized trial (benchmark) | **+$1,794** | [474 ; 3,115] |
| **A** · Naive comparison, NSW vs. CPS | −$8,498 | [−9,648 ; −7,347] |
| **A** · ATT on common support: regression · IPW · matching · AIPW | +$1,600 · +$1,604 · +$1,555 · +$1,388 | bootstrap, 200 replicates |
| **A** · Placebo on 1975 earnings (should be zero), IPW | −$1,437 | [−2,480 ; −504] |
| **B** · "Women" e-mail, average effect on site visits | **+4.5 pts** | [3.9 ; 5.2] |
| **B** · Qini coefficient: S-learner · business rule · X · T · DR | 51.2 · 50.0 · 47.4 · 41.3 · 40.2 | test set (12,808 customers) |
| **B** · Business-rule targeting vs. sending to everyone, per 100k customers | **+$549** | [145 ; 965] |

**Takeaways.** Without randomization, selection bias (≈ −$10,300) flips the sign of the effect; once corrected, observational estimators land close to the experimental benchmark, but the failed placebo test is a reminder that ignorability remains an assumption. On the marketing side, a one-line business rule targets almost as well as the best meta-learner — and any targeted policy beats sending the e-mail to everyone.

## 👥 Team

<img src="docs/assets/equipe.svg" alt="Roles of the 5 members and their dependencies" width="100%"/>

| | Role | Functions | Questions | Notebook |
|:-:|---|---|:-:|:-:|
| 🔵 **1** | Experimental benchmark and the observational trap | `difference_moyennes` · `smd` | Q1 · Q2 | `A1` |
| 🟣 **2** | DAG, propensity score, overlap | `score_propension` · `restreindre_support` | Q3 · Q4 | `A2` |
| 🔴 **3** | ATT estimators, bootstrap, placebo | `att_regression` · `att_ipw` · `att_appariement` · `att_aipw` · `bootstrap` | Q5 · Q6 | `A3` |
| 🟠 **4** | A/B test and meta-learners | `test_srm` · `cuped` · `s_learner` · `t_learner` · `x_learner` · `dr_learner` | Q7 · Q8 | `B1` |
| 🟢 **5** | Qini, decision and synthesis | `courbe_qini` · `coefficient_qini` · `uplift_par_decile` · `valeur_politique` | Q9 | `B2` |

Detailed checklists, dependencies and planning are in **[TACHES.md](TACHES.md)** (in French, like the code and notebooks).

## 🚀 Quick start

```bash
git clone https://github.com/mkh-dev/causal-ml-uplift-modeling.git
cd causal-ml-uplift-modeling
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Datasets download automatically on first use, then stay cached in `donnees/` (not versioned):

```python
import projet_causal as cp

nsw, obs = cp.charger_lalonde()    # NSW trial + observational sample (NSW treated + CPS)
hill = cp.charger_hillstrom()      # e-mail A/B test, 64,000 customers
```

<details>
<summary><b>Data sources</b></summary>

- **LaLonde / NSW + CPS**: Python package [`causaldata`](https://pypi.org/project/causaldata/); original data on [R. Dehejia's page](https://users.nber.org/~rdehejia/data/.nswdata2.html).
- **Hillstrom**: [`hillstorm_no_indices.csv.gz`](https://hillstorm1.s3.us-east-2.amazonaws.com/hillstorm_no_indices.csv.gz); original write-up on the [MineThatData blog](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html).

</details>

## 📁 Repository layout

```
causal-ml-uplift-modeling/
├── projet_causal.py            # all estimators (section 0 provided, one section per member)
├── test_projet.py              # 23 tests on simulated data with a known true effect, all passing
├── notebooks/
│   ├── A1_reference_et_piege.ipynb     # member 1
│   ├── A2_dag_et_propension.ipynb      # member 2
│   ├── A3_att_et_placebo.ipynb         # member 3
│   ├── B1_abtest_et_learners.ipynb     # member 4
│   ├── B2_qini_et_decision.ipynb       # member 5
│   └── projet_final.ipynb              # DELIVERABLE: the 5 notebooks merged and executed
├── outils/
│   └── assembler_notebook.py   # merges the 5 notebooks into the final one
├── rapport/
│   ├── note_synthese.pdf       # DELIVERABLE: one-page executive summary
│   ├── note_synthese.md        # same content, Markdown
│   ├── soutenance_3_diapos.pptx # DELIVERABLE: 5-minute talk, 3 slides, speaker notes
│   └── plan_oral.md            # talk outline
├── app/                        # Streamlit app (live demo)
├── docs/assets/                # README visuals
├── TACHES.md                   # task split, checklists, planning
└── requirements.txt
```

## ✅ Tests

Each test simulates data with a **known** causal effect and checks that the estimator recovers it.

```bash
python -m pytest -q test_projet.py                       # all tests
python -m pytest -q test_projet.py -k "att or bootstrap"  # one member's tests
```

| Member | `-k` keyword | What is checked |
|:-:|---|---|
| 1 | `moyennes or smd` | Welch CI of the right width, exact SMDs (weighted or not) |
| 2 | `propension or support` | score correlated with the true score, correct common support |
| 3 | `att or bootstrap` | ATT recovered despite a biased naive estimate, AIPW double robustness, CI covers the effect |
| 4 | `srm or cuped or learner` | SRM detected, CUPED variance reduction, heterogeneous uplift recovered |
| 5 | `qini or decile or politique` | exact Qini curve, decile calibration, policy values |

## 🔀 Git workflow

<img src="docs/assets/workflow.svg" alt="Git workflow: pull, code, test, commit, Pull Request, main" width="100%"/>

> [!IMPORTANT]
> - **One branch per member**: `membre1-reference`, `membre2-propension`, `membre3-att`, `membre4-learners`, `membre5-qini`.
> - Each member edits **only their own section** of `projet_causal.py` and their own notebook.
> - Before committing a notebook: *Kernel → Restart & Clear Output*, to avoid merge conflicts on outputs.

## 📦 Deliverables

| Deliverable | Points |
|---|:-:|
| Written answers Q1–Q9 (causal reasoning, 3 to 6 lines each) | **8** |
| Correct code, all tests passing, notebook executed end to end | **6** |
| One-page summary (PDF) + 5-minute talk, 3 slides max | **4** |
| Readable, commented charts | **2** |

**Status: complete.** All three deliverables are in the repository:

1. [`notebooks/projet_final.ipynb`](notebooks/projet_final.ipynb), executed end to end (≈ 1 min), with a complete `projet_causal.py` (23/23 tests passing);
2. [`rapport/note_synthese.pdf`](rapport/note_synthese.pdf), one page: questions, methods, key figures with CIs, limitations, two recommendations;
3. [`rapport/soutenance_3_diapos.pptx`](rapport/soutenance_3_diapos.pptx), 3 slides with the full talk in the speaker notes.

To rebuild the final notebook: `python outils/assembler_notebook.py`, then `jupyter nbconvert --to notebook --execute --inplace notebooks/projet_final.ipynb` (or "Restart & Run All").

> [!WARNING]
> Allowed libraries: numpy, pandas, scikit-learn, statsmodels, scipy, matplotlib. **No off-the-shelf causal library** (DoWhy, EconML, CausalML, CausalInference…).

## 📚 References

- R. LaLonde, *Evaluating the econometric evaluations of training programs with experimental data*, American Economic Review, 1986.
- R. Dehejia and S. Wahba, *Causal effects in nonexperimental studies*, JASA, 1999.
- S. Künzel et al., *Metalearners for estimating heterogeneous treatment effects using machine learning*, PNAS, 2019.
- E. Kennedy, *Towards optimal doubly robust estimation of heterogeneous causal effects*, Electronic Journal of Statistics, 2023.
- N. Radcliffe, *Using control groups to target on predicted lift*, Direct Marketing Analytics Journal, 2007.
- A. Deng et al., *Improving the sensitivity of online controlled experiments by utilizing pre-experiment data* (CUPED), WSDM, 2013.
- S. Cunningham, [*Causal Inference: The Mixtape*](https://mixtape.scunning.com/), Yale University Press, 2021.
