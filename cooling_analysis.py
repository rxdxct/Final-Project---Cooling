from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "coffee_temperature.csv"
FIGURE_FILE = ROOT / "figures" / "cooling_analysis.png"
ROOM_TEMP_F = 71.0
EULER_STEPS_MIN = (10.0, 5.0, 2.0, 1.0)


def euler_cooling(k, initial_temp_f, end_time_min, max_step_min):
    """Integrate Newton's cooling ODE using forward Euler steps."""
    times = [0.0]
    temperatures = [initial_temp_f]

    while times[-1] < end_time_min:
        step = min(max_step_min, end_time_min - times[-1])
        rate_f_per_min = -k * (temperatures[-1] - ROOM_TEMP_F)
        temperatures.append(temperatures[-1] + step * rate_f_per_min)
        times.append(times[-1] + step)

    return np.asarray(times), np.asarray(temperatures)


def main():
    data = np.genfromtxt(DATA_FILE, delimiter=",", names=True)
    time_min = data["time_min"]
    measured_temp_f = data["temp_f"]

    # Linearize Newton's law: ln(T - T_room) = ln(A) - k*t.
    excess_temp_f = measured_temp_f - ROOM_TEMP_F
    slope, intercept = np.polyfit(time_min, np.log(excess_temp_f), 1)
    k = -slope
    fitted_initial_temp_f = ROOM_TEMP_F + np.exp(intercept)
    end_time_min = float(time_min[-1])

    exact_time_min = np.linspace(0.0, end_time_min, 500)
    exact_temp_f = ROOM_TEMP_F + (fitted_initial_temp_f - ROOM_TEMP_F) * np.exp(-k * exact_time_min)

    print(f"Room temperature: {ROOM_TEMP_F:.1f} F")
    print(f"Estimated cooling constant k: {k:.5f} per minute")
    print(f"Fitted initial temperature: {fitted_initial_temp_f:.2f} F")
    print("Euler comparison (RMSE against measured temperatures):")

    fig, (ax_temp, ax_resid) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    ax_temp.scatter(time_min, measured_temp_f, color="black", label="Published measurements", zorder=3)
    ax_temp.plot(exact_time_min, exact_temp_f, color="tab:blue", label="Exact Newton cooling solution")

    for step_min in EULER_STEPS_MIN:
        euler_time_min, euler_temp_f = euler_cooling(
            k, fitted_initial_temp_f, end_time_min, step_min
        )
        predicted_at_data = np.interp(time_min, euler_time_min, euler_temp_f)
        rmse_data = np.sqrt(np.mean((predicted_at_data - measured_temp_f) ** 2))
        exact_at_euler_times = ROOM_TEMP_F + (fitted_initial_temp_f - ROOM_TEMP_F) * np.exp(-k * euler_time_min)
        max_error_exact = np.max(np.abs(euler_temp_f - exact_at_euler_times))
        print(
            f"  dt={step_min:g} min: max Euler/exact difference="
            f"{max_error_exact:.3f} F; RMSE against data={rmse_data:.3f} F"
        )
        ax_temp.plot(euler_time_min, euler_temp_f, "--", linewidth=1.2, label=f"Euler dt={step_min:g} min")
        ax_resid.plot(time_min, predicted_at_data - measured_temp_f, marker="o", label=f"dt={step_min:g} min")

    ax_temp.set_ylabel("Temperature (F)")
    ax_temp.set_title("Coffee cooling: Newton's law and Euler's method")
    ax_temp.grid(True, alpha=0.3)
    ax_temp.legend(ncol=2, fontsize=8)
    ax_resid.axhline(0.0, color="black", linewidth=0.8)
    ax_resid.set_xlabel("Time (minutes)")
    ax_resid.set_ylabel("Euler minus data (F)")
    ax_resid.grid(True, alpha=0.3)
    fig.tight_layout()
    FIGURE_FILE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_FILE, dpi=160)
    print(f"Saved plot to {FIGURE_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
