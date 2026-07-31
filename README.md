# Student Data Analysis Chatbot

A web-based chatbot that answers questions about a dataset of **5,000 university
students** using Natural Language Processing and Machine Learning. The intent
behind every question is classified with **TF-IDF + Logistic Regression**, then
answered by querying the student dataset dynamically.

This project is the implementation of the published paper
["Pengembangan Chatbot Analisis Data Mahasiswa dengan TF-IDF dan Logistic
Regression"](paper/jurnal-algoritma-logika-dan-komputasi-2026.pdf) (Jurnal
Algoritma, Logika dan Komputasi, Vol. IX No. 01, 2026, pp. 875-885).

## Features

- Chat interface (desktop and mobile friendly) with quick-reply suggestions
- Answers questions about:
  - Total, midterm, final, quiz, assignment and participation scores
  - Highest / lowest / average values for any metric
  - Student counts (total, by gender, by grade)
  - Attendance statistics and graduation percentage
  - Grade distribution and full descriptive statistics
- Runs the user's question through a trained intent classifier before querying
  the dataset, so phrasing variations are handled naturally
- Model retrains automatically if the persisted model is missing or corrupt
- User input is never executed as code (regex + classifier only)

## Tech Stack

- **Backend:** Python, Flask
- **ML/NLP:** scikit-learn (TF-IDF + Logistic Regression)
- **Data:** pandas
- **Frontend:** Vanilla HTML/CSS/JavaScript

## Dataset

The cleaned dataset lives in `data/students.csv` (5,000 rows, 12 columns):
Email, Gender, Age, Attendance (%), Midterm_Score, Final_Score,
Assignments_Avg, Quizzes_Avg, Participation_Score, Projects_Score,
Total_Score, Grade.

Cleaning steps (reproducible via `scripts/preprocess_dataset.py` from the raw
export in `data/raw/students_raw.csv`):

1. **Participation scale** normalized from 0-10 to 0-100 to match every other
   score column.
2. **Total_Score** recomputed with a documented weighted formula:
   `Total = 0.20·Midterm + 0.25·Final + 0.20·Assignments + 0.15·Quizzes + 0.10·Projects + 0.10·Participation`.
   (In the raw export, Total_Score had ~0 correlation with its components.)
3. **Grade** derived from Total_Score with the standard Indonesian university
   scale `A ≥ 80, B ≥ 70, C ≥ 60, D ≥ 50, F < 50`. (In the raw export, grades
   were randomly assigned — only ~21% were consistent with the total score.)

## Model & Accuracy

Pipeline: `TfidfVectorizer(ngram_range=(1,1), sublinear_tf=True) →
LogisticRegression(C=10, class_weight="balanced")`.

Hyperparameters are chosen with **stratified 5-fold cross-validation** on the
intent dataset (`data/intents.json`, 34 intents, 1,074 patterns), so the
reported numbers reflect generalization, not overfitting:

| Metric | Paper (2026) | This repo |
| --- | --- | --- |
| Cross-validation accuracy | — | **90.8%** |
| Held-out test accuracy | 83% | **89.3%** |
| Held-out weighted F1 | 0.82 | **0.89** |

Note: bigrams (`(1,2)`) were tested but scored *lower* in cross-validation, so
the simpler unigram model was kept — a deliberate anti-overfitting choice.

## Project Structure

```
Chatbot_AI_project/
├── app.py                  # Flask web app (entry point)
├── wsgi.py                 # WSGI entry point (PythonAnywhere)
├── chatbot/
│   ├── __init__.py
│   ├── model.py            # TF-IDF + LR training, CV, evaluation
│   └── engine.py           # intent -> slots -> dataset query engine
├── data/
│   ├── students.csv        # cleaned dataset (5,000 students)
│   ├── intents.json        # intents: patterns + responses
│   └── raw/                # original raw dataset export
├── models/
│   └── intent_classifier.pkl  # trained model (auto-regenerated if missing)
├── scripts/
│   ├── preprocess_dataset.py  # raw -> cleaned dataset
│   └── train_model.py         # cross-validate + train + evaluate
├── static/
│   ├── css/style.css
│   ├── js/app.js
│   └── img/                # bot & user avatars
├── templates/
│   └── index.html
├── paper/                  # the published journal paper (PDF)
├── requirements.txt
├── LICENSE
└── README.md
```

## Getting Started

Prerequisites: Python 3.10+.

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/Chatbot_AI_project.git
cd Chatbot_AI_project

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux / macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open **http://localhost:5000** in your browser and start asking questions, e.g.:

- "Ada berapa siswa?"
- "Siapa yang nilai totalnya paling tinggi?"
- "Berapa rata-rata nilai kuis?"
- "Siapa yang kehadirannya terendah?"
- "Berapa persen yang lulus?"
- "Distribusi nilai gimana?"
- "Tampilkan statistik dataset"

> If `models/intent_classifier.pkl` is missing, it is trained automatically on
> the first import.

### Rebuilding the model / dataset

```bash
python scripts/train_model.py       # cross-validate, train, evaluate, save
python scripts/preprocess_dataset.py  # regenerate data/students.csv from raw
```

## Deployment: PythonAnywhere (free)

This app is fully compatible with the **free "Beginner" plan** on
[PythonAnywhere](https://www.pythonanywhere.com/). Vercel and Cloudflare are
not recommended here — they do not natively host persistent Python/Flask web
apps the way this project needs.

1. Register a free account and create a **Web app** (Manual configuration,
   Python 3.11 or newer).
2. Get the code onto the server (clone your GitHub repo or upload the files).
3. Open the **Bash** console and install dependencies:
   ```bash
   pip install --user -r requirements.txt
   ```
4. In the Web tab, set the **WSGI configuration file** to point at `wsgi.py`
   from this project.
5. Click **Reload**. Your chatbot is live at
   `https://<your-username>.pythonanywhere.com`.

## Security Notes

- User input is capped at 500 characters and never evaluated as code.
- All frontend output is rendered with `textContent` (no HTML injection).
- The app sends standard hardening headers (`nosniff`, `DENY`, `no-referrer`).
- No secrets are stored in the repository.

## License

[MIT](LICENSE) &copy; 2026 Melvin Wijaya Susanto.
