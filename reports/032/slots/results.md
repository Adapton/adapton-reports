# Private slots through batch 128

[Method and interpretation](README.md)

All times are ms across 16 rows. Lower is better. Session covers construction, first demand and 128 batches. Opening includes construction and first demand. Stable and changed cover 112 and 16 batches respectively. Each column takes a median across six rotations and then three seeds. Independent medians need not sum.

## Chrome after js_of_ocaml

### Cumulative time

| Edits per row | Width | Direct | Bits | Labelled | Slots | SlotBits | Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 5.900 | 5.750 | 5.600 | 5.100 | 4.750 | 6.050 |
| 1 | 32 | 14.350 | 14.900 | 13.700 | 8.600 | 9.650 | 12.650 |
| 1 | 128 | 23.350 | 21.550 | 20.500 | 12.450 | 11.700 | 16.000 |
| 1 | 512 | 53.000 | 46.400 | 38.100 | 25.950 | 19.950 | 28.550 |
| 8 | 8 | 7.650 | 8.900 | 8.650 | 6.950 | 8.350 | 8.350 |
| 8 | 32 | 22.850 | 23.200 | 22.950 | 17.050 | 19.150 | 21.300 |
| 8 | 128 | 26.700 | 25.900 | 26.100 | 18.850 | 18.900 | 19.900 |
| 8 | 512 | 75.100 | 69.300 | 60.800 | 39.300 | 36.100 | 42.450 |

### Paired session differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Slots vs Direct | SlotBits vs Bits | Labelled vs Bits | SlotBits vs Labelled | Slots vs Incremental | SlotBits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -0.800 (2/3) | -1.050 (3/3) | +0.100 (1/3) | -0.800 (3/3) | -1.000 (2/3) | -1.300 (3/3) |
| 1 | 32 | -5.450 (3/3) | -4.850 (3/3) | -0.900 (3/3) | -4.100 (3/3) | -4.050 (3/3) | -3.550 (3/3) |
| 1 | 128 | -11.500 (3/3) | -9.450 (3/3) | -0.450 (2/3) | -8.600 (3/3) | -3.550 (3/3) | -3.850 (3/3) |
| 1 | 512 | -25.900 (3/3) | -27.550 (3/3) | -9.600 (3/3) | -19.400 (3/3) | -2.400 (3/3) | -8.550 (3/3) |
| 8 | 8 | -0.600 (3/3) | -0.350 (2/3) | +0.000 (1/3) | -0.050 (2/3) | -1.900 (3/3) | -0.400 (2/3) |
| 8 | 32 | -6.550 (3/3) | -5.200 (3/3) | -1.900 (2/3) | -3.700 (3/3) | -3.600 (3/3) | -1.950 (3/3) |
| 8 | 128 | -8.300 (3/3) | -6.900 (3/3) | -1.000 (2/3) | -7.700 (3/3) | -1.600 (2/3) | -0.900 (2/3) |
| 8 | 512 | -36.650 (3/3) | -31.900 (3/3) | -7.100 (3/3) | -23.600 (3/3) | -2.150 (2/3) | -6.000 (3/3) |

### Paired construction differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Slots vs Direct | SlotBits vs Bits | Labelled vs Bits | SlotBits vs Labelled | Slots vs Incremental | SlotBits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -1.300 (3/3) | -1.150 (3/3) | +0.100 (0/3) | -1.150 (3/3) | +0.000 (1/3) | -0.150 (3/3) |
| 1 | 32 | -4.550 (3/3) | -4.950 (3/3) | -0.900 (3/3) | -3.900 (3/3) | -1.000 (3/3) | -1.100 (3/3) |
| 1 | 128 | -9.650 (3/3) | -9.450 (3/3) | -0.900 (3/3) | -8.250 (3/3) | -1.500 (3/3) | -1.200 (3/3) |
| 1 | 512 | -24.000 (3/3) | -24.450 (3/3) | -6.800 (3/3) | -17.900 (3/3) | -6.050 (3/3) | -5.600 (3/3) |
| 8 | 8 | -0.650 (3/3) | -0.600 (3/3) | +0.050 (1/3) | -0.600 (3/3) | -0.100 (3/3) | -0.050 (3/3) |
| 8 | 32 | -5.350 (3/3) | -4.650 (3/3) | -0.600 (3/3) | -4.000 (3/3) | -1.050 (3/3) | -1.050 (3/3) |
| 8 | 128 | -10.400 (3/3) | -9.300 (3/3) | -0.850 (3/3) | -9.100 (3/3) | -2.100 (3/3) | -2.100 (3/3) |
| 8 | 512 | -31.800 (3/3) | -31.050 (3/3) | -7.750 (3/3) | -24.150 (3/3) | -6.550 (3/3) | -7.350 (3/3) |

### Paired repair differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Slots vs Direct | SlotBits vs Bits | Labelled vs Bits | SlotBits vs Labelled | Slots vs Incremental | SlotBits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | +0.550 (0/3) | +0.250 (1/3) | -0.050 (2/3) | +0.200 (0/3) | +0.600 (0/3) | +0.150 (0/3) |
| 1 | 32 | -0.350 (2/3) | -0.050 (2/3) | +0.400 (1/3) | -0.400 (2/3) | +0.500 (0/3) | +0.750 (0/3) |
| 1 | 128 | +0.050 (1/3) | -0.400 (2/3) | +0.100 (0/3) | -0.600 (2/3) | +0.200 (1/3) | -1.350 (3/3) |
| 1 | 512 | -0.600 (3/3) | -1.100 (3/3) | +0.300 (0/3) | -1.550 (3/3) | +5.200 (0/3) | -1.850 (3/3) |
| 8 | 8 | +0.100 (1/3) | +0.350 (0/3) | -0.200 (2/3) | +0.250 (0/3) | -0.600 (3/3) | +0.750 (0/3) |
| 8 | 32 | -1.000 (3/3) | +0.450 (1/3) | +0.050 (1/3) | +1.050 (1/3) | -1.050 (2/3) | +2.300 (0/3) |
| 8 | 128 | +0.900 (0/3) | +1.800 (0/3) | -0.550 (2/3) | +0.450 (0/3) | +2.600 (0/3) | +2.300 (0/3) |
| 8 | 512 | -0.200 (2/3) | -1.500 (3/3) | -1.100 (3/3) | -0.650 (2/3) | +5.850 (0/3) | +1.950 (0/3) |

### 1 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 4.750 | 0.900 | 1.000 | 1.800 | 3.050 | 2.750 | 0.450 |
| Slots | 5.100 | 0.900 | 1.000 | 2.050 | 3.200 | 2.700 | 0.550 |
| Labelled | 5.600 | 2.050 | 1.000 | 2.950 | 2.700 | 2.250 | 0.450 |
| Bits | 5.750 | 2.050 | 0.850 | 3.000 | 2.750 | 2.150 | 0.450 |
| Direct | 5.900 | 2.350 | 0.950 | 3.200 | 2.650 | 2.100 | 0.400 |
| Incremental | 6.050 | 1.050 | 2.150 | 3.300 | 2.800 | 1.850 | 0.900 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.200, +0.150, +0.000.

### 1 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 8.600 | 1.500 | 2.700 | 4.150 | 4.350 | 3.750 | 0.650 |
| SlotBits | 9.650 | 1.500 | 3.100 | 4.550 | 4.950 | 3.550 | 1.100 |
| Incremental | 12.650 | 2.600 | 5.750 | 8.750 | 3.850 | 2.600 | 1.300 |
| Labelled | 13.700 | 5.400 | 3.050 | 8.550 | 5.050 | 3.700 | 1.150 |
| Direct | 14.350 | 6.200 | 3.050 | 9.650 | 5.000 | 4.000 | 0.950 |
| Bits | 14.900 | 6.500 | 2.950 | 9.250 | 4.900 | 3.450 | 1.100 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +1.050, +0.700, +0.750.

### 1 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 11.700 | 1.850 | 5.150 | 7.050 | 4.650 | 2.800 | 1.700 |
| Slots | 12.450 | 1.600 | 4.650 | 6.250 | 5.900 | 4.450 | 1.400 |
| Incremental | 16.000 | 3.050 | 6.650 | 9.950 | 5.750 | 2.300 | 3.350 |
| Labelled | 20.500 | 10.200 | 4.950 | 15.050 | 5.350 | 3.400 | 2.100 |
| Bits | 21.550 | 11.450 | 5.250 | 16.750 | 5.100 | 3.150 | 1.600 |
| Direct | 23.350 | 11.100 | 5.500 | 16.500 | 6.400 | 4.950 | 1.450 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -0.950, -1.750, -1.350.

### 1 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 19.950 | 3.900 | 9.750 | 13.750 | 5.700 | 3.150 | 2.600 |
| Slots | 25.950 | 3.500 | 9.850 | 13.600 | 12.850 | 8.300 | 3.350 |
| Incremental | 28.550 | 9.550 | 11.000 | 20.400 | 7.600 | 2.050 | 5.550 |
| Labelled | 38.100 | 21.750 | 9.850 | 31.450 | 6.950 | 3.650 | 3.500 |
| Bits | 46.400 | 27.700 | 12.350 | 39.950 | 6.650 | 3.150 | 3.200 |
| Direct | 53.000 | 27.400 | 11.450 | 39.900 | 13.350 | 9.750 | 3.700 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -1.850, -1.850, -1.300.

### 8 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 6.950 | 0.700 | 0.750 | 1.500 | 5.500 | 4.750 | 0.550 |
| Direct | 7.650 | 1.350 | 0.850 | 2.250 | 5.400 | 4.800 | 0.700 |
| SlotBits | 8.350 | 0.750 | 0.900 | 1.700 | 6.850 | 6.050 | 0.750 |
| Incremental | 8.350 | 0.850 | 2.050 | 2.900 | 5.650 | 4.550 | 1.150 |
| Labelled | 8.650 | 1.300 | 0.900 | 2.200 | 6.250 | 5.600 | 0.700 |
| Bits | 8.900 | 1.400 | 0.800 | 2.200 | 6.600 | 5.650 | 0.800 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.350, +1.250, +0.750.

### 8 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 17.050 | 1.500 | 3.500 | 5.100 | 11.100 | 9.700 | 1.250 |
| SlotBits | 19.150 | 1.550 | 3.200 | 4.800 | 14.300 | 12.000 | 1.850 |
| Incremental | 21.300 | 2.550 | 7.100 | 9.750 | 11.300 | 9.150 | 2.150 |
| Direct | 22.850 | 6.700 | 3.300 | 9.950 | 12.600 | 10.850 | 1.700 |
| Labelled | 22.950 | 5.500 | 3.350 | 8.800 | 12.800 | 11.100 | 1.650 |
| Bits | 23.200 | 6.200 | 3.700 | 9.500 | 13.600 | 12.050 | 1.500 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +3.600, +2.300, +2.100.

### 8 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 18.850 | 1.500 | 5.650 | 7.200 | 10.950 | 9.300 | 1.750 |
| SlotBits | 18.900 | 1.500 | 5.500 | 6.950 | 11.400 | 8.800 | 1.900 |
| Incremental | 19.900 | 3.500 | 7.250 | 10.450 | 8.900 | 6.450 | 2.350 |
| Bits | 25.900 | 11.050 | 4.950 | 16.550 | 9.650 | 8.000 | 1.750 |
| Labelled | 26.100 | 10.600 | 4.850 | 15.600 | 10.250 | 8.350 | 1.900 |
| Direct | 26.700 | 11.850 | 4.450 | 15.900 | 10.050 | 8.450 | 1.700 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +2.300, +2.000, +3.500.

### 8 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 36.100 | 4.800 | 12.800 | 17.900 | 18.000 | 12.950 | 4.850 |
| Slots | 39.300 | 4.950 | 12.950 | 18.100 | 22.000 | 17.050 | 5.250 |
| Incremental | 42.450 | 11.550 | 14.200 | 26.600 | 15.400 | 9.150 | 6.550 |
| Labelled | 60.800 | 29.200 | 13.650 | 42.600 | 17.900 | 12.950 | 5.200 |
| Bits | 69.300 | 36.800 | 13.150 | 49.350 | 19.250 | 13.250 | 5.550 |
| Direct | 75.100 | 37.050 | 16.000 | 51.250 | 23.000 | 17.300 | 5.050 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +3.000, +0.650, +1.950.

## Native OCaml

### Cumulative time

| Edits per row | Width | Direct | Bits | Labelled | Slots | SlotBits | Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 0.178 | 0.176 | 0.170 | 0.155 | 0.158 | 0.164 |
| 1 | 32 | 0.507 | 0.472 | 0.455 | 0.451 | 0.398 | 0.592 |
| 1 | 128 | 1.061 | 0.834 | 0.766 | 0.780 | 0.571 | 1.985 |
| 1 | 512 | 7.840 | 7.584 | 6.093 | 4.936 | 4.096 | 10.269 |
| 8 | 8 | 0.641 | 0.722 | 0.734 | 0.611 | 0.698 | 0.663 |
| 8 | 32 | 1.542 | 1.788 | 1.778 | 1.444 | 1.661 | 1.709 |
| 8 | 128 | 1.865 | 1.968 | 1.899 | 1.499 | 1.612 | 1.994 |
| 8 | 512 | 11.623 | 11.079 | 10.277 | 8.056 | 8.711 | 12.473 |

### Paired session differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Slots vs Direct | SlotBits vs Bits | Labelled vs Bits | SlotBits vs Labelled | Slots vs Incremental | SlotBits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -0.021 (3/3) | -0.018 (3/3) | -0.009 (3/3) | -0.011 (3/3) | -0.005 (2/3) | +0.000 (1/3) |
| 1 | 32 | -0.070 (3/3) | -0.063 (3/3) | -0.021 (3/3) | -0.058 (3/3) | -0.154 (3/3) | -0.200 (3/3) |
| 1 | 128 | -0.276 (3/3) | -0.262 (3/3) | -0.077 (3/3) | -0.194 (3/3) | -1.208 (3/3) | -1.413 (3/3) |
| 1 | 512 | -2.962 (3/3) | -3.583 (3/3) | -1.550 (3/3) | -2.093 (3/3) | -5.199 (3/3) | -6.237 (3/3) |
| 8 | 8 | -0.043 (3/3) | -0.029 (3/3) | +0.013 (0/3) | -0.043 (3/3) | -0.050 (3/3) | +0.036 (0/3) |
| 8 | 32 | -0.110 (3/3) | -0.101 (3/3) | -0.018 (2/3) | -0.118 (3/3) | -0.238 (3/3) | -0.026 (2/3) |
| 8 | 128 | -0.305 (3/3) | -0.383 (3/3) | -0.091 (3/3) | -0.284 (3/3) | -0.416 (3/3) | -0.306 (3/3) |
| 8 | 512 | -3.380 (3/3) | -2.538 (3/3) | -0.911 (3/3) | -1.698 (3/3) | -4.321 (3/3) | -3.801 (3/3) |

### Paired construction differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Slots vs Direct | SlotBits vs Bits | Labelled vs Bits | SlotBits vs Labelled | Slots vs Incremental | SlotBits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -0.016 (3/3) | -0.015 (3/3) | -0.005 (3/3) | -0.011 (3/3) | -0.025 (3/3) | -0.025 (3/3) |
| 1 | 32 | -0.066 (3/3) | -0.067 (3/3) | -0.022 (3/3) | -0.045 (3/3) | -0.211 (3/3) | -0.212 (3/3) |
| 1 | 128 | -0.255 (3/3) | -0.256 (3/3) | -0.070 (3/3) | -0.190 (3/3) | -1.258 (3/3) | -1.247 (3/3) |
| 1 | 512 | -4.514 (3/3) | -4.872 (3/3) | -2.989 (3/3) | -1.925 (3/3) | -4.740 (3/3) | -4.729 (3/3) |
| 8 | 8 | -0.016 (3/3) | -0.016 (3/3) | -0.005 (3/3) | -0.011 (3/3) | -0.035 (3/3) | -0.035 (3/3) |
| 8 | 32 | -0.066 (3/3) | -0.067 (3/3) | -0.022 (3/3) | -0.046 (3/3) | -0.229 (3/3) | -0.229 (3/3) |
| 8 | 128 | -0.249 (3/3) | -0.245 (3/3) | -0.073 (3/3) | -0.168 (3/3) | -0.552 (3/3) | -0.572 (3/3) |
| 8 | 512 | -4.840 (3/3) | -4.895 (3/3) | -2.857 (3/3) | -1.983 (3/3) | -5.489 (3/3) | -5.442 (3/3) |

### Paired repair differences

Subtract the second client within each rotation. Negative favors the first. Parentheses count seeds with a strictly negative median difference.

| Edits | Width | Slots vs Direct | SlotBits vs Bits | Labelled vs Bits | SlotBits vs Labelled | Slots vs Incremental | SlotBits vs Incremental |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | -0.004 (2/3) | -0.002 (2/3) | -0.004 (2/3) | +0.001 (1/3) | +0.026 (0/3) | +0.030 (0/3) |
| 1 | 32 | -0.005 (2/3) | +0.004 (1/3) | +0.006 (0/3) | -0.007 (2/3) | +0.094 (0/3) | +0.044 (0/3) |
| 1 | 128 | -0.022 (3/3) | -0.003 (3/3) | -0.001 (2/3) | -0.007 (2/3) | +0.198 (0/3) | -0.033 (3/3) |
| 1 | 512 | +0.044 (0/3) | +0.016 (1/3) | +1.181 (0/3) | -1.194 (3/3) | -0.166 (3/3) | -1.172 (3/3) |
| 8 | 8 | -0.011 (2/3) | -0.013 (2/3) | +0.018 (0/3) | -0.032 (3/3) | -0.006 (3/3) | +0.083 (0/3) |
| 8 | 32 | -0.070 (3/3) | -0.033 (2/3) | +0.004 (1/3) | -0.073 (3/3) | +0.003 (1/3) | +0.242 (0/3) |
| 8 | 128 | -0.050 (3/3) | -0.129 (3/3) | -0.018 (3/3) | -0.117 (3/3) | +0.234 (0/3) | +0.331 (0/3) |
| 8 | 512 | -0.123 (3/3) | +0.957 (0/3) | +1.651 (0/3) | -0.830 (3/3) | +1.486 (0/3) | +1.932 (0/3) |

### 1 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 0.155 | 0.007 | 0.013 | 0.021 | 0.135 | 0.115 | 0.021 |
| SlotBits | 0.158 | 0.008 | 0.013 | 0.021 | 0.137 | 0.116 | 0.021 |
| Incremental | 0.164 | 0.033 | 0.019 | 0.051 | 0.106 | 0.080 | 0.027 |
| Labelled | 0.170 | 0.019 | 0.014 | 0.033 | 0.138 | 0.116 | 0.022 |
| Bits | 0.176 | 0.024 | 0.014 | 0.037 | 0.138 | 0.117 | 0.021 |
| Direct | 0.178 | 0.024 | 0.013 | 0.036 | 0.142 | 0.119 | 0.022 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.039, +0.028, +0.030.

### 1 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 0.398 | 0.032 | 0.063 | 0.095 | 0.302 | 0.234 | 0.068 |
| Slots | 0.451 | 0.032 | 0.059 | 0.091 | 0.347 | 0.278 | 0.070 |
| Labelled | 0.455 | 0.077 | 0.060 | 0.137 | 0.316 | 0.235 | 0.071 |
| Bits | 0.472 | 0.099 | 0.065 | 0.164 | 0.298 | 0.231 | 0.069 |
| Direct | 0.507 | 0.099 | 0.057 | 0.155 | 0.354 | 0.281 | 0.071 |
| Incremental | 0.592 | 0.244 | 0.091 | 0.334 | 0.252 | 0.172 | 0.077 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.047, +0.044, +0.043.

### 1 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 0.571 | 0.087 | 0.162 | 0.250 | 0.310 | 0.193 | 0.113 |
| Labelled | 0.766 | 0.280 | 0.164 | 0.449 | 0.308 | 0.193 | 0.117 |
| Slots | 0.780 | 0.080 | 0.150 | 0.231 | 0.548 | 0.398 | 0.136 |
| Bits | 0.834 | 0.343 | 0.169 | 0.518 | 0.307 | 0.196 | 0.113 |
| Direct | 1.061 | 0.335 | 0.151 | 0.486 | 0.571 | 0.426 | 0.139 |
| Incremental | 1.985 | 1.340 | 0.285 | 1.639 | 0.347 | 0.154 | 0.196 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -0.048, -0.016, -0.033.

### 1 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| SlotBits | 4.096 | 0.261 | 2.921 | 3.182 | 0.907 | 0.513 | 0.400 |
| Slots | 4.936 | 0.251 | 2.795 | 3.058 | 1.875 | 1.393 | 0.497 |
| Labelled | 6.093 | 2.188 | 1.818 | 4.006 | 2.067 | 1.609 | 0.446 |
| Bits | 7.584 | 5.119 | 1.573 | 6.691 | 0.873 | 0.504 | 0.368 |
| Direct | 7.840 | 4.761 | 1.236 | 6.021 | 1.821 | 1.339 | 0.487 |
| Incremental | 10.269 | 4.992 | 3.253 | 8.158 | 2.064 | 0.251 | 1.813 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are -1.172, -1.188, -1.167.

### 8 of 8 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 0.611 | 0.008 | 0.013 | 0.021 | 0.588 | 0.512 | 0.077 |
| Direct | 0.641 | 0.025 | 0.014 | 0.038 | 0.604 | 0.519 | 0.077 |
| Incremental | 0.663 | 0.044 | 0.021 | 0.065 | 0.597 | 0.502 | 0.093 |
| SlotBits | 0.698 | 0.008 | 0.014 | 0.022 | 0.675 | 0.590 | 0.088 |
| Bits | 0.722 | 0.025 | 0.015 | 0.039 | 0.683 | 0.596 | 0.088 |
| Labelled | 0.734 | 0.019 | 0.014 | 0.033 | 0.701 | 0.611 | 0.091 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.083, +0.071, +0.084.

### 8 of 32 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 1.444 | 0.032 | 0.059 | 0.091 | 1.335 | 1.143 | 0.192 |
| Direct | 1.542 | 0.098 | 0.057 | 0.157 | 1.387 | 1.190 | 0.203 |
| SlotBits | 1.661 | 0.033 | 0.061 | 0.094 | 1.567 | 1.347 | 0.235 |
| Incremental | 1.709 | 0.261 | 0.093 | 0.355 | 1.343 | 1.105 | 0.227 |
| Labelled | 1.778 | 0.079 | 0.060 | 0.139 | 1.641 | 1.398 | 0.241 |
| Bits | 1.788 | 0.100 | 0.064 | 0.164 | 1.625 | 1.385 | 0.240 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.278, +0.242, +0.238.

### 8 of 128 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 1.499 | 0.078 | 0.147 | 0.224 | 1.260 | 1.044 | 0.228 |
| SlotBits | 1.612 | 0.076 | 0.146 | 0.221 | 1.399 | 1.167 | 0.247 |
| Direct | 1.865 | 0.325 | 0.142 | 0.467 | 1.411 | 1.171 | 0.242 |
| Labelled | 1.899 | 0.242 | 0.152 | 0.395 | 1.504 | 1.251 | 0.254 |
| Bits | 1.968 | 0.318 | 0.161 | 0.472 | 1.520 | 1.270 | 0.258 |
| Incremental | 1.994 | 0.650 | 0.240 | 0.893 | 1.087 | 0.777 | 0.295 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +0.423, +0.331, +0.327.

### 8 of 512 positions edited per row

| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots | 8.056 | 0.309 | 3.223 | 3.525 | 4.537 | 3.588 | 0.952 |
| SlotBits | 8.711 | 0.317 | 3.349 | 3.666 | 5.050 | 3.243 | 1.782 |
| Labelled | 10.277 | 2.304 | 2.139 | 4.475 | 5.752 | 4.066 | 1.685 |
| Bits | 11.079 | 5.263 | 1.809 | 7.042 | 4.071 | 3.186 | 0.872 |
| Direct | 11.623 | 5.136 | 1.708 | 6.845 | 4.676 | 3.765 | 0.911 |
| Incremental | 12.473 | 5.807 | 3.618 | 9.525 | 2.958 | 1.377 | 1.591 |

Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, respectively, are +2.018, +1.932, +1.932.
