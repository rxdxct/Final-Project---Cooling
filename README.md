# Coffee cooling: Newton's law and Euler's method

## Project question
How accurately does Newton's law of cooling describe published coffee temperature measurements, and how does Euler's time step affect the numerical solution?

## Data
`data/coffee_temperature.csv` contains measurements transcribed from the University of Manitoba's [Coffee Experiment Data handout](https://server.math.umanitoba.ca/~coopers5/pastcourses_unl_materials/project1_coffee_data.pdf). The handout describes measurements of cooling coffee taken at regular intervals and reports a room temperature of 71 °F. The data are published measurements, not measurements collected for this project.

## Model and method
Newton's law of cooling is

\[
\frac{dT}{dt}=-k(T-T_{room}),
\]

where `T` is the coffee temperature and `k` is the cooling constant. The script estimates `k` by fitting the linearized relation `ln(T - T_room) = ln(A) - k*t`. It then compares the exact exponential solution with forward Euler simulations at several maximum time steps. Each Euler simulation starts at the fitted initial temperature so the comparison isolates the time-step effect. The script reports each trajectory's maximum difference from the exact curve (numerical error) and its RMSE against the published measurements (fit to data).

## Run

In an Anaconda Prompt opened at the project folder, create and activate an environment, then install the listed packages:

```powershell
conda create -n cooling-project python
conda activate cooling-project
python -m pip install -r requirements.txt
python cooling_analysis.py
```

The script prints the fitted cooling constant, Euler-versus-exact maximum difference, and RMSE against measurements for each Euler step size, then saves `figures/cooling_analysis.png`.

## Current scope and limitations

This is a starter analysis. The fit assumes constant room temperature and a single cooling constant. The dataset is relatively small, and measurements are not evenly spaced throughout. The fitted parameter and error values should be interpreted as properties of this model and dataset, not universal properties of coffee cooling. Review the assignment requirements and discuss the model assumptions before treating this as the final project.

## Source
“Project 1: Measuring Temperature & Newton’s Law of Cooling,” University of Manitoba, coffee experiment data handout. See the linked PDF above.
