    if std::env::args().nth(5).unwrap()=="peer" {
        t.run(
            || {
                let mut db=Db::default();
                let mut blocks=Vec::new();
                for (a,body,x) in &parts {
                    blocks.push(BlockInput::new(&db,*a,(**body).clone(),*x,blocks.last().copied()));
                }
                let p=Program::new(&db,blocks.clone());
                (db,blocks,p,None)
            },
            |(db,blocks,p,out),i| {
                if i>0 {blocks[owner[ids[(i-1)/2]].0].set_omit(db).to(omit(i));}
                *out=Some(demand_range(db,*p,0,blocks.len()));
            },
            |(_,_,_,out),i| {
                let mut values=Vec::new();
                out.as_ref().unwrap().read(&mut values);
                assert_eq!(values,oracle(i));
            },
        );
        return;
    }
