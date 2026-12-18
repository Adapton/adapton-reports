using Adapton
include(ARGS[1])
function build(g,c,i,tc)
    if i>=8
        return c[i-7]
    end
    a,b=build(g,c,2i,tc),build(g,c,2i+1,tc)
    read=i>=4 ? readcell : force!
    thunk!(g,"t$i",(a,b)) do
        x,y=read(g,a),read(g,b)
        tc ? (x==y ? x : [2]) : mergeprefix(x,y,8)
    end
end
function run(tc,limit)
    g=Engine()
    xs=tc ? zeros(Int,8) : collect(10:17)
    c=[cell!(g,"x$i",[x]) for (i,x) in enumerate(xs)]
    root=build(g,c,1,tc)
    excluded=Base.gc_time_ns()
    for i=0:limit
        p=mod((i-1)÷2,8)+1
        if i>0
            xs[p]=isodd(i) ? 1 : tc ? 0 : 9+p
        end
        t=time_ns()
        i>0 && putcell!(g,c[p],[xs[p]])
        got=force!(g,root)
        dt=time_ns()-t
        @assert got==(tc ? [1 in xs ? 2 : 0] : sort(xs))
        i>0 && limit>10 && println("T ",dt)
        if i in (0,1,10,100,1000,10000)
            before=Base.gc_time_ns()
            GC.gc()
            excluded+=Base.gc_time_ns()-before
            es=collect(Iterators.flatten(values(g.readers)))
            @assert all(e->e.src!=Adapton.TOP,es)
            bytes=Base.summarysize(g)
            limit>10 && println("C $i $(length(g.nodes)) $(length(es)) 0 $bytes $(Base.gc_bytes()) $(Base.gc_time_ns()-excluded)")
        end
    end
end
run(ARGS[end]=="type",10)
run(ARGS[end]=="type",10000)
