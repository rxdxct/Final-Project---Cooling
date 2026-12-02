"""Fit Newton's cooling model to several published cooling datasets."""

from collections import defaultdict
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "cooling_measurements.csv"
METADATA_FILE = ROOT / "data" / "datasets.csv"
FIGURE_FILE = ROOT / "figures" / "cooling_comparison.png"
SUMMARY_FILE = ROOT / "results" / "fit_summary.csv"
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

    fig, axes = plt.subplots(2, 1, figsize=(11, 10))
    colors = plt.get_cmap("tab10")
    for index, result in enumerate(results):
        color = colors(index % 10)
        time = result["time"]
        temp = result["temperature"]
        room = result["room"]
        fitted = room + (result["initial"] - room) * np.exp(-result["k"] * time)
        axes[0].scatter(time, temp, color=color, s=20, alpha=0.8)
        dense_time = np.linspace(0, result["end_time"], 200)
        axes[0].plot(dense_time, room + (result["initial"] - room) * np.exp(-result["k"] * dense_time), color=color,
                     label=f"{result['label']} (k={result['k']:.3f}/min)")
        axes[1].plot(time, fitted - temp, "o-", color=color, markersize=3, label=result["label"])

    axes[0].set_title("Newton cooling fits across published experiments")
    axes[0].set_ylabel("Temperature (°C)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8, ncol=2)
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].set_xlabel("Time (minutes)")
    axes[1].set_ylabel("Fitted temperature − measurement (°C)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=8, ncol=2)
    fig.tight_layout()
    FIGURE_FILE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_FILE, dpi=160)

    print("Fit comparison (datasets are separate experiments; compare cautiously):")
    print("Dataset                              k (/min)  half-life  RMSE (C)  time to 60 C")
    for result in results:
        threshold = "n/a" if result["threshold_time"] is None else f"{result['threshold_time']:.1f} min"
        print(f"{result['label'][:34]:34s} {result['k']:7.4f}  {result['half_life']:7.1f} min  {result['rmse']:7.2f}  {threshold}")
    print(f"Saved comparison plot: {FIGURE_FILE.relative_to(ROOT)}")
    print(f"Saved fit table: {SUMMARY_FILE.relative_to(ROOT)}")

    print("\nEuler step-size study (errors versus exact fitted curve):")
    for result in results:
        print(f"  {result['label']}:")
        for step in EULER_STEPS_MIN:
            euler_time, euler_temp = euler_cooling(result["k"], result["initial"], result["room"], result["end_time"], step)
            exact = result["room"] + (result["initial"] - result["room"]) * np.exp(-result["k"] * euler_time)
            print(f"    dt={step:g} min: max abs difference = {np.max(np.abs(euler_temp - exact)):.3f} C")


if __name__ == "__main__":
    main()
