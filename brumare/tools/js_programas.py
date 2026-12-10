"""Extrai do index.html os leitores 3.0.1 e 3.0.2 (todos os programas novos) e monta um script
para o Node: le uma pasta ou arquivo e imprime, em JSON, o resumo de cada calculo montado pela pagina.
Usado por tests/test_programas.py para conferir que a pagina e o brumare.py leem os mesmos numeros."""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def script():
    H = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()

    def ate(ini, fim):
        i = H.index(ini)
        return H[i:H.index(fim, i) + len(fim)]
    partes = [ate("const HA2EV = ", ";"), ate("const GAMMA = ", ";"), ate("function inv3(A){", "\n}"), ate("const SYMBOLS = (", ";"),
              H[H.index("/* ======================================================================\n   3.0.1:"):H.index("/* ---------- correção do gap: tesoura")]]
    return "\n".join(partes) + r"""
const fs = require('fs'), path = require('path');
const arqs = p => fs.statSync(p).isFile() ? [p] : fs.readdirSync(p).map(n => path.join(p, n)).filter(x => fs.statSync(x).isFile());
(async () => {
  const c = process.argv[2], dir = fs.statSync(c).isDirectory();
  const lista = arqs(c).map(fn => ({name: path.basename(fn), _rel: (dir ? path.basename(c) + '/' : '') + path.basename(fn), text: async () => fs.readFileSync(fn, 'latin1'), arrayBuffer: async () => { const b = fs.readFileSync(fn); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); }}));
  const {grupos} = await separarNovos(lista), out = [];
  for (const G of grupos) for (const r of lerGrupoNovo(G)){ const D = {name: r.nome}; genToSeed(D, r.R); const B = D.bands;
    let soma = 0; for (const x of B.eig) if (isFinite(x)) soma += x; const P = D.dosProg; let somaDP = 0; if (P) for (const y of P.data) for (const v of y) somaDP += v;
    out.push({nome: r.nome, dos: !!r.dos, code: D.code, ns: B.ns, nk: B.nk, nb: B.nb, nelec: B.nelec, efermi: B.efermi, spinor: !!B.spinor, soma,
      natom: D.cellS ? D.cellS.atoms.length : 0, pdos: D.pdos ? (D.pdos.curves ? 'curvas' : 'pesos') : null, norb: D.pdos ? D.pdos.norb : 0, dosProg: !!P, somaDP, natomos: D.castepS ? D.castepS.atoms.length : 0}); }
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e); process.exit(1); });
"""


if __name__ == "__main__":
    sys.stdout.write(script())
