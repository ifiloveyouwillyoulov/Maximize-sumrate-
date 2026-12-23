"""Đo TỔNG tài nguyên: wall-clock + bộ nhớ đỉnh, không chỉ FE."""
import time, tracemalloc, numpy as np
from metade.alg.Alg_MetaDE_Paper import run_metade_paper, paper_budget
from metade.alg.Alg_PDE import run_pde
from metade.functions import make_objective
from metade.demo.common import K, M, PMAX, S, build_channel

SEED=3100; GENS,POP,PROBE,KG=300,20,30,5
rm=build_channel(SEED); f=make_objective("sumrate", rm, PMAX); dim=K*(S+M+1)
PAPER=dict(meta_iters=20, meta_pop=12, base_iters=60, base_pop=20)

class Counter:
    def __init__(s,fn): s.fn=fn; s.n=0
    def __call__(s,x): s.n+=1; return s.fn(x)

# ---------- 1. FRESH ----------
c=Counter(f); tracemalloc.start(); t=time.perf_counter()
_,fit_fresh,_=run_metade_paper(c,S,M,K,rng=np.random.default_rng(SEED+50),**PAPER)
t_fresh=time.perf_counter()-t; m_fresh=tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
n_fresh=c.n

# library (5 theta) - built once, reuse for guard
lib=[]
for s in range(5):
    rm_s=build_channel(3000+s)
    _,_,th=run_metade_paper(make_objective("sumrate",rm_s,PMAX),S,M,K,
                            rng=np.random.default_rng(3050+s),**PAPER)
    lib.append(th)

# ---------- 2. GUARD k=5 ----------
c2=Counter(f); tracemalloc.start(); t=time.perf_counter()
init=np.random.default_rng(SEED+7000).random((POP,dim))
curves=[]
for th in lib:
    _,_,conv=run_pde(c2,dim,PROBE,POP,th,rng=np.random.default_rng(SEED+7001),
                     init_pop=init,jitter=0.0)
    curves.append(np.maximum.accumulate(conv))
t_sel=time.perf_counter()
lead=int(np.argmax([cv[PROBE-1] for cv in curves]))     # <-- TOÀN BỘ "cơ chế" guard
t_sel=time.perf_counter()-t_sel
_,fit_guard,_=run_pde(c2,dim,GENS,POP,lib[lead],rng=np.random.default_rng(SEED+7001),
                      init_pop=init,jitter=0.0)
t_guard=time.perf_counter()-t; m_guard=tracemalloc.get_traced_memory()[1]; tracemalloc.stop()

print(f"{'':22s}{'FE':>10s}{'giây':>10s}{'RAM đỉnh':>12s}{'fitness':>10s}")
print(f"{'FRESH (MetaDE đầy đủ)':22s}{n_fresh:>10,}{t_fresh:>10.2f}{m_fresh/1e6:>10.2f}MB{fit_fresh:>10.2f}")
print(f"{'GUARD k=5':22s}{c2.n:>10,}{t_guard:>10.2f}{m_guard/1e6:>10.2f}MB{fit_guard:>10.2f}")
print()
print(f"  FE      : {n_fresh/c2.n:6.1f}x")
print(f"  giây    : {t_fresh/t_guard:6.1f}x")
print(f"  RAM     : {m_guard/m_fresh:6.2f}x  (guard / fresh)")
print(f"  loss    : {100*(fit_fresh-fit_guard)/fit_fresh:+.4f} %")
print()
print(f"  thời gian của argmax (TOÀN BỘ logic guard) = {t_sel*1e9:,.0f} ns")
print(f"  tỉ lệ so với cả lần chạy guard             = {t_sel/t_guard:.2e}")
print(f"  thời gian 1 FE (guard)                     = {t_guard/c2.n*1e3:.4f} ms")
