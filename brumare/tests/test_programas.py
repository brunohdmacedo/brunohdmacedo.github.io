"""3.0.1: leitura de CP2K, ABINIT, FHI-aims, Elk, exciting, Gaussian e Molden com arquivos reais
(testes e exemplos publicos dos proprios programas; origem em tests/data/programas/ORIGEM.md).
Os valores de referencia sao os que cada programa escreveu na propria saida."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import brumare as bm  # noqa: E402

D = os.path.join(RAIZ, "tests", "data", "programas")


def carrega(rel):
    bm._VIRT.clear()
    s, ds, code = bm.load_novo(os.path.join(D, rel))
    return s, ds, code, bm._VIRT[s + ".bands"]


def ev(x):
    return x * bm.HA2EV


def gap(B):
    """Gap N -> N+1 (como o resumo), com a contagem de eletrons do proprio arquivo."""
    h = B["hdr"]; e = B["eig"] * bm.HA2EV; out = []
    for s in range(h["ns"]):
        N = int(round(h["nelec"][s] / (2 if h["ns"] == 1 and not h.get("spinor") else 1)))
        out.append(float(e[s][:, N].min() - e[s][:, N - 1].max()))
    return out


def test_cp2k_bandas_rotulos_e_fermi():
    s, ds, code, B = carrega("cp2k/Si")
    assert code == "CP2K" and B["hdr"]["ns"] == 2 and B["hdr"]["nk"] == 20
    assert ev(B["hdr"]["efermi"][0]) == pytest.approx(5.095958, abs=1e-6)       # "Fermi Energy [eV] :    5.095958"
    labs = {l for _, l in B["labelmap"]}
    assert {"Γ", "X", "W", "K", "L", "U"} <= labs
    assert bm._VIRT[s + ".cell"]["struct"]["sp"] == ["Si", "Si"]
    assert bm._VIRT.get(s + "_PDOS.pdos_bin") is not None                      # PDOS do .pdos (so ALPHA): calculo separado
    assert ds is None


def test_abinit_datasets_caminho_e_malha():
    s, ds, code, B = carrega("abinit/tbase3_5.abo")
    assert s.endswith("_DS2") and ds.endswith("_DS1")
    assert B["hdr"]["nk"] == 39 and B["hdr"]["nelec"] == [8]
    assert B["hdr"]["efermi"][0] == pytest.approx(0.16832)                        # "Fermi (or HOMO) energy (hartree) = 0.16832"
    assert B.get("pre") is None                                                   # kptopt2 = -3: caminho
    lat = bm._VIRT[s + ".cell"]["struct"]["lat"]
    assert abs(np.linalg.det(lat)) == pytest.approx((10.195 * bm.BOHR2ANG) ** 3 / 4, rel=1e-6)


def test_abinit_metal_com_ocupacoes():
    s, ds, code, B = carrega("abinit/mgb2_scf.abo")
    assert bm._VIRT[s + ".cell"]["struct"]["sp"] == ["Mg", "B", "B"]
    assert B["hdr"]["nelec"] == [8] and B["hdr"]["nk"] == 40


def test_fhiaims_bandas_somam_mu_e_batem_com_o_homo():
    s, ds, code, B = carrega("fhi-aims/Si")
    assert ev(B["hdr"]["efermi"][0]) == pytest.approx(-5.730854, abs=1e-6)       # "Chemical potential is -5.730854 eV"
    e = B["eig"][0] * bm.HA2EV
    assert e[:, 13].max() == pytest.approx(-6.02130240, abs=2e-3)                 # "Highest occupied state : -6.02130240 eV"
    assert B["hdr"]["nelec"] == [28]
    assert gap(B)[0] == pytest.approx(0.6068, abs=1e-3)


def test_fhiaims_saida_principal_e_pdos_por_especie():
    s, ds, code, B = carrega("fhi-aims/NaCl")
    assert gap(B)[0] == pytest.approx(5.06539331, abs=1e-4)                       # "ESTIMATED overall HOMO-LUMO gap: 5.06539331 eV"
    P = bm._VIRT[s + ".pdos_bin"]
    assert P.get("curves") is not None and set(P["curves"]["orbs"][i]["sp"] for i in range(len(P["curves"]["orbs"]))) == {"Na", "Cl"}


def test_fhiaims_spin():
    s, ds, code, B = carrega("fhi-aims/Fe_spin")
    assert B["hdr"]["ns"] == 2 and bm._VIRT[s + ".pdos_bin"]["curves"]["ns"] == 2


def test_exciting_rotulos_do_programa():
    s, ds, code, B = carrega("exciting/Al")
    assert code == "exciting" and B["hdr"]["nk"] == 100
    assert {l for _, l in B["labelmap"]} >= {"W", "L", "Γ", "X", "K"}
    assert ev(B["hdr"]["efermi"][0]) == pytest.approx(0.2591982204 * bm.HA2EV, abs=1e-6)


def test_exciting_spin_colinear_em_duas_metades():
    s, ds, code, B = carrega("exciting/CeO2")
    assert B["hdr"]["ns"] == 2 and B["hdr"]["nelec"] == [12, 12]                  # carga de valencia 74 - 50 = 24
    assert min(gap(B)) > 0


def test_elk_gap_igual_ao_do_programa():
    s, ds, code, B = carrega("elk/GaAs")
    assert code == "Elk" and B["hdr"]["nelec"] == [28]
    assert gap(B)[0] == pytest.approx(0.5011830783e-01 * bm.HA2EV, abs=1e-4)      # INFO.OUT: "Estimated indirect band gap"
    assert bm._VIRT[s + ".pdos_bin"]["curves"]["data"].shape[0] == 32             # 2 atomos x 16 (l <= 3, m)


def test_gaussian_fchk_e_log():
    s, ds, code, B = carrega("gaussian/water_ccpvdz_pure_hf_g03.fchk")
    assert B["hdr"]["nelec"] == [10.0] and B["hdr"]["efermi"][0] == pytest.approx(-4.92350776e-01)
    s, ds, code, B = carrega("gaussian/Al_scf.out")
    assert code == "Gaussian" and bm._VIRT[s + ".cell"]["struct"]["sp"] == ["Al"]


def test_molden():
    s, ds, code, B = carrega("molden/nh3_orca.molden")
    assert code == "Molden (ORCA)" and B["hdr"]["nelec"] == [10.0]
    assert bm._VIRT[s + ".cell"]["struct"]["sp"] == ["N", "H", "H", "H"]


CASOS = ["cp2k/Si", "abinit/tbase3_5.abo", "abinit/mgb2_scf.abo", "fhi-aims/Si", "fhi-aims/NaCl", "fhi-aims/Fe_spin", "exciting/Al",
         "exciting/CeO2", "elk/GaAs", "gaussian/water_ccpvdz_pure_hf_g03.fchk", "gaussian/Al_scf.out", "molden/nh3_orca.molden"]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js nao instalado")
@pytest.mark.parametrize("rel", CASOS)
def test_pagina_le_os_mesmos_numeros(rel, tmp_path):
    sys.path.insert(0, os.path.join(RAIZ, "tools"))
    import js_programas
    js = tmp_path / "programas.js"
    js.write_text(js_programas.script(), encoding="utf-8")
    r = subprocess.run(["node", str(js), os.path.join(D, rel)], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr
    W = json.loads(r.stdout)
    s, ds, code, B = carrega(rel)
    w = W[0]
    h = B["hdr"]
    assert w["code"] == code and w["ns"] == h["ns"] and w["nk"] == h["nk"] and w["nb"] == B["eig"].shape[2]
    assert w["nelec"] == pytest.approx(h["nelec"], abs=1e-6)
    assert w["efermi"] == pytest.approx(h["efermi"], abs=1e-9)
    assert w["spinor"] == bool(h.get("spinor"))
    assert w["soma"] == pytest.approx(float(np.nansum(B["eig"])), rel=1e-9, abs=1e-6)
