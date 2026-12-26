# Data dictionary

Raw CSV rows use UTF-8 headers. `trial`, `replicate`, `n`, and counts are
integers; `e`, `r`, `beta`, `T`, and errors are decimal numeric values. Empty
fields mean not computed, never a negative result. `E04b_paths.bin` stores
interleaved x,u values as two little-endian 40-bit unsigned integers per event,
4,096 events per path; `E04b_paths.csv` gives byte offsets and lengths.

Every summary is derived from `raw/` plus the frozen lock. The raw integer block
is lossless; floating summaries do not replace exact labels.
