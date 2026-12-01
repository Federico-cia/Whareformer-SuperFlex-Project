# Calibration contribution

The current pipeline reuses the reconstructed `fit` and `ce` functions from `reconstructed_fit_bw.py`. The 66-row oracle pilot is historical evidence, not training or test data for the final memory.

The estimator minimizes mean softmax cross-entropy with L2 coefficient 0.001 on the bias and distance weight scaled by the median positive development distance. It uses L-BFGS-B with `w ≥ 0`.

This file was reconstructed after the original HPC job; it is not the original training source. On the 66 pilot rows, it reproduced the reported fits: MoGE `b=1.282407, w=0.700362`, DA `b=1.440272, w=3.456351`, versus original `1.282405/0.700344` and `1.440272/3.456357`.

Original oracle rows, development JSON, export reports and [author reports](risultati_originali/) remain unchanged. The original code constructing rows from the checkpoint/LMDB and original environment versions were not supplied. Personal HPC instructions are excluded.

The final pipeline constructs new rows from its own view-bank export, with separate development fit and retrospective test targets. It calls the supplied estimator without attributing that reconstruction to the original job. [Protocol](../../pipeline/PROTOCOLLO_VALUTAZIONE.md) - [Final results](../../results/final/RESULTS.md).
