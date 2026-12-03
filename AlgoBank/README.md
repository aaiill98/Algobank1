# AlgoBank Dashboard

An interactive dashboard that helps a bank marketing team decide **which customers to call first** in a term-deposit campaign, so a limited number of calls reaches as many subscribers as possible.

Built with Python and Streamlit as part of the AlgoBank capstone project. It is designed for a non-technical bank employee: plain language, no technical charts.

## What it shows

| Page | What the user gets |
|---|---|
| Home | Project overview and headline results |
| About the Project | The idea, how it works, plain-English terms, the two models |
| Who to Call | A ranked call list: choose how many customers to call, see how many subscribers that reaches, download the list |
| Business Impact | What the ranking saves compared with random calling |
| Campaign Insights | Which customers and months respond best |
| Model Results | How well the model works and how it compares with the baseline |
| Explainability & Fairness | What drives the predictions, and performance by age group and job |
| AI Assistant | A chatbot that answers questions about the project and the data |

## Models

- **CatBoost (primary model):** ranks customers from most to least likely to subscribe. Sigmoid-calibrated, trained on a time-ordered split.
- **Logistic Regression (baseline):** a simple yardstick.

Results on the latest 9,043 customers the models never saw (time-ordered test set, 20% call budget):

| | CatBoost | Logistic Regression |
|---|---|---|
| ROC-AUC | 0.689 | 0.647 |
| Subscribers reached by calling the top 20% | 30.6% | 29.5% |
| Better than random calling | 1.53x | 1.47x |
| Subscribers per 100 calls | 48.4 | 46.5 |

Use the **rank**, not the score: probabilities are approximate, the order is what matters.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The AI Assistant needs an Anthropic API key. Locally, put it in a `.env` file:

```
ANTHROPIC_API_KEY=your-key-here
```

All other pages work without a key.

## Deploy as a link (Streamlit Community Cloud)

1. Push this folder to a GitHub repository.
2. On share.streamlit.io choose **Create app** and select the repository.
3. Main file path: `dashboard/app.py`
4. In **Advanced settings > Secrets** add `ANTHROPIC_API_KEY = "your-key-here"`.
5. Deploy.

Never commit the API key to the repository.

## Project structure

```
dashboard/
  app.py            navigation and page setup
  views/            one file per page
  utils/            data loading, theme, home page visuals
  outputs/          exported results (CSV) for each model and for customer prioritization
  data/processed/   bank_clean.csv
  src/              algobank_utils.py (needed only to open the saved CatBoost model file)
  static/           images used by the pages
assistant/          the AI Assistant (knowledge base and Claude connection)
docs/               project documents
requirements.txt
```

The dashboard reads the exported CSV files, so it does not need CatBoost installed. To open the saved CatBoost `.joblib` file instead, install `catboost` and `scikit-learn==1.6.1`.

## Data note

The data comes from historical bank marketing campaigns. Customers in it were contacted before, so results may not generalise to the whole customer base (historical selection bias).
