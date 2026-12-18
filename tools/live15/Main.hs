{-# LANGUAGE BangPatterns #-}
import Adapton
import Control.Monad
import Control.Monad.State.Strict (runState)
import Control.Exception (evaluate)
import Control.DeepSeq (deepseq)
import Data.List (sort)
import qualified Data.Map.Strict as M
import qualified Data.IntMap.Strict as I
import GHC.Stats
import GHC.Clock
import System.Mem
import System.Environment

merge [] b=b
merge a []=a
merge a@(x:xs) b@(y:ys) | x<=y=x:merge xs b
                        | otherwise=y:merge a ys
runG (A f)=runState f
main=do
  tc <- (==["type"]) <$> getArgs
  let xs=if tc then replicate 8 0 else [10..17::Int]
      combine a b=if tc then (if a==b then a else [2]) else merge a b
      build :: [Cell [Int]] -> Int -> A (Thunk [Int])
      build c i | i>=4=thunk ("t"++show i) (c!!(2*i-8),c!!(2*i-7)) $ \(a,b)->combine <$> get a <*> get b
                | otherwise=do
                    a<-build c (2*i)
                    b<-build c (2*i+1)
                    thunk ("t"++show i) (a,b) $ \(l,r)->combine <$> force l <*> force r
      setup=do
        c<-sequence [cell ("x"++show i) [x]|(x,i)<-zip xs [0..]]
        root<-build c 1
        return (c,root)
      ((cells,root),initial)=runG setup (Graph Performance 0 1001 "" M.empty I.empty M.empty [] (replicate 6 0) [] [] [])
      loop !i !old !g !excluded=when (i<=10000) $ do
        let p=((i-1)`quot`2)`mod`8
            v=if odd i then 1 else if tc then 0 else 10+p
            ys=take p old++[v]++drop (p+1) old
        ys `deepseq` return ()
        t<-getMonotonicTimeNSec
        let (got,next)=runG (when (i>0) (put (cells!!p) [v]) >> force root) g
        got `deepseq` evaluate next
        end<-getMonotonicTimeNSec
        unless (got==if tc then [if 1 `elem` ys then 2 else 0] else sort ys) (error "wrong")
        when (i>0) (putStrLn ("T "++show (end-t)))
        ex<-if i `elem` [0,1,10,100,1000,10000] then do
          when (any ((==("",0)).source) (I.elems (edges next))) (error "Here edge")
          before<-gc_elapsed_ns <$> getRTSStats
          performGC
          st<-getRTSStats
          putStrLn $ unwords ["C",show i,show (M.size (nodes next)),show (I.size (edges next)),"0",
             show (gcdetails_live_bytes (gc st)),show (allocated_bytes st),show (before-excluded)]
          return (excluded+gc_elapsed_ns st-before)
          else return excluded
        loop (i+1) ys next ex
  loop (0::Int) xs initial 0
