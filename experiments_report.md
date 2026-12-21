# CRF improvement experiments

Weights were chosen only on labelled train/val images inside the cross-validation folds (nested); the test set was not segmented. Differences are paired against E0 with 95% bootstrap intervals over eyes.

## E0 - Baseline
- **What changed:** Reference: cup weights chosen by cup Dice; shape priors about the crop centre; single pass.
- **CRF parameter / energy term:** none (lam_sd, lam_p by disc Dice; lam_sc, lam_ic by cup Dice)
- **Cup Dice:** 0.783 (disc 0.904). Improved? reference
- **vCDR agreement:** MAE 0.070, correlation 0.360. Improved? reference
- **Classification AUC (CRF profiles, primary RS model):** 0.781 (vCDR-only 0.769). Improved? reference
- **Computation time increased?** reference; 166 ms per image, weight selection 3260 s, total 3403 s

## E1a - Tune on vCDR error
- **What changed:** Cup weights chosen to minimise class-balanced vertical-CDR error instead of maximising cup Dice.
- **CRF parameter / energy term:** selection criterion for lam_sc (cup smoothness) and lam_ic (disc-cup ratio prior)
- **Cup Dice:** 0.762 (disc 0.904). Improved? No (worse); change -0.021 [-0.025, -0.017], disc -0.001
- **vCDR agreement:** MAE 0.072, correlation 0.405. Improved? No clear change (+); MAE change +0.001 [-0.002, +0.005]
- **Classification AUC (CRF profiles, primary RS model):** 0.822 (vCDR-only 0.784). Improved? Yes; change +0.040 [+0.003, +0.078]
- **Computation time increased?** Yes (segmentation x1.85, total x1.39); 307 ms per image, weight selection 4462 s, total 4732 s

## E1b - vCDR tuning + weak ratio prior
- **What changed:** As E1a, and the disc-cup ratio prior is held at its weakest grid value (lam_ic = 0.25) so it cannot pull cups to the mean ratio.
- **CRF parameter / energy term:** lam_ic fixed at 0.25 (disc-cup ratio prior); lam_sc by vCDR error
- **Cup Dice:** 0.741 (disc 0.904). Improved? No (worse); change -0.041 [-0.047, -0.036], disc +0.000
- **vCDR agreement:** MAE 0.088, correlation 0.376. Improved? No (worse); MAE change +0.018 [+0.014, +0.022]
- **Classification AUC (CRF profiles, primary RS model):** 0.792 (vCDR-only 0.756). Improved? No clear change (+); change +0.011 [-0.023, +0.048]
- **Computation time increased?** No (segmentation x1.42, total x0.74); 235 ms per image, weight selection 2291 s, total 2510 s

## E2 - Re-centred second pass
- **What changed:** After the first pass, the polar grid is re-centred on the predicted disc centroid and the CRF is run again with priors fitted in that frame. Weights as E0.
- **CRF parameter / energy term:** polar origin of both rings; shape priors mu_d, mu_r, sd_r refitted in the centroid frame
- **Cup Dice:** 0.783 (disc 0.906). Improved? No clear change (+); change +0.000 [-0.005, +0.006], disc +0.002
- **vCDR agreement:** MAE 0.075, correlation 0.361. Improved? No (worse); MAE change +0.005 [+0.001, +0.008]
- **Classification AUC (CRF profiles, primary RS model):** 0.788 (vCDR-only 0.740). Improved? No clear change (+); change +0.007 [-0.034, +0.049]
- **Computation time increased?** Yes (segmentation x3.58, total x3.01); 593 ms per image, weight selection 9749 s, total 10249 s

## E3 - E1b + E2 combined
- **What changed:** Weak ratio prior, vCDR-balanced tuning and the re-centred second pass together.
- **CRF parameter / energy term:** lam_ic fixed at 0.25; lam_sc by vCDR error; polar origin re-centred
- **Cup Dice:** 0.736 (disc 0.904). Improved? No (worse); change -0.047 [-0.053, -0.040], disc +0.000
- **vCDR agreement:** MAE 0.096, correlation 0.331. Improved? No (worse); MAE change +0.026 [+0.021, +0.031]
- **Classification AUC (CRF profiles, primary RS model):** 0.797 (vCDR-only 0.739). Improved? No clear change (+); change +0.015 [-0.031, +0.062]
- **Computation time increased?** Yes (segmentation x3.45, total x1.67); 572 ms per image, weight selection 5181 s, total 5669 s
