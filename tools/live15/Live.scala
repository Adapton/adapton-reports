import adapton.Engine

object Live:
  type Block = Vector[Int]
  type Edits = Vector[(Int,Block)]

  def merge(a: Block, b: Block, cap: Int): Block =
    var i = 0
    var j = 0
    val out = Vector.newBuilder[Int]
    while i+j < cap && (i<a.size || j<b.size) do
      if j==b.size || (i<a.size && a(i)<=b(j)) then
        out += a(i)
        i += 1
      else
        out += b(j)
        j += 1
    out.result()

  def main(args: Array[String]): Unit =
    import java.lang.management.ManagementFactory
    import scala.jdk.CollectionConverters.*
    val bean=ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    def allocated=bean.getThreadAllocatedBytes(Thread.currentThread.getId)
    def gc=ManagementFactory.getGarbageCollectorMXBeans.asScala.map(_.getCollectionTime).sum
    val rt=Runtime.getRuntime
    val tc=args.head=="type"
    val g=Engine()
    val xs=Array.tabulate(8)(i=>if tc then 0 else i+10)
    val c=xs.zipWithIndex.map((x,i)=>g.cell("x"+i,Vector(x)))
    def combine(a:Block,b:Block)=if tc then (if a==b then a else Vector(2)) else merge(a,b,8)
    def build(i:Int):g.Thunk[Block]=
      if i>=4 then
        val a=c(2*i-8)
        val b=c(2*i-7)
        g.thunk("t"+i,(a,b))(combine(g.get(a),g.get(b)))
      else
        val a=build(2*i)
        val b=build(2*i+1)
        g.thunk("t"+i,(a,b))(combine(g.force(a),g.force(b)))
    val root=build(1)
    var excluded=gc
    for i <- 0 to 10000 do
      val p=(i-1)/2%8
      if i>0 then xs(p)=if i%2==1 then 1 else if tc then 0 else 10+p
      val start=System.nanoTime()
      if i>0 then g.put(c(p),Vector(xs(p)))
      val got=g.force(root)
      val dt=System.nanoTime()-start
      require(got==(if tc then Vector(if xs.contains(1) then 2 else 0) else xs.sorted.toVector))
      if i>0 then println(s"T $dt")
      if Set(0,1,10,100,1000,10000)(i) then
        val (n,e)=g.census
        val before=gc
        System.gc()
        val live=rt.totalMemory()-rt.freeMemory()
        excluded+=gc-before
        println(s"C $i $n $e 0 $live $allocated ${(gc-excluded)*1000000}")
