# School Closure Predictor (Iran)

This repository provides a small command-line program that estimates the likelihood of school closures in Iran, with a specific focus on Arak. It uses a simple heuristic model based on temperature, precipitation, wind, snow depth, and air quality.

> **Note:** This is a lightweight, rule-based estimator. It does **not** replace official announcements.

## Usage

```bash
python3 school_closure_predictor.py --city Arak --temp-c -3 --snow-cm 8 --aqi 160
```

JSON output:

```bash
python3 school_closure_predictor.py --city Arak --temp-c -3 --snow-cm 8 --aqi 160 --json
```

## Inputs

- `--temp-c`: Temperature in Celsius
- `--precip-mm`: Precipitation in mm
- `--wind-kph`: Wind speed in kph
- `--snow-cm`: Snow depth in cm
- `--aqi`: Air Quality Index

Defaults are tuned for Arak and can be overridden for other cities.
