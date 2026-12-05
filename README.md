# Telecom Customer Churn Prediction & Retention Strategy

**Independent portfolio project | Htet Khaing Lin**  
Python · Jupyter Notebook · Scikit-learn · Anvil

## How this project started

Last semester, I took a Python course as part of my MSc in Economic Data Analysis at Prague University of Economics and Business (VŠE). My teammate and I worked on a group project focused on diabetes prediction.

With my previous working experience in telecommunications, I was curious to see how the same machine learning methods could be applied to customer churn. So, I decided to explore further through an independent project outside class hours.

I analysed 3,150 customer records and compared Logistic Regression and Random Forest. One of the most interesting findings was that Logistic Regression identified more churners, while Random Forest offered a better overall balance between precision and recall on the holdout dataset.

I became interested in how these predictions could actually be used by businesses, so I decided to build an interactive web application using Anvil. The most challenging part was connecting my Python models to Anvil through the Uplink and making everything work together. It was also the part I enjoyed exploring the most.

The result is an end-to-end project combining Python data analysis, machine learning and an interactive application for customer risk scoring, batch analysis and retention campaign planning.

## Live interactive application

[![Open Anvil application](https://img.shields.io/badge/Open-Telecom%20Retention%20Intelligence-18324F?style=for-the-badge)](https://super-valuable-pollution.anvil.app)

[Open the published app](https://super-valuable-pollution.anvil.app). The live prediction and batch tools require a connected Python Uplink backend.

The published app uses a minimal navy-and-white interface. The overview includes a labelled saved snapshot of the analysis; live predictions and CSV operations require an active Uplink connection.

## Application walkthrough

Actual screenshots from the published application, captured during testing on 5 December 2026. Images are cropped to remove browser chrome and unused margins; no model results or interface elements have been generated or altered.

### Executive overview

Historical churn KPIs and held-out model performance, with an option to refresh from the backend.

[![Executive overview](overview.png)](https://super-valuable-pollution.anvil.app)

### Individual customer prediction

Enter ten customer attributes and calculate a model score. The demonstrated record returned **66.3%**, classified as **medium risk** and **predicted churn** at the 0.50 classification threshold. This is a ranking score, not a calibrated probability.

![Actual individual prediction result](customer_prediction.png)

[View the customer input form](customer_inputs.png)

### Batch customer analysis

Upload a CSV, score customer records, inspect risk segments and download ranked predictions. The demonstrated 100-record batch contained **80 low-risk, 9 medium-risk and 11 high-risk records**. The highest score was 98.6%.

![Actual batch risk distribution](batch_risk_distribution.png)

![Actual ranked prediction preview](batch_ranked_predictions.png)

[View the CSV upload screen](batch_upload.png)

### Retention campaign planner

Using the scored batch, a hypothetical budget of 1,000 currency units, contact cost of 10 and net retention value of 100 targets 100 records and requires 10 successful retentions (10.0%) to break even. The lowest targeted score is 0.0%, since this scenario targets the entire batch. This is a scenario calculation, not a forecast of campaign success.

![Actual retention planner results](retention_results.png)

[View the campaign assumptions](retention_inputs.png)

[Application setup](#run-locally-or-in-jupyterlab)

## Project highlights

| Indicator | Result |
|---|---:|
| Customer records | 3,150 |
| Observed historical churn | 15.71% |
| Random Forest holdout accuracy | 95.53% |
| Random Forest holdout F1 | 0.857 |
| Random Forest holdout ROC-AUC | 0.982 |

## Dataset and objective

The [Iranian Churn Dataset](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) (UCI, 2020; [DOI](https://doi.org/10.24432/C5JW3Z); CC BY 4.0) records customer characteristics during the first nine months, with churn observed at month 12. The objective is to rank customers by churn risk before the outcome is observed.

| Dataset characteristic | Successful run |
|---|---:|
| Records | 3,150 |
| Source columns (including target) | 14 |
| Churned records | 495 |
| Historical churn rate | 15.71% |
| Training / holdout | 2,523 / 627 |
| Holdout churned / retained | 98 / 529 |
| Original / engineered predictors | 10 / 3 |

## Key findings

- In the training set, 84.85% of customers with a complaint churned, compared with 9.85% of those without a complaint (198 vs. 2,325 records).
- Pay-as-you-go (code 1) customers had a 16.84% observed churn rate; contractual (code 2) customers had a 2.56% rate.
- Complaints had the highest Random Forest impurity-based feature importance. Usage frequency and the monthly usage proxy were also among the top predictors. These are associations, not causal findings.

![Observed churn by complaint status](churn_by_complaints.svg)

## Model performance

Final held-out results (627 records). The model was selected by training cross-validation F1, not holdout performance.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 86.44% | **95.53%** |
| Precision (churn) | 53.99% | **85.71%** |
| Recall (churn) | **89.80%** | 85.71% |
| F1 (churn) | 0.674 | **0.857** |
| ROC-AUC | 0.945 | **0.982** |
| Tuned CV F1 | 0.595 | **0.859** |

Random Forest correctly identified 84 of 98 churners, missed 14 and incorrectly flagged 14 retained records. Logistic Regression identified 88 churners but flagged 75 retained records. Random Forest offers a stronger precision/recall balance for this split, while Logistic Regression offers higher recall.

![Held-out model performance](model_performance.svg)

![Original held-out ROC curves](roc_curves.png)

![Random Forest confusion matrix](confusion_matrix_random_forest.svg)

![Random Forest feature importance](feature_importance.png)

## Seven-stage methodology

1. Problem definition and data inspection.
2. Exploratory analysis: distributions, correlations, boxplots and segment churn rates.
3. Preprocessing: meaningful zeros retained; feature engineering (average call duration, call failure ratio, usage proxy), median/mode imputation, RobustScaler and dummy encoding within validation folds. Exclude Status and Customer Value conservatively; use Age Group rather than exact Age.
4. Baseline Logistic Regression and Random Forest with balanced class weights; grouped stratified split and five-fold grouped cross-validation to keep identical selected-feature vectors together.
5. GridSearchCV with F1 selection (8 LR candidates and 12 RF candidates).
6. Evaluate holdout accuracy, precision, recall, F1, ROC-AUC, confusion matrices and feature importance.
7. Export model pipelines and summary; connect Jupyter to Anvil via private Server Uplink.

## Anvil: Customer Retention Intelligence

The application provides an executive overview, individual customer scoring, batch CSV scoring with downloadable ranked predictions, and a retention budget planner. The planner uses hypothetical costs and values rather than estimating treatment effects.

The successful notebook run confirms local predictions, Uplink connection and registration of the four backend functions. Screenshots supplied by the project author show the published redesigned interface, a completed individual prediction, batch scoring and ranking, and a calculated retention scenario. These demonstrate the principal workflow; independent browser testing, mobile validation, offline behavior and actual ranked CSV download were not separately verified. A running Uplink backend is required for live predictions and CSV operations.

## Run locally or in JupyterLab

1. Download the [Iranian Churn Dataset](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) and extract `Customer Churn.csv` beside the analysis notebook (or into a `data/` folder).
2. Open `Telecom_Churn_Analysis.ipynb` in Jupyter. If necessary run `%pip install -r requirements.txt` in a cell and restart the kernel.
3. Run all cells through Part 7. The notebook writes trained models, charts, demo data and summary to `outputs/`.
4. For the interactive application, create or open a Material Design Anvil app with Form1 as its startup form. In Client Code → Form1 → Code, replace the code with [Form1.py](Form1.py). Keep the existing layout if updating the published application.
5. Enable Server Uplink in Anvil and run `Anvil_Deployment.ipynb` in the same Jupyter folder. Enter your own private key at the hidden prompt. Never commit it, and rotate any previously exposed key.
6. Run and test the app: refresh the overview from the backend, score an individual demo record, download and upload the demo CSV, inspect the ranking, and calculate a retention scenario. Publish the tested version. Keep the deployment kernel running for live predictions and CSV operations. The overview includes a labelled saved snapshot.

The successful environment used Python 3.12.6 and scikit-learn 1.8.0. Version differences may change the scores; the reported results are preserved in the CSV files in the repository root. The notebook now exports new figures at 300 dpi and as SVG. Selected charts in the repository root are vector redraws of the documented numerical results. ROC curves, histograms, boxplots, correlation and feature-importance charts now use the directly supplied image exports, without PDF extraction. Rerun the notebook to generate full-resolution vector versions of the remaining charts. The raw dataset and generated models are not redistributed. The recorded accuracy, precision, recall and F1 were calculated from the documented confusion matrices; ROC-AUC and cross-validation F1 are rounded as reported. No model was refitted during packaging.

## Repository contents

| File or directory | Purpose |
|---|---|
| `Telecom_Churn_Analysis.ipynb` | Self-contained analysis source |
| `Anvil_Deployment.ipynb` | Self-contained deployment backend |
| `Form1.py` | Published-interface source (layout-compatible frontend) |
| `overview.png`, `customer_*.png`, `batch_*.png`, `retention_*.png` | Eight genuine application screenshots |
| `demonstration_results.csv` | Recorded application test results |
| `model_comparison.csv`, `churn_by_segment.csv` | Reported metrics and segment data |
| Other `.png` and `.svg` files | Twelve analytical charts (one file per chart) |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Excludes generated outputs and local/private configuration |

## Limitations

The dataset represents one provider and period, with duplicate feature vectors and no reliable customer identifier. Grouping identical vectors reduces overlap but cannot establish full customer independence. There is no external or prospective validation. Class-weighted model scores are not calibrated probabilities; 0.30/0.70 risk bands and 0.50 classification threshold are illustrative. Feature importance does not establish causality and correlated predictors can split importance. Retention scenarios do not prove campaign effectiveness. Use only demo or authorized anonymized data.

## Data attribution and development notes

Dataset: Iranian Churn [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5JW3Z. Licensed under CC BY 4.0. AI assistance was used for code drafting, troubleshooting and portfolio packaging.
