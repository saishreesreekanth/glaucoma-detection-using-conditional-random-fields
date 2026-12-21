# Glaucoma Screening with CRF Segmentation and Bayesian Classification

Probabilistic Reasoning course project on retinal images from the REFUGE dataset. A conditional random field (CRF) segments the optic disc and cup, and a Bayesian classifier uses the resulting cup/disc profiles to score glaucoma.

## Files

- `refuge_roi.py`: region-of-interest preparation
- `refuge_crf.py`: CRF segmentation
- `refuge_bayes.py`: classification
- `refuge_experiments.py`: CRF improvement experiments (E0 to E3)
- `refuge_plots.py`: figures and tables
- `run_final.py`: final evaluation
- `experiments_report.md`: experiment results

## Run

    pip install -r requirements.txt
    python run_final.py --zip path/to/REFUGE.zip --workers 4

The REFUGE dataset, predicted masks and retinal image overlays are not included.
