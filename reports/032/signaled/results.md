# Per-thunk signaled masks through edit 128

[Study and method](README.md)

All times are ms. Lower is better. Session includes opening and all repairs. Wins count seeds with a strictly lower median paired session difference than typed Incremental. Each metric uses the median of six rotations per seed, then the median of three seeds. Independent medians need not add up.

## Chrome after js_of_ocaml

### Repair time changes

Each column subtracts the second client from the first within a rotation. Negative means a saving. The last column covers all three steps together.

| Workload | Maintain − Fixed | Mask − Maintain | Skip − Mask | Skip − Fixed | Seeds saving repair time vs Fixed (of 3) |
|---|---:|---:|---:|---:|---:|
| lazy · near | -0.25 | +1.00 | -0.50 | -0.25 | 2 |
| lazy · far | +0.50 | -1.25 | +0.25 | -0.20 | 2 |
| lazy · uses | +0.40 | -1.30 | -2.05 | +0.25 | 1 |
| plain · near | -0.05 | -1.15 | -0.35 | -0.35 | 2 |
| plain · far | -1.40 | +0.00 | -1.80 | -2.30 | 2 |
| plain · uses | +0.55 | -0.70 | -0.65 | -0.80 | 2 |

### Paired changes from Fixed

Negative changes favor the variant. Wins count seeds with a strictly lower median paired time than Fixed. Each row has three seeds.

| Workload | Variant | Session change | Repair change | Session wins | Repair wins |
|---|---|---:|---:|---:|---:|
| lazy · near | Maintain | -1.20 | -0.25 | 3 | 2 |
| lazy · near | Mask | -0.55 | -1.05 | 2 | 2 |
| lazy · near | Skip | -0.70 | -0.25 | 3 | 2 |
| lazy · far | Maintain | +0.65 | +0.50 | 1 | 1 |
| lazy · far | Mask | +1.35 | +0.55 | 1 | 1 |
| lazy · far | Skip | -0.30 | -0.20 | 2 | 2 |
| lazy · uses | Maintain | +0.70 | +0.40 | 1 | 1 |
| lazy · uses | Mask | +0.55 | +1.00 | 1 | 1 |
| lazy · uses | Skip | -1.50 | +0.25 | 2 | 1 |
| plain · near | Maintain | -0.80 | -0.05 | 2 | 2 |
| plain · near | Mask | -0.75 | -0.05 | 2 | 2 |
| plain · near | Skip | -0.65 | -0.35 | 2 | 2 |
| plain · far | Maintain | -1.70 | -1.40 | 2 | 2 |
| plain · far | Mask | -0.50 | -0.35 | 3 | 3 |
| plain · far | Skip | -2.15 | -2.30 | 3 | 2 |
| plain · uses | Maintain | +0.45 | +0.55 | 1 | 1 |
| plain · uses | Mask | +0.45 | +0.45 | 1 | 0 |
| plain · uses | Skip | -0.60 | -0.80 | 2 | 2 |

### Lazy · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 24.05 | 7.40 | 17.05 | — |
| Skip | 25.95 | 5.40 | 19.80 | 1 |
| Mask | 26.45 | 5.70 | 20.80 | 1 |
| Maintain | 26.85 | 5.80 | 20.65 | 0 |
| Fixed | 27.60 | 5.90 | 21.70 | 0 |
| Incremental | 27.80 | 6.90 | 20.20 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 30.45 | 6.50 | 23.95 | — |
| Mask | 33.85 | 5.75 | 28.20 | 0 |
| Maintain | 34.20 | 5.40 | 28.45 | 0 |
| Fixed | 34.30 | 5.45 | 28.60 | 0 |
| Incremental | 34.50 | 6.55 | 28.40 | 0 |
| Skip | 34.55 | 5.30 | 29.40 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 32.75 | 10.30 | 22.60 | — |
| Incremental | 35.30 | 9.95 | 25.45 | 0 |
| Fixed | 35.70 | 8.95 | 27.40 | 0 |
| Skip | 36.80 | 8.25 | 28.40 | 0 |
| Mask | 37.15 | 8.30 | 28.50 | 0 |
| Maintain | 37.25 | 8.10 | 29.25 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 33.20 | 5.55 | 27.60 | — |
| Mask | 36.80 | 4.35 | 32.25 | 0 |
| Fixed | 37.25 | 4.35 | 32.30 | 0 |
| Maintain | 37.45 | 4.30 | 33.40 | 0 |
| Skip | 38.30 | 4.00 | 34.45 | 0 |
| Incremental | 38.55 | 5.65 | 31.30 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 33.05 | 5.90 | 27.40 | — |
| Incremental | 35.05 | 5.90 | 29.45 | 1 |
| Fixed | 37.25 | 4.40 | 32.95 | 0 |
| Mask | 37.75 | 4.50 | 33.25 | 0 |
| Skip | 37.85 | 4.45 | 33.50 | 0 |
| Maintain | 38.80 | 4.55 | 34.30 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 15.45 | 8.05 | 7.70 | — |
| Skip | 15.55 | 5.25 | 9.85 | 0 |
| Fixed | 16.30 | 5.75 | 10.55 | 0 |
| Mask | 16.85 | 5.95 | 10.60 | 0 |
| Incremental | 17.30 | 8.35 | 9.70 | 0 |
| Maintain | 17.50 | 6.10 | 11.05 | 0 |

## Native OCaml

### Repair time changes

Each column subtracts the second client from the first within a rotation. Negative means a saving. The last column covers all three steps together.

| Workload | Maintain − Fixed | Mask − Maintain | Skip − Mask | Skip − Fixed | Seeds saving repair time vs Fixed (of 3) |
|---|---:|---:|---:|---:|---:|
| lazy · near | +0.24 | -0.27 | +0.66 | +0.38 | 0 |
| lazy · far | +0.20 | -0.39 | +0.27 | +0.22 | 1 |
| lazy · uses | -0.06 | -0.29 | +0.73 | +0.38 | 0 |
| plain · near | +0.88 | -1.91 | +2.72 | +2.06 | 0 |
| plain · far | +0.49 | -0.51 | +1.00 | +0.83 | 0 |
| plain · uses | -0.02 | +0.02 | +0.18 | +0.11 | 0 |

### Paired changes from Fixed

Negative changes favor the variant. Wins count seeds with a strictly lower median paired time than Fixed. Each row has three seeds.

| Workload | Variant | Session change | Repair change | Session wins | Repair wins |
|---|---|---:|---:|---:|---:|
| lazy · near | Maintain | +0.21 | +0.24 | 1 | 1 |
| lazy · near | Mask | +0.00 | +0.05 | 1 | 1 |
| lazy · near | Skip | +0.41 | +0.38 | 0 | 0 |
| lazy · far | Maintain | +0.19 | +0.20 | 1 | 1 |
| lazy · far | Mask | -0.05 | -0.01 | 3 | 3 |
| lazy · far | Skip | +0.22 | +0.22 | 1 | 1 |
| lazy · uses | Maintain | -0.05 | -0.06 | 2 | 2 |
| lazy · uses | Mask | -0.27 | -0.22 | 3 | 3 |
| lazy · uses | Skip | +0.41 | +0.38 | 0 | 0 |
| plain · near | Maintain | +0.91 | +0.88 | 0 | 0 |
| plain · near | Mask | -0.79 | -0.78 | 3 | 3 |
| plain · near | Skip | +2.15 | +2.06 | 0 | 0 |
| plain · far | Maintain | +0.48 | +0.49 | 1 | 1 |
| plain · far | Mask | -0.13 | -0.13 | 3 | 3 |
| plain · far | Skip | +0.85 | +0.83 | 0 | 0 |
| plain · uses | Maintain | +0.00 | -0.02 | 1 | 2 |
| plain · uses | Mask | -0.08 | -0.07 | 3 | 3 |
| plain · uses | Skip | +0.21 | +0.11 | 0 | 0 |

### Lazy · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 15.46 | 1.26 | 14.20 | — |
| Incremental | 15.88 | 1.25 | 14.63 | 0 |
| Mask | 16.12 | 1.25 | 14.88 | 0 |
| Fixed | 16.27 | 1.27 | 15.00 | 0 |
| Maintain | 16.50 | 1.25 | 15.26 | 0 |
| Skip | 16.75 | 1.28 | 15.46 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 19.71 | 0.96 | 18.74 | — |
| Incremental | 19.97 | 0.95 | 19.03 | 0 |
| Fixed | 20.38 | 0.94 | 19.49 | 0 |
| Maintain | 20.50 | 0.92 | 19.59 | 0 |
| Mask | 20.66 | 0.91 | 19.73 | 0 |
| Skip | 20.68 | 0.93 | 19.75 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 17.69 | 1.50 | 16.20 | — |
| Incremental | 18.57 | 1.53 | 17.00 | 0 |
| Mask | 18.96 | 1.48 | 17.42 | 0 |
| Maintain | 19.23 | 1.50 | 17.70 | 0 |
| Fixed | 19.26 | 1.52 | 17.67 | 0 |
| Skip | 19.72 | 1.55 | 18.12 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 19.71 | 0.67 | 19.02 | — |
| Mask | 20.51 | 0.64 | 19.88 | 0 |
| Incremental | 20.60 | 0.72 | 19.88 | 0 |
| Fixed | 21.16 | 0.67 | 20.49 | 0 |
| Maintain | 22.15 | 0.70 | 21.45 | 0 |
| Skip | 22.76 | 0.74 | 22.02 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 25.64 | 0.93 | 24.75 | — |
| Incremental | 26.76 | 0.95 | 25.81 | 0 |
| Mask | 27.09 | 0.91 | 26.18 | 0 |
| Fixed | 27.20 | 0.91 | 26.28 | 0 |
| Maintain | 27.68 | 0.92 | 26.77 | 0 |
| Skip | 28.14 | 0.95 | 27.20 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 6.52 | 1.11 | 5.42 | — |
| Mask | 6.70 | 1.05 | 5.64 | 0 |
| Maintain | 6.72 | 1.08 | 5.64 | 0 |
| Fixed | 6.72 | 1.06 | 5.69 | 0 |
| Incremental | 6.77 | 1.13 | 5.65 | 0 |
| Skip | 6.88 | 1.10 | 5.81 | 0 |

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
