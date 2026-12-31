```
graph 21011 nodes 27972 edges
Louvain communities 862; sizes top5 [1884, 1622, 1526, 1511, 1080]
walked uniform: 400 x 8 in 0s (kappa cache 0)
walked neg_curv: 400 x 8 in 85s (kappa cache 15266)
walked pos_curv: 400 x 8 in 91s (kappa cache 16847)
walked inv_degree: 400 x 8 in 91s (kappa cache 16847)
walked hub_pref: 400 x 8 in 91s (kappa cache 16847)
fragment nodes visited 3052, with 384-d embedding 2631

policy       comms/walk  leave-seed-comm  distinct-nodes  revisit%  frag-spread  cos-to-seed  mean-deg-visited
uniform           1.37           31.2%           7.05    21.7%       0.179       0.605        44.2
neg_curv          1.67           50.2%           7.67    14.8%       0.198       0.568        43.4
pos_curv          1.14           13.2%           6.23    30.8%       0.140       0.657        34.7
inv_degree        1.19           17.2%           6.32    29.8%       0.155       0.634        36.9
hub_pref          1.50           39.5%           7.38    18.0%       0.188       0.584        47.1
```
