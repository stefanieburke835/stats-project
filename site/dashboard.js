(() => {
  "use strict";

  const actual = {
    requests: 20000,
    completed: 16827,
    cancelled: 2966,
    inProgress: 207,
    averageFare: 35.929750995424016,
    fareSd: 26.441414127846357,
    weekdays: {
      requests: 14329,
      completed: 12062,
      cancelled: 2127,
      inProgress: 140,
      days: 650,
      averageFare: 37.51664234786934,
    },
    weekends: {
      requests: 5671,
      completed: 4765,
      cancelled: 839,
      inProgress: 67,
      days: 261,
      averageFare: 31.912734522560335,
    },
  };
  const colors = {
    blue: "#508fc1",
    blueLight: "#91b8d5",
    coral: "#e78d7e",
    gray: "#cbd6df",
    ink: "#172f46",
    muted: "#8192a0",
    grid: "#e8eef3",
  };
  const preciseActualInputs = {
    "weekday-completion": 12062 / 14329 * 100,
    "weekday-cancellation": 2127 / 14329 * 100,
    "weekday-fare": 37.51664234786934,
    "weekend-completion": 4765 / 5671 * 100,
    "weekend-cancellation": 839 / 5671 * 100,
    "weekend-fare": 31.912734522560335,
  };
  const regressionResults = {
    model: { r2: 0.8789674561, mae: 5.7608195392, rmse: 8.8014051050 },
    baseline: { r2: -0.0003484593, mae: 18.2723716600, rmse: 25.3032661675 },
  };
  const byId = (id) => document.getElementById(id);
  const money = (value, decimals = 2) =>
    `$${Number(value).toLocaleString("en-US", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })}`;
  const number = (value) => Math.round(value).toLocaleString("en-US");

  function renderTable(id, caption, headers, rows) {
    const table = document.createElement("table");
    table.className = "stats-table";
    const tableCaption = document.createElement("caption");
    tableCaption.textContent = caption;
    table.append(tableCaption);
    const head = document.createElement("thead");
    const headerRow = document.createElement("tr");
    headers.forEach((value) => {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = value;
      headerRow.append(cell);
    });
    head.append(headerRow);
    table.append(head);
    const body = document.createElement("tbody");
    rows.forEach((row) => {
      const tableRow = document.createElement("tr");
      row.forEach((value) => {
        const cell = document.createElement("td");
        cell.textContent = value;
        tableRow.append(cell);
      });
      body.append(tableRow);
    });
    table.append(body);
    byId(id).replaceChildren(table);
  }

  function renderActualKpis() {
    const cards = [
      ["↗", actual.requests.toLocaleString("en-US"), "Total ride requests"],
      ["✓", actual.completed.toLocaleString("en-US"), "Completed rides"],
      ["×", actual.cancelled.toLocaleString("en-US"), "Cancelled rides"],
      ["$", money(actual.averageFare), "Average completed fare"],
      ["%", `${(actual.completed / actual.requests * 100).toFixed(2)}%`, "Completion rate"],
      ["◒", `${(actual.cancelled / actual.requests * 100).toFixed(2)}%`, "Cancellation rate"],
    ];
    byId("actual-kpis").innerHTML = cards
      .map(([icon, value, label]) => `
        <article class="kpi-card">
          <span class="kpi-icon" aria-hidden="true">${icon}</span>
          <strong class="kpi-value">${value}</strong>
          <span class="kpi-label">${label}</span>
        </article>`)
      .join("");
  }

  function barChart({ labels, values, format, color = colors.blue, height = 190 }) {
    const width = 560;
    const left = 44;
    const right = 18;
    const top = 14;
    const bottom = 38;
    const chartWidth = width - left - right;
    const chartHeight = height - top - bottom;
    const max = Math.max(...values, 1) * 1.18;
    const slot = chartWidth / values.length;
    const barWidth = Math.min(94, slot * 0.46);
    const gridLines = [0, 0.5, 1];
    const ticks = gridLines
      .map((ratio) => {
        const y = top + chartHeight * (1 - ratio);
        const label = format(max * ratio);
        return `<line x1="${left}" x2="${width - right}" y1="${y}" y2="${y}" stroke="${colors.grid}"/>
          <text x="${left - 8}" y="${y + 3}" text-anchor="end" fill="${colors.muted}" font-size="9">${label}</text>`;
      })
      .join("");
    const bars = values
      .map((value, index) => {
        const barHeight = (value / max) * chartHeight;
        const x = left + slot * index + (slot - barWidth) / 2;
        const y = top + chartHeight - barHeight;
        const cx = x + barWidth / 2;
        return `<rect x="${x}" y="${y}" width="${barWidth}" height="${barHeight}" rx="6" fill="${color}"/>
          <text x="${cx}" y="${y - 7}" text-anchor="middle" fill="${colors.ink}" font-size="11" font-weight="700">${format(value)}</text>
          <text x="${cx}" y="${height - 17}" text-anchor="middle" fill="${colors.ink}" font-size="10" font-weight="600">${labels[index]}</text>`;
      })
      .join("");
    return `<svg viewBox="0 0 ${width} ${height}" role="presentation" xmlns="http://www.w3.org/2000/svg">${ticks}${bars}</svg>`;
  }

  function stackedChart(groups, height = 175) {
    const width = 560;
    const left = 40;
    const right = 18;
    const top = 20;
    const bottom = 34;
    const chartWidth = width - left - right;
    const chartHeight = height - top - bottom;
    const colorsByStatus = [colors.blue, colors.coral, colors.gray];
    const barWidth = Math.min(110, chartWidth / groups.length * 0.48);
    const labels = ["Completed", "Cancelled", "In progress"];
    const bars = groups
      .map((group, index) => {
        const x = left + chartWidth / groups.length * (index + 0.5) - barWidth / 2;
        const values = [group.completed, group.cancelled, group.inProgress];
        let currentY = top + chartHeight;
        const segments = values
          .map((value, segmentIndex) => {
            const segmentHeight = value * chartHeight;
            currentY -= segmentHeight;
            return `<rect x="${x}" y="${currentY}" width="${barWidth}" height="${segmentHeight}" fill="${colorsByStatus[segmentIndex]}">
              <title>${group.label} ${labels[segmentIndex]}: ${(value * 100).toFixed(2)}%</title></rect>`;
          })
          .join("");
        return `${segments}<text x="${x + barWidth / 2}" y="${height - 12}" text-anchor="middle" fill="${colors.ink}" font-size="10" font-weight="600">${group.label}</text>`;
      })
      .join("");
    return `<svg viewBox="0 0 ${width} ${height}" role="presentation" xmlns="http://www.w3.org/2000/svg">
      <line x1="${left}" x2="${width - right}" y1="${top + chartHeight}" y2="${top + chartHeight}" stroke="${colors.grid}"/>
      <text x="${left - 7}" y="${top + chartHeight + 3}" text-anchor="end" fill="${colors.muted}" font-size="9">0%</text>
      <text x="${left - 7}" y="${top + 4}" text-anchor="end" fill="${colors.muted}" font-size="9">100%</text>${bars}</svg>`;
  }

  function renderActualCharts() {
    const demandValues = [
      actual.weekdays.requests / actual.weekdays.days,
      actual.weekends.requests / actual.weekends.days,
    ];
    byId("demand-chart").innerHTML = barChart({
      labels: ["Weekday", "Weekend"],
      values: demandValues,
      format: (value) => value.toFixed(1),
    });
    byId("fare-chart").innerHTML = barChart({
      labels: ["Weekday", "Weekend"],
      values: [actual.weekdays.averageFare, actual.weekends.averageFare],
      format: (value) => `$${value.toFixed(0)}`,
      color: colors.blueLight,
    });
    byId("fare-sample-sizes").textContent =
      `Weekday n = ${actual.weekdays.completed.toLocaleString("en-US")} · Weekend n = ${actual.weekends.completed.toLocaleString("en-US")}`;
    byId("fare-difference").textContent =
      `${money(actual.weekdays.averageFare - actual.weekends.averageFare)} higher`;
    byId("status-chart").innerHTML = stackedChart([
      {
        label: "Weekday",
        completed: actual.weekdays.completed / actual.weekdays.requests,
        cancelled: actual.weekdays.cancelled / actual.weekdays.requests,
        inProgress: actual.weekdays.inProgress / actual.weekdays.requests,
      },
      {
        label: "Weekend",
        completed: actual.weekends.completed / actual.weekends.requests,
        cancelled: actual.weekends.cancelled / actual.weekends.requests,
        inProgress: actual.weekends.inProgress / actual.weekends.requests,
      },
    ]);
    renderTable(
      "demand-table",
      "Actual ride demand",
      ["Day type", "Requests", "Days", "Requests / day"],
      [
        ["Weekday", number(actual.weekdays.requests), number(actual.weekdays.days), demandValues[0].toFixed(2)],
        ["Weekend", number(actual.weekends.requests), number(actual.weekends.days), demandValues[1].toFixed(2)],
      ],
    );
    renderTable(
      "fare-table",
      "Actual completed-trip fares",
      ["Day type", "Completed trips", "Average fare"],
      [
        ["Weekday", number(actual.weekdays.completed), money(actual.weekdays.averageFare)],
        ["Weekend", number(actual.weekends.completed), money(actual.weekends.averageFare)],
        ["Overall", number(actual.completed), money(actual.averageFare)],
      ],
    );
    renderTable(
      "cancellation-table",
      "Actual trip outcomes by day type",
      ["Day type", "Requests", "Completed", "Cancelled", "In progress", "Cancel rate"],
      [
        [
          "Weekday",
          number(actual.weekdays.requests),
          number(actual.weekdays.completed),
          number(actual.weekdays.cancelled),
          number(actual.weekdays.inProgress),
          `${(actual.weekdays.cancelled / actual.weekdays.requests * 100).toFixed(2)}%`,
        ],
        [
          "Weekend",
          number(actual.weekends.requests),
          number(actual.weekends.completed),
          number(actual.weekends.cancelled),
          number(actual.weekends.inProgress),
          `${(actual.weekends.cancelled / actual.weekends.requests * 100).toFixed(2)}%`,
        ],
      ],
    );
    renderTable(
      "model-table",
      "Held-out test-set performance",
      ["Model", "R²", "MAE", "RMSE"],
      [
        ["Linear regression", regressionResults.model.r2.toFixed(3), money(regressionResults.model.mae), money(regressionResults.model.rmse)],
        ["Mean-only baseline", regressionResults.baseline.r2.toFixed(3), money(regressionResults.baseline.mae), money(regressionResults.baseline.rmse)],
      ],
    );
  }

  function scenarioInputs() {
    const valueFor = (id) => {
      const input = byId(id);
      if (input.dataset.edited !== "true" && id in preciseActualInputs) {
        return preciseActualInputs[id];
      }
      return Number(input.value);
    };
    return {
      weekdayRequests: valueFor("weekday-requests"),
      weekdayCompletion: valueFor("weekday-completion") / 100,
      weekdayCancellation: valueFor("weekday-cancellation") / 100,
      weekdayFare: valueFor("weekday-fare"),
      weekendRequests: valueFor("weekend-requests"),
      weekendCompletion: valueFor("weekend-completion") / 100,
      weekendCancellation: valueFor("weekend-cancellation") / 100,
      weekendFare: valueFor("weekend-fare"),
    };
  }

  function errorsFor(inputs) {
    const errors = [];
    for (const [label, value] of [
      ["Weekday requests", inputs.weekdayRequests],
      ["Weekend requests", inputs.weekendRequests],
      ["Weekday average fare", inputs.weekdayFare],
      ["Weekend average fare", inputs.weekendFare],
    ]) {
      if (!Number.isFinite(value) || value < 0) {
        errors.push(`${label} must be a non-negative number.`);
      }
    }
    for (const [label, value] of [
      ["Weekday completion rate", inputs.weekdayCompletion],
      ["Weekday cancellation rate", inputs.weekdayCancellation],
      ["Weekend completion rate", inputs.weekendCompletion],
      ["Weekend cancellation rate", inputs.weekendCancellation],
    ]) {
      if (!Number.isFinite(value) || value < 0 || value > 1) {
        errors.push(`${label} must be between 0% and 100%.`);
      }
    }
    if (inputs.weekdayCompletion + inputs.weekdayCancellation > 1) {
      errors.push("Weekday completion and cancellation rates cannot total more than 100%.");
    }
    if (inputs.weekendCompletion + inputs.weekendCancellation > 1) {
      errors.push("Weekend completion and cancellation rates cannot total more than 100%.");
    }
    return errors;
  }

  function calculate(inputs) {
    const weekdayCompleted = inputs.weekdayRequests * inputs.weekdayCompletion;
    const weekdayCancelled = inputs.weekdayRequests * inputs.weekdayCancellation;
    const weekendCompleted = inputs.weekendRequests * inputs.weekendCompletion;
    const weekendCancelled = inputs.weekendRequests * inputs.weekendCancellation;
    const weekday = {
      requests: inputs.weekdayRequests,
      completed: weekdayCompleted,
      cancelled: weekdayCancelled,
      inProgress: inputs.weekdayRequests - weekdayCompleted - weekdayCancelled,
      revenue: weekdayCompleted * inputs.weekdayFare,
      requestsPerDay: inputs.weekdayRequests / actual.weekdays.days,
    };
    const weekend = {
      requests: inputs.weekendRequests,
      completed: weekendCompleted,
      cancelled: weekendCancelled,
      inProgress: inputs.weekendRequests - weekendCompleted - weekendCancelled,
      revenue: weekendCompleted * inputs.weekendFare,
      requestsPerDay: inputs.weekendRequests / actual.weekends.days,
    };
    const totalRequests = weekday.requests + weekend.requests;
    const totalCompleted = weekday.completed + weekend.completed;
    const totalCancelled = weekday.cancelled + weekend.cancelled;
    const totalRevenue = weekday.revenue + weekend.revenue;
    return {
      weekday,
      weekend,
      totalRequests,
      totalCompleted,
      totalCancelled,
      totalRevenue,
      averageFare: totalCompleted > 0 ? totalRevenue / totalCompleted : 0,
      cancellationRate: totalRequests > 0 ? totalCancelled / totalRequests : 0,
    };
  }

  function renderScenario() {
    const inputs = scenarioInputs();
    byId("weekday-completion-output").value = `${(inputs.weekdayCompletion * 100).toFixed(2)}%`;
    byId("weekday-cancellation-output").value = `${(inputs.weekdayCancellation * 100).toFixed(2)}%`;
    byId("weekend-completion-output").value = `${(inputs.weekendCompletion * 100).toFixed(2)}%`;
    byId("weekend-cancellation-output").value = `${(inputs.weekendCancellation * 100).toFixed(2)}%`;
    const errors = errorsFor(inputs);
    const errorBox = byId("scenario-error");
    if (errors.length) {
      errorBox.textContent = errors.join(" ");
      errorBox.hidden = false;
      byId("scenario-kpis").replaceChildren();
      byId("scenario-status-chart").replaceChildren();
      byId("scenario-revenue-chart").replaceChildren();
      byId("scenario-demand-chart").replaceChildren();
      byId("scenario-table").replaceChildren();
      return;
    }
    errorBox.hidden = true;
    const result = calculate(inputs);
    const cards = [
      ["Total requests", number(result.totalRequests)],
      ["Completed rides", number(result.totalCompleted)],
      ["Cancellations", number(result.totalCancelled)],
      ["Estimated revenue", money(result.totalRevenue, 0)],
      ["Average fare", money(result.averageFare)],
      ["Cancellation rate", `${(result.cancellationRate * 100).toFixed(2)}%`],
    ];
    byId("scenario-kpis").innerHTML = cards
      .map(([label, value]) => `<article class="scenario-kpi"><strong>${value}</strong><span>${label}</span></article>`)
      .join("");
    byId("scenario-status-chart").innerHTML = stackedChart([
      {
        label: "Weekday",
        completed: inputs.weekdayCompletion,
        cancelled: inputs.weekdayCancellation,
        inProgress: 1 - inputs.weekdayCompletion - inputs.weekdayCancellation,
      },
      {
        label: "Weekend",
        completed: inputs.weekendCompletion,
        cancelled: inputs.weekendCancellation,
        inProgress: 1 - inputs.weekendCompletion - inputs.weekendCancellation,
      },
    ], 165);
    renderTable(
      "scenario-table",
      "Hypothetical scenario estimates",
      ["Day type", "Requests", "Requests / day", "Completed", "Cancelled", "In progress", "Est. revenue"],
      [
        [
          "Weekday",
          number(result.weekday.requests),
          result.weekday.requestsPerDay.toFixed(2),
          number(result.weekday.completed),
          number(result.weekday.cancelled),
          number(result.weekday.inProgress),
          money(result.weekday.revenue),
        ],
        [
          "Weekend",
          number(result.weekend.requests),
          result.weekend.requestsPerDay.toFixed(2),
          number(result.weekend.completed),
          number(result.weekend.cancelled),
          number(result.weekend.inProgress),
          money(result.weekend.revenue),
        ],
      ],
    );
    byId("scenario-revenue-chart").innerHTML = barChart({
      labels: ["Weekday", "Weekend"],
      values: [result.weekday.revenue, result.weekend.revenue],
      format: (value) => money(value, 0),
      height: 155,
    });
    byId("scenario-demand-chart").innerHTML = barChart({
      labels: ["Weekday", "Weekend"],
      values: [result.weekday.requests, result.weekend.requests],
      format: (value) => number(value),
      color: colors.blueLight,
      height: 155,
    });
  }

  function resetScenario() {
    byId("scenario-form").reset();
    byId("scenario-form").querySelectorAll("input").forEach((input) => {
      delete input.dataset.edited;
    });
    renderScenario();
  }

  function init() {
    renderActualKpis();
    renderActualCharts();
    byId("scenario-form").addEventListener("input", (event) => {
      event.target.dataset.edited = "true";
      renderScenario();
    });
    byId("reset-scenario").addEventListener("click", resetScenario);
    renderScenario();
  }

  init();
})();
