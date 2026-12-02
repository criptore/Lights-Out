"""Measure how long the three final models take to train and to predict.

The frozen models in models/ are not changed: each one is cloned (same
settings, no fitted state), fitted again on the training storms and used to
predict the test storms, with the same data, features and storm split as
scripts/freeze_models.py. Each step is timed REPEATS times and the median is
kept. The result goes to results/compute_time.csv (table in the README
appendix).

Run from the repository root:  python scripts/time_models.py
"""
import os
import platform
import time

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone

from freeze_models import CAT, MODELS, NUM_A, NUM_B, RES, load, split

REPEATS = 3


def median_time(fn):
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        fn()
        times.append(time.perf_counter() - start)
    return float(np.median(times))


def main():
    full = load()
    rows = []

    df = full[full['peak_share_out'].notna()]
    X, y = df[CAT + NUM_A], (df['peak_share_out'] > 0.10).astype(int).to_numpy()
    jobs = [('Classifier (random forest)', 'classifier', X, y, df['event_id'].to_numpy(), CAT + NUM_A)]

    df = full[full['hours_to_90pct_restored'].notna()]
    y = np.log1p(df['hours_to_90pct_restored']).to_numpy()
    for setup, num in [('A', NUM_A), ('B', NUM_B)]:
        jobs.append((f'Regression setup {setup}', f'regression_{setup}', df[CAT + num], y,
                     df['event_id'].to_numpy(), CAT + num))

    for label, name, X, y, groups, cols in jobs:
        tr, te = split(X, y, groups)
        model = clone(joblib.load(MODELS / f'{name}.joblib'))
        fit = median_time(lambda: model.fit(X.iloc[tr][cols], y[tr]))
        predict = median_time(lambda: model.predict(X.iloc[te][cols]))
        rows.append({'model': label, 'training rows': len(tr), 'test rows': len(te),
                     'fit time (s)': round(fit, 2), 'predict time (s)': round(predict, 3)})
        print(rows[-1])

    out = pd.DataFrame(rows)
    out.attrs = {}
    (RES / 'compute_time.csv').write_text(
        f'# {platform.machine()} CPU, {os.cpu_count()} cores, Python {platform.python_version()}, '
        f'scikit-learn {sklearn.__version__}, median of {REPEATS} runs\n' + out.to_csv(index=False))


if __name__ == '__main__':
    main()
