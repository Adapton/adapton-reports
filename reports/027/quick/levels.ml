let ()=for i=0 to 49999 do
 let s=Symbol.nat (i+1) in
 if Symbol.whole_level s>=9 then Printf.printf "%d %d %d\n" i (Symbol.level s)(Symbol.whole_level s)
done
