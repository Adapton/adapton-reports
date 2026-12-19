#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export BFS=1
echo 'mode,cap,level,depth,n,rep,step,ms,bytes,spans,pops,discoveries,commits,paths,seals,refills,nodes,edges,gets,puts,reevals'
for spec in 'fresh 16 3 4' 'whole 16 3 4' 'bits 16 3 4' 'batch 16 3 4' 'single 16 3 4' 'batch 8 3 4' 'batch 32 3 4' 'batch 16 3 7' 'batch 16 5 4' 'rows 16 3 3' 'packed 16 3 1' 'packed 32 3 1'; do
  ./bfs/pilot $spec 3 2
done
