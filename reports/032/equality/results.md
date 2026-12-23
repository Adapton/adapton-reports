# Equality trials through edit 128

[Methods and findings](README.md)

Times are in ms. Lower is better. Each column takes the median over six rotations and then three seeds. Session includes opening and repairs. Independent medians can differ from their sum. Repair change pairs each rotation with the unmodified client of the same library. Negative means faster. Wins count seeds where the median paired session difference against typed Incremental was strictly negative.

## Chrome after js_of_ocaml

### Lazy · near

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 23.90 | 7.35 | 16.05 | -4.00 | — |
| Incremental | 27.00 | 7.05 | 20.35 | +0.00 | 1 |
| Adapton both | 28.50 | 6.25 | 22.05 | -6.80 | 0 |
| Adapton env | 30.90 | 5.65 | 25.60 | -3.30 | 0 |
| Adapton input | 33.00 | 6.30 | 26.90 | -3.00 | 0 |
| Adapton | 34.60 | 6.05 | 29.00 | +0.00 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 47.00 | 9.60 | 37.20 | -4.05 | — |
| Incremental | 48.75 | 9.55 | 38.70 | +0.00 | 0 |
| Adapton both | 50.70 | 7.10 | 43.40 | -7.50 | 0 |
| Adapton env | 55.90 | 7.80 | 48.50 | -2.00 | 0 |
| Adapton | 57.90 | 7.65 | 50.70 | +0.00 | 0 |
| Adapton input | 58.75 | 8.05 | 50.35 | -1.05 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 32.65 | 10.20 | 22.35 | -4.75 | — |
| Incremental | 36.95 | 10.30 | 26.35 | +0.00 | 0 |
| Adapton both | 37.85 | 8.20 | 30.20 | -6.35 | 0 |
| Adapton input | 41.80 | 8.15 | 33.85 | -2.30 | 0 |
| Adapton env | 41.95 | 8.25 | 33.70 | -1.40 | 0 |
| Adapton | 43.45 | 8.40 | 35.25 | +0.00 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 27.70 | 5.05 | 22.95 | -2.30 | — |
| Incremental | 29.50 | 5.05 | 24.60 | +0.00 | 1 |
| Adapton both | 32.50 | 3.65 | 28.35 | -2.05 | 0 |
| Adapton input | 32.70 | 3.70 | 28.70 | -2.10 | 0 |
| Adapton | 34.25 | 3.80 | 30.70 | +0.00 | 0 |
| Adapton env | 34.60 | 3.65 | 30.75 | +1.25 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 41.75 | 7.15 | 34.00 | -2.30 | — |
| Incremental | 44.30 | 6.80 | 37.00 | +0.00 | 0 |
| Adapton input | 47.65 | 4.85 | 42.75 | -4.55 | 0 |
| Adapton both | 51.35 | 5.00 | 45.95 | +0.25 | 0 |
| Adapton | 52.95 | 5.00 | 47.10 | +0.00 | 0 |
| Adapton env | 53.55 | 5.30 | 47.65 | -0.85 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 16.10 | 8.45 | 7.65 | -3.00 | — |
| Adapton both | 16.85 | 6.25 | 10.60 | -5.95 | 0 |
| Incremental | 18.65 | 8.10 | 10.90 | +0.00 | 0 |
| Adapton input | 20.60 | 5.95 | 14.95 | -4.05 | 0 |
| Adapton | 22.95 | 5.60 | 17.05 | +0.00 | 0 |
| Adapton env | 23.60 | 6.00 | 17.50 | +0.20 | 0 |

## Native OCaml

### Lazy · near

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 15.13 | 1.23 | 13.89 | -0.60 | — |
| Adapton env | 15.49 | 1.15 | 14.37 | -0.81 | 0 |
| Adapton both | 15.50 | 1.14 | 14.35 | -1.17 | 0 |
| Incremental | 15.81 | 1.22 | 14.61 | +0.00 | 0 |
| Adapton input | 15.84 | 1.15 | 14.69 | -0.58 | 0 |
| Adapton | 16.75 | 1.18 | 15.54 | +0.00 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 29.82 | 1.44 | 28.37 | -1.40 | — |
| Incremental | 30.73 | 1.47 | 29.29 | +0.00 | 0 |
| Adapton input | 31.64 | 1.38 | 30.27 | -1.04 | 0 |
| Adapton env | 31.94 | 1.37 | 30.56 | -1.01 | 0 |
| Adapton both | 32.02 | 1.40 | 30.62 | -0.94 | 0 |
| Adapton | 32.99 | 1.41 | 31.59 | +0.00 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 17.52 | 1.39 | 16.12 | -0.58 | — |
| Incremental | 17.99 | 1.39 | 16.59 | +0.00 | 0 |
| Adapton input | 18.24 | 1.34 | 16.91 | -0.89 | 0 |
| Adapton both | 18.42 | 1.34 | 17.09 | -0.61 | 0 |
| Adapton env | 18.79 | 1.31 | 17.50 | -0.36 | 0 |
| Adapton | 19.32 | 1.33 | 18.03 | +0.00 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 20.60 | 0.73 | 19.88 | -0.25 | — |
| Adapton input | 20.81 | 0.69 | 20.12 | -0.35 | 0 |
| Incremental | 21.20 | 0.74 | 20.46 | +0.00 | 0 |
| Adapton both | 21.34 | 0.69 | 20.65 | -0.08 | 0 |
| Adapton | 21.34 | 0.70 | 20.65 | +0.00 | 0 |
| Adapton env | 21.57 | 0.68 | 20.89 | -0.57 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 32.86 | 1.20 | 31.66 | -0.73 | — |
| Incremental | 33.62 | 1.21 | 32.42 | +0.00 | 0 |
| Adapton input | 34.02 | 1.13 | 32.89 | -1.00 | 0 |
| Adapton env | 34.19 | 1.10 | 33.09 | -0.42 | 0 |
| Adapton both | 34.67 | 1.15 | 33.51 | -0.53 | 0 |
| Adapton | 34.97 | 1.12 | 33.86 | +0.00 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|---:|
| Incremental typed | 6.73 | 1.15 | 5.60 | -0.19 | — |
| Adapton both | 6.76 | 1.08 | 5.70 | -0.71 | 1 |
| Adapton input | 6.89 | 1.06 | 5.82 | -0.62 | 0 |
| Incremental | 6.91 | 1.18 | 5.74 | +0.00 | 0 |
| Adapton env | 7.22 | 1.06 | 6.17 | -0.21 | 0 |
| Adapton | 7.50 | 1.09 | 6.41 | +0.00 | 0 |
