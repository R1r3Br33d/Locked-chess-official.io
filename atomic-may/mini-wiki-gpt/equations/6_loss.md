# 6 Loss

```text
  chance it gave the right letter      loss
              90%                      ▏       0.11
              50%                      █       0.69
               1%                      ██████  4.61
```

```math
\text{loss} = -\frac{1}{n} \sum_{t=1}^{n} \ln p_t(\text{right letter})
```

The loss is how surprised it was by the real next letter, averaged over all *n* guesses. A perfect guess scores 0.

In the code: `learn` in [model.js](../model.js).

Next: [7 Step](7_step.md)
