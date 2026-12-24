# Single-reader leaves through batch 128

[Method and interpretation](README.md)

All times are ms across 16 rows. Lower is better. Session covers construction, first demand and 128 batches. Opening includes construction and first demand. Stable and changed cover 112 and 16 batches respectively. Each column takes a median across six rotations and then three seeds. Independent medians need not sum.

## Chrome after js_of_ocaml

### Cumulative time

| Edits per row | Width | Settled | Indexed | Compact | Direct | Bits | Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 14.950 | 15.300 | 9.850 | 8.450 | 8.500 | 10.600 |
| 1 | 32 | 17.250 | 17.950 | 11.900 | 11.000 | 10.450 | 9.500 |
| 1 | 128 | 32.150 | 32.100 | 22.550 | 22.450 | 19.400 | 15.450 |
| 1 | 512 | 114.300 | 105.700 | 78.200 | 80.250 | 67.600 | 39.800 |
| 8 | 8 | 28.450 | 30.950 | 15.850 | 12.450 | 12.350 | 13.300 |
| 8 | 32 | 34.750 | 36.450 | 20.100 | 16.900 | 17.150 | 15.450 |
| 8 | 128 | 99.800 | 108.350 | 54.050 | 49.900 | 48.850 | 35.050 |
| 8 | 512 | 130.600 | 128.550 | 82.100 | 72.500 | 68.800 | 41.450 |

### Paired session differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Compact vs Settled | Direct vs Compact | Bits vs Direct | Bits vs Indexed | Direct vs Incremental | Bits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -5.150 (3/3) | -1.700 (3/3) | +0.250 (0/3) | -7.050 (3/3) | -1.700 (3/3) | -2.100 (3/3) |
| 1 | 32 | -5.950 (3/3) | -1.000 (3/3) | -0.400 (2/3) | -7.550 (3/3) | +1.500 (0/3) | +1.150 (0/3) |
| 1 | 128 | -9.950 (3/3) | -0.800 (2/3) | -2.250 (3/3) | -12.200 (3/3) | +7.000 (0/3) | +3.800 (0/3) |
| 1 | 512 | -37.800 (3/3) | +2.850 (1/3) | -12.000 (3/3) | -36.500 (3/3) | +38.650 (0/3) | +29.650 (0/3) |
| 8 | 8 | -12.500 (3/3) | -3.100 (3/3) | +0.750 (1/3) | -18.550 (3/3) | -2.000 (3/3) | -1.000 (2/3) |
| 8 | 32 | -15.150 (3/3) | -2.600 (3/3) | +0.200 (1/3) | -20.800 (3/3) | +1.650 (0/3) | +1.150 (0/3) |
| 8 | 128 | -45.900 (3/3) | -2.700 (3/3) | -0.900 (2/3) | -56.950 (3/3) | +14.400 (0/3) | +14.200 (0/3) |
| 8 | 512 | -51.600 (3/3) | -5.700 (3/3) | -2.800 (3/3) | -63.200 (3/3) | +31.150 (0/3) | +28.750 (0/3) |

### 1 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 8.450 | 3.200 | 1.300 | 4.500 | 3.750 | 2.950 | 0.750 |
| Bits | 8.500 | 2.950 | 1.350 | 4.300 | 4.100 | 3.650 | 0.700 |
| Compact | 9.850 | 3.200 | 1.300 | 4.500 | 5.400 | 4.400 | 0.850 |
| Incremental | 10.600 | 1.500 | 3.300 | 4.800 | 5.450 | 3.450 | 1.800 |
| Settled | 14.950 | 4.350 | 1.700 | 6.050 | 8.550 | 7.450 | 1.100 |
| Indexed | 15.300 | 4.300 | 1.700 | 5.950 | 9.350 | 7.800 | 1.300 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -1.150, -1.200, -0.800.

### 1 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 9.500 | 1.850 | 4.650 | 6.550 | 3.000 | 1.950 | 1.000 |
| Bits | 10.450 | 4.600 | 2.350 | 6.900 | 3.600 | 2.800 | 0.850 |
| Direct | 11.000 | 4.600 | 2.350 | 7.200 | 3.200 | 2.700 | 0.600 |
| Compact | 11.900 | 4.900 | 2.500 | 7.650 | 4.200 | 3.550 | 0.750 |
| Settled | 17.250 | 7.600 | 2.650 | 10.300 | 7.300 | 6.300 | 1.000 |
| Indexed | 17.950 | 7.000 | 2.800 | 10.250 | 7.750 | 6.550 | 1.200 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.650, +0.700, +0.800.

### 1 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 15.450 | 3.150 | 6.250 | 9.650 | 5.800 | 2.300 | 3.400 |
| Bits | 19.400 | 9.550 | 5.250 | 15.050 | 4.350 | 2.850 | 1.450 |
| Direct | 22.450 | 10.250 | 5.300 | 16.400 | 6.100 | 4.700 | 1.300 |
| Compact | 22.550 | 10.300 | 5.600 | 15.500 | 6.950 | 5.550 | 1.400 |
| Indexed | 32.100 | 16.050 | 7.150 | 23.300 | 8.450 | 6.550 | 2.050 |
| Settled | 32.150 | 15.450 | 6.100 | 21.900 | 10.650 | 8.600 | 2.000 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -1.850, -1.000, -1.550.

### 1 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 39.800 | 13.850 | 15.100 | 28.550 | 10.400 | 2.900 | 7.900 |
| Bits | 67.600 | 39.450 | 20.550 | 59.950 | 8.300 | 4.450 | 3.850 |
| Compact | 78.200 | 40.300 | 19.350 | 59.550 | 19.050 | 14.000 | 4.750 |
| Direct | 80.250 | 41.750 | 19.000 | 60.950 | 19.050 | 14.200 | 4.650 |
| Indexed | 105.700 | 68.400 | 22.000 | 90.200 | 15.300 | 10.750 | 4.750 |
| Settled | 114.300 | 70.050 | 20.000 | 91.250 | 24.500 | 19.250 | 5.550 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -2.700, -2.150, -2.900.

### 8 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bits | 12.350 | 1.950 | 1.250 | 3.100 | 9.250 | 7.950 | 1.050 |
| Direct | 12.450 | 1.900 | 1.300 | 3.150 | 8.700 | 7.550 | 1.100 |
| Incremental | 13.300 | 1.150 | 3.100 | 4.200 | 9.250 | 7.250 | 1.550 |
| Compact | 15.850 | 1.900 | 1.200 | 3.150 | 12.100 | 10.050 | 1.550 |
| Settled | 28.450 | 2.900 | 1.800 | 4.550 | 23.900 | 21.550 | 2.600 |
| Indexed | 30.950 | 3.050 | 1.750 | 4.800 | 26.250 | 23.450 | 2.800 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -0.250, +0.050, +0.350.

### 8 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 15.450 | 1.950 | 5.150 | 7.000 | 8.600 | 7.250 | 1.250 |
| Direct | 16.900 | 4.700 | 2.500 | 7.350 | 9.550 | 8.200 | 1.250 |
| Bits | 17.150 | 4.200 | 2.400 | 6.550 | 10.250 | 8.500 | 1.400 |
| Compact | 20.100 | 5.250 | 2.600 | 7.400 | 12.100 | 10.500 | 1.450 |
| Settled | 34.750 | 7.200 | 3.550 | 10.450 | 23.550 | 20.100 | 3.100 |
| Indexed | 36.450 | 7.200 | 3.500 | 11.000 | 26.750 | 23.000 | 3.050 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +1.000, +3.250, +1.150.

### 8 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 35.050 | 6.550 | 12.100 | 19.200 | 16.450 | 11.700 | 4.350 |
| Bits | 48.850 | 20.750 | 9.450 | 30.500 | 18.800 | 14.850 | 3.900 |
| Direct | 49.900 | 20.450 | 8.750 | 29.050 | 20.400 | 16.550 | 3.550 |
| Compact | 54.050 | 19.250 | 8.700 | 28.200 | 26.800 | 21.100 | 4.800 |
| Settled | 99.800 | 30.000 | 10.500 | 39.700 | 58.700 | 49.450 | 9.300 |
| Indexed | 108.350 | 30.350 | 11.400 | 42.000 | 65.900 | 56.450 | 10.850 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +3.850, +2.850, +3.450.

### 8 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incremental | 41.450 | 10.750 | 12.350 | 23.200 | 17.750 | 11.450 | 6.600 |
| Bits | 68.800 | 31.800 | 14.150 | 47.050 | 22.400 | 17.400 | 5.100 |
| Direct | 72.500 | 31.900 | 15.300 | 47.350 | 25.450 | 19.800 | 5.100 |
| Compact | 82.100 | 31.650 | 15.000 | 48.100 | 32.050 | 25.450 | 7.200 |
| Indexed | 128.550 | 50.950 | 19.150 | 71.250 | 59.450 | 49.200 | 10.550 |
| Settled | 130.600 | 51.050 | 18.800 | 69.500 | 62.200 | 49.650 | 10.700 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +5.150, +4.200, +5.150.

## Native OCaml

### Cumulative time

| Edits per row | Width | Settled | Indexed | Compact | Direct | Bits | Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 0.570 | 0.639 | 0.345 | 0.240 | 0.248 | 0.244 |
| 1 | 32 | 0.827 | 0.797 | 0.475 | 0.406 | 0.365 | 0.487 |
| 1 | 128 | 2.524 | 2.369 | 1.221 | 1.155 | 0.887 | 1.969 |
| 1 | 512 | 20.915 | 19.311 | 12.317 | 11.887 | 10.903 | 14.425 |
| 8 | 8 | 3.588 | 3.953 | 1.835 | 0.882 | 1.010 | 0.902 |
| 8 | 32 | 3.814 | 4.227 | 2.184 | 1.214 | 1.382 | 1.323 |
| 8 | 128 | 12.783 | 13.398 | 5.747 | 2.973 | 3.317 | 3.285 |
| 8 | 512 | 19.738 | 19.345 | 10.586 | 8.753 | 8.524 | 9.878 |

### Paired session differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Compact vs Settled | Direct vs Compact | Bits vs Direct | Bits vs Indexed | Direct vs Incremental | Bits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -0.226 (3/3) | -0.093 (3/3) | +0.006 (0/3) | -0.350 (3/3) | +0.003 (1/3) | +0.001 (1/3) |
| 1 | 32 | -0.352 (3/3) | -0.076 (3/3) | -0.037 (3/3) | -0.433 (3/3) | -0.079 (3/3) | -0.121 (3/3) |
| 1 | 128 | -1.306 (3/3) | -0.069 (3/3) | -0.273 (3/3) | -1.480 (3/3) | -0.817 (3/3) | -1.086 (3/3) |
| 1 | 512 | -8.614 (3/3) | -0.275 (3/3) | -0.993 (3/3) | -8.414 (3/3) | -2.402 (3/3) | -3.038 (3/3) |
| 8 | 8 | -1.732 (3/3) | -0.962 (3/3) | +0.123 (0/3) | -2.946 (3/3) | -0.015 (3/3) | +0.102 (0/3) |
| 8 | 32 | -1.631 (3/3) | -0.971 (3/3) | +0.168 (0/3) | -2.853 (3/3) | -0.108 (3/3) | +0.058 (0/3) |
| 8 | 128 | -6.877 (3/3) | -2.707 (3/3) | +0.285 (0/3) | -10.120 (3/3) | -0.241 (3/3) | -0.002 (2/3) |
| 8 | 512 | -8.519 (3/3) | -1.696 (3/3) | -0.123 (3/3) | -10.769 (3/3) | -1.129 (3/3) | -1.165 (3/3) |

### 1 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 0.240 | 0.024 | 0.018 | 0.042 | 0.198 | 0.166 | 0.032 |
| Incremental | 0.244 | 0.042 | 0.026 | 0.069 | 0.174 | 0.127 | 0.042 |
| Bits | 0.248 | 0.025 | 0.019 | 0.044 | 0.205 | 0.172 | 0.034 |
| Compact | 0.345 | 0.024 | 0.018 | 0.042 | 0.296 | 0.253 | 0.044 |
| Settled | 0.570 | 0.041 | 0.026 | 0.067 | 0.500 | 0.430 | 0.069 |
| Indexed | 0.639 | 0.040 | 0.026 | 0.067 | 0.572 | 0.491 | 0.080 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.034, +0.063, +0.025.

### 1 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bits | 0.365 | 0.083 | 0.050 | 0.132 | 0.231 | 0.178 | 0.052 |
| Direct | 0.406 | 0.082 | 0.047 | 0.131 | 0.271 | 0.216 | 0.054 |
| Compact | 0.475 | 0.081 | 0.047 | 0.128 | 0.346 | 0.281 | 0.065 |
| Incremental | 0.487 | 0.205 | 0.074 | 0.279 | 0.197 | 0.132 | 0.066 |
| Indexed | 0.797 | 0.212 | 0.076 | 0.289 | 0.508 | 0.420 | 0.089 |
| Settled | 0.827 | 0.221 | 0.076 | 0.301 | 0.529 | 0.439 | 0.090 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.034, +0.030, +0.029.

### 1 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bits | 0.887 | 0.322 | 0.189 | 0.514 | 0.369 | 0.216 | 0.151 |
| Direct | 1.155 | 0.337 | 0.178 | 0.515 | 0.640 | 0.463 | 0.171 |
| Compact | 1.221 | 0.319 | 0.177 | 0.499 | 0.719 | 0.525 | 0.190 |
| Incremental | 1.969 | 1.310 | 0.292 | 1.614 | 0.358 | 0.164 | 0.192 |
| Indexed | 2.369 | 1.050 | 0.521 | 1.571 | 0.798 | 0.584 | 0.217 |
| Settled | 2.524 | 1.051 | 0.519 | 1.575 | 0.955 | 0.738 | 0.217 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.004, +0.007, +0.013.

### 1 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bits | 10.903 | 7.237 | 2.598 | 9.843 | 1.084 | 0.466 | 0.620 |
| Direct | 11.887 | 6.827 | 1.976 | 8.810 | 3.102 | 2.231 | 0.873 |
| Compact | 12.317 | 6.901 | 2.046 | 8.951 | 3.344 | 2.418 | 0.930 |
| Incremental | 14.425 | 7.562 | 4.626 | 12.463 | 2.026 | 0.266 | 1.742 |
| Indexed | 19.311 | 12.350 | 5.080 | 17.572 | 1.760 | 0.975 | 0.760 |
| Settled | 20.915 | 12.264 | 4.961 | 17.310 | 3.602 | 2.661 | 0.941 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -0.959, -0.991, -0.905.

### 8 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 0.882 | 0.029 | 0.018 | 0.048 | 0.834 | 0.728 | 0.106 |
| Incremental | 0.902 | 0.064 | 0.027 | 0.090 | 0.815 | 0.684 | 0.130 |
| Bits | 1.010 | 0.028 | 0.020 | 0.050 | 0.956 | 0.832 | 0.124 |
| Compact | 1.835 | 0.029 | 0.019 | 0.048 | 1.788 | 1.577 | 0.215 |
| Settled | 3.588 | 0.047 | 0.025 | 0.075 | 3.506 | 3.068 | 0.428 |
| Indexed | 3.953 | 0.051 | 0.028 | 0.077 | 3.869 | 3.396 | 0.482 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.145, +0.107, +0.147.

### 8 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 1.214 | 0.084 | 0.047 | 0.132 | 1.079 | 0.926 | 0.154 |
| Incremental | 1.323 | 0.224 | 0.074 | 0.303 | 1.028 | 0.855 | 0.172 |
| Bits | 1.382 | 0.082 | 0.050 | 0.132 | 1.248 | 1.067 | 0.176 |
| Compact | 2.184 | 0.081 | 0.047 | 0.129 | 2.049 | 1.784 | 0.264 |
| Settled | 3.814 | 0.216 | 0.079 | 0.301 | 3.515 | 3.078 | 0.438 |
| Indexed | 4.227 | 0.216 | 0.077 | 0.299 | 3.924 | 3.438 | 0.500 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.261, +0.224, +0.204.

### 8 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 2.973 | 0.464 | 0.242 | 0.716 | 2.250 | 1.844 | 0.420 |
| Incremental | 3.285 | 1.248 | 0.347 | 1.587 | 1.679 | 1.135 | 0.544 |
| Bits | 3.317 | 0.470 | 0.257 | 0.758 | 2.562 | 2.092 | 0.473 |
| Compact | 5.747 | 0.461 | 0.233 | 0.705 | 5.031 | 3.010 | 2.049 |
| Settled | 12.783 | 1.483 | 0.521 | 1.992 | 10.767 | 9.629 | 1.149 |
| Indexed | 13.398 | 1.490 | 0.534 | 2.032 | 11.411 | 9.757 | 1.667 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.879, +0.817, +0.904.

### 8 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bits | 8.524 | 4.318 | 1.440 | 5.785 | 2.803 | 2.108 | 0.689 |
| Direct | 8.753 | 4.218 | 1.367 | 5.584 | 3.124 | 2.401 | 0.724 |
| Incremental | 9.878 | 5.054 | 2.773 | 7.753 | 2.014 | 1.149 | 0.866 |
| Compact | 10.586 | 4.223 | 1.380 | 5.617 | 4.970 | 3.236 | 1.723 |
| Indexed | 19.345 | 7.600 | 3.191 | 10.774 | 8.471 | 7.319 | 1.173 |
| Settled | 19.738 | 7.660 | 2.910 | 10.577 | 9.161 | 7.832 | 1.329 |

Paired Bits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.674, +0.754, +0.842.
