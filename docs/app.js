const DATA_URL = "./cooling_data.json";
const chart = document.querySelector("#cooling-chart");
const select = document.querySelector("#dataset-select");
const volumeField = document.querySelector("#volume-field");
const volumeInput = document.querySelector("#volume-input");
const initialInput = document.querySelector("#initial-input");
const roomInput = document.querySelector("#room-input");
const targetInput = document.querySelector("#target-input");
const kInput = document.querySelector("#k-input");
const kOutput = document.querySelector("#k-output");
const fittedKOutput = document.querySelector("#fitted-k");
const kDifferenceOutput = document.querySelector("#k-difference");
const kComparisonNote = document.querySelector("#k-comparison-note");
const fittedTargetOutput = document.querySelector("#fitted-target-time");
const halfLifeOutput = document.querySelector("#half-life");
const targetResult = document.querySelector("#target-result");
const targetExplanation = document.querySelector("#target-explanation");
const status = document.querySelector("#status");
const chartNote = document.querySelector("#chart-note");
const sourceLine = document.querySelector("#source-line");
const sourceLink = document.querySelector("#data-source-link");
const resetButton = document.querySelector("#reset-button");

let datasets = [];

function formatK(value) {
  return `${Number(value).toFixed(5)} per minute`;
}

function selectedDataset() {
  return datasets.find((dataset) => dataset.id === select.value);
}

function volumeDatasets() {
  return datasets
    .filter((dataset) => dataset.material === "water")
    .map((dataset) => ({
      volume: Number(dataset.condition.match(/[0-9]+/)[0]),
      k: dataset.k_per_min,
    }))
    .sort((a, b) => a.volume - b.volume);
}

function estimatedKForVolume(volume) {
  const points = volumeDatasets();
  if (volume <= points[0].volume) return points[0].k;
  if (volume >= points.at(-1).volume) return points.at(-1).k;
  for (let i = 0; i < points.length - 1; i += 1) {
    const left = points[i];
    const right = points[i + 1];
    if (volume <= right.volume) {
      const fraction = (volume - left.volume) / (right.volume - left.volume);
      return left.k + fraction * (right.k - left.k);
    }
  }
  return points.at(-1).k;
}

function fittedTemperature(dataset, time) {
  return dataset.room_c + (dataset.fitted_initial_c - dataset.room_c) * Math.exp(-dataset.k_per_min * time);
}

function scenarioTemperature(initial, room, k, time) {
  return room + (initial - room) * Math.exp(-k * time);
}

function svgElement(name, attributes = {}, text = "") {
  const element = document.createElementNS("http://www.w3.org/2000/svg", name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, String(value));
  if (text) element.textContent = text;
  return element;
}

function drawChart(dataset, initial, room, k) {
  const width = 800;
  const height = 430;
  const left = 72;
  const right = 24;
  const top = 35;
  const bottom = 65;
  const plotWidth = width - left - right;
  const plotHeight = height - top - bottom;
  const maxDataTime = Math.max(...dataset.measurements.map((point) => point.time_min));
  const targetTime = calculateTargetTime(initial, room, k, Number(targetInput.value));
  const maxTime = Math.min(120, Math.max(60, maxDataTime, targetTime ? targetTime * 1.08 : 0));
  const dataTemps = dataset.measurements.map((point) => point.temperature_c);
  const minTemp = Math.min(room, ...dataTemps) - 3;
  const maxTemp = Math.max(initial, ...dataTemps) + 3;
  const x = (time) => left + (time / maxTime) * plotWidth;
  const y = (temperature) => top + ((maxTemp - temperature) / (maxTemp - minTemp)) * plotHeight;
  chart.replaceChildren();
  chart.setAttribute("aria-label", `Measured points and Newton cooling predictions for ${dataset.label}`);

  for (let i = 0; i <= 5; i += 1) {
    const time = (maxTime * i) / 5;
    const px = x(time);
    chart.append(svgElement("line", { x1: px, y1: top, x2: px, y2: top + plotHeight, class: "gridline" }));
    chart.append(svgElement("text", { x: px, y: top + plotHeight + 22, "text-anchor": "middle", class: "tick-label" }, time.toFixed(0)));
  }
  for (let i = 0; i <= 5; i += 1) {
    const temperature = minTemp + ((maxTemp - minTemp) * i) / 5;
    const py = y(temperature);
    chart.append(svgElement("line", { x1: left, y1: py, x2: left + plotWidth, y2: py, class: "gridline" }));
    chart.append(svgElement("text", { x: left - 10, y: py + 4, "text-anchor": "end", class: "tick-label" }, temperature.toFixed(0)));
  }
  chart.append(svgElement("line", { x1: left, y1: top, x2: left, y2: top + plotHeight, class: "axis" }));
  chart.append(svgElement("line", { x1: left, y1: top + plotHeight, x2: left + plotWidth, y2: top + plotHeight, class: "axis" }));
  chart.append(svgElement("text", { x: left + plotWidth / 2, y: height - 15, "text-anchor": "middle", class: "axis-label" }, "Time (minutes)"));
  chart.append(svgElement("text", { x: 18, y: top + plotHeight / 2, transform: `rotate(-90 18 ${top + plotHeight / 2})`, "text-anchor": "middle", class: "axis-label" }, "Temperature (°C)"));
  chart.append(svgElement("text", { x: left, y: 20, class: "chart-title" }, dataset.label));

  const targetTemperature = Number(targetInput.value);
  const targetVisible = targetTemperature >= minTemp && targetTemperature <= maxTemp;
  if (targetVisible) {
    const targetY = y(targetTemperature);
    chart.append(svgElement("line", {
      x1: left, y1: targetY, x2: left + plotWidth, y2: targetY, class: "target-line",
    }));
    chart.append(svgElement("text", {
      x: left + plotWidth - 4, y: targetY - 6, "text-anchor": "end", class: "target-label",
    }, `Target ${targetTemperature.toFixed(1)} °C`));
  }

  for (const point of dataset.measurements) {
    chart.append(svgElement("circle", { cx: x(point.time_min), cy: y(point.temperature_c), r: 4, class: "measurement" }));
  }
  const curvePath = (temperatureAt) => {
    const steps = 100;
    let path = "";
    for (let i = 0; i <= steps; i += 1) {
      const time = (maxTime * i) / steps;
      path += `${i === 0 ? "M" : "L"}${x(time).toFixed(2)},${y(temperatureAt(time)).toFixed(2)} `;
    }
    return path;
  };
  chart.append(svgElement("path", { d: curvePath((time) => fittedTemperature(dataset, time)), class: "fit-line" }));
  chart.append(svgElement("path", { d: curvePath((time) => scenarioTemperature(initial, room, k, time)), class: "scenario-line" }));
  if (targetTime !== null && Number.isFinite(targetTime) && targetTime <= maxTime && targetVisible) {
    const crossingX = x(targetTime);
    const crossingY = y(targetTemperature);
    chart.append(svgElement("line", {
      x1: crossingX, y1: crossingY, x2: crossingX, y2: top + plotHeight, class: "target-crossing-line",
    }));
    chart.append(svgElement("circle", {
      cx: crossingX, cy: crossingY, r: 6, class: "target-point",
    }));
    chart.append(svgElement("text", {
      x: crossingX + 7, y: top + plotHeight - 8, class: "target-label",
    }, `${targetTime.toFixed(1)} min`));
  }
}

function calculateTargetTime(initial, room, k, target) {
  if (!(initial > target && target > room) || k <= 0) return null;
  return Math.log((initial - room) / (target - room)) / k;
}

function currentBaseK(dataset) {
  if (dataset.material === "water") return estimatedKForVolume(Number(volumeInput.value));
  return dataset.k_per_min;
}

function update() {
  const dataset = selectedDataset();
  if (!dataset) return;
  const water = dataset.material === "water";
  volumeField.hidden = !water;
  const baseK = currentBaseK(dataset);
  const initial = Number(initialInput.value);
  const room = Number(roomInput.value);
  const target = Number(targetInput.value);
  const k = Number(kInput.value);
  kOutput.textContent = formatK(k);
  fittedKOutput.textContent = formatK(baseK);
  const kDifference = k - baseK;
  if (Math.abs(kDifference) < 0.000005) {
    kDifferenceOutput.textContent = "0.00000/min (matches reference)";
    kComparisonNote.textContent = "Your chosen k matches the data-based reference. The dashed curve still responds to your chosen starting and room temperatures.";
  } else {
    const direction = kDifference > 0 ? "higher" : "lower";
    const relativeDifference = Math.abs((kDifference / baseK) * 100);
    const signedDifference = `${kDifference > 0 ? "+" : "−"}${Math.abs(kDifference).toFixed(5)}`;
    kDifferenceOutput.textContent = `${signedDifference}/min (${relativeDifference.toFixed(1)}% ${direction})`;
    kComparisonNote.textContent = `Your chosen k is ${Math.abs(kDifference).toFixed(5)} per minute (${relativeDifference.toFixed(1)}%) ${direction} than the data-based reference. The dashed curve is a what-if; the solid curve remains the data fit.`;
  }
  halfLifeOutput.textContent = `${(Math.log(2) / k).toFixed(1)} minutes`;
  const time = calculateTargetTime(initial, room, k, target);
  const fittedTime = calculateTargetTime(initial, room, baseK, target);
  fittedTargetOutput.textContent = fittedTime === null || !Number.isFinite(fittedTime)
    ? "Not reached"
    : `${fittedTime.toFixed(1)} min`;
  if (time === null || !Number.isFinite(time)) {
    targetResult.textContent = "Not reached";
    targetExplanation.textContent = "For this cooling model, the target must be between the starting and room temperatures.";
  } else {
    targetResult.textContent = `${time.toFixed(1)} min`;
    targetExplanation.textContent = `Estimated time to cool from ${initial.toFixed(1)} °C to ${target.toFixed(1)} °C in a ${room.toFixed(1)} °C room.`;
  }
  drawChart(dataset, initial, room, k);
  sourceLine.innerHTML = `Dataset: <a href="${dataset.source_url}" target="_blank" rel="noreferrer">${dataset.label} source</a>.`;
  sourceLink.href = dataset.source_url;
  if (water) {
    chartNote.textContent = `The markers are the published ${dataset.condition} measurements. The dashed line is your scenario at ${Number(volumeInput.value)} mL; intermediate volumes use a straight-line interpolation of fitted k between measured volumes.`;
    volumeInput.value = String(Math.max(100, Math.min(800, Number(volumeInput.value))));
  } else {
    chartNote.textContent = "The markers are the published measurements. The solid curve is the best fit to those data; the dashed curve uses your selected starting temperature, room temperature, and k.";
  }
  chartNote.textContent += " The gray guide marks the target temperature; its dot shows the scenario's predicted crossing time when it is within the graph.";
  status.textContent = "Predictions update as you change the controls.";
}

function setDatasetDefaults(dataset) {
  if (dataset.material === "water") {
    const volume = Number(dataset.condition.match(/[0-9]+/)[0]);
    volumeInput.value = String(volume);
  }
  initialInput.value = dataset.fitted_initial_c.toFixed(1);
  roomInput.value = dataset.room_c.toFixed(1);
  kInput.value = currentBaseK(dataset).toFixed(5);
}

async function start() {
  try {
    const response = await fetch(DATA_URL);
    if (!response.ok) throw new Error(`Could not load fitted data (${response.status})`);
    datasets = await response.json();
    select.replaceChildren();
    for (const dataset of datasets) {
      const option = document.createElement("option");
      option.value = dataset.id;
      option.textContent = dataset.label;
      select.append(option);
    }
    select.disabled = false;
    const first = datasets.find((dataset) => dataset.id === "water_300ml") ?? datasets[0];
    select.value = first.id;
    setDatasetDefaults(first);
    select.addEventListener("change", () => {
      const dataset = selectedDataset();
      setDatasetDefaults(dataset);
      update();
    });
    volumeInput.addEventListener("input", () => {
      const dataset = selectedDataset();
      volumeInput.value = String(Math.max(100, Math.min(800, Number(volumeInput.value) || 100)));
      kInput.value = estimatedKForVolume(Number(volumeInput.value)).toFixed(5);
      update();
    });
    for (const input of [initialInput, roomInput, targetInput, kInput]) input.addEventListener("input", update);
    resetButton.addEventListener("click", () => {
      const dataset = selectedDataset();
      setDatasetDefaults(dataset);
      update();
    });
    update();
  } catch (error) {
    status.textContent = `Data did not load: ${error.message}. Run cooling_analysis.py to generate docs/cooling_data.json.`;
    chart.setAttribute("aria-label", "Cooling data could not be loaded");
  }
}

start();
