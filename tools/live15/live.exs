defmodule Benchmark do
  import Adapton
  defp merge(_, _, 0), do: []
  defp merge([], b, k), do: Enum.take(b, k)
  defp merge(a, [], k), do: Enum.take(a, k)
  defp merge([x | xs], [y | _] = b, k) when x <= y, do: [x | merge(xs, b, k - 1)]
  defp merge(a, [y | ys], k), do: [y | merge(a, ys, k - 1)]
  defp build(_,c,i,_) when i>=8, do: elem(c,i-8)
  defp build(g,c,i,tc) do
    a=build(g,c,i*2,tc)
    b=build(g,c,i*2+1,tc)
    read=if i>=4, do: &get/2, else: &force/2
    thunk(g,"t#{i}",{a,b},fn ->
      x=read.(g,a)
      y=read.(g,b)
      if tc, do: (if x==y, do: x, else: [2]), else: merge(x,y,8)
    end)
  end
  def main(tc) do
    with_graph(fn g ->
      xs=for i <- 0..7, do: (if tc, do: 0, else: i+10)
      c=Enum.with_index(xs,fn x,i -> cell(g,"x#{i}",[x]) end) |> List.to_tuple()
      root=build(g,c,1,tc)
      Enum.reduce(0..10000,xs,fn i,old ->
        p=rem(div(i-1,2),8)
        v=if rem(i,2)==1, do: 1, else: (if tc, do: 0, else: p+10)
        xs=List.replace_at(old,p,v)
        start=System.monotonic_time(:nanosecond)
        if i>0, do: put(g,elem(c,p),[v])
        got=force(g,root)
        dt=System.monotonic_time(:nanosecond)-start
        ^got=if tc, do: (if 1 in xs, do: [2], else: [0]), else: Enum.sort(xs)
        if i>0, do: IO.puts("T #{dt}")
        if i in [0,1,10,100,1000,10000] do
          :erlang.garbage_collect()
          r=Process.get({Adapton,g})
          ns=for {{:node,_},_} <- r, do: 1
          es=for {{:edge,_},e} <- r, do: e
          false=Enum.any?(es,fn e -> hd(e.src)=="Here" end)
          bytes=(:erts_debug.size(r)+:ets.info(g,:memory))*:erlang.system_info(:wordsize)
          IO.puts("C #{i} #{length(ns)} #{length(es)} 0 #{bytes} -1 -1")
        end
        xs
      end)
    end)
  end
end
Benchmark.main(List.last(System.argv())=="type")
