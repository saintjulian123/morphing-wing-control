# Flight control of a morphing-wing aircraft

**Julian Chipo Nthoyiwa** · Mechanical Engineering, University of Botswana · Final-year simulation project

I set out to investigate whether changing wing geometry could reduce fuel use on a Cessna 172-class aircraft. The most informative tests came when I asked a more immediate question. **Could the simulated aircraft deliver the control inputs my feedback designs demanded?**

I found locally stabilising feedback gains at all 37 operating points that passed my trim screen. In a separate nonlinear landing test, the requested elevator command exceeded its configured limit by more than 0.25° in 35% of samples. The project did not establish a fuel saving.

[Read the control experiments](docs/control-experiments.md) · [Check the evaluation results](docs/results.md) · [Explore the notebooks and setup](docs/walkthrough.md)

## Three experiments worth inspecting

| Question | What I observed | Evidence |
| --- | --- | --- |
| Where could I design local feedback? | Of 44 phase and geometry combinations, 23 trims were rated good, 14 usable and 7 rejected. Both four-state models passed the controllability and closed-loop eigenvalue checks at each retained point. | [Trim and feedback tests](docs/control-experiments.md#local-feedback) |
| What happened to a command as the aircraft state changed? | In a descent diagnostic, a +0.70°/s flight-path reference request passed unchanged in the initial state, fell to +0.24°/s with bank and sideslip, and was blocked in a separate high-angle-of-attack test. | [Command trace](docs/control-experiments.md#command-trace) |
| Did higher reward mean a better landing? | In the same landing task, a run labelled `ground` earned +29.4 while a run labelled `landing_success` earned +24.9. | [Policy comparison](docs/control-experiments.md#policy-comparison) |

## How the simulation worked

```text
Airfoil coordinates → aerodynamic maps → trim and local models → feedback gains

Policy → flight references → command governors ─────┐
       ↳ shape request     → filter and rate limits ┘ → feedback → aircraft
   ↑                                                               │
   └────────────────── simulated state observations ────────────────┘
```

The diagram summarises the development workflow. In the later evaluation I changed both the aircraft model and controller design. I used C172P coefficient tables from JSBSim with assumed shape effects and rebuilt feedback gains by pole placement. That experiment cannot independently validate the geometry-derived aerodynamics or the earlier LQR design.

## What the evaluation established

The [40 saved phase episodes](validation/comparison_results/metrics_jsbsim.csv) include four cruise runs labelled successful. **All four ended before the strict 120-second minimum.** Nine of ten cruise runs held effectively constant geometry. The [evaluation notes](docs/results.md) explain the stopping rule, tracking errors and limitations of the fuel comparison.

## Current work · Is one cruise shape enough?

I am investigating whether a Cessna 172-class aircraft needs different trailing-edge camber settings at two cruise weights. At the same airspeed, altitude and centre of gravity, how much required thrust could a weight-dependent setting save over the best single fixed setting while retaining elevator travel in both directions?

The [six-case study design](docs/cruise-study.md) is a follow-up to this project. Results are pending.

## Explore the project

| Start here | Contents |
| --- | --- |
| [Control experiments](docs/control-experiments.md) | Short technical note with test conditions, source locations and a reproducible check |
| [Airfoil geometry](docs/airfoil-method.md) | Two families of 11 interpolated sections, equations and geometry limitations |
| [Project walkthrough](docs/walkthrough.md) | All six main notebooks in reading order, controller versions and policy selection |
| [Setup and available artifacts](docs/walkthrough.md#setup-and-available-artifacts) | Dependencies, missing caches and local paths needed for rerunning experiments |
| [Saved figures and datasets](docs/results.md#where-to-find-the-outputs) | Where to find the different evaluation batches |

The technical note and tables can be read without installing anything. The notebooks preserve the development history, including failed runs and alternative implementations.

## Credits

- [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), by Peter Sharpe, MIT License.
- [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil), for neural aerodynamic modelling used in the project workflow.
- [JSBSim](https://github.com/JSBSim-Team/jsbsim), source of the C172P aerodynamic tables used by the Python evaluation plant.

- Marek M. Cel (2019), [Cessna 172 Flight Simulation Data](https://www.researchgate.net/publication/353752543_Cessna_172_Flight_Simulation_Data), is referenced in the notebook notes. Its OpenFOAM dataset is distinct from the JSBSim tables used by the current evaluation code.

The bundled anchor files identify LS(1)-0413, SC(2)-0714, and NACA 23012 airfoils. Their original coordinate-file provider is not recorded in the repository and still needs attribution. Third-party software and data retain their respective licenses and attribution requirements.

## License and contact

Project code is available under the [MIT licence](LICENSE). Copyright (c) 2026 Julian Chipo Nthoyiwa.

Contact: Julian Chipo Nthoyiwa  
Email: [nthoyiwaj@gmail.com](mailto:nthoyiwaj@gmail.com)
