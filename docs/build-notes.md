# Build Notes

This package does not include a complete upstream DL-FIND checkout. It contains modified source files that should be applied to a compatible DL-FIND/libdlfind source tree.

## Required ordering

The patched `modified-src/CMakeLists.txt` includes:

```cmake
${dir}/dlf_lor_state.f90
${dir}/dlf_phase_flag.f90
${dir}/dlf_dimer.f90
```

`dlf_lor_state.f90` and `dlf_phase_flag.f90` must be compiled before `dlf_dimer.f90`.

## Windows notes

The experiments were developed in a Windows + MinGW/libdlfind style workflow. If Python cannot load `libdlfind.dll`, check:

- whether the rebuilt DLL path is correct;
- whether MinGW runtime DLLs are discoverable;
- whether `DLFIND_DLL_PATH` is set for scripts that use `ctypes.CDLL`;
- whether Python and the compiled library use compatible architectures.

## DLL path for the phase-breakdown runner

```bat
set DLFIND_DLL_PATH=D:\path\to\libdlfind.dll
python experiments\mb25\run_mb25_with_breakdown.py
```
