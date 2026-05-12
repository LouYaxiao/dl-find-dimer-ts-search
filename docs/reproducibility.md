# Reproducibility Notes

To reproduce the experiments, you need:

1. A compatible DL-FIND/libdlfind source tree.
2. The files in `modified-src/` applied to that source tree.
3. A rebuilt `libdlfind.dll` / shared library.
4. Python dependencies such as NumPy, pandas, and matplotlib.
5. The missing `R*_start_geom.xyz` input files placed next to the MB-25 runner or in the configured input path.

The included result tables are preserved outputs from the previous working environment. Full reruns require the original geometry inputs and the compatible modified build.
