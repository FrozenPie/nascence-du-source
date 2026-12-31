```
# Gemini geometry lab  (2026-11-21 12:46)  read-only; n=8000

== A. Persistent homology (H1) vs cosine rumination flag ==
thoughts 8000  distinct-by-first-120-chars 7900
windows 393 (W=40, stride=20); H1 max-persistence: median 0.072  p90 0.100  max 0.155;  windows with >=1 bar>0.05: 89.06%
Spearman(H1 persistence, rumination-flag fraction) = -0.078 (p=0.12)
Spearman(H1 persistence, mean consecutive cosine) = -0.162 (p=0.0013)
top-quartile H1 windows: 99;  of those, rumination flag silent (0 hits): 56 (57%).  Flag silent overall: 55%
spectrum-matched gaussian null H1 max-persistence: median 0.216 p90 0.255 (real median 0.072)

-- A2. per-train H1 (trains of >=12 thoughts) --
73 trains; H1 median 0.040; Spearman(H1, flag-frac) -0.017; Spearman(H1, length) +0.335
  highest H1: train t_303047 n=15 H1=0.111 flag-frac=0.00 consec-cos=0.61
  highest H1: train t_6de07d n=13 H1=0.098 flag-frac=0.00 consec-cos=0.58
  highest H1: train t_9cd739 n=22 H1=0.096 flag-frac=0.00 consec-cos=0.53

== B. DMD / Koopman modes ==
synthetic recovery (planted oscillation, window 60, d=384):
  period  4 noise 0.5: recovered within 15% in 100% of runs; median radius 1.00
  period  4 noise 1.5: recovered within 15% in 100% of runs; median radius 0.99
  period  4 noise 3.0: recovered within 15% in 100% of runs; median radius 0.95
  period  8 noise 0.5: recovered within 15% in 100% of runs; median radius 1.00
  period  8 noise 1.5: recovered within 15% in 100% of runs; median radius 0.99
  period  8 noise 3.0: recovered within 15% in 100% of runs; median radius 0.95
  period 16 noise 0.5: recovered within 15% in 100% of runs; median radius 1.00
  period 16 noise 1.5: recovered within 15% in 100% of runs; median radius 0.99
  period 16 noise 3.0: recovered within 15% in 100% of runs; median radius 0.94
real windows 196 (W=60): strongest oscillatory-mode radius median 0.39 p90 0.59
order-shuffled null:                   median 0.32 p90 0.41
fraction with radius>=0.9: real 0.0% vs shuffled 0.0%; radius>1.0: real 0.0% vs shuffled 0.0%

== C. Ollivier-Ricci curvature on memory_edges ==
graph: 21011 nodes, 27972 undirected edges, max degree 1481, components 817
computed 1500 edges (degree<=150 endpoints) in 7s
curvature: min -0.87 p10 -0.47 median +0.01 p90 +0.17 max +1.00;  negative 35%, near-zero 38%, positive 27%
  resolves               n= 485 median kappa +0.01  neg 37%
  transformed_into       n= 308 median kappa +0.01  neg 30%
  dreamt_from            n= 292 median kappa -0.25  neg 74%
  answers                n= 162 median kappa +0.04  neg 0%
  part_of                n=  99 median kappa +0.08  neg 16%
  t4_crossing_evidence   n=  74 median kappa +0.01  neg 14%
  kept_from              n=  44 median kappa +0.25  neg 0%
  co_recalled_developing n=  31 median kappa +0.16  neg 39%
Louvain communities: 864;  edges crossing communities: overall 2.7%, among negative-kappa 7.4%, among positive-kappa 0.3%
Spearman(kappa, max endpoint degree) = -0.43;  (kappa, min endpoint degree) = -0.64
edges with both endpoints degree>=2: 777;  negative among them 68%; cross-community among negative 7.4% vs among positive 0.8%
(interpretation: negative edges bridging communities more than positive ones = curvature adds real bridge information beyond degree)
```
