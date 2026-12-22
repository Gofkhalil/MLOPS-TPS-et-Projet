(() => {
  const read = (id) => JSON.parse(document.getElementById(id)?.textContent ?? "null");
  const format = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 2 });
  const shortDate = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "short", timeZone: "UTC" });
  const svgNS = "http://www.w3.org/2000/svg";
  const palette = ["#9378ff", "#387fef", "#42dfca", "#f7b876", "#68b1f8", "#e58dcc"];

  const observations = read("lab-observations");
  if (observations && document.querySelector("[data-observation]")) {
    const category = document.querySelector("[data-category]");
    const publication = document.querySelector("[data-observation]");
    const renderObservation = () => {
      const row = observations[category.value]?.[publication.value];
      for (const field of document.querySelectorAll("[data-observed]")) {
        const value = row?.[field.dataset.observed];
        field.textContent = typeof value === "number" ? `${format.format(value / 1e9)} Mds MAD` : "N/D";
      }
    };
    const renderDates = (selected) => {
      const dates = Object.keys(observations[category.value] || {}).sort().reverse();
      publication.replaceChildren(...dates.map(date => new Option(shortDate.format(new Date(date)) + ` ${date.slice(0, 4)}`, date)));
      publication.value = dates.includes(selected) ? selected : (dates[0] || "");
      renderObservation();
    };
    category.addEventListener("change", () => renderDates(publication.value));
    publication.addEventListener("change", renderObservation);
    document.querySelector("[data-fill-example]")?.addEventListener("click", () => {
      const row = observations[category.value]?.[publication.value];
      for (const field of document.querySelectorAll("[data-scenario]")) {
        const value = row?.[field.dataset.scenario];
        field.value = typeof value === "number" ? value.toFixed(2) : "";
      }
    });
    renderDates(publication.dataset.selected);
  }

  const items = [...document.querySelectorAll("[data-allocation]")];
  if (items.length) {
    const weights = items.map(item => Math.max(0, Number(item.dataset.allocation) || 0));
    const total = weights.reduce((sum, weight) => sum + weight, 0);
    if (total > 0) {
      let offset = 0;
      const stops = items.map((item, index) => {
        const color = palette[index % palette.length];
        item.style.setProperty("--legend-color", color);
        const start = offset;
        offset += weights[index] / total * 100;
        return `${color} ${start}% ${offset}%`;
      });
      document.querySelector("[data-donut]").style.background = `conic-gradient(${stops.join(",")})`;
    }
  }

  const drift = [...document.querySelectorAll("[data-psi]")];
  const maximum = Math.max(...drift.map(row => Number(row.dataset.psi)), 1);
  for (const row of drift) {
    row.querySelector(".track i").style.width = `${Number(row.dataset.psi) / maximum * 100}%`;
  }

  const x0 = 46, x1 = 620, y0 = 18, y1 = 219;
  const shape = (parent, name, attributes, value) => {
    const node = document.createElementNS(svgNS, name);
    for (const [key, item] of Object.entries(attributes)) node.setAttribute(key, item);
    if (value !== undefined) node.textContent = value;
    parent.append(node);
    return node;
  };
  for (const box of document.querySelectorAll(".xai")) {
    const rows = [...box.querySelectorAll("[data-contribution]")];
    const peak = Math.max(...rows.map(row => Math.abs(Number(row.dataset.contribution))), 0.000001);
    for (const row of rows) {
      const value = Number(row.dataset.contribution);
      const bar = row.querySelector(".track i");
      bar.style.width = `${100 * Math.abs(value) / peak}%`;
      bar.style.background = value < 0 ? "#ffab9a" : "#4df2d8";
    }
    const waterfall = box.querySelector("[data-waterfall]");
    if (waterfall) {
      const svg = waterfall.querySelector("svg");
      const base = Number(waterfall.dataset.baseline), final = Number(waterfall.dataset.final);
      const terms = rows.slice(0, 5).map(row => Number(row.dataset.contribution));
      terms.push(final - base - terms.reduce((a,b) => a+b, 0));
      const entries = [{ name: "Référence", from: 0, to: base, total: true }];
      let current = base;
      terms.forEach((term,i) => {
        entries.push({ name: i===5?"Autres":`Var. ${i+1}`, from: current, to: current+term });
        current += term;
      });
      entries.push({ name: "Prédiction", from: 0, to: final, total: true });
      const edges = entries.flatMap(entry=>[entry.from,entry.to]);
      const low = Math.min(...edges), hi = Math.max(...edges), height = Math.max(hi-low, 0.0001);
      const y = value => 196-(value-low)/height*148;
      shape(svg,"line",{x1:20,x2:622,y1:y(0),y2:y(0),stroke:"#617890","stroke-width":1});
      entries.forEach((entry,i) => {
        const x=24+i*77, positive=entry.to>=entry.from;
        const upper=Math.min(y(entry.to),y(entry.from));
        shape(svg,"rect",{x,y:upper,width:48,height:Math.max(2,Math.abs(y(entry.to)-y(entry.from))),
          rx:3,fill:entry.total?"#b9a9ff":positive?"#4df2d8":"#ffab9a"});
        shape(svg,"text",{x:x+24,y:upper-7,fill:"#cbd9eb","font-size":12,"text-anchor":"middle"},format.format(entry.total?entry.to:entry.to-entry.from));
        shape(svg,"text",{x:x+24,y:220,fill:"#a1b1c8","font-size":11,"text-anchor":"middle"},entry.name);
      });
    }
  }
  for (const graph of document.querySelectorAll("[data-scenario-chart]")) {
    const series = [...graph.querySelectorAll("[data-scenario-value]")];
    const peak = Math.max(...series.map(el=>Math.abs(Number(el.dataset.scenarioValue))), 0.00001);
    series.forEach(el=>{
      const value=Number(el.dataset.scenarioValue), bar=el.querySelector("i");
      bar.style.width=`${Math.abs(value)/peak*42}%`;
      bar.style.left=value<0?`${50-Math.abs(value)/peak*42}%`:"50%";
      bar.style.background=value<0?"#ffab9a":"#4df2d8";
    });
  }
  const backtest = read("backtest-series");
  if (backtest?.length) {
    const plot = document.querySelector("[data-backtest-chart] svg");
    const values = backtest.flatMap(row => [row.observed, row.predicted]);
    const low = Math.min(...values), high = Math.max(...values);
    const span = Math.max(high - low, 1e-6);
    for (let i = 0; i <= 4; i++) {
      const y = y0 + i * (y1 - y0) / 4;
      shape(plot, "line", { x1: x0, x2: x1, y1: y, y2: y, stroke: "#28364c" });
      shape(plot, "text", { x: 1, y: y + 4, fill: "#a1b1c8", "font-size": 12 },
        format.format(high - i * span / 4));
    }
    for (const [key, color] of [["observed", "#b9a9ff"], ["predicted", "#4df2d8"]]) {
      const positions = backtest.map((row, index) => [x0 + index / Math.max(backtest.length - 1, 1) * (x1 - x0),
        y1 - (row[key] - low) / span * (y1 - y0)]);
      if (positions.length === 1) shape(plot, "circle", { cx: positions[0][0], cy: positions[0][1], r: 4, fill: color });
      else shape(plot, "polyline", { points: positions.map(p => p.join(",")).join(" "), fill: "none", stroke: color, "stroke-width": 2.4 });
    }
    for (const ix of new Set([0, Math.floor((backtest.length - 1) / 2), backtest.length - 1])) {
      const x = x0 + ix / Math.max(backtest.length - 1, 1) * (x1 - x0);
      shape(plot, "text", { x, y: 244, fill: "#a1b1c8", "font-size": 13,
        "text-anchor": ix === 0 ? "start" : ix === backtest.length - 1 ? "end" : "middle" },
        shortDate.format(new Date(backtest[ix].target)));
    }
  }

  const dataset = read("market-series");
  if (!dataset) return;
  const chart = document.querySelector("[data-chart] svg");
  const detail = document.querySelector("[data-chart-detail]");
  const periods = [...document.querySelectorAll("[data-window]")];
  let visible = [];
  let coordinates = [];
  let marker;
  let active = 0;
  const inspect = (index) => {
    active = index;
    const point = visible[index];
    const [x, y] = coordinates[index];
    marker.setAttribute("cx", x);
    marker.setAttribute("cy", y);
    detail.textContent = `${shortDate.format(new Date(point.date))} · ${format.format(point.value)} Mds MAD`;
  };
  const renderChart = (count) => {
    visible = dataset.slice(-count);
    chart.replaceChildren();
    if (visible.length < 2) {
      detail.textContent = "Historique indisponible";
      return;
    }
    const values = visible.map(point => point.value);
    const span = Math.max(1, Math.max(...values) - Math.min(...values));
    const high = Math.max(...values) + span * 0.12;
    const low = Math.min(...values) - span * 0.12;
    coordinates = visible.map((point, i) => [x0 + i / (visible.length - 1) * (x1 - x0),
      y1 - (point.value - low) / (high - low) * (y1 - y0)]);
    const defs = shape(chart, "defs", {});
    const gradient = shape(defs, "linearGradient", { id: "market-area", x2: "0%", y2: "100%" });
    shape(gradient, "stop", { offset: "0%", "stop-color": "#32d9c2", "stop-opacity": ".33" });
    shape(gradient, "stop", { offset: "100%", "stop-color": "#32d9c2", "stop-opacity": ".01" });
    for (let i = 0; i <= 4; i++) {
      const y = y0 + i * (y1 - y0) / 4;
      shape(chart, "line", { x1: x0, x2: x1, y1: y, y2: y, stroke: "#28364c" });
      shape(chart, "text", { x: 1, y: y + 4, fill: "#a1b1c8", "font-size": 13 },
        format.format(Math.round(high - i * (high - low) / 4)));
    }
    const path = coordinates.map(([x, y], i) => `${i ? "L" : "M"}${x},${y}`).join(" ");
    shape(chart, "path", { d: `${path} L${x1},${y1} L${x0},${y1} Z`, fill: "url(#market-area)" });
    shape(chart, "path", { d: path, fill: "none", stroke: "#4df2d8", "stroke-width": 2.4, "stroke-linejoin": "round" });
    for (const part of [0, 0.25, 0.5, 0.75, 1]) {
      const i = Math.round(part * (visible.length - 1));
      shape(chart, "text", { x: coordinates[i][0], y: 244, fill: "#a1b1c8", "font-size": 13, "text-anchor": part === 1 ? "end" : part ? "middle" : "start" },
        shortDate.format(new Date(visible[i].date)));
    }
    marker = shape(chart, "circle", { r: 4.2, fill: "#c0fff2", stroke: "#087e7b", "stroke-width": 1.4 });
    inspect(visible.length - 1);
  };
  chart.setAttribute("tabindex", "0");
  chart.addEventListener("pointermove", (event) => {
    if (visible.length < 2) return;
    const bounds = chart.getBoundingClientRect();
    const x = (event.clientX - bounds.left) / bounds.width * 640;
    const progress = Math.min(1, Math.max(0, (x - x0) / (x1 - x0)));
    inspect(Math.round(progress * (visible.length - 1)));
  });
  chart.addEventListener("keydown", (event) => {
    if (visible.length < 2 || !["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault();
    inspect(Math.max(0, Math.min(visible.length - 1, active + (event.key === "ArrowLeft" ? -1 : 1))));
  });
  for (const button of periods) button.addEventListener("click", () => {
    for (const other of periods) other.setAttribute("aria-pressed", String(button === other));
    renderChart(Number(button.dataset.window));
  });
  renderChart(52);
})();
