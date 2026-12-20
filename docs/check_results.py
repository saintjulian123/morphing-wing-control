"""Check reported historical results without executing notebook code."""
import csv
import json
import re
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def outputs(name, *numbers):
    cells = json.loads((ROOT / name).read_bytes())["cells"]
    return ["".join("".join(o.get("text", [])) for o in cells[n - 1]["outputs"])
            for n in numbers]


def check(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: found {actual}, expected {expected}")
    print(label, actual)


lqr, runs = outputs("01_stability.ipynb", 37, 61)
trials, trace = outputs("04_training_continued.ipynb", 30, 34)
rows = [line.split() for line in lqr.splitlines()
        if re.match(r"\s*(TC|CL|DS|LD)\s+\d", line)]
check("Distinct phase/shape pairs", len({tuple(r[:2]) for r in rows}), 44)
for phase, counts in zip(("TC", "CL", "DS", "LD"),
                         [(9, 0, 2), (1, 6, 4), (5, 6, 0), (8, 2, 1)]):
    quality = Counter(r[2] for r in rows if r[0] == phase)
    check(phase + " good/usable/bad", tuple(quality[k] for k in ("GOOD", "USABLE", "BAD")), counts)
accepted = [r for r in rows if r[2] in ("GOOD", "USABLE")]
check("Full rank and locally stable on both axes",
      sum(r[3:5] == ["4/4", "4/4"] and r[-2:] == ["True", "True"] for r in accepted), 37)
check("Elevator flag fractions", re.findall(r"(\w{2}) λ=0.70 .*sat_e_rate=([\d.]+)", runs),
      [("TC", "0.03"), ("CL", "0.03"), ("DS", "0.00"), ("LD", "0.35")])
commands = [tuple(map(float, re.findall(r"(?:decode|mpc_lon|mpc_lat)=([-\d.]+)", line)))
            for line in trace.splitlines() if "decode=" in line]
check("Descent commands", commands, [(.7, .7, .7), (-.7, -.7, -.7), (.7, .7, .24), (.7, 0., 0.)])
check("Cross-policy episodes", trials.count("Episode total reward:"), 32)
check("Policy blocks", trials.count("### AGENT: "), 4)
for block in trials.split("### AGENT: ")[1:]:
    agent = block.split()[0]
    block = block.split("Phase=LD  Episode=1")[1]
    pairs = re.findall(r"\b(ground|landing_success)\s+Episode total reward:\s*([-\d.]+)", block)
    values = {"CL": [29.4, 14.0], "TC": [24.9, 24.1], "DS": [-50.7, -43.7], "LD": [-5.8, -11.2]}
    reason = "ground" if agent == "CL" else "landing_success"
    check(agent + " landing attempts", [(k, float(v)) for k, v in pairs],
          [(reason, value) for value in values[agent]])

with (ROOT / "validation/comparison_results/metrics_jsbsim.csv").open() as f:
    data = list(csv.DictReader(f))
check("Phase episodes", len(data), 40)
for phase, expected in {"TC": (0, 4, 10.24, 281.27), "CL": (4, 9, 2.20, 244.73),
                        "DS": (0, 0, 15.10, 407.60), "LD": (0, 10, 6.06, 24.73)}.items():
    group = [r for r in data if r["phase"] == phase]
    check(phase + " episodes", len(group), 10)
    check(phase + " logged/constant/speed RMSE/altitude RMSE",
          (sum(r["success"] == "True" for r in group),
           sum(float(r["lam_std"]) < 1e-9 for r in group),
           *(round(mean(float(r[key]) for r in group), 2) for key in ("RMSE_V", "RMSE_h"))), expected)
check("Logged success durations (s)",
      sorted(round(float(r["duration_s"]), 1) for r in data if r["success"] == "True"),
      [9.4, 10.8, 40.6, 74.6])
