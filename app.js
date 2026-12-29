const get = id => document.getElementById(id);
const pct = value => (value * 100).toFixed(2) + "%";
const descriptions = {
  "f1-score": "F1 combines precision and recall using their harmonic mean.",
  precision: "Of all predictions with a given label, how many matched the test label?",
  recall: "Of all examples with a given test label, how many did the model identify?"
};

function show([cnn, mobile]) {
  const labels = Object.keys(cnn.classes);
  const total = labels.reduce((n, label) => n + cnn.classes[label].support, 0);
  get("count").textContent = total.toLocaleString("en-US");
  get("cnn").textContent = pct(cnn.accuracy);
  get("mobile").textContent = pct(mobile.accuracy);
  const bar = (value, second) =>
    '<div class="bar" aria-label="' + (second ? "MobileNetV2 " : "Scratch CNN ") + pct(value) +
    '"><span><i class="' + (second ? "transfer" : "") + '" style="width:' + pct(value) +
    '"></i></span><b>' + pct(value) + '</b></div>';

  function update() {
    const metric = get("metric").value;
    const order = get("order").value;
    const rows = labels.map(name => {
      const a = cnn.classes[name], b = mobile.classes[name];
      return {name, support:a.support, first:a[metric], second:b[metric], change:b[metric]-a[metric]};
    });
    rows.sort((a,b) => b.change - a.change);
    const best = rows[0];
    if (order === "name") rows.sort((a,b) => a.name.localeCompare(b.name));
    if (order === "support") rows.sort((a,b) => b.support - a.support);
    get("description").textContent = descriptions[metric] + " The upper bar shows the scratch CNN. The lower bar shows MobileNetV2.";
    get("chart").replaceChildren();
    for (const row of rows) {
      const el = document.createElement("div");
      el.className = "row";
      el.innerHTML = '<div class="name"><b></b><small></small></div><div class="bars">' +
        bar(row.first, false) + bar(row.second, true) + '</div><div class="delta"></div>';
      el.querySelector("b").textContent = row.name;
      el.querySelector("small").textContent = row.support.toLocaleString("en-US") + " examples";
      el.querySelector(".delta").textContent = (row.change >= 0 ? "+" : "") + (row.change * 100).toFixed(2) + " pp";
      get("chart").append(el);
    }
    get("finding").textContent = "The largest gain in " + get("metric").selectedOptions[0].text.toLowerCase() +
      " is for “" + best.name + "”, up " + (best.change * 100).toFixed(2) + " percentage points across " +
      best.support.toLocaleString("en-US") + " examples.";
  }
  get("metric").onchange = get("order").onchange = update;
  update();
}

fetch("./metrics.json").then(response => {
  if (!response.ok) throw Error("Missing report");
  return response.json();
}).then(show).catch(() => {
  get("finding").textContent = "Results could not load. Check the metrics file and reload.";
});
