const filter = document.querySelector("#service-filter");
const number = new Intl.NumberFormat("en-US");

async function loadDashboard() {
  const query = filter.value ? `?service=${encodeURIComponent(filter.value)}` : "";
  const response = await fetch(`/api/usage/${query}`);
  if (!response.ok) throw new Error("Usage API request failed");
  const data = await response.json();
  if (!filter.options.length || filter.options.length === 1) {
    for (const service of data.services) {
      const option = document.createElement("option");
      option.value = service;
      option.textContent = service;
      filter.append(option);
    }
  }
  document.querySelector("#requests").textContent = number.format(data.summary.requests);
  document.querySelector("#errors").textContent = `${number.format(data.summary.errors)} errors`;
  document.querySelector("#error-rate").textContent = `${data.summary.error_rate_pct.toFixed(2)}%`;
  document.querySelector("#cost").textContent = `$${number.format(data.summary.cost_usd.toFixed(2))}`;
  document.querySelector("#row-count").textContent = `${data.rows.length} records`;
  document.querySelector("#status").textContent = data.filter || "All services";
  renderChart(data.daily);
  renderRows(data.rows);
}

function renderChart(days) {
  const svg = document.querySelector("#chart");
  svg.replaceChildren();
  const width = 900, height = 250, pad = 20;
  const max = Math.max(...days.map(d => d.requests), 1);
  const points = days.map((d, i) => `${pad + i * (width - pad * 2) / Math.max(days.length - 1, 1)},${height - pad - d.requests / max * (height - pad * 2)}`).join(" ");
  const area = document.createElementNS("http://www.w3.org/2000/svg", "polygon");
  area.setAttribute("points", `${pad},${height-pad} ${points} ${width-pad},${height-pad}`);
  area.setAttribute("class", "chart-area"); svg.append(area);
  const line = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
  line.setAttribute("points", points); line.setAttribute("class", "chart-line"); svg.append(line);
  document.querySelector("#chart-labels").innerHTML = days.length ? `<span>${days[0].date}</span><span>${days[Math.floor((days.length-1)/2)].date}</span><span>${days.at(-1).date}</span>` : "";
}

function renderRows(rows) {
  document.querySelector("#usage-rows").innerHTML = rows.map(row => `<tr><td>${row.date}</td><td><span class="service-dot"></span>${row.service}</td><td>${row.region}</td><td>${number.format(row.requests)}</td><td>${number.format(row.errors)}</td><td>${row.p95_ms == null ? "—" : `${number.format(row.p95_ms)} ms`}</td><td>${row.cost_usd == null ? "—" : `$${row.cost_usd.toFixed(2)}`}</td></tr>`).join("");
}

filter.addEventListener("change", () => loadDashboard().catch(showError));
function showError(error) { document.querySelector("#status").textContent = error.message; }
loadDashboard().catch(showError);
