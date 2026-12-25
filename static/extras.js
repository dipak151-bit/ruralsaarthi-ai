(() => {
  const q = (id) => document.getElementById(id);
  const node = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text ?? ""; if (cls) e.className = cls; return e; };
  const money = (n) => "₹" + Math.round(n).toLocaleString("en-IN");

  function plan() {
    const v = {};
    for (const [k, x] of new FormData(q("x-money"))) v[k] = Math.max(0, Number(x) || 0);
    const goods = v.unit * v.units, fixed = v.rent + v.wages + v.other;
    const fin = typeof lastData !== "undefined" && lastData?.finance?.ok ? lastData.finance : null;
    const repay = fin ? fin.instalment / 3 : 0;
    const revenue = v.price * v.units, operating = goods + fixed, margin = v.price - v.unit;
    const rows = [
      ["Monthly revenue (your estimate)", money(revenue)],
      ["Monthly operating cost", money(operating)],
      ["Working capital needed", money(operating * v.months)],
      ["Monthly loan set-aside", fin ? money(repay) : "Calculate loan first"],
      ["Left each month", money(revenue - operating - repay)],
      ["Break-even sales per month", margin > 0 ? Math.ceil((fixed + repay) / margin).toLocaleString("en-IN") : "Price too low"],
    ];
    if (fin) {
      const r = fin.rate / 1200, n = fin.tenure_years * 12 - fin.moratorium_months;
      rows.push(["Illustrative monthly EMI", money((fin.loan * r) / (1 - (1 + r) ** -n))]);
      rows.push(["Project cost minus working capital", money(fin.project_cost - operating * v.months)]);
    }
    q("x-kpis").replaceChildren(...rows.map(([label, value]) => {
      const card = node("div", "", "kpi");
      card.append(node("div", label, "kpi-label"), node("div", value, "kpi-value"));
      return card;
    }));
    const costs = [["Goods", goods], ["Rent", v.rent], ["Wages", v.wages], ["Electricity and other", v.other], ["Loan", repay]];
    const max = Math.max(1, ...costs.map((c) => c[1]));
    q("x-bars").replaceChildren(...costs.map(([name, value]) => {
      const row = node("div", `${name}: ${money(value)}`), bar = node("div");
      bar.style.cssText = `height:10px;border-radius:5px;background:var(--primary);width:${(value / max) * 100}%`;
      row.append(bar);
      return row;
    }));
    return { monthlyRevenue: revenue, monthlyOperatingCost: operating, monthlyLoanSetAside: Math.round(repay) };
  }

  function eligibility() {
    const sc = q("x-sc").value, income = q("x-income").value;
    q("x-elig").textContent =
      sc === "no" ? "These two NSFDC loans do not apply to you. Your business plan still works; ask your bank or search myscheme.gov.in." :
      Number(income) > 500000 ? "Family income is above the ₹5 lakh limit, so these loans do not apply." :
      sc === "yes" && income !== "" && Number(income) >= 0 ? "You meet the caste and income conditions. The agency will check the rest." :
      "Answer both questions to check eligibility.";
  }

  async function post(url, body) {
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    return data;
  }

  async function search() {
    const out = q("x-nearby"), button = q("x-search");
    button.disabled = true;
    out.textContent = "Searching…";
    try {
      const d = await post("/api/nearby", {
        village: q("village").value, block: q("block").value, district: q("district").value, state: q("state").value,
        radius: q("x-radius").value, lat: q("x-lat").value, lon: q("x-lon").value,
      });
      out.replaceChildren(node("p", `Map match: ${d.matched}. Check that this is your village.`, "notice info"));
      if (d.sparse) out.append(node("p", "Too few businesses are mapped to suggest gaps. Do a walking survey.", "notice"));
      for (const g of d.gaps) out.append(node("p", `Possible gap: ${g.label}. ${g.reason}`, "notice info"));
      for (const row of d.rows) {
        const box = node("div", "", "sub-card");
        box.append(node("h3", `${row.label}: ${row.count} mapped`));
        for (const p of row.places) {
          const link = node("a", `${p.name}, ${p.km} km in a straight line`);
          link.href = `https://www.openstreetmap.org/?mlat=${p.lat}&mlon=${p.lon}#map=17/${p.lat}/${p.lon}`;
          link.target = "_blank"; link.rel = "noopener";
          const line = node("div"); line.append(link); box.append(line);
        }
        out.append(box);
      }
    } catch (e) { out.textContent = e.message; }
    button.disabled = false;
  }

  const history = [];
  function openChat(open) {
    q("x-box").hidden = !open;
    q("x-fab").setAttribute("aria-expanded", String(open));
    if (open) q("x-q").focus();
  }
  q("x-fab").addEventListener("click", () => openChat(q("x-box").hidden));
  q("x-close").addEventListener("click", () => openChat(false));
  q("x-open-nav").addEventListener("click", (e) => { e.preventDefault(); openChat(true); });
  let waiting = false;
  q("x-chat").addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = q("x-q").value.trim();
    if (!question || waiting) return;
    waiting = true;
    const answer = node("p", "Typing…", "bot");
    q("x-log").append(node("p", question, "me"), answer);
    q("x-q").value = "";
    answer.scrollIntoView({ block: "nearest" });
    try {
      const d = await post("/api/chat", {
        question, history: history.slice(-8), lang: q("lang").value,
        context: { category: q("category").value, village: q("village").value, district: q("district").value, estimates: plan(), loan: typeof lastData !== "undefined" ? lastData?.finance?.loan : null },
      });
      history.push({ role: "user", text: question }, { role: "model", text: d.answer });
      answer.textContent = d.answer;
    } catch (e) { answer.textContent = e.message; }
    waiting = false;
    q("x-log").scrollTop = q("x-log").scrollHeight;
  });
  q("x-money").addEventListener("input", plan);
  q("x-money").addEventListener("submit", (e) => e.preventDefault());
  q("x-sc").addEventListener("change", eligibility);
  q("x-income").addEventListener("input", eligibility);
  q("x-radius").addEventListener("input", (e) => (q("x-km").textContent = e.target.value));
  q("x-locate").addEventListener("click", () => {
    const status = q("x-location-status"), button = q("x-locate");
    if (!navigator.geolocation) {
      status.textContent = "Location is unavailable in this browser. Enter coordinates manually.";
      return;
    }
    button.disabled = true;
    status.textContent = "Getting your location…";
    navigator.geolocation.getCurrentPosition((position) => {
      q("x-lat").value = position.coords.latitude.toFixed(6);
      q("x-lon").value = position.coords.longitude.toFixed(6);
      status.textContent = "Location filled. Searching the area.";
      button.disabled = false;
      search();
    }, (error) => {
      const messages = {
        1: "Location permission was denied. Enter coordinates manually or allow location in your browser.",
        2: "Your location is unavailable. Enter coordinates manually.",
        3: "Location request timed out. Try again or enter coordinates manually."
      };
      status.textContent = messages[error.code] || "Could not get your location.";
      button.disabled = false;
    }, { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 });
  });
  q("x-search").addEventListener("click", search);
  document.addEventListener("finance-ready", plan);
  plan();
  eligibility();
})();
