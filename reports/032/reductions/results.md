# Fixed reductions through batch 128

[Interpretation and method](README.md)

Lower times are better. Each timing is in ms for 16 rows together. Stable totals 112 batches whose derived values stay equal. Changed totals the 16 other batches. Session includes opening. Each column takes a median over six rotations and then over three seeds. Independent medians need not sum. Changes subtract Fixed within each rotation. A negative difference favors the row. Wins count seeds with a strictly negative median paired session difference against Fixed.

## Chrome after js_of_ocaml

### Cumulative time

| Signals per row | Width | Fixed | Settled | Indexed | Fixed tree | Incremental | Incremental tree |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 15.450 | 14.500 | 16.000 | 18.400 | 9.650 | 9.500 |
| 1 | 32 | 17.650 | 16.100 | 16.300 | 22.050 | 8.000 | 8.200 |
| 1 | 128 | 46.050 | 38.100 | 35.850 | 51.950 | 18.000 | 16.100 |
| 1 | 512 | 106.650 | 79.200 | 70.450 | 103.600 | 28.950 | 35.400 |
| 8 | 8 | 23.400 | 22.600 | 26.600 | 31.800 | 10.050 | 10.900 |
| 8 | 32 | 37.050 | 34.150 | 36.700 | 54.500 | 15.000 | 16.000 |
| 8 | 128 | 84.950 | 72.900 | 78.000 | 131.850 | 28.150 | 30.650 |
| 8 | 512 | 147.100 | 112.900 | 115.150 | 205.250 | 37.050 | 49.200 |

### Paired comparisons

Each entry gives the median session difference in ms (first minus second) and the number of seeds where the first was faster. Negative favors the first.

| Signals | Width | Indexed vs Settled | Indexed vs Incremental | Fixed tree vs Fixed | Incremental tree vs Incremental | Fixed tree vs Incremental tree |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | +2.350 (1/3) | +5.950 (0/3) | +3.150 (0/3) | -0.950 (3/3) | +9.300 (0/3) |
| 1 | 32 | +0.450 (1/3) | +7.850 (0/3) | +3.450 (0/3) | -0.150 (2/3) | +13.600 (0/3) |
| 1 | 128 | -0.150 (2/3) | +17.550 (0/3) | +5.750 (0/3) | -1.100 (3/3) | +36.200 (0/3) |
| 1 | 512 | -7.000 (3/3) | +44.050 (0/3) | -4.550 (3/3) | +6.400 (0/3) | +66.400 (0/3) |
| 8 | 8 | +3.050 (0/3) | +16.450 (0/3) | +6.650 (0/3) | +0.600 (0/3) | +19.650 (0/3) |
| 8 | 32 | +2.350 (0/3) | +22.250 (0/3) | +16.100 (0/3) | +2.350 (0/3) | +37.650 (0/3) |
| 8 | 128 | +5.700 (0/3) | +49.350 (0/3) | +46.900 (0/3) | +2.450 (0/3) | +98.300 (0/3) |
| 8 | 512 | +1.050 (0/3) | +77.600 (0/3) | +57.750 (0/3) | +12.650 (0/3) | +155.000 (0/3) |

### 1 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental tree | 9.500 | 5.200 | 4.250 | 3.250 | 1.000 | -5.900 | -4.750 | 3 |
| Incremental | 9.650 | 4.850 | 5.000 | 3.100 | 1.600 | -5.000 | -4.300 | 3 |
| Settled | 14.500 | 5.750 | 8.300 | 7.150 | 1.050 | -1.250 | -0.800 | 2 |
| Fixed | 15.450 | 6.000 | 9.500 | 7.000 | 2.200 | +0.000 | +0.000 | — |
| Indexed | 16.000 | 5.950 | 10.150 | 8.400 | 1.400 | +0.550 | +0.500 | 1 |
| Fixed tree | 18.400 | 7.500 | 10.800 | 8.450 | 2.450 | +3.150 | +1.750 | 0 |

### 1 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 8.000 | 5.250 | 2.700 | 1.750 | 0.850 | -9.000 | -6.200 | 3 |
| Incremental tree | 8.200 | 5.850 | 2.400 | 1.750 | 0.750 | -9.600 | -6.700 | 3 |
| Settled | 16.100 | 9.200 | 6.950 | 5.900 | 0.900 | -1.850 | -2.800 | 3 |
| Indexed | 16.300 | 9.200 | 6.800 | 5.800 | 0.950 | -1.450 | -2.300 | 2 |
| Fixed | 17.650 | 8.350 | 9.050 | 5.850 | 3.200 | +0.000 | +0.000 | — |
| Fixed tree | 22.050 | 12.150 | 9.750 | 7.650 | 2.100 | +3.450 | +0.250 | 0 |

### 1 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental tree | 16.100 | 12.350 | 3.350 | 2.200 | 1.200 | -29.500 | -18.000 | 3 |
| Incremental | 18.000 | 10.850 | 6.350 | 2.750 | 3.750 | -27.850 | -15.000 | 3 |
| Indexed | 35.850 | 25.400 | 10.050 | 8.050 | 2.600 | -10.100 | -11.300 | 3 |
| Settled | 38.100 | 25.000 | 12.000 | 9.900 | 2.400 | -7.800 | -9.050 | 3 |
| Fixed | 46.050 | 24.500 | 22.250 | 10.200 | 11.200 | +0.000 | +0.000 | — |
| Fixed tree | 51.950 | 36.250 | 15.650 | 12.200 | 3.750 | +5.750 | -5.100 | 0 |

### 1 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 28.950 | 19.950 | 7.950 | 2.200 | 5.950 | -79.150 | -36.800 | 3 |
| Incremental tree | 35.400 | 31.250 | 3.450 | 2.450 | 1.300 | -74.200 | -39.800 | 3 |
| Indexed | 70.450 | 59.550 | 10.350 | 6.450 | 3.950 | -36.100 | -33.200 | 3 |
| Settled | 79.200 | 62.650 | 17.150 | 12.800 | 4.450 | -28.300 | -26.800 | 3 |
| Fixed tree | 103.600 | 86.100 | 18.200 | 13.250 | 4.750 | -4.550 | -25.450 | 3 |
| Fixed | 106.650 | 62.550 | 43.650 | 16.550 | 29.000 | +0.000 | +0.000 | — |

### 8 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 10.050 | 3.200 | 7.000 | 5.900 | 1.150 | -13.950 | -13.550 | 3 |
| Incremental tree | 10.900 | 3.050 | 7.900 | 6.150 | 1.400 | -12.800 | -12.200 | 3 |
| Settled | 22.600 | 3.700 | 18.750 | 16.700 | 2.150 | -0.900 | -0.450 | 2 |
| Fixed | 23.400 | 3.650 | 19.600 | 17.000 | 2.500 | +0.000 | +0.000 | — |
| Indexed | 26.600 | 3.800 | 22.600 | 19.250 | 2.650 | +2.350 | +2.100 | 1 |
| Fixed tree | 31.800 | 4.950 | 26.650 | 22.300 | 3.850 | +6.650 | +5.600 | 0 |

### 8 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 15.000 | 6.700 | 8.050 | 6.550 | 1.350 | -22.700 | -19.050 | 3 |
| Incremental tree | 16.000 | 7.600 | 8.500 | 6.050 | 2.300 | -19.800 | -17.750 | 3 |
| Settled | 34.150 | 11.950 | 23.100 | 20.500 | 2.600 | -3.900 | -4.300 | 2 |
| Indexed | 36.700 | 11.150 | 26.350 | 22.800 | 3.050 | +0.350 | -0.550 | 1 |
| Fixed | 37.050 | 11.050 | 26.600 | 21.750 | 5.100 | +0.000 | +0.000 | — |
| Fixed tree | 54.500 | 14.700 | 39.700 | 32.050 | 7.450 | +16.100 | +12.850 | 0 |

### 8 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 28.150 | 16.250 | 12.450 | 9.350 | 3.100 | -55.650 | -39.350 | 3 |
| Incremental tree | 30.650 | 16.800 | 13.000 | 8.700 | 4.550 | -53.550 | -38.400 | 3 |
| Settled | 72.900 | 32.400 | 39.550 | 33.750 | 6.500 | -11.550 | -9.900 | 3 |
| Indexed | 78.000 | 33.450 | 45.550 | 37.150 | 6.050 | -8.150 | -8.050 | 3 |
| Fixed | 84.950 | 34.150 | 52.850 | 36.100 | 16.900 | +0.000 | +0.000 | — |
| Fixed tree | 131.850 | 44.450 | 83.950 | 63.550 | 21.050 | +46.900 | +33.850 | 0 |

### 8 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 37.050 | 21.950 | 15.650 | 9.400 | 5.900 | -108.900 | -63.850 | 3 |
| Incremental tree | 49.200 | 34.200 | 15.250 | 9.900 | 5.150 | -98.400 | -63.900 | 3 |
| Settled | 112.900 | 65.500 | 49.600 | 40.900 | 9.050 | -34.650 | -31.150 | 3 |
| Indexed | 115.150 | 69.100 | 47.250 | 36.950 | 10.450 | -29.750 | -31.100 | 3 |
| Fixed | 147.100 | 66.150 | 78.200 | 42.250 | 38.700 | +0.000 | +0.000 | — |
| Fixed tree | 205.250 | 103.200 | 101.600 | 80.000 | 22.250 | +57.750 | +23.350 | 0 |

## Native OCaml

### Cumulative time

| Signals per row | Width | Fixed | Settled | Indexed | Fixed tree | Incremental | Incremental tree |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 0.707 | 0.549 | 0.647 | 0.974 | 0.248 | 0.255 |
| 1 | 32 | 1.044 | 0.740 | 0.709 | 1.371 | 0.411 | 0.416 |
| 1 | 128 | 4.713 | 2.479 | 2.340 | 5.742 | 2.028 | 2.054 |
| 1 | 512 | 19.727 | 14.444 | 14.083 | 22.003 | 10.688 | 11.311 |
| 8 | 8 | 3.008 | 2.791 | 3.300 | 3.764 | 0.817 | 0.873 |
| 8 | 32 | 4.172 | 3.812 | 4.253 | 7.511 | 1.355 | 1.543 |
| 8 | 128 | 10.992 | 10.153 | 10.575 | 22.866 | 2.800 | 3.236 |
| 8 | 512 | 28.761 | 24.861 | 25.485 | 50.978 | 11.749 | 14.547 |

### Paired comparisons

Each entry gives the median session difference in ms (first minus second) and the number of seeds where the first was faster. Negative favors the first.

| Signals | Width | Indexed vs Settled | Indexed vs Incremental | Fixed tree vs Fixed | Incremental tree vs Incremental | Fixed tree vs Incremental tree |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | +0.086 (0/3) | +0.390 (0/3) | +0.273 (0/3) | +0.015 (0/3) | +0.705 (0/3) |
| 1 | 32 | -0.025 (3/3) | +0.305 (0/3) | +0.330 (0/3) | +0.014 (1/3) | +0.959 (0/3) |
| 1 | 128 | -0.151 (3/3) | +0.364 (1/3) | +1.048 (0/3) | +0.036 (1/3) | +3.694 (0/3) |
| 1 | 512 | -0.935 (3/3) | +3.663 (0/3) | +2.544 (0/3) | +0.704 (0/3) | +10.685 (0/3) |
| 8 | 8 | +0.475 (0/3) | +2.486 (0/3) | +0.774 (0/3) | +0.051 (0/3) | +2.892 (0/3) |
| 8 | 32 | +0.430 (0/3) | +2.907 (0/3) | +3.372 (0/3) | +0.179 (0/3) | +5.946 (0/3) |
| 8 | 128 | +0.398 (0/3) | +7.804 (0/3) | +11.921 (0/3) | +0.416 (0/3) | +19.620 (0/3) |
| 8 | 512 | +0.568 (0/3) | +13.922 (0/3) | +21.924 (0/3) | +2.826 (0/3) | +36.429 (0/3) |

### 1 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.248 | 0.069 | 0.179 | 0.131 | 0.042 | -0.456 | -0.451 | 3 |
| Incremental tree | 0.255 | 0.074 | 0.179 | 0.127 | 0.051 | -0.448 | -0.439 | 3 |
| Settled | 0.549 | 0.069 | 0.481 | 0.412 | 0.069 | -0.155 | -0.151 | 3 |
| Indexed | 0.647 | 0.072 | 0.575 | 0.493 | 0.080 | -0.062 | -0.059 | 3 |
| Fixed | 0.707 | 0.075 | 0.635 | 0.495 | 0.141 | +0.000 | +0.000 | — |
| Fixed tree | 0.974 | 0.096 | 0.876 | 0.696 | 0.175 | +0.273 | +0.248 | 0 |

### 1 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.411 | 0.236 | 0.176 | 0.112 | 0.054 | -0.634 | -0.602 | 3 |
| Incremental tree | 0.416 | 0.261 | 0.158 | 0.109 | 0.049 | -0.627 | -0.615 | 3 |
| Indexed | 0.709 | 0.265 | 0.440 | 0.364 | 0.076 | -0.338 | -0.327 | 3 |
| Settled | 0.740 | 0.270 | 0.467 | 0.390 | 0.079 | -0.302 | -0.299 | 3 |
| Fixed | 1.044 | 0.266 | 0.774 | 0.534 | 0.232 | +0.000 | +0.000 | — |
| Fixed tree | 1.371 | 0.367 | 1.006 | 0.805 | 0.198 | +0.330 | +0.235 | 0 |

### 1 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 2.028 | 1.695 | 0.341 | 0.148 | 0.186 | -2.687 | -2.811 | 3 |
| Incremental tree | 2.054 | 1.828 | 0.232 | 0.152 | 0.075 | -2.617 | -2.939 | 3 |
| Indexed | 2.340 | 1.579 | 0.769 | 0.584 | 0.178 | -2.397 | -2.416 | 3 |
| Settled | 2.479 | 1.551 | 0.912 | 0.728 | 0.188 | -2.244 | -2.218 | 3 |
| Fixed | 4.713 | 1.550 | 3.171 | 1.316 | 1.847 | +0.000 | +0.000 | — |
| Fixed tree | 5.742 | 3.500 | 2.248 | 1.763 | 0.476 | +1.048 | -0.904 | 0 |

### 1 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 10.688 | 8.591 | 2.083 | 0.238 | 1.840 | -9.591 | -5.147 | 3 |
| Incremental tree | 11.311 | 10.009 | 1.304 | 1.129 | 0.178 | -7.922 | -5.848 | 3 |
| Indexed | 14.083 | 12.565 | 1.534 | 1.014 | 0.512 | -5.715 | -5.665 | 3 |
| Settled | 14.444 | 11.913 | 2.530 | 1.952 | 0.579 | -5.032 | -4.641 | 3 |
| Fixed | 19.727 | 12.517 | 7.184 | 3.038 | 4.137 | +0.000 | +0.000 | — |
| Fixed tree | 22.003 | 18.459 | 3.532 | 2.797 | 0.746 | +2.544 | -3.684 | 0 |

### 8 of 8 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 0.817 | 0.070 | 0.744 | 0.629 | 0.116 | -2.192 | -2.203 | 3 |
| Incremental tree | 0.873 | 0.077 | 0.796 | 0.637 | 0.160 | -2.140 | -2.159 | 3 |
| Settled | 2.791 | 0.056 | 2.736 | 2.401 | 0.338 | -0.196 | -0.205 | 3 |
| Fixed | 3.008 | 0.056 | 2.947 | 2.554 | 0.392 | +0.000 | +0.000 | — |
| Indexed | 3.300 | 0.057 | 3.240 | 2.842 | 0.394 | +0.290 | +0.286 | 0 |
| Fixed tree | 3.764 | 0.075 | 3.688 | 3.099 | 0.583 | +0.774 | +0.756 | 0 |

### 8 of 32 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 1.355 | 0.301 | 1.049 | 0.865 | 0.178 | -2.813 | -2.818 | 3 |
| Incremental tree | 1.543 | 0.334 | 1.212 | 0.865 | 0.343 | -2.629 | -2.679 | 3 |
| Settled | 3.812 | 0.305 | 3.506 | 3.071 | 0.434 | -0.374 | -0.406 | 3 |
| Fixed | 4.172 | 0.290 | 3.881 | 3.208 | 0.649 | +0.000 | +0.000 | — |
| Indexed | 4.253 | 0.298 | 3.946 | 3.453 | 0.498 | +0.078 | +0.084 | 0 |
| Fixed tree | 7.511 | 0.403 | 7.109 | 5.322 | 1.788 | +3.372 | +3.264 | 0 |

### 8 of 128 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 2.800 | 1.287 | 1.494 | 1.085 | 0.416 | -8.208 | -7.842 | 3 |
| Incremental tree | 3.236 | 1.562 | 1.652 | 1.117 | 0.534 | -7.792 | -7.713 | 3 |
| Settled | 10.153 | 1.652 | 8.497 | 7.689 | 0.832 | -0.873 | -0.876 | 3 |
| Indexed | 10.575 | 1.685 | 8.932 | 7.801 | 1.122 | -0.363 | -0.383 | 3 |
| Fixed | 10.992 | 1.637 | 9.351 | 7.577 | 1.772 | +0.000 | +0.000 | — |
| Fixed tree | 22.866 | 3.987 | 18.890 | 14.358 | 4.543 | +11.921 | +9.588 | 0 |

### 8 of 512 positions signaled per row

| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 11.749 | 8.686 | 3.079 | 1.444 | 1.619 | -16.930 | -13.339 | 3 |
| Incremental tree | 14.547 | 10.020 | 4.457 | 3.290 | 1.165 | -14.454 | -11.928 | 3 |
| Settled | 24.861 | 12.230 | 12.569 | 10.508 | 2.018 | -3.900 | -3.953 | 3 |
| Indexed | 25.485 | 12.980 | 12.451 | 10.540 | 1.941 | -3.086 | -3.957 | 3 |
| Fixed | 28.761 | 12.338 | 16.433 | 10.402 | 5.985 | +0.000 | +0.000 | — |
| Fixed tree | 50.978 | 19.776 | 30.846 | 23.623 | 7.223 | +21.924 | +14.466 | 0 |
