const API = "http://127.0.0.1:8000";
const ids = ["AGEGROUP", "STAGEBSL", "ECOG_ECOG_LAST", "PRIORMED_N", "CMCOUNT"];

function readForm() {
  const features = {};
  for (const id of ids) {
    const v = document.getElementById(id).value;
    if (v !== "") features[id] = Number(v);
  }
  if (document.getElementById("METALOC4").checked) features["METALOC4"] = 1;
  return { features };
}

const NAMES = {
  METALOC4: "Metastasis at site 4", METALOC2: "Metastasis at site 2",
  METALOC6: "Metastasis at site 6", ECOG_ECOG_LAST: "ECOG performance status",
  RECSTATUS2: "Receptor status 2", THERAPY2: "Aromatase inhibitor therapy",
  PRIORMED_PD: "Prior drugs stopped for progression", CMCOUNT: "Other medications",
  PRIORMED_N: "Prior drug treatments", AGEGROUP: "Age group",
  STAGEBSL: "Stage at baseline", META: "Metastatic disease",
};
const nice = f => NAMES[f] || f;
async function post(path, body) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error("Server error " + res.status);
  return res.json();
}

document.getElementById("go").addEventListener("click", async () => {
  const err = document.getElementById("error");
  err.textContent = "";
  try {
    const body = readForm();
    const [pred, exp] = await Promise.all([post("/predict", body), post("/explain", body)]);

    document.getElementById("result").hidden = false;
    const g = document.getElementById("group");
    g.textContent = pred.risk_group + " risk";
    g.className = "badge " + pred.risk_group;
    document.getElementById("score").textContent = pred.risk_score;

    const labels = { "180_days": "6 months", "365_days": "12 months", "730_days": "24 months" };
    document.getElementById("bars").innerHTML = Object.entries(pred.progression_free_probability)
      .map(([k, p]) => `<div class="bar-row">
        <div class="bar-label"><span>${labels[k]}</span><span>${(p * 100).toFixed(1)}%</span></div>
        <div class="bar"><div style="width:${p * 100}%"></div></div></div>`).join("");

    document.getElementById("factors").innerHTML = exp.top_factors
      .filter(f => Math.abs(f.effect) > 0.02)
      .map(f => `<li><strong>${nice(f.feature)}</strong>: <span class="${f.effect > 0 ? "up" : "down"}">${f.direction}</span> (${f.effect})</li>`)
      .join("");
  } catch (e) {
    err.textContent = "Could not reach the backend. Is the server running? (" + e.message + ")";
  }
});