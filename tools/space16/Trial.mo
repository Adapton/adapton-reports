import A "lib";
import P "mo:⛔";

func trial(width : Nat, mode : Nat, history : Bool) {
  func emit(kind : A.Part, line : Text) { P.debugPrint(debug_show(kind) # line) };
  let g = A.Engine<Nat>(func(a,b) = a == b,func n = debug_show n,if (history) ?emit else null);
  let x = g.cell("x",0);
  let y = g.cell("y",3);
  let z = g.cell("z",7);
  func install(j : Nat, version : Nat) : Text {
    g.thunk("t" # debug_show j,debug_show version,func() : Nat {
      let v = g.get(x);
      let quiet = if (mode == 1 and v == 1) z else y;
      v + g.get(quiet) + version
    })
  };
  let readers = P.Array_tabulate<Text>(width,func j = install(j,0));
  let root = g.thunk("root","sum",func() : Nat {
    var sum = 0;
    for (t in readers.values()) sum += g.force(t);
    sum
  });
  var i = 0;
  while (i <= (if(history) 16 else 512)) {
    let v = i % 2;
    if(i > 0) {
      if(mode == 2) {
        for(j in readers.keys()) assert (install(j,v) == readers[j])
      } else g.put(x,v)
    };
    let got = g.force(root);
    assert(got == width * (if(mode == 1 and v == 1) 8 else 3+v));
    if(not history and (i == 0 or i == 1 or i == 8 or i == 32 or i == 128 or i == 512)) {
      let alloc = P.rts_total_allocation();
      let stats = g.readerStats();
      assert(stats.live == 3*width);
      P.debugPrint("P " # debug_show i # " " # debug_show stats.live # " " # debug_show stats.obsolete # " " # debug_show alloc)
    };
    i += 1
  };
  // Exercise the shared dependency after the stress sequence.
  g.put(y,11);
  assert(g.force(root) == width*11)
};
