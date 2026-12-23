# Spatial inlining through edit 128

[Study and method](README.md)

All times are ms. Lower is better. Session includes opening and all repairs. Wins count seeds with a strictly lower median paired session difference than typed Incremental. Each metric uses the median of six rotations per seed, then the median of three seeds. Independent medians need not add up.

## Chrome after js_of_ocaml

### Repair time changes

Each column subtracts the second client from the first within a rotation. Negative means a saving. The last column covers all three steps together.

| Workload | Boxed − Fixed | Inline − Boxed | Masks − Inline | Masks − Fixed | Seeds saving repair time vs Fixed (of 3) |
|---|---:|---:|---:|---:|---:|
| lazy · near | +1.60 | -0.60 | -0.55 | +0.20 | 1 |
| lazy · far | +4.80 | -1.00 | -1.00 | +3.10 | 0 |
| lazy · uses | +2.50 | -0.30 | -0.90 | +0.70 | 1 |
| plain · near | +1.25 | -0.25 | -1.00 | +0.60 | 0 |
| plain · far | +3.25 | -0.50 | -2.60 | -0.10 | 2 |
| plain · uses | +1.35 | -0.65 | +0.15 | +0.45 | 1 |

### Lazy · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 21.35 | 6.50 | 15.00 | — |
| Fixed | 25.25 | 5.65 | 19.50 | 0 |
| Incremental | 25.50 | 7.10 | 18.80 | 0 |
| Masks | 25.75 | 5.70 | 20.25 | 0 |
| Inline | 26.10 | 5.80 | 20.55 | 0 |
| Boxed | 26.35 | 5.60 | 21.05 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 37.55 | 7.35 | 30.15 | — |
| Incremental | 39.35 | 7.40 | 31.80 | 0 |
| Fixed | 41.55 | 6.15 | 34.20 | 0 |
| Inline | 44.20 | 6.30 | 37.85 | 0 |
| Boxed | 44.35 | 6.55 | 37.65 | 0 |
| Masks | 44.75 | 6.40 | 38.55 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 22.60 | 6.35 | 16.00 | — |
| Incremental | 25.25 | 6.50 | 18.60 | 0 |
| Fixed | 25.95 | 5.50 | 20.60 | 0 |
| Masks | 26.75 | 5.85 | 21.10 | 0 |
| Inline | 29.80 | 5.75 | 23.90 | 0 |
| Boxed | 30.15 | 6.45 | 23.55 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 27.45 | 5.00 | 22.40 | — |
| Incremental | 28.10 | 4.70 | 23.20 | 1 |
| Fixed | 31.55 | 3.75 | 27.45 | 0 |
| Masks | 32.10 | 3.75 | 28.25 | 0 |
| Inline | 33.85 | 3.95 | 29.60 | 0 |
| Boxed | 33.90 | 4.00 | 29.75 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 32.65 | 5.90 | 26.70 | — |
| Incremental | 36.15 | 5.60 | 30.10 | 1 |
| Masks | 36.55 | 4.25 | 32.45 | 0 |
| Fixed | 38.35 | 4.85 | 33.40 | 0 |
| Inline | 40.45 | 4.60 | 35.55 | 0 |
| Boxed | 42.85 | 4.65 | 38.00 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 14.80 | 7.60 | 7.25 | — |
| Fixed | 15.50 | 5.55 | 9.95 | 1 |
| Masks | 16.15 | 5.65 | 10.40 | 0 |
| Inline | 16.30 | 5.75 | 10.55 | 1 |
| Incremental | 16.80 | 7.35 | 9.45 | 0 |
| Boxed | 17.50 | 5.95 | 11.20 | 0 |

## Native OCaml

### Repair time changes

Each column subtracts the second client from the first within a rotation. Negative means a saving. The last column covers all three steps together.

| Workload | Boxed − Fixed | Inline − Boxed | Masks − Inline | Masks − Fixed | Seeds saving repair time vs Fixed (of 3) |
|---|---:|---:|---:|---:|---:|
| lazy · near | +0.21 | +0.23 | -0.27 | +0.41 | 1 |
| lazy · far | +1.52 | +0.22 | -0.36 | +1.29 | 0 |
| lazy · uses | +0.89 | -0.06 | -0.34 | +0.52 | 0 |
| plain · near | +0.05 | +0.62 | -0.37 | +0.58 | 0 |
| plain · far | +1.73 | -0.06 | -0.51 | +1.12 | 0 |
| plain · uses | +0.22 | -0.00 | -0.11 | +0.18 | 0 |

### Lazy · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 12.67 | 1.03 | 11.67 | — |
| Fixed | 12.80 | 0.97 | 11.85 | 0 |
| Incremental | 13.33 | 1.03 | 12.29 | 1 |
| Inline | 13.45 | 0.97 | 12.47 | 0 |
| Boxed | 13.63 | 0.99 | 12.61 | 0 |
| Masks | 13.66 | 0.98 | 12.68 | 0 |

### Lazy · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 25.12 | 1.22 | 23.90 | — |
| Incremental | 25.67 | 1.23 | 24.43 | 0 |
| Fixed | 26.49 | 1.17 | 25.30 | 0 |
| Masks | 27.86 | 1.23 | 26.61 | 0 |
| Inline | 28.23 | 1.26 | 26.98 | 0 |
| Boxed | 28.29 | 1.27 | 27.05 | 0 |

### Lazy · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 15.54 | 1.30 | 14.24 | — |
| Incremental | 16.05 | 1.31 | 14.74 | 0 |
| Fixed | 16.14 | 1.28 | 14.86 | 0 |
| Masks | 16.82 | 1.32 | 15.51 | 0 |
| Boxed | 17.08 | 1.36 | 15.71 | 0 |
| Inline | 17.14 | 1.33 | 15.80 | 0 |

### Plain · near

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 20.72 | 0.72 | 19.98 | — |
| Incremental | 20.82 | 0.73 | 20.09 | 1 |
| Fixed | 21.30 | 0.68 | 20.62 | 1 |
| Masks | 22.12 | 0.68 | 21.42 | 0 |
| Boxed | 22.16 | 0.68 | 21.43 | 1 |
| Inline | 22.49 | 0.69 | 21.79 | 0 |

### Plain · far

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Incremental typed | 25.73 | 0.94 | 24.80 | — |
| Incremental | 26.04 | 0.95 | 25.10 | 1 |
| Fixed | 26.09 | 0.87 | 25.20 | 0 |
| Masks | 27.31 | 0.93 | 26.44 | 0 |
| Inline | 27.86 | 0.93 | 26.94 | 0 |
| Boxed | 27.97 | 0.94 | 27.05 | 0 |

### Plain · uses

| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |
|---|---:|---:|---:|---:|
| Fixed | 5.56 | 0.84 | 4.74 | 0 |
| Incremental typed | 5.57 | 0.91 | 4.69 | — |
| Incremental | 5.75 | 0.93 | 4.86 | 0 |
| Inline | 5.82 | 0.85 | 4.98 | 0 |
| Boxed | 5.91 | 0.90 | 4.97 | 0 |
| Masks | 5.99 | 0.90 | 5.06 | 0 |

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
