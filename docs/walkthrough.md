# Project walkthrough

[Back to the project overview](../README.md)

## Reading the project

This repository is a record of a final-year simulation project, organised mainly as notebooks. Start with the [control experiments](control-experiments.md), then follow the numbered notebooks to inspect the implementation. The notebooks contain successive experiments rather than a single packaged application.

| Stage | Source | Role in the project |
| --- | --- | --- |
| Airfoil geometry | [airfoil_generator.ipynb](../interpolation/airfoil_generator.ipynb), especially cells 20 and 24 | Generates two families of shapes between three reference airfoils. |
| Aerodynamic analysis | [01_stability.ipynb](../01_stability.ipynb) | Explores aerodynamic coefficients, derivatives, trim and control design. |
| Nonlinear analysis | [02_nonlinear_stability.ipynb](../02_nonlinear_stability.ipynb) | Examines anchor configurations and nonlinear stability/control behaviour. |
| Initial training | [03_training.ipynb](../03_training.ipynb) | Develops reinforcement-learning experiments and the simulation environment. |
| Continued training | [04_training_continued.ipynb](../04_training_continued.ipynb) | Continues training through flight-phase stages and policy experiments. |
| Evaluation | [05_validation.ipynb](../validation/05_validation.ipynb) | Uses a different aerodynamic coefficient representation, rebuilt gains and saved phase evaluations. |

Cell references use the original project numbering, counting all cells from one. The four numbered root notebooks retain that numbering. The evaluation and interpolation notebooks now have an extra introductory markdown cell; their original code-cell numbers are marked in source comments. Notebook numbering provides a reading order; some later notebooks load previously generated caches and models rather than running the earlier notebooks automatically.

## How the components connect

1. **Geometry:** the airfoil-generation notebook blends camber and thickness distributions. The coordinates used for analysis are in [fixed_airfoils](../fixed_airfoils/). See the [method notes](airfoil-method.md) for the equations and retained geometry limitations.
2. **Aerodynamics:** AeroSandbox analysis, including NeuralFoil through AeroBuildup, supplies aerodynamic information for the shape configurations.
3. **Control:** trim and linearised models support feedback-control experiments. Scheduled LQR appears in the development work; the later C172P-based evaluation explicitly builds a pole-placement gain library.
4. **Learning:** SAC policies propose flight-reference adjustments and a morphing command. Reference governors and morphing filters adjust those proposals before the feedback controller acts on the simulated aircraft.
5. **Evaluation:** saved phase rollouts record tracking, control activity, morphing, fuel-model outputs and termination reasons. The table-based evaluation adds assumed morphing perturbations to C172P coefficients; it is not a second geometric aerodynamic analysis or a running JSBSim simulation.

The evaluation's active longitudinal reference governor solves a constrained command-adjustment problem. Separate predictive-controller experiments are retained in the notebooks, but should not be confused with the configuration used for those saved evaluations.

## Training, rewards and policy selection

### Cruise-first curriculum

The continued-training notebook preserves several training configurations. One explicit curriculum in [04_training_continued.ipynb](../04_training_continued.ipynb), cell 51, runs cruise first, then warm-starts climb from cruise, descent from climb, and landing from descent. That configuration allocates 150,000, 250,000, 120,000 and 80,000 environment transitions respectively. These are the configured budgets for that experiment, not a total across all project training runs.

The curriculum and CPU parallelisation serve different purposes: the curriculum transfers a learned policy between tasks, while parallel environment workers collect experience concurrently within a training stage. Cruise-first training is not itself a mechanism for parallelising CPU work.

### Phase-specific rewards

The reward function selects a branch using the current flight phase. It combines that branch with shared terms such as stall, ground-contact, instability, control-saturation and action-smoothness penalties. The continued-training environment defines this in cell 25; the evaluation environment retains corresponding logic in cell 20.

| Active phase | Behaviour encouraged by the phase-specific terms |
| --- | --- |
| Takeoff/climb | Gain altitude, then level off and accelerate toward the exit condition; account for aerodynamic efficiency and fuel-model demand. |
| Cruise | Hold altitude and airspeed while favouring lift-to-drag ratio and lower fuel-model demand. |
| Descent | Make downward progress while controlling speed and avoiding excessively low altitude. |
| Landing | Track a suitable sink rate and approach speed, limit attitude errors, and favour acceptable near-ground conditions. |

Reward shaping was used to express the behaviour sought in each phase. The author's development experience was that these terms helped guide policy behaviour. The repository does not isolate their effect in a controlled reward-ablation study, so this describes the design and development experience rather than a measured causal improvement.

The learning reward is distinct from the morphing filter's cost function, which ranks candidate configurations. Both influence behaviour, but they operate at different points in the control loop. During evaluation, computing rewards records performance; it does not update a policy loaded for inference.

### CPU and GPU workload

The author reports that environment processing on the CPU, rather than GPU capacity, constrained training speed in the project runs. The implementation is consistent with substantial CPU work: each environment performs aerodynamic lookups, controller calculations and repeated flight-dynamics integration. Neural-network operations can use the GPU when selected and available.

Cell 51 configures four subprocess environment workers; other retained experiments use different worker counts. Cell 57 compares a single environment with four subprocess environments over the same total number of transitions. That timing cell has no saved timing output, so no measured speedup or CPU/GPU utilisation percentage is claimed here. Worker count should be selected from measured throughput on the available machine, because process overhead and CPU contention can offset parallelism.

### Why policies were selected by phase

During development, the author found that one policy did not generalise satisfactorily across all flight phases and explored a two-policy selection approach based on the behaviour observed. The current evaluation notebook preserves a later configuration with three loaded checkpoints:

| Evaluated phase | Selected policy in cell 33 |
| --- | --- |
| Takeoff/climb | TC checkpoint from `SAC_run6/best_model/stage1_TC/best_model` |
| Cruise | CL checkpoint from `sacf/stage1_CL_model` |
| Descent | The same CL checkpoint |
| Landing | LD checkpoint from `sacf/stage4_LD_model` |

This mapping appears in both the current `DISPATCH` dictionary and the saved cell 33 output. The two-policy development account should not be read as the checkpoint mapping for the current 40-episode CSV, which also records TC, CL, CL and LD policy labels.

The system supplies autonomous commands to a simulated aircraft through the learned supervisor and feedback-control layers. The saved phase rollouts demonstrate that implemented control loop, with [important scoring limitations](results.md#why-four-runs-were-labelled-successful); they do not establish reliable autonomous completion of a whole flight. The main CSV contains ten episodes per phase, a limited evaluation sample rather than a count of training transitions.

## Terms and phase labels

| Term | Meaning here |
| --- | --- |
| TC | Takeoff/climb phase |
| CL | Cruise phase; distinct from the lift coefficient, usually written `CL` in code or C_L in equations |
| DS | Descent phase |
| LD | Landing phase; distinct from lift-to-drag ratio, written L/D |
| Lambda / λ | Scalar morphing coordinate, generally between 0 and 1 |
| Trim | An operating condition used as the reference for local control design |
| LQR | Linear quadratic regulator |
| LPV | Linear parameter-varying; used in the project for scheduled model/controller families |
| SAC | Soft Actor-Critic reinforcement-learning algorithm |
| Reference governor | A layer that adjusts requested flight references before they reach the feedback controller |
| RMSE | Root mean square tracking error |

In the later evaluation, descent uses the cruise policy and landing holds lambda at 0.5. Phase labels therefore do not imply four independently evaluated active-morphing policies.

## Setup and available artifacts

### Browse without running

Open the notebooks on GitHub to read their code and saved outputs. The [results guide](results.md) links the main CSV and the different figure collections. Large notebooks may be easier to inspect locally in Jupyter.

### Local environment

The recorded project environment uses Python 3.13. From the repository root, the existing Windows setup is:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m jupyter lab
```

[requirements.txt](../requirements.txt) lists the project's direct dependencies, including Jupyter and TensorBoard. Use it to set up your environment. Versions are not pinned to the author's original development/CUDA builds, so exact package-version matching is not provided. Installation and complete execution have not been rechecked during this presentation cleanup.

The numbered analysis, training and evaluation notebooks use `ROOT = Path.cwd()`. Their kernel working directory must be the repository root, including when opening the notebook inside `validation/`. The airfoil-generation notebook instead expects the `interpolation/` folder as its working directory for its local coordinate filenames. The optional interpolation scratch notebook locates its sibling helper from either directory. Check the working directory before executing cells that load or save files. In the continued-training notebook, `DATA_ROOT` refers to an external folder with the original Kaggle `input/` and `working/` subdirectories.

### Artifact inventory

The unbundled caches and training checkpoints are outputs from the author's local runs, not additional source datasets that readers must request. To repeat the workflow, generate your own analysis caches and train your own policies. Selected historical checkpoints are included as examples, but the repository is not a complete snapshot of the author's local training directories.

| Artifact | Availability | Note |
| --- | --- | --- |
| Airfoil coordinate files | Included in [fixed_airfoils](../fixed_airfoils/) and [interpolation](../interpolation/) | The analysis uses the `fixed_airfoils/` family. |
| Saved phase policies | Included in [agents](../agents/) | TC, CL, DS and LD archives, with normalisation files in `agents/normalization/`. |
| Additional policy variants | Included in [LD_LOCKED](../LD_LOCKED/) and [final](../final/) | Retained experiment artifacts; folder names do not identify the source of every published metric. |
| Saved metrics and figures | Included | See [results and interpretation](results.md). |
| `morphing_kaggle_lqr_cache.pkl` | Generate locally | The stability notebook contains a `KAGGLE_CACHE` export. Generate the analysis/control data before running cells that load this cache. |
| `sacf/` and `SAC_run6/` evaluation checkpoints | Author's local run paths | Train your own policies and update the evaluation model paths. Do not assume the archives in `agents/` are interchangeable without checking their training configuration. |
| Original Kaggle directory layout | Author's local/platform layout | Set `DATA_ROOT` and the relevant load/save paths to your own data and generated training outputs. |

### Repeating the workflow with your own outputs

1. Install the packages in `requirements.txt` and set the notebook working directories as described above.
2. Follow the geometry, aerodynamic and control-analysis stages. In `01_stability.ipynb`, locate the `KAGGLE_CACHE` construction and `pickle.dump` export to generate `morphing_kaggle_lqr_cache.pkl` from your analysis variables.
3. Select the training configuration you want to repeat in the training notebooks, set your local paths, and save the resulting policies and any corresponding normalisation state.
4. Update the evaluation checkpoint paths and phase-to-policy mapping to use those outputs, keeping each policy paired with its training environment and observation definition.
5. Save your new evaluation outputs separately from the retained historical results.

This is the intended workflow, not a claim that every notebook can be run sequentially without configuration. Independently generated training runs may produce different results; reproducing the exact historical numbers would also require the original run configuration and matching artifacts.

Model and normalisation files need to match the environment and observation definition that produced them. The current evaluation code does not load normalisation alongside its policy loads, so the presence of normalisation files elsewhere is not evidence that they were used for those results.

### Known execution limitations

- The interleaved paste in `01_stability.ipynb`, cell 45, has been disentangled: the outer definition is restored and the inserted alternative is preserved in the [controller archive](archive/README.md). The repair passes a syntax check, but the controller has not been rerun.
- Cells that load caches or policies require those outputs to have been generated first and their paths updated for the reader's machine.
- Some notebooks redefine classes and functions as experiments evolve. Saved outputs may reflect a previous interactive execution state.
- The geometry notebook retains earlier interpolation experiments with saved `ValueError` traces. Its reading guide points to the later shape-generation examples. Those old errors and all other outputs are explicitly labelled historical; the geometry algorithms have not been redesigned in this cleanup.
- Training can be substantially more demanding than browsing results or running a small analysis. No portable runtime estimate is recorded.

These notes describe the preserved project state. The [results guide](results.md) explains how that affects interpretation of the saved evaluations.
