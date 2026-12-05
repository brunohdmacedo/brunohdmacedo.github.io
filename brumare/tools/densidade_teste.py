#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""SO PARA TESTES (CI): escreve um par defeito/puro SINTETICO na mesma celula a partir de um CHGCAR,
subtraindo uma gaussiana conhecida no dopante. Nao e resultado fisico.

    python tools/densidade_teste.py tests/data/bader_MgH2_Fe/CHGCAR tests/data/castep_MgH2_Fe/mgh2_Fe Fe saida/
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import brumare as b

chg, seed, el, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
G = b.read_density(chg); st = b.struct_of(seed)
n = np.array(G["n"]); i = list(st["sp"]).index(el)
fr = np.indices(n).reshape(3, -1).T / n - G["chg_f"][i]; fr -= np.round(fr)
D = (0.4 * np.exp(-np.linalg.norm(fr @ G["lat"], axis=1) ** 2 / (2 * 0.5 ** 2))).reshape(tuple(n))
stc = dict(st, f=G["chg_f"])
b.write_chgcar(os.path.join(out, "CHGCAR_def"), stc, G, G["rho"], title="defeito (teste)")
b.write_chgcar(os.path.join(out, "CHGCAR_puro"), stc, G, G["rho"] - D, title="puro SINTETICO (teste)")
print("ok:", os.path.join(out, "CHGCAR_def"), os.path.join(out, "CHGCAR_puro"))
