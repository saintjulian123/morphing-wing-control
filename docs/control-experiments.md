# From local feedback to constrained commands

[Overview](../README.md) · [Evaluation](results.md) · [Notebook guide](walkthrough.md)

I tested three parts of the simulation separately. The first tests concern local aircraft models, the second follows a single command through two governors, and the third compares policy outcomes. Each uses saved development outputs. The later C172P evaluation uses a different controller and aerodynamic representation.

## Local feedback

**Can I find a trim point and stabilise small perturbations around it?** I varied the shape parameter λ from 0 to 1 at intervals of 0.1 in four flight phases. Each phase uses one of [two airfoil families](airfoil-method.md), so the 44 cases include repeated geometries under different operating conditions.

| Phase | Good trim | Usable trim | Rejected | Both local loops stable |
| --- | ---: | ---: | ---: | ---: |
| Takeoff and climb (TC) | 9 | 0 | 2 | 9/9 |
| Cruise (CL) | 1 | 6 | 4 | 7/7 |
| Descent (DS) | 5 | 6 | 0 | 11/11 |
| Landing (LD) | 8 | 2 | 1 | 10/10 |
| **Total** | **23** | **14** | **7** | **37/37** |

“Good” and “usable” are numerical screening labels. Rejected cases were skipped. At each retained point the longitudinal and lateral controllability matrices both had numerical rank four. I designed separate linear quadratic regulators (LQR) and checked the eigenvalues of A − BK. Those checks apply at the individual operating points. They give no guarantee during a change of shape or when inputs saturate.

### Elevator limits in nonlinear simulation

I applied a perturbation at λ = 0.70 in each phase. All four points had passed the local checks. Each revised rollout ran for 60 steps of 0.2 seconds. The code flagged a sample when the requested elevator deflection differed from the clipped deflection by more than 0.25°.

| Phase | Samples flagged, rounded |
| --- | ---: |
| Takeoff and climb | 3% |
| Cruise | 3% |
| Descent | 0% |
| Landing | **35%** |

The landing case illustrates why I checked the command history as well as the eigenvalues. The revised controller used phase-specific gain scaling, error clipping and deflection limits. These short runs cannot isolate the effect of any one tuning change or establish a physical actuator requirement. Earlier saturation estimates appear in code comments and are excluded from the table.

**Source** · [01_stability.ipynb](../01_stability.ipynb), cells 37 and 61. Search for `Cell 12Rc` and `Cell 12Re (revised)`.

## Command trace

**Where does a supervisory request change?** I applied the same positive flight-path angle reference rate in three descent test states. Each row follows the request from left to right. Values are in degrees per second.

| Test state | Decoded | After longitudinal governor | After lateral governor |
| --- | ---: | ---: | ---: |
| Initial descent state | +0.70 | +0.70 | +0.70 |
| Bank 20°, sideslip 10° | +0.70 | +0.70 | **+0.24** |
| Angle of attack 12°, bank and sideslip reset to zero | +0.70 | **0.00** | 0.00 |

In the second test the lateral governor reduced a longitudinal request by about 66%. In the third test the longitudinal governor had already blocked the request. These are outputs from direct calls to the command logic. The tests do not measure the aircraft’s subsequent motion or prove stall protection.

**Source** · [04_training_continued.ipynb](../04_training_continued.ipynb), cell 34. Search for `DS stability checks`.

## Policy comparison

**Would accumulated reward rank landing attempts in the same order as the termination criterion?** I evaluated four Soft Actor-Critic policies on each of four phases, twice per pairing. Below are all eight landing attempts from that diagnostic.

| Policy trained on | Return 1 | Return 2 | Termination in both attempts |
| --- | ---: | ---: | --- |
| Cruise | +29.4 | +14.0 | `ground` |
| Climb | +24.9 | +24.1 | `landing_success` |
| Descent | −50.7 | −43.7 | `landing_success` |
| Landing | −5.8 | −11.2 | `landing_success` |

The highest return belonged to an attempt that missed the success criterion. Initial conditions and episode lengths differed. Two trials per pairing cannot establish which policy generalises best. The success label describes the simulated approach condition, not a verified touchdown.

**Source** · [04_training_continued.ipynb](../04_training_continued.ipynb), cell 30. Search for `Run each agent on its own phase`. These trials are separate from the [40-episode evaluation](results.md).

## Verify the numbers

From the repository root, run `python docs/check_results.py` with Python 3.9 or newer. The [checker](check_results.py) reads notebook text outputs and the main evaluation CSV using the standard library. It never executes notebook code or loads trained models. It verifies the archived numbers only. See the [setup notes](walkthrough.md#setup-and-available-artifacts) for simulation dependencies and unavailable artifacts.
