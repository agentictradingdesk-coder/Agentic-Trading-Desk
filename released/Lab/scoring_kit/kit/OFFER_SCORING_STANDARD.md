Should I skip this minute?

**Use the existing FAIR_SCORING_V1.** The decision spends attention on a window. A low chance means skip first. Either direction qualifies. An offer must clear the registered cost requirement and margin by its original deadline.

| Design question | Frozen answer |
|---|---|
| One decision and one unit? | One chance per admitted case at its decision minute. Use a separate card run for each of 5, 15, 30, 45 and 60 minutes. The real class is an absolute excursion of at least 1.5 × need_bp × the registered horizon multiplier from the anchor. The benchmark uses the same window, starting price and bar. |
| What can the model see? | Only information available by the decision. The law governs when costs and features were available. The evaluator supplies the matured class. Grey and nothing both have outcome zero and retain separate counts. Unknown labels cannot become zero. |
| What should teach it? | Feed the eventual yes/no outcome after its original window closes. An optional timing head may predict first-hit intervals at the same bar. Give it multiclass log loss. Keep future path, stable departure, retrospective visibility, analogue flag and exemption status out of the anchor features and loss weights. |
| How much attention? | Rank by chance within month. Skip the lowest 40% by count with shared ties. Show the law's 30–50% band. Also show the actual burden from a cut set using an earlier month. |
| What always counts? | Every missed offer: skipped real / all real, paired with counts. Judge the issued chance on all cases with proper probability scores. In the skipped population compare the sum of forward-calibrated chances with the number that actually occurred, with a whole-day uncertainty interval. |
| What is fair to investigate? | Defer a real offer only if stable progress starts after halfway and the frozen minute-zero reference had no elevated-risk signal. Stable progress is the first one-third of the bar in the eventual direction that persists above the one-sixth floor until crossing. Missing attribution earns no exemption. The fair loss is the larger of (a) skipped / real on the remaining offers and (b) excess suppression of deferred offers over matched non-offers, floored at zero. Print both terms and their denominators. The analogue has measurable false positives and misses. |
| Does a second look count? | Charge each extra window attended. Credit recovery only when the original crossing is still ahead and a full qualifying move remains from the new price before the original deadline. A fresh full horizon is a separate outcome. |
| What decides? | Use law §3g for the ranking band and forward log loss, six separate seeds, paired nulls and uncertainty diagnostics. The fair line explains misses. It cannot promote a model. |

## V0.3 calibration and cutoff

For each scoring month fit Platt calibration only on earlier-month cases whose original outcome was known before the month began. Clip the issued probability to [0.000001, 0.999999] for its logit. With one outcome class, leave calibration EMPTY. With both classes and a constant logit, use the earlier offer rate. With both classes and overlapping logit ranges, retain the published unpenalised fit.

When one class's largest logit is at or below the other's smallest logit, in either order, fit the intercept and signed slope by minimising mean binary log loss plus 0.0001 × slope² / 2. The intercept is unpenalised. This includes complete separation and a shared boundary value. Reversing the ranking is possible during calibration. Score the issued forecast and attention ranking separately. Keep calibrated probabilities within the same clipping interval.

All supplied row clocks must precede the exclusive seal. The original label matures at anchor + h minutes. For admitted original labels, the auxiliary fresh window ends at anchor + floor(h/2) + h minutes. If that endpoint reaches or exceeds the seal, set fresh_left to EMPTY before scoring, regardless of its supplied value. Retain the original offer and original-deadline outcomes. A missing fresh outcome contributes to missing coverage on a recheck and earns no fresh credit.
