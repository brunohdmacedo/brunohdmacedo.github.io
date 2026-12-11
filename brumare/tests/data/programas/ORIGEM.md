# Origem dos arquivos de teste (tests/data/programas)

Arquivos copiados sem alteração de repositórios públicos: testes e exemplos dos próprios programas ou de leitores conhecidos
(pymatgen, NOMAD, cclib, aim2dat, iodata, jarvis-tools). Nenhum dado foi gerado ou editado; cada arquivo mantém a licença do repositório de origem.
Removidos só arquivos grandes que o BrUMaRe não usa (dos.xml, info.xml e um .zip do exemplo de CeO2). Alguns arquivos foram renomeados para não colidir (ex.: output.ref → scf-property.ref).

Cada pasta com nome de material é um cálculo: arraste a pasta inteira para o BrUMaRe (ou `brumare pasta/`). Arquivos soltos (moléculas, .abo, .gpw) são um cálculo cada.

| Pasta | Arquivo | Material | Licença | Origem |
|---|---|---|---|---|
| cp2k/Si | `BAND.bs` | Si | MIT | [pymatgen-test-files](https://github.com/materialsproject/pymatgen-test-files/blob/85005108e99e40cbd59e78f067459b0ca664efc6/io/cp2k/BAND.bs) |
| cp2k/Si | `CP2K-1.dos` | Si | MIT | [pymatgen-test-files](https://github.com/materialsproject/pymatgen-test-files/blob/85005108e99e40cbd59e78f067459b0ca664efc6/io/cp2k/CP2K-1.dos) |
| cp2k/Si | `Static-ALPHA_k1-1.pdos` | Si | MIT | [pymatgen-test-files](https://github.com/materialsproject/pymatgen-test-files/blob/85005108e99e40cbd59e78f067459b0ca664efc6/io/cp2k/Static-ALPHA_k1-1.pdos) |
| cp2k/Si | `cp2k.out` | Si | MIT | [pymatgen-test-files](https://github.com/materialsproject/pymatgen-test-files/blob/85005108e99e40cbd59e78f067459b0ca664efc6/io/cp2k/cp2k.out) |
| cp2k/grafeno | `Grafene15x15-alone-smear-cell-opt.out` | grafeno 15×15 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/cp2k/graphene_15x15_pdos/Grafene15x15-alone-smear-cell-opt.out) |
| cp2k/grafeno | `GrafeneAloneSmearCellOpt-ALPHA_k1-1.pdos` | grafeno 15×15 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/cp2k/graphene_15x15_pdos/GrafeneAloneSmearCellOpt-ALPHA_k1-1.pdos) |
| cp2k/grafeno | `GrafeneAloneSmearCellOpt-BETA_k1-1.pdos` | grafeno 15×15 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/cp2k/graphene_15x15_pdos/GrafeneAloneSmearCellOpt-BETA_k1-1.pdos) |
| abinit | `tbase3_5.abo` | — | GPL-3.0 | [abinit](https://github.com/abinit/abinit/blob/edbeb6602f0856ff3d74d9b7c6cec29eb01fff99/tests/tutorial/Refs/tbase3_5.abo) |
| abinit | `mgb2_scf.abo` | — | MIT | [pymatgen-test-files](https://github.com/materialsproject/pymatgen-test-files/blob/85005108e99e40cbd59e78f067459b0ca664efc6/io/abinit/mgb2_scf.abo) |
| abinit | `t07o_DOS` | — | GPL-3.0 | [abinit](https://github.com/abinit/abinit/blob/edbeb6602f0856ff3d74d9b7c6cec29eb01fff99/tests/v1/Refs/t07o_DOS) |
| abinit | `t46o_DS2_DOS` | — | GPL-3.0 | [abinit](https://github.com/abinit/abinit/blob/edbeb6602f0856ff3d74d9b7c6cec29eb01fff99/tests/v3/Refs/t46o_DS2_DOS) |
| fhi-aims/Cs3Sb_SOC | `band1001.out` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/band1001.out) |
| fhi-aims/Cs3Sb_SOC | `band1002.out` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/band1002.out) |
| fhi-aims/Cs3Sb_SOC | `band1003.out` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/band1003.out) |
| fhi-aims/Cs3Sb_SOC | `band1004.out` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/band1004.out) |
| fhi-aims/Cs3Sb_SOC | `band1005.out` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/band1005.out) |
| fhi-aims/Cs3Sb_SOC | `control.in` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/control.in) |
| fhi-aims/Cs3Sb_SOC | `geometry.in` | Cs3Sb, spin–órbita | LGPL-2.1 | [aim2dat](https://github.com/aim2dat/aim2dat/blob/a842449d30bd24801254989ec1eb119388767d9e/example_notebooks/files/el_bands_fhi-aims/geometry.in) |
| fhi-aims/NaCl | `ClNa_dos.out` | NaCl | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/fhiaims/ClNa_dos/ClNa_dos.out) |
| fhi-aims/NaCl | `KS_DOS_total.dat` | NaCl | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/fhiaims/ClNa_dos/KS_DOS_total.dat) |
| fhi-aims/NaCl | `Na_l_proj_dos.dat` | NaCl | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/fhiaims/ClNa_dos/Na_l_proj_dos.dat) |
| fhi-aims/NaCl | `Cl_l_proj_dos.dat` | NaCl | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/fhiaims/ClNa_dos/Cl_l_proj_dos.dat) |
| fhi-aims/Si | `Si_band_dos_v171221_1` | Si | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/tree/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/fhiaims/Si_band_dos_v171221_1) |
| fhi-aims/Fe_spin | `Fe_band_spinpol` | Fe (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/tree/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/fhiaims/Fe_band_spinpol) |
| exciting/Al | `input.xml` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/input.xml) |
| exciting/Al | `INFO.OUT` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/INFO.OUT) |
| exciting/Al | `EFERMI.OUT` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/EFERMI.OUT) |
| exciting/Al | `EIGVAL.OUT` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/EIGVAL.OUT) |
| exciting/Al | `TDOS.OUT` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/TDOS.OUT) |
| exciting/Al | `bandstructure.dat` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/bandstructure.dat) |
| exciting/Al | `bandstructure.xml` | Al | GPL-3.0 | [exciting](https://github.com/exciting/exciting/blob/49b8d08dcc9a0f4037366d9ca18644b16512bc40/test/test_farm/groundstate/PBE-Al/ref/bandstructure.xml) |
| exciting/CeO2 | `CeO_dos` | CeO2 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/tree/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/exciting/CeO_dos) |
| elk/GaAs | `elk.in` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/elk.in) |
| elk/GaAs | `INFO.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/INFO.OUT) |
| elk/GaAs | `EIGVAL.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/EIGVAL.OUT) |
| elk/GaAs | `EFERMI.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/EFERMI.OUT) |
| elk/GaAs | `KPOINTS.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/KPOINTS.OUT) |
| elk/GaAs | `GAP.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/GAP.OUT) |
| elk/GaAs | `TDOS.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/TDOS.OUT) |
| elk/GaAs | `PDOS_S01_A0001.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/PDOS_S01_A0001.OUT) |
| elk/GaAs | `PDOS_S02_A0001.OUT` | GaAs | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/elk/GaAs/PDOS_S02_A0001.OUT) |
| gaussian | `dvb_sp_revA.02.out` | — | BSD-3 | [cclib-data](https://github.com/cclib/cclib-data/blob/fe0f0f7fa4a36e3693a6ec36c5ce6250627bd7cf/Gaussian/Gaussian09/dvb_sp_revA.02.out) |
| gaussian | `dvb_mk.out` | — | BSD-3 | [cclib-data](https://github.com/cclib/cclib-data/blob/fe0f0f7fa4a36e3693a6ec36c5ce6250627bd7cf/Gaussian/Gaussian16/dvb_mk.out) |
| gaussian | `Al.out` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/gaussian/Al_scf/Al.out) |
| gaussian | `water_ccpvdz_pure_hf_g03.fchk` | — | LGPL-3.0 | [iodata](https://github.com/theochem/iodata/blob/25926adfa44a8001b4d0ff5ffcf650a5fd5ab396/iodata/test/data/water_ccpvdz_pure_hf_g03.fchk) |
| gaussian | `cubegen_h2o_5points.cube` | — | LGPL-3.0 | [iodata](https://github.com/theochem/iodata/blob/25926adfa44a8001b4d0ff5ffcf650a5fd5ab396/iodata/test/data/cubegen_h2o_5points.cube) |
| molden | `nh3_orca.molden` | — | LGPL-3.0 | [iodata](https://github.com/theochem/iodata/blob/25926adfa44a8001b4d0ff5ffcf650a5fd5ab396/iodata/test/data/nh3_orca.molden) |
| molden | `nh3_psi4.molden` | — | LGPL-3.0 | [iodata](https://github.com/theochem/iodata/blob/25926adfa44a8001b4d0ff5ffcf650a5fd5ab396/iodata/test/data/nh3_psi4.molden) |
| molden | `h2o_ccpvdz_cfour.molden` | — | LGPL-3.0 | [iodata](https://github.com/theochem/iodata/blob/25926adfa44a8001b4d0ff5ffcf650a5fd5ab396/iodata/test/data/h2o_ccpvdz_cfour.molden) |
| openmx/SiC | `sic_primitive.out` | SiC (spin não colinear) | GPL-3.0 | [pranabdas](https://github.com/pranabdas/openmx/blob/d08e7ffab8cf981ce1a0e2b1db2c2383826b6906/src/SiC/sic_primitive.out) |
| openmx/SiC | `sic_primitive.BANDDAT1` | SiC (spin não colinear) | GPL-3.0 | [pranabdas](https://github.com/pranabdas/openmx/blob/d08e7ffab8cf981ce1a0e2b1db2c2383826b6906/src/SiC/sic_primitive.BANDDAT1) |
| openmx/diamante | `diamond.BANDDAT1` | diamante | GPL-3.0 | [pranabdas](https://github.com/pranabdas/openmx/blob/d08e7ffab8cf981ce1a0e2b1db2c2383826b6906/src/diamond/diamond.BANDDAT1) |
| openmx/diamante | `diamond.DOS.Tetrahedron` | diamante | GPL-3.0 | [pranabdas](https://github.com/pranabdas/openmx/blob/d08e7ffab8cf981ce1a0e2b1db2c2383826b6906/src/diamond/diamond.DOS.Tetrahedron) |
| openmx/CrO2 | `CrO2.out` | CrO2 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/openmx/CrO2_single_point/CrO2.out) |
| openmx/CrO2 | `CrO2.dat` | CrO2 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/openmx/CrO2_single_point/CrO2.dat) |
| openmx/CrO2 | `CrO2.DOS.Gaussian` | CrO2 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/openmx/CrO2_single_point/CrO2.DOS.Gaussian) |
| dftb+/TiO2 | `TiO2_band.out` | TiO2 | LGPL-3.0 | [dftbplus](https://github.com/dftbplus/dftbplus/blob/949c2485f625fff1a70e1136c25fd9ef9ab230c4/test/tools/dptools/dp_dos/TiO2_band.out) |
| dftb+/TiO2 | `TiO2.dat` | TiO2 | LGPL-3.0 | [dftbplus](https://github.com/dftbplus/dftbplus/blob/949c2485f625fff1a70e1136c25fd9ef9ab230c4/test/tools/dptools/dp_dos/TiO2.dat) |
| dftb+/simples | `band.out` | — | LGPL-3.0 | [dftbplus](https://github.com/dftbplus/dftbplus/blob/949c2485f625fff1a70e1136c25fd9ef9ab230c4/test/tools/dptools/dp_bands/band.out) |
| crystal/NaCl | `NaCl.out` | NaCl (HF) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/crystal/dos/nacl_hf/NaCl.out) |
| crystal/NaCl | `NaCl_dat.BAND` | NaCl (HF) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/crystal/dos/nacl_hf/NaCl_dat.BAND) |
| crystal/NaCl | `NaCl_dat.DOSS` | NaCl (HF) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/crystal/dos/nacl_hf/NaCl_dat.DOSS) |
| crystal/NaCl | `NaCl.f25` | NaCl (HF) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/crystal/dos/nacl_hf/NaCl.f25) |
| crystal/MgO_so_DOS | `main.out` | MgO (só DOS: não forma cálculo sozinho) | LGPL-3.0 | [aiida-crystal17](https://github.com/aiidaplugins/aiida-crystal17/blob/c6642adc1636c3be968c5bed5ed7d4ccc389ac1c/aiida_crystal17/tests/raw_files/doss/mgo_sto3g_scf/main.out) |
| crystal/MgO_so_DOS | `DOSS.DAT` | MgO (só DOS: não forma cálculo sozinho) | LGPL-3.0 | [aiida-crystal17](https://github.com/aiidaplugins/aiida-crystal17/blob/c6642adc1636c3be968c5bed5ed7d4ccc389ac1c/aiida_crystal17/tests/raw_files/doss/mgo_sto3g_scf/DOSS.DAT) |
| crystal/MgO_so_DOS | `fort.25` | MgO (só DOS: não forma cálculo sozinho) | LGPL-3.0 | [aiida-crystal17](https://github.com/aiidaplugins/aiida-crystal17/blob/c6642adc1636c3be968c5bed5ed7d4ccc389ac1c/aiida_crystal17/tests/raw_files/doss/mgo_sto3g_scf/fort.25) |
| wien2k/CrO2 | `dos` | CrO2 (spin) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/tree/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/wien2k/dos) |
| wien2k/mBJ | `64k_8Rk_mBJkol.struct` | — (mBJ) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/wien2k/eigenvalues/64k_8Rk_mBJkol.struct) |
| wien2k/mBJ | `64k_8Rk_mBJkol.scf` | — (mBJ) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/wien2k/eigenvalues/64k_8Rk_mBJkol.scf) |
| wien2k/mBJ | `64k_8Rk_mBJkol.energy` | — (mBJ) | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/wien2k/eigenvalues/64k_8Rk_mBJkol.energy) |
| wien2k/FeSe | `FeSe.energy` | FeSe | NIST (domínio público) | [usnistgov](https://github.com/usnistgov/jarvis/blob/3b0c9d0f0c15759135de857dbc93e010db01eb29/jarvis/tests/testfiles/io/wien2k/FeSe.energy) |
| wien2k/FeSe | `FeSe.scf` | FeSe | NIST (domínio público) | [usnistgov](https://github.com/usnistgov/jarvis/blob/3b0c9d0f0c15759135de857dbc93e010db01eb29/jarvis/tests/testfiles/io/wien2k/FeSe.scf) |
| wien2k/spaghetti | `ICSD-42662.spaghetti_ene` | ICSD-42662 | NIST (domínio público) | [usnistgov](https://github.com/usnistgov/jarvis/blob/3b0c9d0f0c15759135de857dbc93e010db01eb29/jarvis/tests/testfiles/io/wien2k/ICSD-42662.spaghetti_ene) |
| gpaw | `Si_pw.gpw2` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/gpaw/Si_pw.gpw2) |
| gpaw | `Si_lcao.gpw2` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/gpaw/Si_lcao.gpw2) |
| gpaw | `H2_fd.gpw2` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/gpaw/H2_fd.gpw2) |
| gpaw | `Fe2.gpw` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/gpaw/Fe2.gpw) |
| gpaw | `H2.gpw` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/gpaw/H2.gpw) |
| wannier90/Si | `silicon.win` | Si | GPL-2.0 | [wannier90](https://github.com/wannier-developers/wannier90/blob/2a24ba4bf8fd0413b34f3e1e0c9ec3c8962d3eb7/test-suite/tests/testw90_example03_bands_plot/silicon.win) |
| wannier90/Si | `silicon.eig` | Si | GPL-2.0 | [wannier90](https://github.com/wannier-developers/wannier90/blob/2a24ba4bf8fd0413b34f3e1e0c9ec3c8962d3eb7/test-suite/tests/testw90_example03_bands_plot/silicon.eig) |
| wannier90/Si | `silicon_band.dat` | Si | GPL-2.0 | [wannier90](https://github.com/wannier-developers/wannier90/blob/2a24ba4bf8fd0413b34f3e1e0c9ec3c8962d3eb7/test-suite/tests/testw90_example03_bands_plot/benchmark/silicon_band.dat) |
| wannier90/Cu | `copper.win` | Cu | GPL-2.0 | [wannier90](https://github.com/wannier-developers/wannier90/blob/2a24ba4bf8fd0413b34f3e1e0c9ec3c8962d3eb7/test-suite/tests/testpostw90_example04_dos/copper.win) |
| wannier90/Cu | `copper.eig` | Cu | GPL-2.0 | [wannier90](https://github.com/wannier-developers/wannier90/blob/2a24ba4bf8fd0413b34f3e1e0c9ec3c8962d3eb7/test-suite/tests/testpostw90_example04_dos/copper.eig) |
| wannier90/Cu | `copper-dos.dat` | Cu | GPL-2.0 | [wannier90](https://github.com/wannier-developers/wannier90/blob/2a24ba4bf8fd0413b34f3e1e0c9ec3c8962d3eb7/test-suite/tests/testpostw90_example04_dos/benchmark/copper-dos.dat) |
| nwchem | `dvb_sp_ks_warnings.out` | — | BSD-3 | [cclib-data](https://github.com/cclib/cclib-data/blob/fe0f0f7fa4a36e3693a6ec36c5ce6250627bd7cf/NWChem/NWChem6.0/dvb_sp_ks_warnings.out) |
| nwchem | `1801.out` | — | BSD-3 | [cclib-data](https://github.com/cclib/cclib-data/blob/fe0f0f7fa4a36e3693a6ec36c5ce6250627bd7cf/NWChem/NWChem7.3/1801.out) |
| nwchem | `pw.out` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/nwchem/pw.out) |
| nwchem | `output.out` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/nwchem/scf_uhf/output.out) |
| psi4 | `dvb_sp_rks.out` | — | BSD-3 | [cclib-data](https://github.com/cclib/cclib-data/blob/fe0f0f7fa4a36e3693a6ec36c5ce6250627bd7cf/Psi4/Psi4-1.0/dvb_sp_rks.out) |
| psi4 | `output.ref` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/psi4/dft-b3lyp/output.ref) |
| psi4 | `output.ref` | — | Apache-2.0 | [nomad-coe](https://github.com/nomad-coe/electronic-parsers/blob/1c0e43a9c6a54bdb19635d3536fb2a487f534c57/tests/data/psi4/scf-property/output.ref) |
| xtb | `1448.out` | — | BSD-3 | [cclib-data](https://github.com/cclib/cclib-data/blob/fe0f0f7fa4a36e3693a6ec36c5ce6250627bd7cf/XTB/basicXTB6.5.1/1448.out) |
