  direct(term){
    if(term[1][0]!==4||term[1][1][0]!==0||X(term)!==X(passes[0][focus].term))throw Error("handle");
    bRe(passes[0][focus].input,term);bRe(passes[1][focus].input,term);aw0(root);
    if(stats.changed||stats.checked!==2)throw Error("unexpected propagation "+JSON.stringify(stats));
    return update(term)
  },
