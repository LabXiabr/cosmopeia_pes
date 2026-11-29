#!/usr/bin/env python3
"""Materializa o recorte 20261129 sem modificar a Silver V3."""
import argparse, csv, json, hashlib, io, zipfile
from pathlib import Path
from collections import Counter
import sys
csv.field_size_limit(sys.maxsize)
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ANALISE = REPO / "analises/saude_digital/conciliacao_20261129"
def reader(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))
def write(path, rows):
    if not rows:
        raise ValueError("Tabela vazia: " + str(path))
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", required=True, type=Path, help="ZIP original ou diretorio extraido da Silver V3")
    ap.add_argument("--out", required=True, type=Path, help="novo diretorio de saida")
    args = ap.parse_args()
    m = json.loads((HERE / "manifesto.json").read_text(encoding="utf-8"))
    if args.corpus.is_file():
        with args.corpus.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != m["input_sha256"]:
            raise ValueError("ZIP diferente do corpus V3 auditado; nao aplicar automaticamente")
        with zipfile.ZipFile(args.corpus) as z:
            def load(name):
                with io.TextIOWrapper(z.open(name), encoding="utf-8-sig", newline="") as f:
                    return list(csv.DictReader(f, delimiter=";"))
            rows, status, audit = map(load, ["meta_matriz.csv", "curadoria_status_extrato.csv", "auditoria_extratos.csv"])
    else:
        rows, status, audit = (reader(args.corpus / n) for n in ["meta_matriz.csv", "curadoria_status_extrato.csv", "auditoria_extratos.csv"])
    obs = {r["id_observacao"]: r for r in audit}
    base = {r["uf"]: r["ultima_aprovada_declarada_id_matriz"] or obs[r["id_observacao_recente_portal"]]["id_matriz"] for r in status}
    initial = [r for r in rows if r["id_matriz"] == base[r["uf"]]]
    assert dict(Counter(r["uf"] for r in initial)) == m["baseline_uf"], "Base diferente da V3 auditada"
    base["PE"] = m["PE"]["id_matriz"]
    base["TO"] = m["TO"]["id_matriz"]
    codes = set(m["TO"]["codigos_conciliados"])
    selected = [r for r in rows if r["id_matriz"] == base[r["uf"]] and (r["uf"] != "TO" or r["codigo_meta"] in codes)]
    assert dict(Counter(r["uf"] for r in selected)) == m["revisao_uf"]
    byid = {r["id_meta_matriz"]: r for r in selected}
    assert len(byid) == m["denominador"]
    classified = reader(ANALISE / "classificacao_341.csv")
    byclass = {r["id_meta_matriz"]: r for r in classified}
    assert len(byclass) == len(classified) == m["recorte"]
    assert set(byclass) <= set(byid)
    assert dict(Counter(r["classe_nova"] for r in classified)) == m["classes"]
    pe_decisions = reader(HERE / "decisoes_PE.csv")
    assert len(pe_decisions) == 77
    assert {r["codigo_meta"] for r in pe_decisions} == {r["codigo_meta"] for r in selected if r["uf"] == "PE"}
    assert {r["codigo_meta"] for r in pe_decisions if r["incluir"] == "1"} == {r["codigo_meta"] for r in classified if r["uf"] == "PE"}
    # Source fields always taken from the frozen corpus; manual classifications from the published CSV.
    joined = []
    for r in selected:
        a = byclass.get(r["id_meta_matriz"], {})
        joined.append(dict(r, recorte_saude_digital=int(bool(a)), classe_nova=a.get("classe_nova", ""), macrotemas_propostos=a.get("macrotemas_propostos", ""), justificativa_nova=a.get("justificativa_nova", "")))
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out / "domi_selecao_20261129.csv", joined)
    write(args.out / "recorte_saude_digital_20261129.csv", [r for r in joined if r["recorte_saude_digital"]])
    write(args.out / "selecao_uf.csv", [dict(uf=uf, id_matriz=base[uf], n_registros=m["revisao_uf"][uf], n_recorte=sum(r["uf"] == uf for r in classified)) for uf in sorted(base)])
    (args.out / "manifesto.json").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: {len(selected)} registros, {len(classified)} no recorte. Saida: {args.out}")
if __name__ == "__main__":
    main()
