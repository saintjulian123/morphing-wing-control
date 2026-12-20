# Morphing Wing Control

This project is my attempt to explore aerospace engineering from a mechanical engineering background, while developing my understanding of aircraft aerodynamics and flight control.

I worked on it for my final-year project at the University of Botswana. I started with a question about fuel efficiency. An aircraft takes off, climbs, cruises, descends and lands under very different conditions. **Could it use less fuel if it could change the shape of its wing along the way?**

With a laptop and the tools available to me, I explored that question in simulation using a Cessna 172-class aircraft model. I was also curious about reinforcement learning. Could a controller learn when to change the wing shape while keeping the aircraft on its intended flight path?

**I couldn’t establish a fuel saving.** What I found most useful came from trying to understand why the simulation behaved the way it did. Sometimes the controller asked for more elevator movement than I had allowed. Sometimes the learning algorithm earned a higher score for an unsuccessful approach. And in nine of ten cruise runs, the wing shape barely changed at all.

[How it works](#how-it-works) · [What I learned](#what-i-learned) · [Explore the notebooks](#explore-the-notebooks) · [Results and limitations](docs/results.md)

## How it works

I started with the cross-section of a wing, called an *airfoil*. I used the coordinates of three reference airfoils to generate two families of shapes, with 11 settings in each. The parameter **λ** selects a shape between two reference profiles. Changing it alters both the curvature and thickness of the section. I modelled the resulting shapes in software. I didn’t design or test a mechanism to move between them.

The diagram follows the order in which the pieces fit together conceptually. The notebooks contain several versions of these experiments, and some steps depend on saved files from previous runs.

```text
Airfoil coordinate processing
            ↓
Parametric geometry generation
            ↓
Aircraft aerodynamic analysis
            ↓
Aerodynamic coefficient maps
            ↓
Stability and control derivatives
            ↓
Aircraft equilibrium calculations
            ↓
Local state-space models
            ↓
Feedback controller synthesis
            ↓
Nonlinear flight simulation
            ↓
Command management and constraints
            ↓
Reinforcement learning environment
            ↓
Policy training and evaluation
            ↓
Alternative aircraft model
            ↓
Disturbance and performance diagnostics
```

### What happens during a simulation step?

A *policy* is the decision rule learned during training. It proposes changes to the flight targets and wing shape. The command governors can adjust the flight requests based on the aircraft’s state. A separate filter selects a wing setting, and rate limits restrict how quickly it can change.

```text
     ┌─ Flight targets → Governors → Feedback controller ─┐
Policy                                                    ├→ Aircraft
  ↑  └─ Wing request → Geometry filter → Rate limits ──────┘      │
  └──────────────── Updated observations ────────────────────────┘
```

The feedback controller uses the aircraft state to correct tracking errors. For example, if the policy asks for a steeper climb, the command governor can limit the request before the controller calculates how far to move the elevator, the tail surface that controls pitch.

I trained Soft Actor-Critic (SAC) policies for different phases and tried them outside their training phase. In the later evaluation, the cruise policy also handled descent. The [project walkthrough](docs/walkthrough.md#training-rewards-and-policy-selection) explains the training sequence and which policies were used.

## What I learned

### Could a controller that looked stable on paper run out of elevator travel?

For each flight phase and shape, I looked for *trim*, an operating condition where the forces and moments balance for the intended motion. Of 44 combinations, 37 passed my numerical screening. I designed linear quadratic regulators (LQR) for those 37 points. The linear models predicted stable responses to small disturbances around each point.

When I tested the controller in the nonlinear simulation, I also recorded the difference between the requested elevator angle and the angle the simulation allowed. In one revised 12-second landing test, that difference exceeded 0.25° in **35% of samples**. Checking the eigenvalues alone would have missed how often the controller reached its limit.

[See the trim counts and elevator tests](docs/control-experiments.md#local-feedback)

### Where did a command change?

I followed the same request through two command governors in a descent test. The request was to increase the flight-path angle at 0.70° per second.

| Simulated condition | Requested | After longitudinal governor | After lateral governor |
| --- | ---: | ---: | ---: |
| Initial state | +0.70°/s | +0.70°/s | +0.70°/s |
| 20° bank and 10° sideslip | +0.70°/s | +0.70°/s | +0.24°/s |
| 12° angle of attack, bank and sideslip reset | +0.70°/s | 0.00°/s | 0.00°/s |

I could see which part of the controller changed the request. These tests stop at the command output, so they cannot tell me whether the aircraft would recover safely.

[Inspect the command trace](docs/control-experiments.md#command-trace)

### Did a higher reward mean a better landing?

In one set of eight simulated approaches, the highest score was **+29.4**. That run ended with the label `ground`. Another scored **−50.7** and met the simulated approach criterion. This made me look at the termination reason and aircraft state alongside the score. The runs had different starting conditions and durations, and the success label did not verify a touchdown.

[Compare all eight approaches](docs/control-experiments.md#policy-comparison)

### How much did the wing actually move?

In the later evaluation, nine of ten cruise episodes had effectively constant λ. The filter also reported changing its incoming proposal at every recorded step in those runs. From the saved summaries alone, I can’t separate the influence of the policy, the filter and the allowed range of shapes.

That matters for my original question. Giving the controller a way to change the wing was only one part of the problem. I also needed to check what shape the aircraft actually flew with and whether it completed the same task as the fixed-wing comparison.

## Where the evaluation fell short

- **The aircraft model changed.** I used AeroSandbox for the geometry-based analysis. Later I implemented C172P aerodynamic tables from JSBSim in Python and added assumed effects of morphing. I also rebuilt the feedback gains using pole placement. This comparison cannot independently validate the earlier shape predictions or LQR design.
- **The success checks disagreed.** Four of 40 phase episodes were logged as successes, all in cruise. All four ended before the stricter 120-second minimum because the logger also accepted the relaxed training rule.
- **The fuel comparison was uneven.** Runs ended at different times. The nominal fixed-wing baseline also allowed the geometry filter to act during a simulation step before resetting λ. I couldn’t verify equivalent flights with one wing held fixed throughout.
- **The disturbance tests were incomplete.** I couldn’t verify that the final wind model affected the aerodynamic calculations used by the aircraft. The saved plots don’t establish gust rejection.

[Read the full evaluation notes](docs/results.md) · [Inspect the 40 recorded episodes](validation/comparison_results/metrics_jsbsim.csv)

## Explore the notebooks

You can read the [control experiments](docs/control-experiments.md) and [project walkthrough](docs/walkthrough.md) without installing anything. The notebooks preserve the original development process, including failed runs and alternative implementations.

| Stage | Where to look |
| --- | --- |
| Geometry | [Airfoil generation](interpolation/airfoil_generator.ipynb) · [Equations and assumptions](docs/airfoil-method.md) |
| Aerodynamics and control | [01 · Stability](01_stability.ipynb) · [02 · Nonlinear stability](02_nonlinear_stability.ipynb) |
| Learning and diagnostics | [03 · Training](03_training.ipynb) · [04 · Continued training](04_training_continued.ipynb) |
| Alternative model and evaluation | [05 · Validation](validation/05_validation.ipynb) · [Saved outputs](docs/results.md#where-to-find-the-outputs) |

<details>
<summary>View saved airfoil and stability figures</summary>

![Stability analysis for the reference airfoils](figures/anchor_stability.png)

![Eigenvalue locations across the modelled wing configurations](figures/lpv_eigenvalue_loci.png)

</details>

To check the reported numbers against the saved outputs, run `python docs/check_results.py` from the repository root with Python 3.9 or newer. The [checker](docs/check_results.py) uses the standard library. Rerunning the simulations requires additional files and configuration. See [setup and available artifacts](docs/walkthrough.md#setup-and-available-artifacts).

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
