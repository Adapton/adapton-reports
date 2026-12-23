# Repair measurements

[Study design and interpretation](README.md)

Times are ms. Each metric takes the median across six rotations per seed, then across three seeds. Session includes opening. Repair excludes opening. Each difference is computed within a rotation before taking medians. A negative difference means less repair time than stock Adapton.

## Chrome after js_of_ocaml

### Uninstrumented clients

#### Lazy · near

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 33.35 | 27.75 | 0.00 |
| Version | 29.35 | 23.50 | -5.10 |
| Side | 33.50 | 27.60 | 0.30 |
| Both | 28.45 | 23.75 | -4.30 |
| Incremental | 27.50 | 20.65 | -6.70 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Lazy · far

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 48.45 | 42.10 | 0.00 |
| Version | 43.70 | 37.75 | -4.00 |
| Side | 46.55 | 41.10 | -0.50 |
| Both | 40.65 | 35.35 | -4.50 |
| Incremental | 39.25 | 31.75 | -9.05 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Lazy · uses

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 34.15 | 27.65 | 0.00 |
| Version | 30.25 | 24.35 | -3.90 |
| Side | 31.10 | 26.30 | -0.65 |
| Both | 29.55 | 23.50 | -3.05 |
| Incremental | 27.10 | 19.20 | -8.10 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Plain · near

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 51.40 | 46.25 | 0.00 |
| Version | 50.00 | 44.35 | -2.20 |
| Side | 52.10 | 47.00 | 0.25 |
| Both | 45.85 | 40.85 | -5.50 |
| Incremental | 46.05 | 38.75 | -8.25 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Plain · far

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 42.00 | 38.25 | 0.00 |
| Version | 40.90 | 36.80 | -2.10 |
| Side | 42.65 | 38.50 | -0.35 |
| Both | 39.95 | 35.50 | -1.65 |
| Incremental | 36.80 | 31.40 | -7.15 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Plain · uses

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 14.45 | 11.15 | 0.00 |
| Version | 11.95 | 8.20 | -3.10 |
| Side | 14.75 | 11.20 | 0.30 |
| Both | 11.45 | 7.80 | -3.30 |
| Incremental | 11.00 | 6.15 | -4.10 |

Version reduced median paired repair time on 3 of 3 seeds.

### Instrumented Adapton repairs

Exclusive clock readings include probe costs. Compare the timed build with stock to gauge perturbation. Columns have independent medians.

| Trace | Stock | Timed | Editor | Graph | Input equality | Env equality | Signal | Poke | Put | Finish | Checker |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lazy · near | 27.75 | 31.00 | 2.50 | 4.20 | 4.05 | 4.70 | 1.60 | 0.60 | 1.25 | 0.95 | 11.75 |
| lazy · far | 42.10 | 48.05 | 3.10 | 5.90 | 4.50 | 4.45 | 3.05 | 1.50 | 1.80 | 1.40 | 23.15 |
| lazy · uses | 27.65 | 32.70 | 2.85 | 4.00 | 4.90 | 2.30 | 2.05 | 1.00 | 1.10 | 0.95 | 12.85 |
| plain · near | 46.25 | 55.25 | 1.25 | 8.50 | 3.75 | 3.10 | 3.25 | 0.20 | 2.95 | 1.80 | 30.20 |
| plain · far | 38.25 | 45.55 | 1.25 | 6.60 | 3.45 | 2.15 | 2.35 | 0.20 | 2.40 | 1.45 | 25.90 |
| plain · uses | 11.15 | 11.35 | 0.90 | 1.65 | 3.45 | 1.15 | 0.60 | 0.25 | 0.20 | 0.20 | 3.15 |

## Native OCaml

### Uninstrumented clients

#### Lazy · near

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 16.14 | 14.96 | 0.00 |
| Version | 15.89 | 14.75 | -0.83 |
| Side | 16.45 | 15.30 | 0.10 |
| Both | 15.35 | 14.23 | -0.71 |
| Incremental | 15.11 | 13.88 | -1.14 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Lazy · far

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 28.12 | 26.91 | 0.00 |
| Version | 27.54 | 26.37 | -0.39 |
| Side | 28.15 | 26.98 | 0.14 |
| Both | 27.01 | 25.84 | -1.31 |
| Incremental | 26.17 | 24.94 | -1.81 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Lazy · uses

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 16.64 | 15.37 | 0.00 |
| Version | 16.24 | 14.98 | -0.39 |
| Side | 16.85 | 15.61 | 0.32 |
| Both | 15.90 | 14.65 | -0.70 |
| Incremental | 15.67 | 14.36 | -0.89 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Plain · near

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 28.82 | 27.97 | 0.00 |
| Version | 28.54 | 27.69 | -0.55 |
| Side | 29.00 | 28.15 | -0.18 |
| Both | 27.29 | 26.47 | -1.61 |
| Incremental | 27.05 | 26.15 | -1.76 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Plain · far

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 21.68 | 21.03 | 0.00 |
| Version | 21.24 | 20.59 | -0.56 |
| Side | 23.74 | 23.00 | 1.94 |
| Both | 20.73 | 20.08 | -0.93 |
| Incremental | 19.93 | 19.27 | -1.62 |

Version reduced median paired repair time on 3 of 3 seeds.

#### Plain · uses

| Client | Session | Repair | Repair difference |
|---|---:|---:|---:|
| Adapton | 4.52 | 3.85 | 0.00 |
| Version | 4.30 | 3.63 | -0.29 |
| Side | 4.60 | 3.94 | 0.01 |
| Both | 4.22 | 3.52 | -0.30 |
| Incremental | 4.20 | 3.49 | -0.41 |

Version reduced median paired repair time on 3 of 3 seeds.

### Instrumented Adapton repairs

Exclusive clock readings include probe costs. Compare the timed build with stock to gauge perturbation. Columns have independent medians.

| Trace | Stock | Timed | Editor | Graph | Input equality | Env equality | Signal | Poke | Put | Finish | Checker |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lazy · near | 14.96 | 16.06 | 1.15 | 0.56 | 0.54 | 0.75 | 0.19 | 0.08 | 0.21 | 0.12 | 12.09 |
| lazy · far | 26.91 | 28.79 | 1.15 | 1.14 | 0.67 | 0.81 | 0.54 | 0.25 | 0.47 | 0.26 | 23.64 |
| lazy · uses | 15.37 | 16.48 | 1.23 | 0.56 | 0.56 | 0.33 | 0.28 | 0.14 | 0.22 | 0.12 | 13.05 |
| plain · near | 27.97 | 30.11 | 0.97 | 1.41 | 0.62 | 0.48 | 0.55 | 0.03 | 0.69 | 0.31 | 25.44 |
| plain · far | 21.03 | 23.67 | 0.65 | 1.15 | 0.47 | 0.45 | 0.47 | 0.03 | 0.64 | 0.25 | 19.41 |
| plain · uses | 3.85 | 3.98 | 0.81 | 0.11 | 0.33 | 0.13 | 0.03 | 0.02 | 0.02 | 0.01 | 2.63 |

## Calls across 128 edits

Counts match across rotations and targets for each seed. Physical hits skip structural comparison.

| Trace | Input equality | Env equality | Signal | Poke | Put | Finish | Checker | Physical hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lazy · near | 1,716 | 2,041 | 1,087 | 572 | 1,049 | 1,049 | 1,049 | 1,732 |
| lazy · far | 5,412 | 4,161 | 3,400 | 1,804 | 2,153 | 2,153 | 2,153 | 3,638 |
| lazy · uses | 2,961 | 1,730 | 1,730 | 987 | 987 | 987 | 987 | 2,034 |
| plain · near | 456 | 6,506 | 2,302 | 152 | 2,270 | 2,270 | 2,270 | 4,116 |
| plain · far | 480 | 6,514 | 2,310 | 160 | 2,278 | 2,278 | 2,278 | 4,212 |
| plain · uses | 480 | 160 | 160 | 160 | 160 | 160 | 160 | 764 |
