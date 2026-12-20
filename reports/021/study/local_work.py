import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text().replace('let turn i j l =','let merged=ref 0 and scanned=ref 0\nlet turn i j l =').replace('let out=Array.make(na+nb)','merged:= !merged+na+nb;let out=Array.make(na+nb)').replace('let local (lo,hi) absent =','let local (lo,hi) absent =scanned:= !scanned+hi-lo;').replace('if count then reset_stats();','if count then (reset_stats();merged:=0;scanned:=0);').replace('s.readers_scanned s.puts)','s.readers_scanned s.puts !merged !scanned)').replace('%d\\n" scenario seed height_level len longest depth (2*j','%d,%d,%d\\n" scenario seed height_level len longest depth (2*j')
p.write_text(s)
