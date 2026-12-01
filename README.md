# Coffee cooling: Newton's law and Euler's method

## Project question
How well does Newton's law of cooling describe published coffee measurements, and how does Euler's time step affect the numerical solution?

## Progress so far
The project uses published measurements of cooling coffee. The script estimates the cooling constant, compares the exact solution of Newton's cooling equation with forward Euler simulations, and plots the measurements and errors.

![Published coffee measurements, fitted cooling curve, Euler simulations, and residuals](figures/cooling_analysis.png)

The current fit gives $k = 0.02599$ per minute and a fitted starting temperature of $178.17\,^{\circ}\mathrm{F}$. The measured starting temperature is $186\,^{\circ}\mathrm{F}$ because the fit balances all the data points instead of forcing the curve through the first one.

| Euler step $\Delta t$ (min) | Maximum difference from exact curve (°F) | RMSE vs. measurements (°F) |
|---:|---:|---:|
| 10 | 5.742 | 4.348 |
| 5 | 2.708 | 3.218 |
| 2 | 1.048 | 3.035 |
| 1 | 0.518 | 3.065 |

As the time step shrinks, Euler's solution gets closer to the exact curve. The RMSE against measurements stays near 3 °F for the smaller steps, showing that reducing time-step error does not remove the mismatch between the simple model and the published data.

## Data and model
The measurements are transcribed from the University of Manitoba's [Coffee Experiment Data handout](https://server.math.umanitoba.ca/~coopers5/pastcourses_unl_materials/project1_coffee_data.pdf). The handout reports a room temperature of 71 °F. These are published measurements, not data collected for this project. The CSV is data/coffee_temperature.csv.

Newton's law of cooling is

$$
\frac{dT}{dt}=-k(T-T_{\text{room}})
$$

where $T$ is the coffee temperature and $k$ is the cooling constant. The script estimates $k$ from the linearized relation $\ln(T-T_{\text{room}})=\ln(A)-kt$ and then uses forward Euler to integrate the equation at several step sizes.

## Run
In an Anaconda Prompt opened at the project folder, create and activate an environment, install the packages, and run the script:

```powershell
conda create -n cooling-project python
conda activate cooling-project
python -m pip install -r requirements.txt
python cooling_analysis.py
```

The script saves the plot to figures/cooling_analysis.png.

## Limitations and next steps
The model assumes a constant room temperature and one cooling constant. The data set is small, and the fitted curve does not match every measurement. Next steps are to review the assignment requirements, explain the model assumptions and fit errors, and prepare the short project video.
