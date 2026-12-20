(* Used after the definitions through [schedule] in rolling.ml. *)
let peak=int_of_string Sys.argv.(2)
let expanded seed =
 let initial,actions=schedule seed in
 let used=Hashtbl.create peak and rng=R.make[|seed;893|] in
 let remember g=Hashtbl.add used (g.vertical,g.pos) () in
 L.iter remember initial.gaps;
 Array.iter(function Open g->remember g|_->())actions;
 let tree k=let _,ps,_=generate 10000 k seed in classify 15 ps in
 let a=tree 8 and b=tree 9 in
 let extra=L.init (peak-5) (fun i->
  let rec draw()=
   let g={vertical=i mod 2=0;pos=1+R.int rng 65535;width=256+32*(i mod 64)} in
   if Hashtbl.mem used (g.vertical,g.pos)||not(crosses g a&&crosses g b)then draw()
   else (remember g;g) in
  let g=draw() in
  let t=R.int rng 65536 and u=1+g.width/2 in
  let x,y,ex,ey=if g.vertical then g.pos-1,t,u,0 else t,g.pos-1,0,u in
  g,{p={id=10136+i;x;y;mark=false};ex;ey}) in
 let gs,os=L.split extra in
 {gaps=initial.gaps@gs;objects=initial.objects@os},actions
