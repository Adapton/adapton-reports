import Adapton
import Dispatch

typealias Block = [Int]
typealias Edits = [(Int, Block)]
func merge(_ a: Block, _ b: Block, _ cap: Int) -> Block {
  var i = 0
  var j = 0
  var out = Block()
  out.reserveCapacity(min(cap, a.count + b.count))
  while i + j < cap && (i < a.count || j < b.count) {
    if j == b.count || (i < a.count && a[i] <= b[j]) {
      out.append(a[i])
      i += 1
    } else {
      out.append(b[j])
      j += 1
    }
  }
  return out
}
import Foundation
let tc=CommandLine.arguments.last=="type"
let g=Engine()
var xs=(0..<8).map {tc ? 0 : 10+$0}
let c=xs.enumerated().map {g.cell("x"+String($0.offset),[$0.element])}
func combine(_ a:Block,_ b:Block)->Block {tc ? (a==b ? a : [2]) : merge(a,b,8)}
func build(_ i:Int)->Thunk<Block>{
  if i>=4 {
    let a=c[2*i-8],b=c[2*i-7]
    return g.thunk("t"+String(i),[a,b]){combine($0.get(a),$0.get(b))}
  }
  let a=build(i*2),b=build(i*2+1)
  return g.thunk("t"+String(i),[a,b]){combine($0.force(a),$0.force(b))}
}
let root=build(1)
for i in 0...10000 {
  let p=(i-1)/2%8
  if i>0 {xs[p]=i%2==1 ? 1 : tc ? 0 : 10+p}
  let start=DispatchTime.now().uptimeNanoseconds
  if i>0 {g.put(c[p],[xs[p]])}
  let result=g.force(root)
  let dt=DispatchTime.now().uptimeNanoseconds-start
  precondition(result == (tc ? [xs.contains(1) ? 2 : 0] : xs.sorted()))
  if i>0 {print("T",dt)}
  if [0,1,10,100,1000,10000].contains(i){
    let (n,e)=g.census()
    let status=try! String(contentsOfFile:"/proc/self/status",encoding:.utf8)
    let rss=status.components(separatedBy:"VmRSS:")[1].split(whereSeparator:{$0.isWhitespace})[0]
    print("C",i,n,e,0,Int(rss)!*1024,-1,-1)
  }
}
