# Morphing Wing Control

**A simulation-based final-year mechanical engineering project exploring aircraft aerodynamics, morphing-wing geometry, and flight control.**

I developed this project at the University of Botswana to explore aerospace engineering from a mechanical engineering background. Working with a laptop and software, I built a Python workflow connecting airfoil geometry, aerodynamic analysis, feedback control, and reinforcement learning on a Cessna 172-class aircraft model.

This repository preserves the project notebooks, selected trained policies, and saved simulation results. It is an exploratory academic project: the experiments include both successful phase episodes and documented failures.

**Author:** Julian Chipo Nthoyiwa

## What I worked on

- Generated a family of airfoil shapes by blending reference camber and thickness distributions.
- Built aerodynamic coefficient sweeps, trim calculations, linearised models, and stability/control derivative analyses.
- Developed scheduled feedback controllers and constrained reference governors.
- Trained Soft Actor-Critic (SAC) policies through flight-phase curriculum stages.
- Evaluated nonlinear responses, tracking, control activity, and morphing behaviour using a separate C172P-based coefficient representation.

The original controller experiments include LQR and predictive control. The later evaluation rebuilds gains using pole placement and uses constrained command adjustments rather than multistep aircraft prediction. The [project walkthrough](docs/walkthrough.md) distinguishes these stages.

## Start here

| To understand…                               | Open                                                                               |
| -------------------------------------------- | ---------------------------------------------------------------------------------- |
| The project stages and how the files connect | [Project walkthrough](docs/walkthrough.md)                                         |
| How the airfoil shapes are generated         | [Airfoil morphing method](docs/airfoil-method.md)                                  |
| The saved results and what they mean         | [Results and interpretation](docs/results.md)                                      |
| How to inspect or run the notebooks          | [Setup and available artifacts](docs/walkthrough.md#setup-and-available-artifacts) |

You can browse the notebooks and saved figures without installing the software. To repeat the workflow, generate your own aerodynamic/control caches and train your own policies, then point the notebooks to those outputs. Paths to my local training runs are retained as examples; selected checkpoints are included for reference. See the [setup guide](docs/walkthrough.md#setup-and-available-artifacts) and [requirements.txt](requirements.txt).

## Workflow and reading order

**Airfoil geometry → aerodynamic analysis → trim and feedback control → policy training → evaluation**

| Stage                    | Notebook                                                    | What to look for                                              |
| ------------------------ | ----------------------------------------------------------- | ------------------------------------------------------------- |
| Geometry                 | [Airfoil generation](interpolation/airfoil_generator.ipynb) | Reference profiles and interpolated shape families            |
| Aerodynamics and control | [01 · Stability](01_stability.ipynb)                        | Aerodynamic sweeps, derivatives and controller experiments    |
| Nonlinear analysis       | [02 · Nonlinear stability](02_nonlinear_stability.ipynb)    | Anchor-airfoil analysis and nonlinear response                |
| Learning                 | [03 · Training](03_training.ipynb)                          | Reinforcement-learning environment and training experiments   |
| Continued learning       | [04 · Continued training](04_training_continued.ipynb)      | Curriculum stages and further policy experiments              |
| Evaluation               | [05 · Evaluation](validation/05_validation.ipynb)           | C172P-based coefficient model, phase rollouts and comparisons |

This is a reading order, not an automated execution pipeline. The notebooks retain alternative definitions and saved outputs from the development process.

## Training approach

Training began with cruise, then continued through climb, descent and landing using warm-started policies. Each phase has its own reward terms: climb progress, steady cruise, controlled descent, or a stable landing approach. Only the current phase's reward branch is active, alongside shared penalties for undesirable behaviour.

In my training runs, CPU-side environment simulation was the practical bottleneck rather than GPU capacity. The flight dynamics and control calculations run on the CPU, while neural-network operations can use the GPU. I used multiple environment workers to collect experience in parallel; the notebooks include a timing check because additional workers do not always improve throughput.

A single policy did not give me the behaviour I wanted across the whole flight, so I explored selecting policies by phase. The current evaluation dispatches a TC policy for climb, a shared CL policy for cruise and descent, and an LD policy for landing. This provides autonomous control of the simulated aircraft during phase episodes, with the limited evaluation results reported below.

See [training, rewards and policy selection](docs/walkthrough.md#training-rewards-and-policy-selection) for the curriculum, reward objectives, and distinction between development experiments and the current evaluation.

## Selected work

### Aerodynamic and stability analysis

![Saved anchor-airfoil stability analysis](figures/anchor_stability.png)

Anchor-airfoil analysis from the saved project runs.

### Scheduled controller analysis

![Saved eigenvalue loci across morphing configurations](figures/lpv_eigenvalue_loci.png)

Local closed-loop eigenvalue analysis across morphing configurations. These checks concern the analysed models and operating points.

## Evaluation snapshot

The saved main evaluation contains **40 phase episodes**, of which **4 met the logged success criterion**, all in cruise. Mean cruise airspeed RMSE was **2.20 m/s**, while mean cruise altitude RMSE was **244.73 m**. The other phases exposed tracking and termination problems.

The evaluation uses aerodynamic tables from JSBSim's C172P model within a Python simulation; it does not run the JSBSim simulator. The saved comparisons do not establish a fuel saving or a validated physical morphing-wing design.

See [results and interpretation](docs/results.md) for the complete phase table, source files, and experimental limitations.

## Repository at a glance

| Folder                                                                                                | Contents                                                                                                |
| ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| [interpolation](interpolation/)                                                                       | Geometry notebooks, helper scripts and reference coordinates                                            |
| [fixed_airfoils](fixed_airfoils/)                                                                     | Shape families used for aerodynamic analysis, anchor files and working notes                            |
| [agents](agents/)                                                                                     | Saved phase-agent models and corresponding normalisation files                                          |
| [LD_LOCKED](LD_LOCKED/) and [final](final/)                                                           | Additional saved policy variants and associated artifacts                                               |
| [figures](figures/)                                                                                   | Selected analysis figures                                                                               |
| [validation](validation/)                                                                             | Evaluation notebook, metrics and comparison figures                                                     |
| [validation_flight](validation_flight/), [policy_scope](policy_scope/), [eval_results](eval_results/) | Additional saved experiment outputs; see the [results guide](docs/results.md#where-to-find-the-outputs) |
| [docs](docs/)                                                                                         | Reading guide, setup notes, methods and result interpretation                                           |

## Credits

- [AeroSandbox](https://github.com/peterdsharpe/AeroSandbox), by Peter Sharpe, MIT License.
- [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil), for neural aerodynamic modelling used in the project workflow.
- [JSBSim](https://github.com/JSBSim-Team/jsbsim), source of the C172P aerodynamic tables used by the Python evaluation plant.

- Marek M. Cel (2019), [Cessna 172 Flight Simulation Data](https://www.researchgate.net/publication/353752543_Cessna_172_Flight_Simulation_Data), is referenced in the notebook notes. Its OpenFOAM dataset is distinct from the JSBSim tables used by the current evaluation code.

The bundled anchor files identify LS(1)-0413, SC(2)-0714, and NACA 23012 airfoils. Their original coordinate-file provider is not recorded in the repository and still needs attribution. Third-party software and data retain their respective licenses and attribution requirements.

## License and contact

Project code: MIT; see `LICENSE`. Copyright (c) 2026 Julian Chipo Nthoyiwa.

Contact: Julian Chipo Nthoyiwa  
Email: [nthoyiwaj@gmail.com](mailto:nthoyiwaj@gmail.com)
