# Arithmetic Prism

Arithmetic Prism is a learning tool for Python operators. Pick an equation or type your own with X, Y and Z, and see each equation beside its answer. It follows Python's own order of operations, so what you learn carries over to your code.

## Features

- Pick equations by topic: Basics, Combined, Logic, If / else.
- Write your own equations, one per line.
- Two-column results: equation on the left, answer on the right.
- Numbers show two decimal places. True and False stay as they are.
- Plain-language messages for mistakes, such as "Cannot divide by zero".
- Safe by design: it only accepts numbers, X, Y, Z, operators, comparisons, `and` / `or` / `not`, `if`/`else`, text in quotes and brackets. It never runs other code.

## Run it on your computer

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt   # includes the test tool
streamlit run app.py
```

Then open the address Streamlit shows (usually http://localhost:8501).

## Run the tests

```bash
python -m pytest -q tests
```

## Deploy (Streamlit Community Cloud)

1. Push this folder to a GitHub repository.
2. Go to https://share.streamlit.io, sign in with GitHub, and choose **New app**.
3. Pick the repository, branch `main`, and main file `app.py`.
4. Click **Deploy**. You get a public link to share.

## How the code is organised

| File | What it does |
|---|---|
| `app.py` | The screen: inputs, topic chips, results table and styling |
| `engine.py` | The maths engine: safe evaluation, limits, formatting and preset equations. No Streamlit code, so it is easy to test |
| `tests/test_engine.py` | Tests for correct answers, errors and unsafe input |
| `requirements.txt` | Package needed to run the app (deployment uses this) |
| `requirements-dev.txt` | Adds pytest for running the tests |

## Limits

- Up to 20 equations show at once.
- Each equation can be up to 200 characters.
- X, Y and Z can be between -1,000,000,000 and 1,000,000,000.
- Powers above 1000 are refused, so an equation cannot freeze the page.

## Feedback

Tell us where an equation confused you, or what you would like added.
