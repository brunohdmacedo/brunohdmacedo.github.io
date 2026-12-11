"""3.0.2: OpenMX, DFTB+, CRYSTAL, WIEN2k, GPAW, Wannier90, NWChem, Psi4 e xtb, e a DOS escrita pelo proprio programa.
Arquivos reais (testes e exemplos publicos; origem em tests/data/programas/ORIGEM.md). Referencias: o que cada programa escreveu."""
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


def gap(B):
    h = B["hdr"]; e = B["eig"] * bm.HA2EV; out = []
    for s in range(h["ns"]):
        N = int(round(h["nelec"][s] / (2 if h["ns"] == 1 and not h.get("spinor") else 1)))
        out.append(float(np.nanmin(e[s][:, N]) - np.nanmax(e[s][:, N - 1])))
    return out


def test_openmx_caminho_do_input_e_spinores():
    s, ds, code, B = carrega("openmx/SiC")
    assert code == "OpenMX" and B["hdr"]["spinor"] and B["hdr"]["nelec"] == [8]
    assert B["hdr"]["efermi"][0] == pytest.approx(-0.129254192798)           # "Chemical potential (Hartree)"
    assert {l for _, l in B["labelmap"]} >= {"K", "Γ", "M"}
    assert ds is not None and bm._VIRT[ds + ".bands"]["hdr"]["nk"] == 100     # malha do SCF listada na saida


def test_openmx_spin_e_dos_do_programa():
    s, ds, code, B = carrega("openmx/CrO2")
    assert B["hdr"]["ns"] == 2 and sum(B["hdr"]["nelec"]) == pytest.approx(52, abs=0.1)   # "Number of States = 52"
    assert B["dos_prog"]["ns"] == 2 and bm._VIRT[s + ".cell"]["struct"]["sp"].count("O") == 4


def test_dftb_band_out_e_dp_dos():
    s, ds, code, B = carrega("dftb/TiO2")
    assert code == "DFTB+" and B["hdr"]["nelec"] == [32] and B["dos_prog"] is not None


def test_crystal_bandas_rotulos_e_vbm():
    s, ds, code, B = carrega("crystal/NaCl")
    assert B["hdr"]["nk"] == 61 and {l for _, l in B["labelmap"]} >= {"Γ", "X", "W", "L"}
    assert B["eig"][0][:, 13].max() == pytest.approx(-3.9685829e-01, abs=2e-4)   # "TOP OF VALENCE BANDS ... EIG"
    assert B["hdr"]["nelec"] == [28]


def test_crystal_fort25_igual_ao_doss_dat():
    pasta = os.path.join(D, "crystal", "MgO_dos")
    f = bm._crystal_f25_dos(open(os.path.join(pasta, "fort.25")).read(), "fort.25")
    d = bm._colunas(os.path.join(pasta, "DOSS.DAT"), 2)
    assert np.allclose(f["data"][0], d[:, -1] / bm.HA2EV, rtol=1e-3, atol=1e-4)
    assert np.allclose(f["E"], (d[:, 0] - 1.46501e-01) * bm.HA2EV, atol=2e-3)


def test_wien2k_struct_scf_energy_e_pdos():
    s, ds, code, B = carrega("wien2k/CrO2")
    assert B["hdr"]["ns"] == 2 and B["hdr"]["efermi"][0] == pytest.approx(0.4716718359 / 2)   # ultimo :FER (Ry)
    st = bm._VIRT[s + ".cell"]["struct"]
    assert sorted(st["sp"]) == ["Cr", "Cr", "O", "O", "O", "O"]
    P = bm._VIRT[s + ".pdos_bin"]["curves"]
    assert P["ns"] == 2 and {o["sp"] for o in P["orbs"]} == {"Cr", "O"}


def test_wien2k_spaghetti():
    s, ds, code, B = carrega("wien2k/spaghetti")
    assert B["eig"].shape == (1, 111, 40) and len(B["pre"][1]) > 2


def test_gpaw_ulm_e_tar():
    s, ds, code, B = carrega("gpaw/Si_pw.gpw2")
    assert code == "GPAW" and B["hdr"]["efermi"][0] * bm.HA2EV == pytest.approx(5.3717743691246449)
    s, ds, code, B = carrega("gpaw/Fe2.gpw")
    assert B["hdr"]["ns"] == 2 and B["kw"].sum() == pytest.approx(1.0) and B["hdr"]["efermi"][0] == pytest.approx(0.33727538827365727)
    s, ds, code, B = carrega("gpaw/H2_fd.gpw2")
    assert B["hdr"]["nelec"] == [1.0, 1.0]                                    # molecula (sem periodicidade)


def test_wannier90_caminho_do_win():
    s, ds, code, B = carrega("w90/Si")
    x, ticks, labs = B["pre"]
    assert labs[0] == "L" and "Γ" in labs and ticks[-1] == pytest.approx(x[-1])
    s, ds, code, B = carrega("w90/Cu")
    assert B["dos_prog"] is not None


def test_moleculas_nwchem_psi4_xtb():
    s, ds, code, B = carrega("nwchem/pw.out")
    assert B["hdr"]["nelec"] == [7.0, 5.0]
    s, ds, code, B = carrega("nwchem/scf_uhf.out")
    assert B["hdr"]["ns"] == 2
    s, ds, code, B = carrega("psi4/scf-property.ref")
    assert B["hdr"]["nelec"] == [5.0, 3.0]                                    # tripleto
    s, ds, code, B = carrega("xtb/1448.out")
    assert gap(B)[0] == pytest.approx(5.278538886532, abs=1e-3)               # ":: HOMO-LUMO gap 5.278538886532 eV"


def test_cli_escreve_dos_do_programa(tmp_path):
    bm._VIRT.clear()
    out = tmp_path / "o"
    subprocess.run([sys.executable, os.path.join(RAIZ, "brumare.py"), os.path.join(D, "openmx", "CrO2"), "--outdir", str(out)],
                   check=True, capture_output=True, timeout=600)
    assert any(f.endswith("dos_programa.dat") for f in os.listdir(out))


CASOS = ["openmx/SiC", "openmx/CrO2", "dftb/TiO2", "crystal/NaCl", "wien2k/CrO2", "wien2k/spaghetti", "gpaw/Si_pw.gpw2", "gpaw/Fe2.gpw",
         "gpaw/H2_fd.gpw2", "w90/Si", "w90/Cu", "nwchem/pw.out", "nwchem/scf_uhf.out", "psi4/scf-property.ref", "xtb/1448.out"]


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
    bm._VIRT.clear()
    s, ds, code = bm.load_novo(os.path.join(D, rel))
    for w, x in zip(W, [y for y in (s, ds) if y]):
        B = bm._VIRT[x + ".bands"]; h = B["hdr"]
        assert w["ns"] == h["ns"] and w["nk"] == h["nk"] and w["nb"] == B["eig"].shape[2]
        assert w["nelec"] == pytest.approx(h["nelec"], abs=1e-5)
        assert w["efermi"] == pytest.approx(h["efermi"], abs=1e-9)
        assert w["soma"] == pytest.approx(float(np.nansum(B["eig"])), rel=1e-9, abs=1e-6)
        dp = B.get("dos_prog")
        assert w["somaDP"] == pytest.approx(float(dp["data"].sum()) if dp else 0.0, rel=1e-6, abs=1e-6)
