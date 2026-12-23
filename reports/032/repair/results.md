# Scope repairs through edit 128

Times are cumulative or interval medians in ms. Late repairs cover edits 97–128. Counts exclude opening. Compare rows within one job and build. Each column is reduced separately. [Protocol and sources](README.md).

## Chrome · 1 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental | 7.350 | 4.900 | 0.950 | 12.200 | 128 | 118,690 |
| Projected | 5.150 | 7.350 | 1.400 | 12.750 | 128 | 118,690 |
| Tagged | 5.700 | 7.650 | 1.500 | 13.400 | 128 | 118,690 |
| Values | 5.700 | 9.650 | 2.100 | 15.350 | 128 | 118,690 |

## Native OCaml · 1 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental | 0.859 | 2.361 | 0.947 | 3.206 | 128 | 118,690 |
| Projected | 0.753 | 2.510 | 0.974 | 3.262 | 128 | 118,690 |
| Tagged | 0.769 | 2.534 | 0.992 | 3.296 | 128 | 118,690 |
| Values | 0.772 | 2.663 | 1.022 | 3.435 | 128 | 118,690 |

## Chrome · 8 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Projected | 5.800 | 9.350 | 1.850 | 15.650 | 146 | 127,626 |
| Tagged | 6.000 | 9.900 | 1.800 | 16.100 | 146 | 127,626 |
| Values | 5.800 | 11.750 | 2.600 | 17.850 | 146 | 127,626 |
| Incremental | 13.600 | 6.250 | 0.900 | 20.200 | 146 | 127,626 |

## Native OCaml · 8 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Projected | 0.715 | 2.175 | 0.624 | 2.883 | 146 | 127,626 |
| Values | 0.723 | 2.374 | 0.675 | 3.097 | 146 | 127,626 |
| Tagged | 0.721 | 2.317 | 0.613 | 3.175 | 146 | 127,626 |
| Incremental | 1.050 | 2.243 | 0.571 | 3.269 | 146 | 127,626 |

## Chrome · 64 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental | 5.500 | 5.300 | 0.850 | 10.900 | 260 | 186,530 |
| Projected | 4.000 | 7.650 | 1.150 | 11.400 | 260 | 186,530 |
| Tagged | 3.650 | 8.050 | 1.600 | 11.750 | 260 | 186,530 |
| Values | 4.050 | 9.900 | 1.900 | 13.750 | 260 | 186,530 |

## Native OCaml · 64 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental | 0.683 | 2.443 | 0.763 | 3.119 | 260 | 186,530 |
| Projected | 0.577 | 2.650 | 0.796 | 3.223 | 260 | 186,530 |
| Tagged | 0.602 | 2.697 | 0.809 | 3.286 | 260 | 186,530 |
| Values | 0.589 | 2.814 | 0.827 | 3.397 | 260 | 186,530 |

## Chrome · 64 base names · rename

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental + last use | 6.700 | 7.300 | 0.900 | 13.600 | 334 | 230,878 |
| Projected + last use | 4.850 | 9.350 | 1.350 | 14.150 | 334 | 230,878 |
| Incremental | 5.100 | 51.300 | 2.850 | 56.750 | 6,254 | 3,256,610 |
| Projected | 3.700 | 62.550 | 3.450 | 66.200 | 6,254 | 3,256,610 |
| Tagged | 4.350 | 89.450 | 4.800 | 94.500 | 6,254 | 3,256,610 |
| Values | 3.850 | 94.350 | 5.250 | 98.450 | 6,254 | 3,256,610 |

## Native OCaml · 64 base names · rename

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Projected + last use | 0.784 | 3.182 | 0.963 | 3.978 | 334 | 230,878 |
| Incremental + last use | 0.905 | 3.574 | 1.187 | 4.477 | 334 | 230,878 |
| Incremental | 0.691 | 39.785 | 1.770 | 40.489 | 6,254 | 3,256,610 |
| Projected | 0.581 | 40.938 | 1.781 | 41.522 | 6,254 | 3,256,610 |
| Values | 0.593 | 49.020 | 2.409 | 49.608 | 6,254 | 3,256,610 |
| Tagged | 0.596 | 49.127 | 2.344 | 49.723 | 6,254 | 3,256,610 |

## Chrome · 512 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental | 5.750 | 17.850 | 1.900 | 23.700 | 934 | 534,220 |
| Projected | 4.150 | 25.550 | 2.950 | 29.550 | 934 | 534,220 |
| Tagged | 4.250 | 26.500 | 3.250 | 30.900 | 934 | 534,220 |
| Values | 4.450 | 27.350 | 3.050 | 31.400 | 934 | 534,220 |

## Native OCaml · 512 base names · omit

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental | 1.005 | 11.875 | 1.853 | 12.859 | 934 | 534,220 |
| Projected | 0.972 | 13.713 | 2.248 | 14.677 | 934 | 534,220 |
| Tagged | 0.968 | 14.073 | 2.307 | 15.030 | 934 | 534,220 |
| Values | 0.971 | 14.194 | 2.361 | 15.156 | 934 | 534,220 |

## Chrome · 512 base names · rename

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental + last use | 7.000 | 18.250 | 2.100 | 25.450 | 942 | 539,260 |
| Projected + last use | 5.950 | 26.450 | 3.050 | 32.350 | 942 | 539,260 |
| Incremental | 5.700 | 68.300 | 3.450 | 74.350 | 6,224 | 3,232,274 |
| Projected | 4.100 | 76.900 | 3.950 | 81.100 | 6,224 | 3,232,274 |
| Tagged | 4.300 | 102.650 | 5.250 | 107.300 | 6,224 | 3,232,274 |
| Values | 4.600 | 108.900 | 5.650 | 113.250 | 6,224 | 3,232,274 |

## Native OCaml · 512 base names · rename

| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |
|---|---:|---:|---:|---:|---:|---:|
| Incremental + last use | 1.230 | 13.299 | 2.870 | 14.520 | 942 | 539,260 |
| Projected + last use | 1.204 | 14.313 | 2.874 | 15.479 | 942 | 539,260 |
| Incremental | 1.026 | 59.002 | 3.873 | 60.032 | 6,224 | 3,232,274 |
| Projected | 0.969 | 59.194 | 2.712 | 60.156 | 6,224 | 3,232,274 |
| Tagged | 0.983 | 66.981 | 4.320 | 67.969 | 6,224 | 3,232,274 |
| Values | 0.981 | 67.197 | 4.340 | 68.179 | 6,224 | 3,232,274 |
