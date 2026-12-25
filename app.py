"""RuralSaarthi prototype - Flask backend. Matches PPT: Python/Flask + AI + SQLite.
Financial maths is deterministic Python (P11 rules). Gemini only does qualitative analysis."""
import json, math, os, sqlite3, urllib.error, urllib.request
from flask import Flask, jsonify, render_template, request

def load_env(path=".env"):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
load_env()

app = Flask(__name__)
from extras import extras
app.register_blueprint(extras)
DB = os.path.join(os.path.dirname(__file__), "ruralsaarthi.db")
LAKH = 100_000
CATEGORIES = ["Dairy farming", "Kirana/general store", "Poultry farming", "Agriculture equipment rental",
              "Food processing", "Tailoring", "Mobile repair shop", "Flour mill",
              "Vegetable and fruit business", "Handicrafts", "Beauty salon", "Carpentry",
              "Welding and fabrication", "Bakery", "Other"]
LANGS = {"en": "English", "hi": "Hindi", "gu": "Gujarati", "mr": "Marathi"}

# ---------- Module 2: deterministic P11 financial engine ----------
def calculate_finance(margin, mor_interest="paid"):
    project_cost = round(margin * 10)               # margin / 10%
    max_loan = round(project_cost * 0.9)            # 90% of project cost
    if project_cost > 50 * LAKH:
        return {"ok": False, "project_cost": project_cost,
                "message": "Project cost is above Rs 50 lakh: outside the provided scheme limits."}
    if project_cost <= 1.4 * LAKH:
        s = dict(id="MICRO", name="Micro Finance Scheme", cap=1.25 * LAKH, rate=6.5, months=36, mor=3)
    else:
        s = dict(id="TERM", name="Term Loan Scheme", cap=45 * LAKH, rate=8.0, months=84, mor=6)
    loan = min(max_loan, s["cap"])
    q = s["rate"] / 100 / 4
    mq, tq = s["mor"] // 3, s["months"] // 3
    rq = tq - mq
    rows, bal = [], float(loan)
    for i in range(1, mq + 1):
        it = bal * q
        if mor_interest == "paid":
            rows.append(dict(q=i, phase="moratorium", interest=it, principal=0.0, payment=it, closing=bal))
        else:
            rows.append(dict(q=i, phase="moratorium", interest=it, principal=0.0, payment=0.0, closing=bal + it))
            bal += it
    emi = bal * q / (1 - (1 + q) ** -rq)
    for i in range(1, rq + 1):
        it = bal * q
        pr = bal if i == rq else emi - it
        bal = 0.0 if i == rq else bal - pr
        rows.append(dict(q=mq + i, phase="repayment", interest=it, principal=pr, payment=pr + it, closing=bal))
    rows = [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()} for r in rows]
    total = round(sum(r["payment"] for r in rows), 2)
    return {"ok": True, "margin": margin, "project_cost": project_cost, "max_loan": max_loan, "loan": loan,
            "cap_applied": loan < max_loan, "your_contribution": project_cost - loan, "scheme": s["name"],
            "rate": s["rate"], "tenure_years": s["months"] / 12, "moratorium_months": s["mor"],
            "instalment": round(emi, 2), "total_interest": round(total - loan, 2), "total_repayment": total,
            "schedule": rows,
            "assumptions": ["Illustrative schedule: the real repayment method must be confirmed with the lending agency.",
                            "Quarterly repayment; tenure includes the moratorium.",
                            f"Interest during moratorium is assumed to be {'paid quarterly' if mor_interest == 'paid' else 'added to the loan'}.",
                            "After the moratorium, equal quarterly instalments are assumed."]}

# ---------- Module 1: Gemini feasibility analysis ----------
REQUIRED = {"summary": str, "feasibility_score": (int, float), "score_reason": str, "market_reach": dict,
            "opportunities": list, "competition": dict, "swot": dict, "risks": list,
            "pricing": list, "startup_costs": list, "action_plan": list, "assumptions": list}

def build_prompt(d, fin, lang):
    return f"""You are a rural business advisor in India. Reply with ONE JSON object only, written in {LANGS[lang]} using simple everyday words
(keep the JSON keys in English). Business: "{d['category']}" ({d.get('idea') or 'no specific idea'}).
Location: village {d['village']}, block/taluka {d.get('block') or '-'}, district {d['district']}, state {d['state']}.
Project budget: Rs {fin['project_cost']}. Strict rules: you have NO live local data. Do NOT state specific local statistics, named competitors or
exact population as facts. Give only reasoned estimates and ranges for a typical rural area of that district/state, and list your assumptions.
Never promise profit or loan approval. JSON keys:
summary (2-3 sentences), feasibility_score (0-100 integer), score_reason (how you judged it),
market_reach {{customer_groups:[..], distribution_channels:[..], reach_note:"customers within 5-10 km, as an estimate"}},
opportunities [underserved niches], competition {{density:"low|medium|high (estimate)", notes:[..], how_to_differentiate:[..]}},
swot {{strengths:[..], weaknesses:[..], opportunities:[..], threats:[..]}}, risks [seasonal, supply chain, single-buyer, etc],
pricing [{{item, price_inr_range, note}}], startup_costs [{{item, amount_inr (number)}}] roughly adding up to the project budget,
action_plan [{{period:"Days 1-30|31-60|61-90", steps:[..]}}], assumptions [..]."""

class GeminiFail(Exception):
    pass

def call_gemini(prompt):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise GeminiFail("NO_KEY")
    model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            data = json.load(r)
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        out = json.loads(text.strip().removeprefix("```json").removesuffix("```").strip())
    except urllib.error.HTTPError as e:
        raise GeminiFail("RATE_LIMIT" if e.code == 429 else "BAD_KEY_OR_MODEL" if e.code in (400, 401, 403) else "API_ERROR")
    except (urllib.error.URLError, TimeoutError):
        raise GeminiFail("NETWORK")
    except (KeyError, IndexError, ValueError):
        raise GeminiFail("BAD_RESPONSE")
    for k, t in REQUIRED.items():
        if not isinstance(out.get(k), t):
            raise GeminiFail("BAD_RESPONSE")
    out["feasibility_score"] = max(0, min(100, int(out["feasibility_score"])))
    return out

def demo_report(d, fin):
    c, cost = d["category"], fin["project_cost"]
    return {"summary": f"SAMPLE DATA: a small {c} unit looks possible for a typical village if started step by step and demand is checked first.",
            "feasibility_score": 68, "score_reason": "Sample score: moderate demand, manageable competition, some seasonal risk.",
            "market_reach": {"customer_groups": ["Village households", "Nearby hamlets", "Local shops/hotels"],
                             "distribution_channels": ["Direct home delivery", "Local market day", "Village shops"],
                             "reach_note": "Sample estimate: villages within 5-10 km can be served on a two-wheeler."},
            "opportunities": ["Quality and regular supply that small sellers miss", "Home delivery", "Selling in nearby villages without a shop"],
            "competition": {"density": "medium (sample estimate)", "notes": ["Some informal sellers likely exist", "Check actual competitors by visiting the market"],
                            "how_to_differentiate": ["Consistent quality", "Fair price", "On-time service"]},
            "swot": {"strengths": ["Low starting cost", "Local knowledge"], "weaknesses": ["Limited capital", "No brand yet"],
                     "opportunities": ["Growing demand for quality products", "Government concessional loan"],
                     "threats": ["Price competition", "Seasonal demand drop", "Raw material price rise"]},
            "risks": ["Seasonal demand changes", "Raw material or supply delays", "Depending on one or two buyers", "Poor roads in monsoon"],
            "pricing": [{"item": f"Main product/service ({c})", "price_inr_range": "Check local market first", "note": "Sample: price slightly below town rates"}],
            "startup_costs": [{"item": "Equipment / assets", "amount_inr": round(cost * 0.45)}, {"item": "Initial stock / raw material", "amount_inr": round(cost * 0.25)},
                              {"item": "Shop / shed setup", "amount_inr": round(cost * 0.15)}, {"item": "Working capital (3 months)", "amount_inr": round(cost * 0.15)}],
            "action_plan": [{"period": "Days 1-30", "steps": ["Visit local market and note prices", "Talk to 10 possible customers", "Prepare project report"]},
                            {"period": "Days 31-60", "steps": ["Apply for loan with the agency", "Arrange place and suppliers"]},
                            {"period": "Days 61-90", "steps": ["Start small", "Track daily sales and costs"]}],
            "assumptions": ["Sample data only, not real local data", "Typical rural conditions assumed"]}

def validate_input(d):
    if not isinstance(d, dict): return "Invalid request."
    for f in ("village", "district", "state"):
        v = d.get(f)
        if not isinstance(v, str) or not v.strip() or len(v) > 80: return f"Please enter a valid {f}."
    for f in ("block", "idea"):
        if d.get(f) is not None and (not isinstance(d[f], str) or len(d[f]) > 200): return f"{f} is too long."
    try: m = float(d.get("margin"))
    except (TypeError, ValueError): return "Margin money must be a number."
    if not math.isfinite(m) or m < 1000: return "Margin money must be at least Rs 1,000."
    if d.get("category") not in CATEGORIES: return "Please choose a business category."
    if d.get("lang", "en") not in LANGS: return "Unsupported language."
    return None

@app.get("/")
def index():
    return render_template("index.html", categories=CATEGORIES, live=bool(os.environ.get("GEMINI_API_KEY")))

@app.post("/api/finance")
def api_finance():
    try: m = float((request.get_json(silent=True) or {}).get("margin"))
    except (TypeError, ValueError): return jsonify(error="Margin money must be a number."), 400
    if not math.isfinite(m) or m <= 0: return jsonify(error="Margin money must be positive."), 400
    return jsonify(calculate_finance(m))

@app.post("/api/analyze")
def api_analyze():
    d = request.get_json(silent=True)
    err = validate_input(d)
    if err: return jsonify(error=err), 400
    d["margin"], lang = float(d["margin"]), d.get("lang", "en")
    fin = calculate_finance(d["margin"], "capitalized" if d.get("mor_interest") == "capitalized" else "paid")
    if not fin["ok"]: return jsonify(finance=fin, report=None, source="none", notice=fin["message"])
    notice, source = "", "gemini"
    try:
        report = call_gemini(build_prompt(d, fin, lang))
    except GeminiFail as e:
        msg = {"NO_KEY": "No Gemini API key set: showing clearly-labelled SAMPLE analysis.",
               "RATE_LIMIT": "Gemini rate limit reached: showing SAMPLE analysis. Try again shortly.",
               "BAD_KEY_OR_MODEL": "Gemini rejected the key or model name: showing SAMPLE analysis.",
               "NETWORK": "Could not reach Gemini: showing SAMPLE analysis."}.get(str(e), "Gemini gave an unusable answer: showing SAMPLE analysis.")
        report, source, notice = demo_report(d, fin), "demo", msg
    with sqlite3.connect(DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, input TEXT, finance TEXT, report TEXT, source TEXT, created DEFAULT CURRENT_TIMESTAMP)")
        db.execute("INSERT INTO reports(input,finance,report,source) VALUES(?,?,?,?)",
                   (json.dumps(d), json.dumps(fin), json.dumps(report), source))
    return jsonify(finance=fin, report=report, source=source, notice=notice)

if __name__ == "__main__":
    app.run(debug=False, port=5000)
