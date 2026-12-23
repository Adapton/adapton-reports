# Fixed connections through edit 128

[Study and method](README.md)

All times are ms. Lower is better. Session includes opening and all repairs. Wins count seeds with a strictly lower median paired session difference than typed Incremental. Each metric uses the median of six rotations per seed, then the median of three seeds. Independent medians need not add up.

## Chrome after js_of_ocaml

### Repair time changes

Each column subtracts the second client from the first within a rotation. Negative means a saving. The last column covers all three steps together.

| Workload | Bound − Equality | Fixed − Bound | Direct − Fixed | Direct − Equality | Seeds saving repair time vs Equality (of 3) |
|---|---:|---:|---:|---:|---:|
| lazy · near | -0.75 | -1.05 | +0.75 | -0.95 | 3 |
| lazy · far | -0.35 | -3.40 | -1.65 | -4.95 | 3 |
| lazy · uses | -0.20 | -0.40 | -0.15 | -0.65 | 2 |
| plain · near | -1.55 | +0.25 | +0.60 | -1.55 | 3 |
| plain · far | -0.20 | -2.80 | -1.05 | -3.75 | 3 |
| plain · uses | -0.55 | -0.10 | -1.05 | -0.95 | 3 |

### Lazy · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 23.00 | 6.65 | 16.30 | — |
| Fixed | 25.25 | 6.10 | 20.30 | 1 |
| Incremental | 26.60 | 7.20 | 19.95 | 0 |
| Direct | 27.00 | 5.80 | 20.70 | 0 |
| Bound | 27.55 | 6.10 | 20.85 | 0 |
| Equality | 27.55 | 6.00 | 21.35 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 37.55 | 7.05 | 30.55 | — |
| Direct | 38.70 | 5.85 | 32.95 | 0 |
| Fixed | 40.00 | 5.85 | 33.90 | 0 |
| Incremental | 41.30 | 7.20 | 34.15 | 0 |
| Equality | 43.35 | 6.10 | 37.35 | 0 |
| Bound | 43.70 | 5.75 | 37.80 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 24.45 | 7.05 | 16.75 | — |
| Incremental | 26.10 | 7.45 | 18.95 | 0 |
| Bound | 27.20 | 6.15 | 20.80 | 0 |
| Fixed | 27.20 | 6.50 | 20.65 | 0 |
| Direct | 27.25 | 6.40 | 21.00 | 0 |
| Equality | 28.15 | 6.15 | 22.10 | 1 |

### Plain · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 33.20 | 5.85 | 27.45 | — |
| Incremental | 35.00 | 5.95 | 28.95 | 0 |
| Bound | 36.95 | 4.25 | 32.65 | 0 |
| Fixed | 37.50 | 4.35 | 33.00 | 0 |
| Direct | 38.35 | 4.50 | 34.10 | 0 |
| Equality | 39.90 | 4.00 | 35.75 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 33.10 | 6.05 | 27.30 | — |
| Incremental | 35.60 | 5.70 | 29.55 | 0 |
| Direct | 35.80 | 3.95 | 31.80 | 0 |
| Fixed | 37.10 | 4.20 | 33.10 | 0 |
| Equality | 39.15 | 4.25 | 34.95 | 0 |
| Bound | 39.85 | 4.45 | 35.65 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Direct | 11.95 | 4.50 | 7.30 | 1 |
| Bound | 12.25 | 4.30 | 7.95 | 1 |
| Incremental typed | 12.25 | 5.65 | 6.35 | — |
| Equality | 12.95 | 4.40 | 8.35 | 0 |
| Fixed | 13.05 | 4.45 | 8.05 | 0 |
| Incremental | 13.40 | 5.50 | 7.85 | 0 |

## Native OCaml

### Repair time changes

Each column subtracts the second client from the first within a rotation. Negative means a saving. The last column covers all three steps together.

| Workload | Bound − Equality | Fixed − Bound | Direct − Fixed | Direct − Equality | Seeds saving repair time vs Equality (of 3) |
|---|---:|---:|---:|---:|---:|
| lazy · near | +0.08 | -0.47 | +0.05 | -0.20 | 2 |
| lazy · far | -0.17 | -1.80 | +1.30 | -0.57 | 3 |
| lazy · uses | -0.22 | -0.44 | -0.16 | -0.55 | 3 |
| plain · near | +0.18 | -1.14 | +0.33 | -0.64 | 3 |
| plain · far | -0.13 | -0.99 | +0.59 | -0.83 | 3 |
| plain · uses | +0.00 | -0.24 | +0.21 | +0.03 | 1 |

### Lazy · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 15.18 | 1.23 | 13.98 | — |
| Incremental | 15.75 | 1.24 | 14.54 | 0 |
| Fixed | 15.90 | 1.21 | 14.70 | 0 |
| Direct | 16.03 | 1.23 | 14.81 | 0 |
| Equality | 16.14 | 1.26 | 14.88 | 0 |
| Bound | 16.18 | 1.25 | 14.94 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 20.23 | 0.98 | 19.26 | — |
| Fixed | 21.04 | 0.94 | 20.09 | 0 |
| Incremental | 21.26 | 0.97 | 20.29 | 0 |
| Direct | 22.12 | 0.98 | 21.14 | 0 |
| Bound | 22.54 | 0.98 | 21.56 | 0 |
| Equality | 22.70 | 1.00 | 21.73 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 15.18 | 1.28 | 13.90 | — |
| Incremental | 15.62 | 1.28 | 14.35 | 0 |
| Fixed | 15.73 | 1.26 | 14.46 | 0 |
| Direct | 15.87 | 1.27 | 14.59 | 0 |
| Bound | 16.22 | 1.28 | 14.92 | 0 |
| Equality | 16.60 | 1.32 | 15.26 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 26.11 | 0.94 | 25.18 | — |
| Incremental | 26.30 | 0.95 | 25.34 | 0 |
| Fixed | 26.56 | 0.89 | 25.67 | 0 |
| Direct | 27.15 | 0.91 | 26.29 | 0 |
| Equality | 27.81 | 0.92 | 26.90 | 0 |
| Bound | 27.96 | 0.91 | 27.02 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 25.22 | 0.93 | 24.29 | — |
| Incremental | 25.89 | 0.95 | 24.96 | 0 |
| Fixed | 26.14 | 0.87 | 25.29 | 0 |
| Direct | 26.75 | 0.90 | 25.88 | 0 |
| Bound | 27.44 | 0.91 | 26.55 | 0 |
| Equality | 27.66 | 0.92 | 26.73 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 4.20 | 0.69 | 3.51 | — |
| Fixed | 4.25 | 0.66 | 3.61 | 0 |
| Bound | 4.49 | 0.71 | 3.78 | 0 |
| Incremental | 4.53 | 0.73 | 3.80 | 0 |
| Equality | 4.58 | 0.72 | 3.86 | 0 |
| Direct | 4.68 | 0.72 | 3.95 | 0 |

## Adapton work across repairs

All four Adapton builds matched at each demand. Median totals across seeds follow.

| Workload | Reevaluations | Signals | Repair checks | Readers scanned |
|---|---:|---:|---:|---:|
| lazy · near | 1,049 | 2,613 | 2,266 | 3,908 |
| lazy · far | 2,153 | 6,440 | 4,144 | 11,078 |
| lazy · uses | 987 | 3,535 | 2,298 | 5,762 |
| plain · near | 2,270 | 4,940 | 4,236 | 8,438 |
| plain · far | 2,278 | 5,036 | 4,340 | 8,514 |
| plain · uses | 160 | 924 | 924 | 924 |
