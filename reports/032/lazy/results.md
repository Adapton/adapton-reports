# Scope through edit 128

Lower is better. Each time is in ms. Session includes opening and all repairs. Each operation column totals the repairs of that kind over the session. Independent medians need not add up. Slots count checker rescans during repairs, excluding index maintenance. [Method and interpretation](README.md)

## Chrome after js_of_ocaml

### 64 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · lazy | 16.85 | 5.75 | 11.10 | 1.70 | 1.05 | 1.20 | 7.20 | 583,478 |
| Incremental · index | 17.65 | 5.70 | 11.75 | 1.75 | 1.65 | 1.40 | 6.90 | 598,264 |
| Adapton · lazy | 22.80 | 4.65 | 18.25 | 2.85 | 1.65 | 2.55 | 10.40 | 583,478 |
| Adapton · index | 22.85 | 5.00 | 17.55 | 2.65 | 2.30 | 2.65 | 9.80 | 598,264 |
| Incremental · plain | 24.00 | 4.35 | 19.60 | 0.80 | 0.65 | 1.10 | 17.15 | 1,374,556 |
| Adapton · plain | 32.65 | 3.30 | 29.20 | 1.35 | 1.10 | 2.00 | 24.55 | 1,374,556 |

### 64 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 31.00 | 5.30 | 25.40 | 0.80 | 0.90 | 1.70 | 22.30 | 1,387,266 |
| Incremental · lazy | 31.70 | 6.65 | 24.40 | 8.75 | 1.40 | 2.15 | 13.20 | 1,067,197 |
| Adapton · lazy | 37.75 | 5.55 | 31.60 | 10.35 | 1.95 | 3.25 | 16.70 | 1,067,197 |
| Adapton · plain | 37.90 | 4.05 | 33.45 | 1.55 | 1.35 | 2.65 | 28.40 | 1,387,266 |
| Incremental · index | 41.95 | 7.30 | 34.20 | 8.30 | 7.85 | 12.15 | 8.15 | 1,705,792 |
| Adapton · index | 48.50 | 5.05 | 42.20 | 10.30 | 8.95 | 16.15 | 9.85 | 1,705,792 |

### 64 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 11.85 | 5.75 | 6.15 | 2.15 | 1.50 | 2.25 | — | 153,058 |
| Adapton · plain | 16.95 | 4.10 | 12.70 | 4.45 | 3.45 | 4.60 | — | 153,058 |
| Incremental · lazy | 21.20 | 7.50 | 13.35 | 9.65 | 1.65 | 2.25 | — | 483,880 |
| Adapton · lazy | 28.35 | 5.60 | 22.75 | 15.75 | 3.10 | 4.10 | — | 483,880 |
| Incremental · index | 33.60 | 7.20 | 26.05 | 7.70 | 6.90 | 11.75 | — | 1,450,100 |
| Adapton · index | 43.65 | 5.75 | 37.70 | 11.05 | 10.00 | 17.05 | — | 1,450,100 |

### 512 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · index | 28.75 | 7.15 | 22.10 | 5.90 | 5.40 | 2.50 | 8.25 | 604,464 |
| Incremental · lazy | 29.70 | 7.20 | 22.55 | 5.75 | 1.85 | 2.40 | 12.45 | 590,771 |
| Adapton · index | 33.85 | 5.55 | 28.75 | 6.80 | 6.35 | 3.55 | 12.45 | 604,464 |
| Adapton · lazy | 35.00 | 5.75 | 29.50 | 7.35 | 2.50 | 3.95 | 15.80 | 590,771 |
| Incremental · plain | 35.15 | 5.40 | 29.50 | 1.35 | 1.20 | 2.00 | 25.35 | 1,272,886 |
| Adapton · plain | 43.20 | 4.10 | 39.00 | 2.30 | 1.80 | 2.90 | 31.85 | 1,272,886 |

### 512 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 48.60 | 7.90 | 40.05 | 1.85 | 1.75 | 2.95 | 33.60 | 1,268,844 |
| Incremental · lazy | 49.50 | 10.05 | 40.15 | 15.60 | 1.90 | 3.60 | 19.25 | 1,196,027 |
| Adapton · plain | 52.50 | 5.75 | 46.55 | 2.40 | 1.95 | 3.70 | 38.15 | 1,268,844 |
| Adapton · lazy | 58.70 | 7.90 | 51.45 | 18.70 | 2.75 | 4.80 | 25.35 | 1,196,027 |
| Incremental · index | 68.95 | 10.25 | 59.10 | 14.65 | 14.20 | 20.50 | 9.05 | 1,945,282 |
| Adapton · index | 76.80 | 7.45 | 68.85 | 16.75 | 16.35 | 23.95 | 12.30 | 1,945,282 |

### 512 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 13.50 | 5.90 | 7.60 | 2.35 | 2.35 | 2.85 | — | 154,810 |
| Adapton · plain | 18.15 | 4.30 | 13.70 | 4.75 | 3.85 | 4.85 | — | 154,810 |
| Incremental · lazy | 27.70 | 7.10 | 20.70 | 15.45 | 2.10 | 2.90 | — | 592,121 |
| Adapton · lazy | 32.95 | 5.85 | 27.40 | 19.00 | 3.45 | 4.05 | — | 592,121 |
| Incremental · index | 49.55 | 7.35 | 41.95 | 12.60 | 11.55 | 17.45 | — | 1,714,890 |
| Adapton · index | 55.55 | 6.10 | 49.30 | 15.15 | 13.80 | 19.50 | — | 1,714,890 |

## Native OCaml

### 64 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · lazy | 8.50 | 0.75 | 7.73 | 1.05 | 0.46 | 0.74 | 4.38 | 583,478 |
| Incremental · index | 8.59 | 0.75 | 7.84 | 1.07 | 0.75 | 0.76 | 4.18 | 598,264 |
| Adapton · lazy | 8.97 | 0.65 | 8.32 | 0.99 | 0.86 | 1.54 | 5.07 | 583,478 |
| Adapton · index | 9.22 | 0.68 | 8.55 | 0.98 | 1.20 | 1.47 | 4.75 | 598,264 |
| Incremental · plain | 16.06 | 0.52 | 15.53 | 0.37 | 0.38 | 1.44 | 13.12 | 1,374,556 |
| Adapton · plain | 16.90 | 0.45 | 16.45 | 0.49 | 0.53 | 0.73 | 14.33 | 1,374,556 |

### 64 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · lazy | 18.09 | 1.00 | 17.09 | 5.73 | 0.47 | 1.16 | 9.92 | 1,067,197 |
| Adapton · lazy | 19.33 | 0.88 | 18.46 | 6.68 | 0.81 | 1.70 | 10.62 | 1,067,197 |
| Incremental · plain | 21.96 | 0.69 | 21.26 | 0.50 | 0.96 | 1.57 | 18.18 | 1,387,266 |
| Adapton · plain | 22.73 | 0.58 | 22.14 | 0.60 | 0.59 | 1.65 | 18.59 | 1,387,266 |
| Incremental · index | 25.17 | 1.01 | 24.15 | 6.71 | 5.75 | 8.45 | 4.84 | 1,705,792 |
| Adapton · index | 26.93 | 0.89 | 26.03 | 4.99 | 6.68 | 10.10 | 6.32 | 1,705,792 |

### 64 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 3.30 | 0.49 | 2.81 | 0.87 | 0.55 | 1.02 | — | 153,058 |
| Adapton · plain | 3.82 | 0.43 | 3.38 | 1.42 | 0.80 | 1.03 | — | 153,058 |
| Incremental · lazy | 8.20 | 0.75 | 7.33 | 5.73 | 0.82 | 0.91 | — | 483,880 |
| Adapton · lazy | 9.00 | 0.69 | 8.22 | 5.87 | 0.95 | 0.94 | — | 483,880 |
| Incremental · index | 18.46 | 0.75 | 17.60 | 4.75 | 3.73 | 8.90 | — | 1,450,100 |
| Adapton · index | 19.62 | 0.69 | 18.86 | 4.56 | 5.54 | 8.76 | — | 1,450,100 |

### 512 base names · near

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · index | 11.80 | 0.95 | 10.88 | 2.26 | 2.35 | 0.92 | 5.25 | 604,464 |
| Incremental · lazy | 11.83 | 0.96 | 10.90 | 2.31 | 0.92 | 1.15 | 6.38 | 590,771 |
| Adapton · lazy | 12.59 | 0.90 | 11.68 | 3.61 | 0.76 | 1.82 | 5.72 | 590,771 |
| Adapton · index | 12.80 | 0.91 | 11.90 | 3.01 | 2.39 | 1.38 | 5.15 | 604,464 |
| Incremental · plain | 19.80 | 0.67 | 19.13 | 1.11 | 0.38 | 0.95 | 16.69 | 1,272,886 |
| Adapton · plain | 21.05 | 0.64 | 20.40 | 0.61 | 0.58 | 1.18 | 18.07 | 1,272,886 |

### 512 base names · far

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · lazy | 30.14 | 1.46 | 28.68 | 10.88 | 0.76 | 1.77 | 15.29 | 1,196,027 |
| Incremental · plain | 31.18 | 1.10 | 30.08 | 0.96 | 0.96 | 1.74 | 25.89 | 1,268,844 |
| Adapton · plain | 32.07 | 1.03 | 31.04 | 0.81 | 1.07 | 2.05 | 27.45 | 1,268,844 |
| Adapton · lazy | 32.66 | 1.40 | 31.28 | 11.30 | 1.35 | 2.53 | 16.27 | 1,196,027 |
| Incremental · index | 44.50 | 1.46 | 43.05 | 9.83 | 10.19 | 16.66 | 5.73 | 1,945,282 |
| Adapton · index | 47.53 | 1.40 | 46.12 | 13.21 | 10.99 | 16.72 | 6.95 | 1,945,282 |

### 512 base names · uses

| Client | Session | Opening | Repairs | Add | Remove | Move | Binding | Slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Incremental · plain | 4.20 | 0.68 | 3.54 | 0.94 | 1.36 | 1.36 | — | 154,810 |
| Adapton · plain | 4.82 | 0.66 | 4.14 | 1.25 | 1.07 | 1.91 | — | 154,810 |
| Incremental · lazy | 11.64 | 0.99 | 10.69 | 8.17 | 1.01 | 1.57 | — | 592,121 |
| Adapton · lazy | 13.26 | 0.95 | 12.26 | 8.94 | 1.37 | 1.92 | — | 592,121 |
| Incremental · index | 26.17 | 0.98 | 25.18 | 7.30 | 7.29 | 10.60 | — | 1,714,890 |
| Adapton · index | 28.10 | 0.93 | 27.14 | 8.37 | 7.67 | 11.02 | — | 1,714,890 |
