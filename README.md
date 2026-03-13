# ∑ Math AI Solver

A **completely free**, locally-running math solver web app built with Python, Streamlit and SymPy.  
No API keys. No internet connection required after install.

---

## ⚡ Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

Your browser will open automatically at `http://localhost:8501`.

---

## 🧮 What it can solve

| Type | Example input |
|------|--------------|
| Linear / quadratic equations | `solve x^2 - 5x + 6 = 0` |
| Derivatives | `derivative of x^3 + sin(x)` |
| Integrals | `integrate x^2 + 3x` |
| Simplification | `simplify (x^2-1)/(x-1)` |
| Factoring polynomials | `factor x^3 - 27` |
| Expansion | `expand (x+2)^4` |
| Limits | `limit of sin(x)/x as x -> 0` |
| Arithmetic | `(3 + 5) * 12 / 4` |
| GCD / LCM | `gcd(48, 18)` or `lcm(12, 18)` |
| Prime check | `is 97 prime?` |
| Prime factorisation | `factorize 360` |
| Inequalities | `solve 2x + 3 > 7` |

Non-math questions are automatically rejected with a friendly message.

---

## 🛠 Tech stack

- **Streamlit** — web UI
- **SymPy** — symbolic math engine (CAS)

Both are free and open-source. Zero paid APIs involved.
