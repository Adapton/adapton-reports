# Chrome after js_of_ocaml

[Method and interpretation](README.md)

Lower is better. All times are cumulative wall milliseconds or differences of readings within a run. Session includes opening and every repair. Take a median across rotations for each seed and then across seeds. Independent medians need not sum. Rows rank by session. The last column counts seeds on which the original Adapton client had a strictly lower median session time than that row.

## Reversal · matched

Size 50,000. For seed 12345 the first removal and restoration affect 11351, then the next pair affects 31566. Indices are zero-based.

| Client | Session at edit 128 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental | 14.400 | 8.000 | 4.950 | 0/3 |
| Adapton eager | 25.050 | 8.350 | 15.550 | 0/3 |
| Adapton | 48.350 | 15.000 | 34.500 | — |

## Reversal · original

Size 50,000. For seed 12345 the first removal and restoration affect 11351, then the next pair affects 31566. Indices are zero-based.

| Client | Session at edit 128 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental | 11.650 | 6.800 | 4.100 | 0/3 |
| Adapton | 42.350 | 11.800 | 30.400 | — |

## Matrix A

Size 256. For seed 12345 the first removal and restoration affect (248, 213), then the next pair affects (115, 155). Indices are zero-based.

| Client | Session at edit 32 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental | 240.950 | 101.600 | 138.050 | 0/3 |
| Adapton | 283.450 | 110.600 | 172.850 | — |

## Matrix B

Size 256. For seed 12345 the first removal and restoration affect (248, 213), then the next pair affects (115, 155). Indices are zero-based.

| Client | Session at edit 32 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental | 251.100 | 112.200 | 139.900 | 0/3 |
| Adapton | 300.850 | 124.500 | 174.650 | — |

## Quadtree uniform

Size 100,000. For seed 12345 the first removal and restoration affect 11351, then the next pair affects 25134. Indices are zero-based.

| Client | Session at edit 128 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental structural | 76.050 | 33.750 | 41.700 | 0/3 |
| Adapton | 147.350 | 60.750 | 85.150 | — |
| Incremental | 499.900 | 35.200 | 464.350 | 3/3 |

## Quadtree clustered

Size 100,000. For seed 12345 the first removal and restoration affect 11351, then the next pair affects 25134. Indices are zero-based.

| Client | Session at edit 128 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental structural | 166.700 | 71.100 | 95.600 | 0/3 |
| Adapton | 298.000 | 110.250 | 187.000 | — |
| Incremental | 1366.100 | 72.350 | 1293.050 | 3/3 |

## QuickHull Gaussian

Size 50,000. For seed 12345 the first removal and restoration affect 24432, then the next pair affects 9284. Indices are zero-based.

| Client | Session at edit 32 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental | 18.900 | 14.050 | 4.700 | 0/3 |
| Adapton | 22.750 | 14.400 | 7.500 | — |

## QuickHull disk

Size 50,000. For seed 12345 the first removal and restoration affect 24796, then the next pair affects 8132. Indices are zero-based.

| Client | Session at edit 32 | Opening | Repairs | Adapton wins |
|---|---:|---:|---:|---:|
| Incremental | 36.100 | 26.000 | 10.350 | 0/3 |
| Adapton | 48.600 | 23.050 | 25.600 | — |
