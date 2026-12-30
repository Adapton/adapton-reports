open Incr_db

let cents = Input.create ~name:"cents"
    ~key:Codec.string ~value:Codec.int ()
let use_b = Input.create ~name:"use_b"
    ~key:Codec.string ~value:Codec.bool ()

let quote = Query.create ~name:"quote" ~version:1
    ~key:Codec.string ~value:Codec.int
    (fun ctx symbol ->
      let market =
        if read ctx use_b symbol then "B" else "A" in
      read ctx cents (symbol ^ "/" ^ market))

let ticket = Query.create ~name:"ticket" ~version:1
    ~key:Codec.string ~value:Codec.int
    (fun ctx symbol -> 2 * get ctx quote symbol)

let () =
  let db = Db.create () in
  let symbol = "XYZ" in
  Input.set db cents "XYZ/A" 100;
  Input.set db cents "XYZ/B" 120;
  Input.set db use_b symbol false;

  let live () = demand db quote symbol in
  let screen = ref (live ()) in
  Input.set db cents "XYZ/A" 105;
  assert (live () = 105);
  Input.set db cents "XYZ/B" 125;
  assert (live () = 105);
  Input.set db use_b symbol true;
  assert (live () = 125);
  assert (!screen = 100);

  let next = live () in
  if next <> !screen then (
    screen := next;
    Printf.printf "Quote %d\n" next
  );
  Input.set db cents "XYZ/B" 130;
  assert (!screen = 125);
  assert (live () = 130);

  assert (demand db ticket symbol = 260);
  Input.set db cents "XYZ/A" 110;
  assert (demand db ticket symbol = 260);
  Input.set db use_b symbol false;
  assert (demand db ticket symbol = 220);
  Db.close db

let units = Input.create ~name:"units"
    ~key:Codec.string ~value:Codec.int ()
let dollars = Query.create ~name:"dollars" ~version:1
    ~key:Codec.string ~value:Codec.int
    (fun ctx item -> read ctx cents item / 100)
let total = Query.create ~name:"total" ~version:1
    ~key:Codec.string ~value:Codec.int
    (fun ctx item ->
      get ctx dollars item * read ctx units item)

let () =
  let db = Db.create () in
  let item = "XYZ/A" in
  Input.set db cents item 100;
  Input.set db units item 2;
  assert (demand db total item = 2);
  Input.set db cents item 105;
  assert (demand db total item = 2);
  Input.set db cents item 200;
  assert (demand db total item = 4);
  Db.close db
