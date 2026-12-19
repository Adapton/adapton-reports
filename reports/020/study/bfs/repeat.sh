#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export BFS=1
head -1 bfs/measurements.csv
for spec in 'fresh 16 3 4' 'whole 16 3 4' 'bits 32 3 1' 'packed 32 3 1'; do
  ./bfs/pilot $spec 3 20
done
