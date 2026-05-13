\# Full MB-25 Toy-PES ForceCalls Reproduction



This document records the confirmed full MB-25 toy-PES ForceCalls reproduction checkpoint.



\## Scope



The labels `R1`–`R25` follow a Baker-style indexing convention. In this repository, however, the actual energy and gradient callback uses the Müller–Brown toy potential projected onto coordinate dimensions `(0, 1)`.



This checkpoint confirms total `ForceCalls` reproduction for the MB-25 toy-PES benchmark. It does not yet confirm rotation/translation phase-level decomposition.



\## Environment



Activate the conda environment:



```cmd

conda activate dlfind-test

