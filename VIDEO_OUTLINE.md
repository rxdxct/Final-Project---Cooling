# Final video outline

Use this as a short guide and explain it in your own words. Aim for about 2 minutes.

## 1. Question and motivation (15–20 seconds)

“My project uses published temperature measurements to study how coffee and water cool. I wanted to see how Newton’s law of cooling fits real data, and whether changing the amount of water or the cup affects the fitted cooling rate.”

## 2. Data and model (30–40 seconds)

“I analyzed six measurement series from three online sources: three water volumes, two coffee cup conditions, and another coffee dataset. I converted temperatures to Celsius and fit each experiment separately, using the room temperature reported by its source.”

Show the model and explain briefly: “Newton’s law says the temperature difference from the room decreases exponentially. I estimate the cooling constant `k` by fitting a straight line to the natural log of temperature above room temperature versus time. A larger `k` means faster cooling.”

## 3. Results and plots (35–45 seconds)

Show `figures/water_comparison.png` and point out that the fitted water `k` decreased from about 0.0405 per minute for 100 mL to 0.0263 per minute for 800 mL in that experiment. Mention that the 100 mL fit has a larger RMSE, about 5.44 °C, so Newton’s one-constant curve fits that series less closely.

Show `figures/coffee_comparison.png`. The insulated-cup series has a lower fitted rate than the pretty-cup series in the source data. Clarify that the coffee and water measurements came from different experiments, so their direct comparison cannot establish that one liquid type inherently cools faster.

Explain the plot key: markers are measured data, solid curves are fitted Newton models, and the lower panels show residuals (fit minus measurement).

## 4. Euler method and interactive calculator (25–35 seconds)

“After fitting `k`, I also use forward Euler’s method to approximate the same differential equation. With the water 100 mL series, decreasing the time step from 10 minutes to 1 minute reduced the largest difference from the exact Newton curve from about 4.92 °C to 0.41 °C.”

If the GitHub Pages calculator is available, briefly change the dataset or `k` slider. Explain that the dashed curve is a what-if prediction; changing its `k` does not refit the measurements.

## 5. Conclusion and limitations (15–20 seconds)

“The data show that Newton’s law gives a useful overall cooling model, but the residuals show it does not match every measurement equally well. The results depend on the individual experiment, and room conditions and measurement methods can differ. The project files include the data, Python analysis, plots, and interactive calculator so the results can be reproduced and explored.”

## Before recording

- Open the interactive site and confirm the graph and controls load. If it is unavailable, show the saved plots instead.
- Have the water and coffee plots ready to share on screen.
- Keep the video short; prioritize the question, data, fitting method, one result, and one limitation.
- Make sure the final submitted video link or file follows the instructor’s submission instructions.
