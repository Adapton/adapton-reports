(* Replace only the final join and publisher. The two partial reductions
   remain private. Each live output path has exactly one writer. *)
let rec finish (path,bit,a,b)=
 let branch l r =
  Children(Array.init 4(fun i->match l.(i),r.(i) with
   |Bucket(_, [||]),Bucket(_, [||])->None
   |u,v->let p=path^string_of_int i in
      Some(memo(Symbol.text("emit-"^p))finish(p,bit-1,u,v)))) in
 let node=match a,b with
 |Bucket(_, [||]),Bucket(_,ps)|Bucket(_,ps),Bucket(_, [||])->Points ps
 |Bucket(_, [||]),Fork cs|Fork cs,Bucket(_, [||])->branch cs (Array.make 4 vacant)
 |Bucket(i,x),Bucket(j,y) when i+j<2||bit<0->Points(Array.append x y)
 |_->branch (children bit a) (children bit b) in
 cell(Symbol.text path)node
let build tree=match get tree with
 |T.Binary{symbol;left;right;_}->
   let side name t=memo(Symbol.call(Symbol.text name)symbol) T.reduce_side (t,vacant,leaf,combine)in
   let l=side "recLeft" left in
   let r=side "recRight" right in finish("Q",15,l,r)
 |T.Element(s,b)->finish("Q",15,leaf s b,vacant)
 |T.Empty->finish("Q",15,vacant,vacant)
