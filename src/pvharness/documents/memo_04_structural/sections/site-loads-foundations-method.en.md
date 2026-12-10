Each check compares a declared demand with a declared capacity and states what is missing when one of them is not available. The study holds no limit, factor or threshold of its own: every one is read from the inputs, with its source, or from the design basis.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $q_s$ | Design snow load of the site | Pa |
| $q_{test}$ | Front test load of the module | Pa |
| $\gamma$ | Load safety factor | - |
| $R_{zone}$ | Test result of a zone (tension or lateral) | kN |
| $F$ | Design action of the array | kN |
| $k$ | Factor applied to the design action | - |
| $n$ | Supports installed | - |
| $f_1$ | Lowest natural frequency of the frame | Hz |
| $f_{lim}$ | Frequency below which the frame is flexible | Hz |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| Declared test load divided by the load safety factor | Capacity of the module against snow |
| Test result against the factored share of the design action | Tension and lateral capacity of each zone |
| Lowest live part against flood level plus required clearance | Site water |
| Frequency against the declared threshold | Rigid or flexible frame |

## Formulation

$$ q_s \leq \frac{q_{test}}{\gamma} $$

$$ k \, \frac{F}{n} \leq R_{zone} $$

$$ f_1 \geq f_{lim} \Rightarrow \text{rigid frame} $$
