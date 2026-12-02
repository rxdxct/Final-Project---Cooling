# Comparing cooling experiments with Newton's law

## Project question

How do measured cooling conditions relate to the fitted cooling rate, and how well does Newton's law predict each dataset? The program analyzes coffee and water measurements, including water volumes and coffee cup conditions. It estimates each experiment separately so differences in room temperature and units are handled explicitly.

The comparisons can answer practical questions such as which published setup cooled fastest and how long the fitted model predicts it takes to reach 60 °C. The 60 °C value is a comparison threshold for this project, not a universal recommendation for drinking temperature.

## Data and interpretation

The program currently fits six published series:

- One coffee series from the [University of Manitoba handout](https://server.math.umanitoba.ca/~coopers5/pastcourses_unl_materials/project1_coffee_data.pdf). The room temperature is reported as 71 °F.
- Three water series (100 mL, 300 mL, and 800 mL) from [Elizabeth Gieseking's experiment](https://jwilson.coe.uga.edu/EMAT6680Fa2014/Gieseking/Exploration%2012/Newton's%20Law%20of%20Cooling.htm). The experiment used beakers, began at 100 °C, and reported a 23 °C room.
- Two coffee series (a pretty cup and an insulated cup) from the New Zealand [Cool coffee activity](https://seniorsecondary.tki.org.nz/Mathematics-and-statistics/Learning-programme-design/Year-12-programme-design/Level-7-example-with-a-statistics-focus/Activity-Cool-coffee). The activity labels these as messy real student-collected measurements and reports a 21 °C room.

The source measurements are in `data/cooling_measurements.csv`; `data/datasets.csv` records the condition, material, source, and notes for each series. Fahrenheit measurements are converted to Celsius during analysis. The code fits each dataset independently rather than pooling measurements from different experiments.

These comparisons are descriptive. A difference in fitted cooling constant may reflect cup or beaker geometry, volume, starting temperature, room conditions, measurement method, or liquid. In particular, the coffee and water datasets come from different experiments, so they cannot isolate liquid type as the cause of a difference. The within-experiment water-volume comparison and coffee cup comparison are more informative about their named condition changes, though their other experimental details may still vary.

## Model and analysis

Newton's law of cooling is

$$
\frac{dT}{dt}=-k(T-T_{room}), \qquad T(t)=T_{room}+A e^{-kt}.
$$

For each series, the script fits the linearized relation `ln(T - T_room) = ln(A) - k*t`, then reports the fitted cooling constant `k`, half-life `ln(2)/k`, root mean square fit error, and fitted time to 60 °C when that threshold is above room temperature and below the fitted starting temperature. It also applies forward Euler's method at several step sizes and compares the numerical values with the exact fitted curve. Residual plots show model minus measurement, which helps distinguish fit mismatch from Euler step-size error.

To estimate `k`, the code first subtracts the room temperature from every measurement, takes the natural log of that temperature difference, then uses a straight-line fit versus time. The slope of that line is `-k`. A larger `k` means faster cooling toward room temperature. In the plots, **markers are the published measurements** and **solid curves are the best-fit Newton models**. The lower panels show residuals: fitted temperature minus measured temperature. For example, a residual of `-5 °C` means the model predicted a temperature 5 °C below the measurement; it does not mean the liquid was at `-5 °C`.

## Results

Run the program to regenerate the comparison plot and `results/fit_summary.csv`. The plot displays all measurements and fitted curves, followed by fit residuals. The console also reports an Euler step-size comparison for each dataset.

In the current fit, the 100 mL water series has the largest fitted `k` (about 0.0405/min) and the shortest predicted time to 60 °C (about 9.4 minutes). Within the same water experiment, fitted `k` decreases from about 0.0405/min at 100 mL to 0.0263/min at 800 mL, consistent with larger samples cooling more slowly in these measurements. The insulated-cup coffee fit has a smaller `k` than the pretty-cup fit (about 0.0166/min versus 0.0252/min), corresponding to fitted half-lives of about 41.8 and 27.5 minutes. These are results from the listed experiments, not universal values for water, coffee, or cup types. The 100 mL water series also has notably larger fit RMSE (about 5.44 °C), so its one-constant Newton model is a weaker description of those measurements.

![Published coffee and water measurements, fitted Newton cooling curves, and residuals](figures/cooling_comparison.png)

### Water volumes only

![Water measurements and Newton fits for the 100 mL, 300 mL, and 800 mL beaker experiments](figures/water_comparison.png)

### Coffee datasets only

![Coffee measurements and Newton fits for the pretty cup, insulated cup, and Manitoba datasets](figures/coffee_comparison.png)

### Fitted rates across water and coffee datasets

![Fitted cooling constants for each dataset, colored by water or coffee](figures/cooling_rates_by_series.png)

The rate plot places the fitted `k` values side by side. Because the source experiments use different setups, it is a descriptive comparison and does not isolate the effect of liquid type.

## Run

In an Anaconda Prompt opened at the project folder:

```powershell
conda create -n cooling-project python
conda activate cooling-project
python -m pip install -r requirements.txt
python cooling_analysis.py
```

The script saves four plots in `figures/`, the fit table to `results/fit_summary.csv`, and the data file for the interactive site to `docs/cooling_data.json`.

## Interactive calculator

The `docs/` folder contains a browser-based calculator built with HTML, CSS, and JavaScript. It loads fitted parameters and published measurements from `docs/cooling_data.json`. The page shows the published data, the best-fit curve, and a separate what-if curve. You can adjust the starting and room temperatures and try different `k` values. For water, you can also choose a volume from 100 to 800 mL; between the measured volumes the calculator linearly interpolates `k` from the 100, 300, and 800 mL fits. It does not extrapolate outside that measured range.

After syncing these files to GitHub, enable Pages for the public repository by opening **Settings → Pages**, choosing **Deploy from a branch**, selecting `main` and `/docs`, then saving. GitHub Pages can publish from a branch folder when changes are pushed to that branch ([GitHub Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)). Once Pages finishes publishing, the calculator will be available at the site URL shown in those settings.

## Limitations and next steps

The model assumes constant room temperature and one cooling constant per experiment. Some measurements are rounded and unevenly spaced. The linearized fit minimizes error in log temperature excess, so its temperature-scale RMSE is a useful descriptive diagnostic but is not the quantity directly minimized by the fit. A fitted initial temperature may differ from the first measured value. Euler error measures numerical approximation error against the exact solution of the fitted model; residuals measure the model's mismatch with data. Neither establishes that the physical assumptions hold perfectly.

For the final explanation, focus on one within-experiment comparison (for example, water volume), one coffee condition comparison, the broader coffee/water comparison with its caveat, and what the residuals and Euler step-size results tell us.
