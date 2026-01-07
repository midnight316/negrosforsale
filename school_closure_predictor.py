#!/usr/bin/env python3
"""Simple school closure predictor for Iran with Arak focus."""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class WeatherInputs:
    temp_c: float
    precip_mm: float
    wind_kph: float
    snow_cm: float
    aqi: float


DEFAULTS_BY_CITY: Dict[str, WeatherInputs] = {
    "arak": WeatherInputs(temp_c=2.0, precip_mm=5.0, wind_kph=18.0, snow_cm=3.0, aqi=95.0),
    "tehran": WeatherInputs(temp_c=5.0, precip_mm=3.0, wind_kph=15.0, snow_cm=1.0, aqi=120.0),
}


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def calculate_score(inputs: WeatherInputs) -> Tuple[float, List[str]]:
    """Return a score and explanations for the score."""
    reasons = []

    # Baseline bias for "not closed"
    score = -1.2

    if inputs.temp_c <= -5:
        score += 1.4
        reasons.append("very cold temperatures")
    elif inputs.temp_c <= 0:
        score += 0.8
        reasons.append("freezing temperatures")

    if inputs.snow_cm >= 10:
        score += 1.3
        reasons.append("heavy snow accumulation")
    elif inputs.snow_cm >= 3:
        score += 0.6
        reasons.append("moderate snow accumulation")

    if inputs.precip_mm >= 20:
        score += 1.0
        reasons.append("heavy precipitation")
    elif inputs.precip_mm >= 5:
        score += 0.4
        reasons.append("notable precipitation")

    if inputs.wind_kph >= 50:
        score += 0.9
        reasons.append("strong winds")
    elif inputs.wind_kph >= 25:
        score += 0.4
        reasons.append("gusty winds")

    if inputs.aqi >= 200:
        score += 1.1
        reasons.append("very poor air quality")
    elif inputs.aqi >= 150:
        score += 0.6
        reasons.append("unhealthy air quality")
    elif inputs.aqi >= 100:
        score += 0.3
        reasons.append("elevated air quality index")

    return score, reasons


def predict_closure(inputs: WeatherInputs) -> Dict[str, object]:
    score, reasons = calculate_score(inputs)
    probability = sigmoid(score)
    decision = "likely" if probability >= 0.6 else "possible" if probability >= 0.4 else "unlikely"

    return {
        "closure_probability": round(probability, 3),
        "decision": decision,
        "reasons": reasons if reasons else ["no strong closure signals"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Predict school closures in Iran (focus on Arak) using weather + air quality inputs."
    )
    parser.add_argument("--city", default="Arak", help="City name (default: Arak)")
    parser.add_argument("--temp-c", type=float, help="Temperature in Celsius")
    parser.add_argument("--precip-mm", type=float, help="Precipitation (mm)")
    parser.add_argument("--wind-kph", type=float, help="Wind speed (kph)")
    parser.add_argument("--snow-cm", type=float, help="Snow depth (cm)")
    parser.add_argument("--aqi", type=float, help="Air Quality Index")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output prediction as JSON",
    )
    return parser.parse_args()


def assemble_inputs(args: argparse.Namespace) -> WeatherInputs:
    defaults = DEFAULTS_BY_CITY.get(args.city.lower(), DEFAULTS_BY_CITY["arak"])
    return WeatherInputs(
        temp_c=args.temp_c if args.temp_c is not None else defaults.temp_c,
        precip_mm=args.precip_mm if args.precip_mm is not None else defaults.precip_mm,
        wind_kph=args.wind_kph if args.wind_kph is not None else defaults.wind_kph,
        snow_cm=args.snow_cm if args.snow_cm is not None else defaults.snow_cm,
        aqi=args.aqi if args.aqi is not None else defaults.aqi,
    )


def main() -> None:
    args = parse_args()
    inputs = assemble_inputs(args)
    prediction = predict_closure(inputs)

    if args.json:
        print(json.dumps({"city": args.city, "inputs": inputs.__dict__, **prediction}, indent=2))
        return

    print(f"City: {args.city}")
    print("Inputs:")
    print(
        f"  Temp: {inputs.temp_c}°C | Precip: {inputs.precip_mm}mm | "
        f"Wind: {inputs.wind_kph}kph | Snow: {inputs.snow_cm}cm | AQI: {inputs.aqi}"
    )
    print(f"Closure probability: {prediction['closure_probability']}")
    print(f"Decision: {prediction['decision']}")
    print("Reasons:")
    for reason in prediction["reasons"]:
        print(f"  - {reason}")


if __name__ == "__main__":
    main()
