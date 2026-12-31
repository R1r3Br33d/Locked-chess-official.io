# 7 Step

```text
  ●
   ╲
    ●
     ╲
      ●
       ╲__●____   lower loss
```

```math
\begin{aligned}
m &\leftarrow 0.9\, m + 0.1\, \nabla \\[4pt]
s &\leftarrow 0.99\, s + 0.01\, \nabla^2 \\[4pt]
w &\leftarrow w - 0.05\, r\, w - r\, \frac{m / (1 - 0.9^k)}{\sqrt{s / (1 - 0.99^k)} + 0.00000001}
\end{aligned}
```

The slope *∇* says which way each weight *w* makes the loss go up, so step *k* moves the other way. *m* is the average slope and *s* is the average of its square, which keep the steps steady. If all the slopes together are longer than 1, they are shortened to 1 first.

The gains *g* skip the part with 0.05, which slowly shrinks weights that aren't needed. The step size *r* climbs to 0.003 over the first 50 steps, then shrinks smoothly to a tenth of that.

In the code: `Adam` and `rateAt` in [train.js](../train.js).

Back to: [1 Letter](1_letter.md)
