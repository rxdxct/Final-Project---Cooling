"""Fit Newton's cooling model to several published cooling datasets."""

from collections import defaultdict
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "cooling_measurements.csv"
METADATA_FILE = ROOT / "data" / "datasets.csv"
FIGURE_FILE = ROOT / "figures" / "cooling_comparison.png"
WATER_FIGURE_FILE = ROOT / "figures" / "water_comparison.png"
COFFEE_FIGURE_FILE = ROOT / "figures" / "coffee_comparison.png"
RATE_FIGURE_FILE = ROOT / "figures" / "cooling_rates_by_series.png"
SUMMARY_FILE = ROOT / "results" / "fit_summary.csv"
SITE_DATA_FILE = ROOT / "docs" / "cooling_data.json"
EULER_STEPS_MIN = (10.0, 5.0, 2.0, 1.0)
THRESHOLD_C = 60.0


def euler_cooling(k, initial_temp, room_temp, end_time, max_step):
    """Integrate dT/dt = -k(T - T_room) with forward Euler steps."""
    times = [0.0]
    temperatures = [initial_temp]
    while times[-1] < end_time:
        step = min(max_step, end_time - times[-1])
        temperatures.append(temperatures[-1] - step * k * (temperatures[-1] - room_temp))
        times.append(times[-1] + step)
    return np.asarray(times), np.asarray(temperatures)


def read_inputs():
    metadata = {}
    with METADATA_FILE.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            metadata[row["series_id"]] = row

    grouped = defaultdict(lambda: {"time": [], "temperature": [], "room": [], "unit": []})
    with DATA_FILE.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            values = grouped[row["series_id"]]
            values["time"].append(float(row["time_min"]))
            values["temperature"].append(float(row["temperature"]))
            values["room"].append(float(row["room_temperature"]))
            values["unit"].append(row["unit"])
    return metadata, grouped


def fit_series(series_id, metadata, values):
    units = set(values["unit"])
    if len(units) != 1:
        raise ValueError(f"{series_id} mixes temperature units")
    unit = units.pop()
    time = np.asarray(values["time"], dtype=float)
    temperature = np.asarray(values["temperature"], dtype=float)
    room = np.asarray(values["room"], dtype=float)
    if unit == "F":
        temperature = (temperature - 32.0) * (5.0 / 9.0)
        room = (room - 32.0) * (5.0 / 9.0)
    elif unit != "C":
        raise ValueError(f"Unsupported temperature unit {unit!r} in {series_id}")
    if not np.allclose(room, room[0]):
        raise ValueError(f"{series_id} must use a constant room temperature")
    room_temp = float(room[0])
    excess = temperature - room_temp
    if np.any(excess <= 0):
        raise ValueError(f"{series_id} has a measurement at/below room temperature")
    slope, intercept = np.polyfit(time, np.log(excess), 1)
    k = -float(slope)
    if k <= 0:
        raise ValueError(f"{series_id} did not produce a positive cooling constant")
    fitted_initial = room_temp + float(np.exp(intercept))
    fitted = room_temp + (fitted_initial - room_temp) * np.exp(-k * time)
    rmse = float(np.sqrt(np.mean((fitted - temperature) ** 2)))
    threshold_time = None
    if fitted_initial > THRESHOLD_C > room_temp:
        threshold_time = float(np.log((fitted_initial - room_temp) / (THRESHOLD_C - room_temp)) / k)
    return {
        "id": series_id,
        "label": metadata["label"],
        "material": metadata["material"],
        "condition": metadata["condition"],
        "source_url": metadata["source_url"],
        "time": time,
        "temperature": temperature,
        "room": room_temp,
        "k": k,
        "half_life": float(np.log(2.0) / k),
        "initial": fitted_initial,
        "rmse": rmse,
        "threshold_time": threshold_time,
        "end_time": float(np.max(time)),
    }


def save_fit_plot(results, figure_file, title):
    fig, axes = plt.subplots(2, 1, figsize=(10, 8))
    colors = plt.get_cmap("tab10")
    water_only = bool(results) and all(result["material"] == "water" for result in results)
    coffee_only = bool(results) and all(result["material"] == "coffee" for result in results)
    for index, result in enumerate(results):
        color = colors(index % 10)
        time = result["time"]
        temperature = result["temperature"]
        room = result["room"]
        fitted = room + (result["initial"] - room) * np.exp(-result["k"] * time)
        if water_only:
            series_label = result["condition"]
        elif coffee_only:
            series_label = result["label"].replace("Student coffee: ", "")
        else:
            series_label = result["label"]
        axes[0].scatter(time, temperature, color=color, s=24, alpha=0.8)
        dense_time = np.linspace(0, result["end_time"], 200)
        dense_temp = room + (result["initial"] - room) * np.exp(-result["k"] * dense_time)
        axes[0].plot(dense_time, dense_temp, color=color,
                     label=f"{series_label} (k={result['k']:.3f}/min)")
        axes[1].plot(time, fitted - temperature, "o-", color=color,
                     markersize=3, label=series_label)

    axes[0].set_title(f"{title}\nMarkers = published measurements; solid lines = fitted Newton models")
    axes[0].set_ylabel("Temperature (°C)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8 if len(results) < 5 else 7, ncol=2 if len(results) > 3 else 1)
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].set_xlabel("Time (minutes)")
    axes[1].set_title("Residual = fitted value − measurement; negative means the fit is lower")
    axes[1].set_ylabel("Temperature difference (°C)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=8, ncol=2 if len(results) > 3 else 1)
    fig.tight_layout()
    figure_file.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_file, dpi=160)
    plt.close(fig)


def save_rate_plot(results):
    ordered = sorted(results, key=lambda result: result["k"])
    labels = [result["label"] for result in ordered]
    values = [result["k"] for result in ordered]
    colors = ["tab:blue" if result["material"] == "water" else "tab:orange" for result in ordered]
    fig, ax = plt.subplots(figsize=(9, 5))
    positions = np.arange(len(ordered))
    ax.barh(positions, values, color=colors)
    ax.set_yticks(positions, labels)
    ax.set_xlabel("Fitted cooling constant k (per minute)")
    ax.set_title("Cooling rates by published dataset")
    ax.text(0.5, -0.20, "Blue = water; orange = coffee. Conditions differ across experiments.",
            transform=ax.transAxes, ha="center", fontsize=9)
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    for position, value in zip(positions, values):
        ax.text(value + 0.0005, position, f"{value:.4f}", va="center", fontsize=8)
    fig.tight_layout()
    RATE_FIGURE_FILE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(RATE_FIGURE_FILE, dpi=160, bbox_inches="tight")
    plt.close(fig)


def save_site_data(results):
    """Export fit parameters and source measurements for the static Pages app."""
    SITE_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    datasets = []
    for result in results:
        datasets.append({
            "id": result["id"],
            "label": result["label"],
            "material": result["material"],
            "condition": result["condition"],
            "room_c": result["room"],
            "k_per_min": result["k"],
            "fitted_initial_c": result["initial"],
            "half_life_min": result["half_life"],
            "source_url": result["source_url"],
            "measurements": [
                {"time_min": float(time), "temperature_c": float(temperature)}
                for time, temperature in zip(result["time"], result["temperature"])
            ],
        })
    SITE_DATA_FILE.write_text(json.dumps(datasets, indent=2), encoding="utf-8")


def main():
    metadata, grouped = read_inputs()
    results = [fit_series(key, metadata[key], values) for key, values in grouped.items()]
    results.sort(key=lambda result: result["id"])

    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with SUMMARY_FILE.open("w", newline="", encoding="utf-8") as file:
        fields = ["series_id", "label", "material", "condition", "room_temp_c", "k_per_min", "half_life_min", "fit_rmse_c", "predicted_minutes_to_60c"]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for result in results:
            writer.writerow({
                "series_id": result["id"], "label": result["label"],
                "material": result["material"], "condition": result["condition"],
                "room_temp_c": f"{result['room']:.2f}", "k_per_min": f"{result['k']:.5f}",
                "half_life_min": f"{result['half_life']:.2f}", "fit_rmse_c": f"{result['rmse']:.2f}",
                "predicted_minutes_to_60c": "" if result["threshold_time"] is None else f"{result['threshold_time']:.2f}",
            })

    save_fit_plot(results, FIGURE_FILE, "Newton cooling fits across all published experiments")
    water_results = [result for result in results if result["material"] == "water"]
    coffee_results = [result for result in results if result["material"] == "coffee"]
    save_fit_plot(water_results, WATER_FIGURE_FILE, "Water cooling: compare measured volumes")
    save_fit_plot(coffee_results, COFFEE_FIGURE_FILE, "Coffee cooling: compare cup conditions and dataset")
    save_rate_plot(results)
    save_site_data(results)

    print("Fit comparison (datasets are separate experiments; compare cautiously):")
    print("Dataset                              k (/min)  half-life  RMSE (C)  time to 60 C")
    for result in results:
        threshold = "n/a" if result["threshold_time"] is None else f"{result['threshold_time']:.1f} min"
        print(f"{result['label'][:34]:34s} {result['k']:7.4f}  {result['half_life']:7.1f} min  {result['rmse']:7.2f}  {threshold}")
    print(f"Saved comparison plot: {FIGURE_FILE.relative_to(ROOT)}")
    print(f"Saved water-only plot: {WATER_FIGURE_FILE.relative_to(ROOT)}")
    print(f"Saved coffee-only plot: {COFFEE_FIGURE_FILE.relative_to(ROOT)}")
    print(f"Saved rate comparison: {RATE_FIGURE_FILE.relative_to(ROOT)}")
    print(f"Saved fit table: {SUMMARY_FILE.relative_to(ROOT)}")
    print(f"Saved interactive site data: {SITE_DATA_FILE.relative_to(ROOT)}")

    print("\nEuler step-size study (errors versus exact fitted curve):")
    for result in results:
        print(f"  {result['label']}:")
        for step in EULER_STEPS_MIN:
            euler_time, euler_temp = euler_cooling(result["k"], result["initial"], result["room"], result["end_time"], step)
            exact = result["room"] + (result["initial"] - result["room"]) * np.exp(-result["k"] * euler_time)
            print(f"    dt={step:g} min: max abs difference = {np.max(np.abs(euler_temp - exact)):.3f} C")


if __name__ == "__main__":
    main()
