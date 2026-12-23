# Wide traces through edit 128

[Interpretation and method](README.md)

Lower times are better. Each timing is in ms for 16 rows together. Stable totals 112 batches whose derived values stay equal. Changed totals the 16 other batches. Session includes opening. Each column takes a median over five rotations and then over three seeds. Independent medians need not sum. Changes subtract Fixed within each rotation. A negative difference favors the row. Wins count seeds with a strictly negative median paired session difference against Fixed.

## Chrome after js_of_ocaml

### Cumulative time

| Signals per row | Width | Fixed | Maintain | Mask | Skip | Incremental |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 10.200 | 9.800 | 8.900 | 9.400 | 5.400 |
| 1 | 32 | 21.200 | 22.000 | 20.300 | 19.400 | 8.900 |
| 1 | 128 | 42.300 | 45.000 | 40.600 | 38.900 | 16.500 |
| 1 | 512 | 122.600 | 124.400 | 112.000 | 109.100 | 30.200 |
| 8 | 8 | 26.100 | 25.800 | 25.600 | 27.500 | 9.800 |
| 8 | 32 | 28.600 | 33.600 | 30.900 | 34.600 | 12.100 |
| 8 | 128 | 83.900 | 88.700 | 86.600 | 86.300 | 29.300 |
| 8 | 512 | 168.200 | 177.400 | 169.000 | 170.300 | 42.300 |

### 1 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 5.400 | 2.900 | 2.600 | 1.700 | 0.700 | -4.400 | -3.300 | 3 |
| Mask | 8.900 | 3.400 | 5.400 | 4.400 | 1.200 | -0.200 | -0.500 | 3 |
| Skip | 9.400 | 3.800 | 5.900 | 4.600 | 1.300 | +0.600 | +0.200 | 0 |
| Maintain | 9.800 | 3.700 | 6.400 | 4.800 | 1.500 | +0.000 | +0.200 | 1 |
| Fixed | 10.200 | 3.300 | 6.500 | 5.300 | 1.200 | +0.000 | +0.000 | — |

### 1 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 8.900 | 5.800 | 2.800 | 1.800 | 1.000 | -12.800 | -7.900 | 3 |
| Skip | 19.400 | 10.000 | 9.300 | 5.900 | 3.400 | -2.100 | -0.600 | 2 |
| Mask | 20.300 | 10.500 | 10.000 | 6.100 | 3.200 | -1.000 | -0.100 | 2 |
| Fixed | 21.200 | 10.300 | 10.500 | 7.000 | 3.400 | +0.000 | +0.000 | — |
| Maintain | 22.000 | 10.700 | 10.700 | 7.500 | 3.700 | -0.400 | +0.300 | 2 |

### 1 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 16.500 | 10.500 | 5.700 | 2.200 | 3.600 | -25.900 | -12.300 | 3 |
| Skip | 38.900 | 21.700 | 14.900 | 5.800 | 8.500 | -5.300 | -4.300 | 3 |
| Mask | 40.600 | 22.400 | 18.700 | 8.400 | 9.400 | -2.900 | -0.200 | 2 |
| Fixed | 42.300 | 23.900 | 18.000 | 8.700 | 9.500 | +0.000 | +0.000 | — |
| Maintain | 45.000 | 24.000 | 20.900 | 9.900 | 10.300 | +3.200 | +3.000 | 1 |

### 1 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 30.200 | 22.100 | 9.200 | 2.300 | 7.100 | -89.000 | -40.900 | 3 |
| Skip | 109.100 | 71.300 | 36.900 | 6.900 | 30.000 | -7.500 | -12.300 | 3 |
| Mask | 112.000 | 72.100 | 39.900 | 12.400 | 28.100 | -12.100 | -8.300 | 3 |
| Fixed | 122.600 | 74.900 | 49.400 | 17.900 | 32.300 | +0.000 | +0.000 | — |
| Maintain | 124.400 | 74.800 | 49.600 | 17.600 | 31.700 | +0.700 | +1.300 | 1 |

### 8 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 9.800 | 3.100 | 6.800 | 5.600 | 1.200 | -15.500 | -14.900 | 3 |
| Mask | 25.600 | 4.000 | 21.700 | 18.900 | 2.700 | +0.200 | +0.500 | 1 |
| Maintain | 25.800 | 3.700 | 22.200 | 19.000 | 3.000 | -0.800 | +0.300 | 2 |
| Fixed | 26.100 | 3.700 | 21.900 | 18.700 | 2.200 | +0.000 | +0.000 | — |
| Skip | 27.500 | 3.900 | 23.200 | 20.400 | 2.600 | +3.100 | +2.900 | 0 |

### 8 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 12.100 | 5.700 | 6.300 | 5.400 | 0.900 | -16.300 | -14.600 | 3 |
| Fixed | 28.600 | 7.200 | 21.400 | 17.300 | 3.200 | +0.000 | +0.000 | — |
| Mask | 30.900 | 8.400 | 22.400 | 19.200 | 3.500 | +4.700 | +1.800 | 1 |
| Maintain | 33.600 | 8.400 | 23.100 | 18.600 | 4.000 | +7.100 | +4.000 | 0 |
| Skip | 34.600 | 9.300 | 25.200 | 20.600 | 4.400 | +10.000 | +4.100 | 0 |

### 8 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 29.300 | 16.300 | 11.600 | 8.700 | 3.400 | -55.800 | -38.000 | 3 |
| Fixed | 83.900 | 32.000 | 50.200 | 34.800 | 15.500 | +0.000 | +0.000 | — |
| Skip | 86.300 | 32.800 | 55.600 | 37.700 | 17.200 | +2.900 | +4.900 | 0 |
| Mask | 86.600 | 33.900 | 52.600 | 36.600 | 17.500 | +1.600 | +3.500 | 1 |
| Maintain | 88.700 | 31.900 | 57.800 | 39.100 | 18.700 | +4.600 | +5.200 | 1 |

### 8 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 42.300 | 24.900 | 17.600 | 11.100 | 6.700 | -120.400 | -72.800 | 3 |
| Fixed | 168.200 | 72.300 | 93.700 | 46.600 | 45.700 | +0.000 | +0.000 | — |
| Mask | 169.000 | 76.500 | 91.400 | 45.300 | 46.700 | +3.000 | -5.600 | 1 |
| Skip | 170.300 | 78.300 | 95.400 | 47.000 | 48.500 | +4.000 | +4.200 | 0 |
| Maintain | 177.400 | 76.300 | 95.800 | 49.500 | 51.600 | +8.700 | +7.700 | 0 |

## Native OCaml

### Cumulative time

| Signals per row | Width | Fixed | Maintain | Mask | Skip | Incremental |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 0.419 | 0.433 | 0.437 | 0.407 | 0.136 |
| 1 | 32 | 1.179 | 1.211 | 1.120 | 1.051 | 0.492 |
| 1 | 128 | 5.006 | 5.053 | 4.640 | 4.374 | 1.968 |
| 1 | 512 | 22.317 | 22.217 | 20.657 | 19.392 | 11.083 |
| 8 | 8 | 2.975 | 3.249 | 3.185 | 3.333 | 0.827 |
| 8 | 32 | 2.962 | 3.252 | 3.164 | 3.373 | 0.918 |
| 8 | 128 | 10.903 | 11.550 | 11.161 | 11.332 | 2.737 |
| 8 | 512 | 27.404 | 28.201 | 27.034 | 26.774 | 11.302 |

### 1 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.136 | 0.048 | 0.090 | 0.068 | 0.023 | -0.280 | -0.281 | 3 |
| Skip | 0.407 | 0.046 | 0.361 | 0.276 | 0.085 | -0.018 | -0.018 | 2 |
| Fixed | 0.419 | 0.046 | 0.372 | 0.288 | 0.083 | +0.000 | +0.000 | — |
| Maintain | 0.433 | 0.045 | 0.387 | 0.302 | 0.084 | +0.018 | +0.019 | 0 |
| Mask | 0.437 | 0.047 | 0.389 | 0.296 | 0.088 | +0.009 | +0.008 | 0 |

### 1 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.492 | 0.283 | 0.204 | 0.133 | 0.069 | -0.686 | -0.664 | 3 |
| Skip | 1.051 | 0.297 | 0.750 | 0.444 | 0.290 | -0.113 | -0.148 | 3 |
| Mask | 1.120 | 0.313 | 0.806 | 0.517 | 0.288 | -0.051 | -0.069 | 3 |
| Fixed | 1.179 | 0.302 | 0.877 | 0.584 | 0.293 | +0.000 | +0.000 | — |
| Maintain | 1.211 | 0.298 | 0.911 | 0.591 | 0.313 | +0.027 | +0.032 | 0 |

### 1 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 1.968 | 1.605 | 0.364 | 0.164 | 0.199 | -3.028 | -3.073 | 3 |
| Skip | 4.374 | 1.589 | 2.785 | 0.628 | 2.158 | -0.615 | -0.641 | 3 |
| Mask | 4.640 | 1.594 | 3.043 | 0.881 | 2.163 | -0.351 | -0.392 | 3 |
| Fixed | 5.006 | 1.574 | 3.430 | 1.286 | 2.156 | +0.000 | +0.000 | — |
| Maintain | 5.053 | 1.594 | 3.471 | 1.235 | 2.252 | +0.053 | +0.020 | 0 |

### 1 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 11.083 | 9.514 | 1.648 | 0.213 | 1.404 | -11.234 | -7.185 | 3 |
| Skip | 19.392 | 13.635 | 5.800 | 0.821 | 4.987 | -2.845 | -3.043 | 3 |
| Mask | 20.657 | 13.622 | 6.983 | 1.970 | 5.058 | -1.591 | -1.853 | 3 |
| Maintain | 22.217 | 13.668 | 8.621 | 3.356 | 5.227 | -0.012 | -0.190 | 2 |
| Fixed | 22.317 | 13.418 | 8.849 | 3.716 | 5.119 | +0.000 | +0.000 | — |

### 8 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.827 | 0.071 | 0.752 | 0.629 | 0.116 | -2.164 | -2.177 | 3 |
| Fixed | 2.975 | 0.055 | 2.920 | 2.512 | 0.396 | +0.000 | +0.000 | — |
| Mask | 3.185 | 0.057 | 3.128 | 2.697 | 0.417 | +0.213 | +0.215 | 0 |
| Maintain | 3.249 | 0.057 | 3.193 | 2.749 | 0.435 | +0.274 | +0.273 | 0 |
| Skip | 3.333 | 0.056 | 3.276 | 2.827 | 0.433 | +0.323 | +0.327 | 0 |

### 8 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.918 | 0.221 | 0.693 | 0.572 | 0.122 | -2.047 | -2.051 | 3 |
| Fixed | 2.962 | 0.224 | 2.745 | 2.292 | 0.463 | +0.000 | +0.000 | — |
| Mask | 3.164 | 0.227 | 2.937 | 2.454 | 0.461 | +0.183 | +0.195 | 0 |
| Maintain | 3.252 | 0.222 | 3.034 | 2.562 | 0.469 | +0.210 | +0.284 | 0 |
| Skip | 3.373 | 0.227 | 3.145 | 2.660 | 0.461 | +0.385 | +0.385 | 0 |

### 8 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 2.737 | 1.274 | 1.463 | 1.062 | 0.401 | -8.117 | -7.785 | 3 |
| Fixed | 10.903 | 1.616 | 9.259 | 7.523 | 1.750 | +0.000 | +0.000 | — |
| Mask | 11.161 | 1.661 | 9.518 | 7.698 | 1.899 | +0.484 | +0.394 | 0 |
| Skip | 11.332 | 1.633 | 9.578 | 7.628 | 1.932 | +0.348 | +0.316 | 0 |
| Maintain | 11.550 | 1.646 | 9.884 | 7.856 | 2.014 | +0.635 | +0.620 | 0 |

### 8 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 11.302 | 8.907 | 2.365 | 1.363 | 0.992 | -16.102 | -12.618 | 3 |
| Skip | 26.774 | 12.744 | 13.803 | 7.491 | 6.312 | -1.059 | -1.202 | 3 |
| Mask | 27.034 | 12.719 | 14.202 | 7.775 | 6.181 | -0.377 | -0.795 | 3 |
| Fixed | 27.404 | 12.301 | 15.065 | 8.790 | 6.234 | +0.000 | +0.000 | — |
| Maintain | 28.201 | 12.684 | 15.214 | 8.806 | 6.437 | +0.705 | +0.320 | 1 |
