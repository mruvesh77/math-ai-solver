import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)
import re

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Math AI Solver",
    page_icon="∑",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,400&family=Syne:wght@400;700;800&display=swap');

/* ── Reset & base ── */
html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
    background-color: #0d0d0d;
    color: #e8e8e8;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 760px; }

/* ── Hero heading ── */
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.2rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -2px;
    color: #f5f5f5;
    margin-bottom: 0;
}
.hero-accent {
    color: #b5ff4d;
}
.hero-sub {
    font-size: 0.78rem;
    letter-spacing: 0.18em;
    color: #666;
    text-transform: uppercase;
    margin-top: 0.4rem;
    margin-bottom: 2.2rem;
}

/* ── Input box ── */
div[data-testid="stTextArea"] textarea {
    background: #161616 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 8px !important;
    color: #e8e8e8 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.95rem !important;
    padding: 14px !important;
    transition: border-color 0.2s;
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: #b5ff4d !important;
    box-shadow: 0 0 0 2px rgba(181,255,77,0.12) !important;
}

/* ── Solve button ── */
div.stButton > button {
    background: #b5ff4d;
    color: #0d0d0d;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.9rem;
    letter-spacing: 0.06em;
    border: none;
    border-radius: 8px;
    padding: 0.65rem 2.2rem;
    cursor: pointer;
    transition: all 0.15s ease;
    width: 100%;
}
div.stButton > button:hover {
    background: #c8ff6e;
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(181,255,77,0.3);
}
div.stButton > button:active {
    transform: translateY(0);
}

/* ── Steps container ── */
.steps-wrap {
    margin-top: 1.8rem;
    border-left: 2px solid #b5ff4d;
    padding-left: 1.4rem;
}
.step-label {
    font-size: 0.65rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #b5ff4d;
    margin-bottom: 0.2rem;
}
.step-card {
    background: #161616;
    border: 1px solid #222;
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.9rem;
    font-size: 0.9rem;
    line-height: 1.65;
    color: #d8d8d8;
}
.step-card code, .result-box code {
    background: #222;
    padding: 2px 6px;
    border-radius: 4px;
    color: #b5ff4d;
    font-family: 'DM Mono', monospace;
}

/* ── Final answer ── */
.result-box {
    background: #131a00;
    border: 1px solid #b5ff4d;
    border-radius: 8px;
    padding: 1.1rem 1.3rem;
    margin-top: 0.4rem;
    font-size: 1rem;
}
.result-label {
    font-size: 0.65rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #b5ff4d;
    margin-bottom: 0.4rem;
}

/* ── Error / non-math ── */
.error-box {
    background: #1a0d00;
    border: 1px solid #ff6b35;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    color: #ff9966;
    font-size: 0.9rem;
    margin-top: 1.2rem;
}

/* ── Examples ── */
.example-chip {
    display: inline-block;
    background: #1a1a1a;
    border: 1px solid #333;
    border-radius: 99px;
    padding: 0.25rem 0.85rem;
    font-size: 0.78rem;
    color: #999;
    margin: 0.2rem 0.2rem 0.2rem 0;
    cursor: default;
}
.section-label {
    font-size: 0.65rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #555;
    margin: 1.6rem 0 0.5rem;
}
</style>
""",
    unsafe_allow_html=True,
)

# ── Helpers ──────────────────────────────────────────────────────────────────

NON_MATH_KEYWORDS = [
    r"\b(who|what|where|when|why|how)\s+(is|are|was|were|did|do|does)\b",
    r"\b(write|tell|explain|describe|story|poem|joke|recipe|code)\b",
    r"\b(capital|president|country|city|history|science|sports|movie)\b",
    r"\b(hello|hi|hey|how are you|what's up)\b",
]

MATH_KEYWORDS = [
    r"\b(solve|simplify|factor|expand|derivative|integral|limit|matrix|"
    r"equation|inequality|prime|gcd|lcm|log|sin|cos|tan|sqrt|root|"
    r"differentiate|integrate|calculate|compute|evaluate|find|graph|"
    r"polynomial|quadratic|linear|system|series|sum|product)\b",
    r"[0-9]",                         # any digit
    r"[\+\-\*/\^=<>]",               # operators
    r"\\frac|\\sqrt|\\int|\\sum",    # LaTeX hints
    r"\b(x|y|z|n)\b.*[=\+\-\*/]",   # variable expressions
]


def is_math_question(text: str) -> bool:
    low = text.lower()
    for pat in NON_MATH_KEYWORDS:
        if re.search(pat, low):
            return False
    for pat in MATH_KEYWORDS:
        if re.search(pat, low):
            return True
    return False


def solve_math(problem: str) -> dict:
    """
    Returns {"steps": [...str...], "answer": str, "error": str|None}
    """
    steps = []
    x, y, z, n = sp.symbols("x y z n")
    local_dict = {"x": x, "y": y, "z": z, "n": n, "e": sp.E, "pi": sp.pi}

    transformations = (
        standard_transformations
        + (implicit_multiplication_application, convert_xor)
    )

    p = problem.strip()

    # ── 1. GCD / LCM ──
    gcd_match = re.search(r"gcd\s*\(?\s*(\d+)\s*,\s*(\d+)\s*\)?", p, re.I)
    lcm_match = re.search(r"lcm\s*\(?\s*(\d+)\s*,\s*(\d+)\s*\)?", p, re.I)
    if gcd_match:
        a, b = int(gcd_match.group(1)), int(gcd_match.group(2))
        steps.append(f"You asked for **GCD({a}, {b})**.")
        steps.append(f"Using the Euclidean algorithm:")
        aa, bb = a, b
        while bb:
            steps.append(f"  {aa} mod {bb} = {aa % bb}")
            aa, bb = bb, aa % bb
        return {"steps": steps, "answer": str(aa), "error": None}

    if lcm_match:
        a, b = int(lcm_match.group(1)), int(lcm_match.group(2))
        steps.append(f"You asked for **LCM({a}, {b})**.")
        g = sp.gcd(a, b)
        steps.append(f"GCD({a}, {b}) = {g}")
        steps.append(f"LCM = {a} × {b} ÷ {g} = {a*b//g}")
        return {"steps": steps, "answer": str(sp.lcm(a, b)), "error": None}

    # ── 2. Is it prime? ──
    prime_match = re.search(r"is\s+(\d+)\s+(?:a\s+)?prime", p, re.I)
    if prime_match:
        num = int(prime_match.group(1))
        result = sp.isprime(num)
        steps.append(f"Check if {num} is prime.")
        if result:
            steps.append(f"{num} has no divisors other than 1 and itself.")
        else:
            factors = sp.factorint(num)
            steps.append(f"Prime factorisation: {factors}")
        return {
            "steps": steps,
            "answer": f"{num} is {'a prime' if result else 'NOT a prime'} number.",
            "error": None,
        }

    # ── 3. Factor a number ──
    factor_num = re.search(r"factor(?:ize|ise|)?\s+(\d+)$", p, re.I)
    if factor_num:
        num = int(factor_num.group(1))
        steps.append(f"Prime-factorize {num} by trial division.")
        factors = sp.factorint(num)
        for prime, exp in factors.items():
            steps.append(f"  {prime}^{exp}")
        expr_str = " × ".join(
            f"{pr}^{ex}" if ex > 1 else str(pr) for pr, ex in factors.items()
        )
        return {"steps": steps, "answer": expr_str, "error": None}

    # ── 4. Derivative ──
    deriv_match = re.search(
        r"(?:derivative|differentiate|d/dx)\s+(?:of\s+)?(.+)", p, re.I
    )
    if deriv_match:
        expr_str = deriv_match.group(1).strip()
        try:
            expr = parse_expr(expr_str, local_dict=local_dict, transformations=transformations)
            steps.append(f"Parse the expression: `{sp.pretty(expr)}`")
            result = sp.diff(expr, x)
            steps.append(f"Apply differentiation rules with respect to x.")
            steps.append(f"d/dx ({expr_str}) = {result}")
            simplified = sp.simplify(result)
            if simplified != result:
                steps.append(f"Simplify: {simplified}")
            return {"steps": steps, "answer": str(simplified), "error": None}
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 5. Integral ──
    integ_match = re.search(
        r"(?:integral|integrate|∫)\s+(?:of\s+)?(.+?)(?:\s+d[xyz])?$", p, re.I
    )
    if integ_match:
        expr_str = integ_match.group(1).strip()
        try:
            expr = parse_expr(expr_str, local_dict=local_dict, transformations=transformations)
            steps.append(f"Parse: `{sp.pretty(expr)}`")
            result = sp.integrate(expr, x)
            steps.append(f"Apply integration rules w.r.t. x.")
            steps.append(f"∫ ({expr_str}) dx = {result} + C")
            return {"steps": steps, "answer": f"{result} + C", "error": None}
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 6. Simplify ──
    simplify_match = re.search(r"simplify\s+(.+)", p, re.I)
    if simplify_match:
        expr_str = simplify_match.group(1).strip()
        try:
            expr = parse_expr(expr_str, local_dict=local_dict, transformations=transformations)
            steps.append(f"Parse expression: `{expr_str}`")
            result = sp.simplify(expr)
            steps.append(f"Apply algebraic simplification rules.")
            return {"steps": steps, "answer": str(result), "error": None}
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 7. Factor expression ──
    factor_expr = re.search(r"factor\s+(.+)", p, re.I)
    if factor_expr:
        expr_str = factor_expr.group(1).strip()
        try:
            expr = parse_expr(expr_str, local_dict=local_dict, transformations=transformations)
            steps.append(f"Parse: `{expr_str}`")
            result = sp.factor(expr)
            steps.append(f"Factor the polynomial.")
            return {"steps": steps, "answer": str(result), "error": None}
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 8. Expand ──
    expand_match = re.search(r"expand\s+(.+)", p, re.I)
    if expand_match:
        expr_str = expand_match.group(1).strip()
        try:
            expr = parse_expr(expr_str, local_dict=local_dict, transformations=transformations)
            steps.append(f"Parse: `{expr_str}`")
            result = sp.expand(expr)
            steps.append("Apply distributive law / binomial expansion.")
            return {"steps": steps, "answer": str(result), "error": None}
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 9. Limit ──
    limit_match = re.search(
        r"limit\s+(?:of\s+)?(.+?)\s+as\s+([xyz])\s*->\s*(.+)", p, re.I
    )
    if limit_match:
        expr_str, var_str, val_str = (
            limit_match.group(1).strip(),
            limit_match.group(2).strip(),
            limit_match.group(3).strip(),
        )
        try:
            var = sp.Symbol(var_str)
            expr = parse_expr(expr_str, local_dict=local_dict, transformations=transformations)
            val = parse_expr(val_str, local_dict=local_dict, transformations=transformations)
            steps.append(f"Compute lim({var} → {val}) of {expr_str}")
            result = sp.limit(expr, var, val)
            steps.append(f"Apply limit laws / L'Hôpital if needed.")
            return {"steps": steps, "answer": str(result), "error": None}
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 10. Solve equation / inequality ──
    solve_match = re.search(
        r"solve\s+(.+?)(?:\s+for\s+([xyz]))?$", p, re.I
    )
    if solve_match or "=" in p or re.search(r"[<>]", p):
        raw = solve_match.group(1).strip() if solve_match else p

        # Inequalities
        if re.search(r"[<>]", raw):
            try:
                lhs_str, *rest = re.split(r"([<>]=?)", raw)
                op = rest[0] if rest else ">"
                rhs_str = rest[1] if len(rest) > 1 else "0"
                lhs = parse_expr(lhs_str.strip(), local_dict=local_dict, transformations=transformations)
                rhs = parse_expr(rhs_str.strip(), local_dict=local_dict, transformations=transformations)
                ineq = sp.Lt(lhs, rhs) if "<" in op else sp.Gt(lhs, rhs)
                steps.append(f"Parse inequality: {raw}")
                result = sp.solve(ineq, x)
                steps.append("Solve the inequality for x.")
                return {"steps": steps, "answer": str(result), "error": None}
            except Exception as e:
                return {"steps": [], "answer": "", "error": str(e)}

        # Equations
        if "=" in raw:
            lhs_str, rhs_str = raw.split("=", 1)
        else:
            lhs_str, rhs_str = raw, "0"

        try:
            lhs = parse_expr(lhs_str.strip(), local_dict=local_dict, transformations=transformations)
            rhs = parse_expr(rhs_str.strip(), local_dict=local_dict, transformations=transformations)
            equation = sp.Eq(lhs, rhs)
            steps.append(f"Form the equation: `{lhs} = {rhs}`")
            var_sym = sp.Symbol(solve_match.group(2)) if solve_match and solve_match.group(2) else x

            # Check which symbols are present
            syms = list(equation.free_symbols)
            if len(syms) == 0:
                val = sp.simplify(lhs - rhs)
                return {"steps": steps, "answer": f"Both sides equal: {val == 0}", "error": None}

            solve_for = syms[0] if var_sym not in syms else var_sym
            steps.append(f"Isolate `{solve_for}` using algebraic manipulation.")
            solutions = sp.solve(equation, solve_for)
            if not solutions:
                steps.append("No real solutions found.")
                return {"steps": steps, "answer": "No solution", "error": None}
            for s in solutions:
                steps.append(f"  `{solve_for}` = `{s}`")
            return {
                "steps": steps,
                "answer": ", ".join(str(s) for s in solutions),
                "error": None,
            }
        except Exception as e:
            return {"steps": [], "answer": "", "error": str(e)}

    # ── 11. Pure arithmetic / expression evaluation ──
    try:
        # Clean up natural language residue
        clean = re.sub(r"[a-df-wyzA-DF-WYZ]+", "", p)  # remove non-math words roughly
        clean = re.sub(r"\s+", " ", clean).strip()
        expr = parse_expr(p, local_dict=local_dict, transformations=transformations)
        steps.append(f"Parse expression: `{p}`")
        result = sp.simplify(expr)
        numeric = sp.N(result, 10)
        steps.append(f"Evaluate numerically: {numeric}")
        return {"steps": steps, "answer": str(result), "error": None}
    except Exception:
        pass

    return {
        "steps": [],
        "answer": "",
        "error": (
            "I couldn't parse this math problem. Try rephrasing — "
            "e.g. 'solve x^2 - 4 = 0', 'derivative of sin(x)', "
            "'integrate x^2', 'simplify (x^2-1)/(x-1)'."
        ),
    }


# ── UI ────────────────────────────────────────────────────────────────────────

st.markdown(
    """
<div class="hero-title">Math<span class="hero-accent">AI</span><br>Solver</div>
<div class="hero-sub">step-by-step · symbolic · 100 % free · runs locally</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">Try one of these</div>', unsafe_allow_html=True)

examples = [
    "solve x^2 - 5x + 6 = 0",
    "derivative of x^3 + sin(x)",
    "integrate x^2 + 3x",
    "simplify (x^2-1)/(x-1)",
    "factor x^3 - 27",
    "expand (x+2)^4",
    "limit of sin(x)/x as x -> 0",
    "gcd(48, 18)",
    "is 97 prime?",
]

chips_html = "".join(f'<span class="example-chip">{e}</span>' for e in examples)
st.markdown(chips_html, unsafe_allow_html=True)

st.markdown('<div class="section-label" style="margin-top:1.6rem">Your problem</div>', unsafe_allow_html=True)

problem = st.text_area(
    label="problem",
    placeholder="e.g.  solve 2x + 5 = 15",
    height=90,
    label_visibility="collapsed",
)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    solve_btn = st.button("Solve →")

if solve_btn and problem.strip():
    if not is_math_question(problem):
        st.markdown(
            '<div class="error-box">⚠️ This AI only answers math questions.</div>',
            unsafe_allow_html=True,
        )
    else:
        with st.spinner("Computing…"):
            result = solve_math(problem)

        if result["error"]:
            st.markdown(
                f'<div class="error-box">⚠️ {result["error"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            # Steps
            if result["steps"]:
                st.markdown('<div class="steps-wrap">', unsafe_allow_html=True)
                for i, step in enumerate(result["steps"], 1):
                    st.markdown(
                        f'<div class="step-label">Step {i}</div>'
                        f'<div class="step-card">{step}</div>',
                        unsafe_allow_html=True,
                    )
                st.markdown("</div>", unsafe_allow_html=True)

            # Answer
            st.markdown(
                f'<div class="result-label">Answer</div>'
                f'<div class="result-box"><code>{result["answer"]}</code></div>',
                unsafe_allow_html=True,
            )

elif solve_btn and not problem.strip():
    st.markdown(
        '<div class="error-box">Please enter a math problem first.</div>',
        unsafe_allow_html=True,
    )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    """
<hr style="border:none;border-top:1px solid #1e1e1e;margin:3rem 0 1rem">
<p style="text-align:center;font-size:0.72rem;color:#444;letter-spacing:0.1em">
POWERED BY SYMPY · 100% LOCAL · NO API KEYS
</p>
""",
    unsafe_allow_html=True,
)
