# Is one cruise camber setting enough?

[Project overview](../README.md) · [Earlier control experiments](control-experiments.md)

**Study design · Results pending**

In nine of ten archived cruise episodes the simulated wing held essentially one shape. That observation describes the controller. It leaves open whether a different shape would have helped at a different weight.

## One comparison

At two aircraft weights, can choosing trailing-edge camber separately for each weight reduce mean required thrust relative to the best single setting feasible at both weights?

I will compare three settings of the same aft-chord deformation at each weight. The forward 70% of the section stays fixed. The original project blended entire airfoils, so its λ values cannot stand in for these settings.

| Cruise case | Trailing edge up | Neutral | Trailing edge down |
| --- | --- | --- | --- |
| Light | Trim 1 | Trim 2 | Trim 3 |
| Heavy | Trim 4 | Trim 5 | Trim 6 |

## What counts as a fair comparison?

- Specify two allowable weights, one common centre of gravity, equal and opposite deflection magnitudes, and a minimum elevator travel reserve before inspecting drag. Document the sources and modelling assumptions.
- Hold true airspeed, altitude and level flight fixed. Re-solve angle of attack, elevator and thrust for force and pitching-moment equilibrium in every case. Record residuals and flag failed solves separately from cases that violate a limit.
- Report required thrust in newtons, elevator angle and remaining travel to each stop in degrees. Travel reserve is a geometric check. It does not establish dynamic control authority.
- Use equal time at each weight as a transparent comparison assumption. Select the fixed setting with the lowest mean thrust among settings feasible at both weights. Then average the lowest feasible thrust at each weight. If no common setting is feasible, report that limitation separately.

## What the result would mean

The fixed mean minus the weight-dependent mean gives the gross thrust saving available on this grid. If one feasible setting wins at both weights, the saving is zero. If the winners differ, check that the difference survives tighter trim tolerances and plausible drag uncertainty before interpreting it.

At the common speed, multiplying the thrust saving by true airspeed gives the corresponding useful power in watts. This is an upper bound on the power available to offset installation penalties under the stated assumptions. Mechanism mass, actuation energy and propulsion losses remain outside this first comparison.

The deliverable is one six-row trim table and one plot of required thrust against camber for both weights, with infeasible points identified. The study uses steady trim calculations only.
