#!/usr/bin/env python3
"""
run_final.py - the final, leakage-controlled evaluation in one command
======================================================================
Runs, in order:
  1. refuge_crf.py   nested weight tuning (each held-out fold's weights chosen from the other
                     folds only), cross-fitted colour/shape models, vCDR-balanced cup objective
                     (experiment E1a), test set segmented last by the whole-pool model
  2. refuge_bayes.py repeated stratified 5-fold x 3 CV on the cross-fitted CRF profiles,
                     bootstrap intervals, cross-camera holdout, test posteriors
then refuge_qa.py (QA sheets of all test images + overlays) and refuge_plots.py (figs 1-6 and tables: Dice histograms + table, typical and worst overlays, vCDR analysis, ROC, AUC comparison, calibration, Brier, log-loss)
and writes final_protocol.txt (what was fitted on what) into the output folder.

    python run_final.py --zip "path/to/REFUGE.zip" --workers 4

Add --objective dice to report the Dice-tuned variant (E0) instead.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

PROTOCOL = """FINAL EVALUATION PROTOCOL
=========================
Segmentation (refuge_crf.py)
  Camera = original image size. Labelled pool per camera = its train/val images.
  * Colour densities and shape priors: fitted on the pool minus one fold (5 folds); every pool
    image is segmented by the model that never saw it (cross-fitting).
  * Energy weights (lam_sd, lam_p by disc Dice; lam_sc, lam_ic by {objective}): NESTED. For
    held-out fold f the weights are chosen on a class-stratified sample drawn from the other
    folds only, each tuning image scored by colour/shape models fitted without its own fold
    and without fold f. Fold f's images, masks and labels play no part in choosing its weights.
  * Test images: segmented once, by the model fitted on the whole labelled pool with weights
    from a final tuning round on the pool. Test images, masks and labels are never used to fit
    or choose anything.
  * Features: per-image normalisation uses only the image's own pixels; the 24-direction
    cup/disc profile is computed from the predicted mask alone.

Classification (refuge_bayes.py)
  * Repeated stratified 5-fold x 3 cross-validation on the cross-fitted CRF profiles of the
    labelled eyes. Class means, covariances and the prevalence prior are fitted inside the
    training folds only. AUC, sensitivity, calibration and bootstrap intervals come from
    out-of-fold predictions.
  * The final model (all labelled eyes) scores the 400 test eyes. No test glaucoma labels exist,
    so test classification accuracy is not reported.

Remaining caveats (stated, not removed)
  * Second-order: the segmentation folds and classifier folds are separate splits. The weights
    that produced a classifier-training eye's profile were chosen with labels of other eyes, which
    may include a classifier-test eye. Four weights tuned on about 40 images make this effect
    negligible, but it is not strictly zero. Removing it would need a doubly nested design.
  * Choosing the objective (vCDR vs Dice) used the same cross-validated data as the evaluation.
"""


def run(cmd, optional=False):
    """Run one step. A failing required step stops the run; a failing optional step (QA sheets,
    figures) only prints a warning, so the segmentation and classification results are never lost."""
    print("\n$ " + " ".join(cmd), flush=True)
    t = time.time()
    r = subprocess.run(cmd)
    if r.returncode:
        if optional:
            print(f"   WARNING: optional step failed (exit {r.returncode}); the results above are saved. "
                  f"Rerun this step on its own later.", flush=True)
            return
        sys.exit(f"step failed (exit {r.returncode})")
    print(f"   done in {time.time() - t:.0f} s", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zip", required=True, help="REFUGE zip (glaucoma labels for tuning and classification)")
    ap.add_argument("--roi", default="roi_dataset")
    ap.add_argument("--out", default="refuge_model_final")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--objective", choices=["vcdr", "dice"], default="vcdr")
    ap.add_argument("--tune-n", type=int, default=40)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--limit", type=int, default=0, help="debug only")
    ap.add_argument("--fast-grid", action="store_true", help="debug only")
    a = ap.parse_args()
    py = sys.executable
    crf = [py, str(HERE / "refuge_crf.py"), "--roi", a.roi, "--out", a.out, "--zip", a.zip,
           "--workers", str(a.workers), "--objective", a.objective, "--tune-scope", "nested",
           "--tune-n", str(a.tune_n), "--no-qa"]
    if a.limit:
        crf += ["--limit", str(a.limit)]
    if a.fast_grid:
        crf += ["--fast-grid"]
    run(crf)
    run([py, str(HERE / "refuge_bayes.py"), "--model", a.out, "--zip", a.zip,
         "--repeats", str(a.repeats), "--boot", str(a.boot)])
    Path(a.out, "final_protocol.txt").write_text(PROTOCOL.replace("{objective}", "vCDR error" if a.objective == "vcdr" else "cup Dice"),
                                                 encoding="utf-8")
    # optional steps: QA sheets for all test images, per-image overlays, figures
    run([py, str(HERE / "refuge_qa.py"), "--model", a.out, "--roi", a.roi, "--overlays"], optional=True)
    run([py, str(HERE / "refuge_plots.py"), "--model", a.out, "--roi", a.roi], optional=True)
    print(f"\nFinal results in {a.out}: seg_report.txt, cls_report.txt, final_protocol.txt, "
          f"figs/, overlays/, qa/, pred_masks/, test_posteriors.csv")


if __name__ == "__main__":
    main()