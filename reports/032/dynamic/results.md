# Scope through edit 128

Lower is better. Each time is in ms. Session includes opening and all repairs. Each operation column totals the repairs of that kind over the session. Independent medians need not add up. Slots count checker rescans during repairs, excluding index maintenance. [Method and interpretation](README.md)

## Chrome after js_of_ocaml

### 64 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · index | 27.40 | 9.20 | 18.00 | 2.70 | 2.30 | 2.15 | 10.35 | 598,264 |
| Adapton · index | 35.05 | 8.15 | 27.10 | 4.30 | 3.50 | 4.10 | 14.90 | 598,264 |
| Incremental · plain | 39.35 | 7.00 | 32.85 | 1.15 | 1.15 | 1.65 | 28.95 | 1,374,556 |
| Adapton · plain | 49.95 | 5.30 | 44.85 | 2.30 | 1.80 | 3.20 | 37.60 | 1,374,556 |
| Incremental · rebuild | 62.20 | 9.55 | 52.60 | 11.35 | 10.85 | 10.85 | 19.65 | 598,264 |
| Adapton · rebuild | 71.10 | 7.95 | 62.65 | 13.10 | 12.05 | 12.75 | 24.35 | 598,264 |

### 64 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 40.65 | 7.70 | 32.70 | 1.10 | 1.05 | 1.95 | 28.30 | 1,387,266 |
| Adapton · plain | 49.60 | 5.10 | 44.80 | 2.05 | 1.70 | 3.70 | 37.35 | 1,387,266 |
| Incremental · index | 57.05 | 10.20 | 46.75 | 10.60 | 11.45 | 16.40 | 10.60 | 1,705,792 |
| Adapton · index | 61.50 | 7.80 | 53.95 | 12.85 | 11.30 | 21.05 | 12.55 | 1,705,792 |
| Incremental · rebuild | 80.00 | 9.75 | 70.80 | 16.75 | 16.30 | 22.45 | 18.80 | 1,705,792 |
| Adapton · rebuild | 86.35 | 7.50 | 79.65 | 18.70 | 18.05 | 25.95 | 20.80 | 1,705,792 |

### 64 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 14.65 | 7.05 | 7.80 | 2.55 | 2.25 | 3.20 | — | 153,058 |
| Adapton · plain | 22.45 | 5.40 | 17.50 | 5.95 | 4.60 | 6.20 | — | 153,058 |
| Incremental · index | 46.25 | 10.30 | 36.10 | 11.10 | 9.80 | 15.50 | — | 1,450,100 |
| Adapton · index | 55.75 | 8.15 | 46.85 | 14.00 | 11.70 | 20.55 | — | 1,450,100 |
| Incremental · rebuild | 80.15 | 9.75 | 70.50 | 23.90 | 22.25 | 23.55 | — | 1,450,100 |
| Adapton · rebuild | 87.60 | 7.55 | 79.75 | 27.45 | 23.75 | 28.85 | — | 1,450,100 |

### 512 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · index | 35.50 | 9.40 | 26.55 | 7.25 | 6.60 | 3.30 | 10.00 | 604,464 |
| Adapton · index | 44.05 | 7.90 | 35.15 | 8.10 | 7.25 | 4.70 | 14.90 | 604,464 |
| Incremental · plain | 46.80 | 7.75 | 39.15 | 1.75 | 1.35 | 2.65 | 32.75 | 1,272,886 |
| Adapton · plain | 53.65 | 5.15 | 48.05 | 3.05 | 2.20 | 3.50 | 39.45 | 1,272,886 |
| Incremental · rebuild | 62.85 | 10.40 | 52.05 | 13.00 | 12.75 | 10.45 | 16.20 | 604,464 |
| Adapton · rebuild | 73.50 | 8.20 | 65.10 | 15.75 | 15.35 | 12.00 | 23.10 | 604,464 |

### 512 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 47.10 | 7.90 | 39.25 | 1.65 | 1.60 | 3.15 | 32.85 | 1,268,844 |
| Adapton · plain | 58.75 | 5.80 | 53.05 | 2.75 | 2.20 | 4.35 | 44.20 | 1,268,844 |
| Incremental · index | 75.75 | 10.20 | 65.50 | 16.00 | 14.75 | 22.60 | 9.05 | 1,945,282 |
| Adapton · index | 79.15 | 7.35 | 71.40 | 17.60 | 16.50 | 24.35 | 13.20 | 1,945,282 |
| Incremental · rebuild | 102.35 | 10.25 | 92.40 | 23.60 | 22.30 | 28.20 | 17.15 | 1,945,282 |
| Adapton · rebuild | 109.15 | 8.90 | 101.20 | 25.10 | 23.45 | 31.55 | 20.45 | 1,945,282 |

### 512 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 18.70 | 7.75 | 11.25 | 3.55 | 2.85 | 4.35 | — | 154,810 |
| Adapton · plain | 25.10 | 5.50 | 18.75 | 6.75 | 5.40 | 6.45 | — | 154,810 |
| Incremental · index | 61.80 | 9.60 | 52.20 | 15.90 | 14.55 | 21.55 | — | 1,714,890 |
| Adapton · index | 69.70 | 7.00 | 62.75 | 19.75 | 17.40 | 25.95 | — | 1,714,890 |
| Incremental · rebuild | 86.85 | 9.95 | 76.90 | 26.05 | 24.55 | 27.20 | — | 1,714,890 |
| Adapton · rebuild | 100.25 | 8.15 | 92.10 | 31.85 | 27.95 | 32.50 | — | 1,714,890 |

## Native OCaml

### 64 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · index | 12.63 | 1.08 | 11.56 | 1.61 | 1.04 | 1.07 | 6.11 | 598,264 |
| Adapton · index | 13.52 | 0.96 | 12.57 | 1.49 | 1.79 | 2.26 | 6.86 | 598,264 |
| Incremental · plain | 23.22 | 0.75 | 22.46 | 0.52 | 0.53 | 2.27 | 18.92 | 1,374,556 |
| Adapton · plain | 25.76 | 0.63 | 25.13 | 0.81 | 0.86 | 1.10 | 21.62 | 1,374,556 |
| Incremental · rebuild | 54.00 | 1.08 | 52.92 | 11.94 | 11.33 | 11.34 | 16.44 | 598,264 |
| Adapton · rebuild | 55.14 | 0.95 | 54.17 | 11.78 | 12.11 | 12.68 | 17.42 | 598,264 |

### 64 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 25.41 | 0.79 | 24.62 | 0.59 | 1.11 | 1.83 | 21.09 | 1,387,266 |
| Adapton · plain | 26.58 | 0.68 | 25.89 | 0.72 | 0.72 | 1.97 | 21.68 | 1,387,266 |
| Incremental · index | 29.63 | 1.16 | 28.47 | 7.61 | 6.68 | 10.25 | 5.74 | 1,705,792 |
| Adapton · index | 31.92 | 1.05 | 30.89 | 6.01 | 7.91 | 11.97 | 7.65 | 1,705,792 |
| Incremental · rebuild | 72.84 | 1.08 | 71.75 | 17.81 | 17.22 | 21.12 | 16.70 | 1,705,792 |
| Adapton · rebuild | 80.06 | 0.95 | 79.09 | 17.87 | 19.65 | 24.72 | 18.98 | 1,705,792 |

### 64 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 4.88 | 0.71 | 4.17 | 1.43 | 0.82 | 1.48 | — | 153,058 |
| Adapton · plain | 5.76 | 0.61 | 5.16 | 2.03 | 1.19 | 1.55 | — | 153,058 |
| Incremental · index | 24.20 | 1.05 | 23.20 | 7.00 | 4.95 | 11.51 | — | 1,450,100 |
| Adapton · index | 25.64 | 0.94 | 24.71 | 5.92 | 7.26 | 11.55 | — | 1,450,100 |
| Incremental · rebuild | 64.89 | 1.05 | 63.87 | 21.82 | 20.53 | 21.43 | — | 1,450,100 |
| Adapton · rebuild | 66.76 | 0.93 | 65.85 | 21.17 | 22.70 | 22.32 | — | 1,450,100 |

### 512 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · index | 19.14 | 1.49 | 17.64 | 3.71 | 3.84 | 1.60 | 8.19 | 604,464 |
| Adapton · index | 20.49 | 1.42 | 19.07 | 4.71 | 4.03 | 2.35 | 8.32 | 604,464 |
| Incremental · plain | 31.99 | 1.11 | 30.86 | 1.70 | 0.68 | 1.62 | 26.85 | 1,272,886 |
| Adapton · plain | 33.39 | 1.04 | 32.34 | 0.93 | 0.87 | 1.80 | 28.73 | 1,272,886 |
| Incremental · rebuild | 62.92 | 1.42 | 61.52 | 14.57 | 14.80 | 12.44 | 19.26 | 604,464 |
| Adapton · rebuild | 67.94 | 1.34 | 66.62 | 16.73 | 16.00 | 14.31 | 20.12 | 604,464 |

### 512 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 33.02 | 1.17 | 31.85 | 1.00 | 1.00 | 1.82 | 27.53 | 1,268,844 |
| Adapton · plain | 34.85 | 1.08 | 33.76 | 0.85 | 1.14 | 2.18 | 29.90 | 1,268,844 |
| Incremental · index | 48.75 | 1.53 | 47.22 | 10.49 | 11.17 | 18.41 | 6.14 | 1,945,282 |
| Adapton · index | 50.89 | 1.45 | 49.43 | 13.84 | 11.60 | 18.02 | 7.29 | 1,945,282 |
| Incremental · rebuild | 92.49 | 1.46 | 91.02 | 21.52 | 21.96 | 29.22 | 17.10 | 1,945,282 |
| Adapton · rebuild | 98.19 | 1.38 | 96.82 | 26.07 | 23.27 | 30.00 | 19.01 | 1,945,282 |

### 512 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 6.77 | 1.13 | 5.64 | 1.59 | 1.98 | 2.28 | — | 154,810 |
| Adapton · plain | 7.44 | 1.08 | 6.36 | 1.87 | 1.70 | 2.87 | — | 154,810 |
| Incremental · index | 41.62 | 1.55 | 40.08 | 11.64 | 11.60 | 16.83 | — | 1,714,890 |
| Adapton · index | 43.72 | 1.48 | 42.26 | 12.78 | 11.98 | 17.62 | — | 1,714,890 |
| Incremental · rebuild | 84.82 | 1.47 | 83.29 | 27.82 | 27.94 | 27.50 | — | 1,714,890 |
| Adapton · rebuild | 89.60 | 1.39 | 88.20 | 30.19 | 29.83 | 28.66 | — | 1,714,890 |
