#!/usr/bin/env python3
"""Auditoria de referencias, versoes e candidatos a revisao de equidade.
Somente leitura dos insumos. Nenhum vinculo textual e aceito automaticamente.
Python >= 3.11; pdftotext (poppler-utils) para a etapa opcional de texto.
"""
import argparse
import csv
import hashlib
import html
import io
import json
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(sys.maxsize)


def load_zip(z, name):
    with io.TextIOWrapper(z.open(name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def norm(s):
    s = unicodedata.normalize("NFKD", html.unescape(s or "")).casefold()
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", s))


def value_norm(field, s):
    # Numeric punctuation and zero vs missing are not normalized away.
    return norm(s) if field in {"meta_original", "indicador_original"} else " ".join((s or "").split())


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def grams(s, n=4):
    t = s.split()
    return {tuple(t[i:i+n]) for i in range(max(0, len(t)-n+1))}


def compare_page(query, pages, index):
    q = norm(query)
    if len(q) < 20:
        return 0, 0.0, "TEXTO_CURTO"
    for i, page in enumerate(pages, 1):
        if q in page:
            return i, 1.0, "LITERAL_NORMALIZADO"
    g = grams(q)
    scores = Counter(i for k in g for i in index.get(k, ()))
    if not g or not scores:
        return 0, 0.0, "SEM_CANDIDATO"
    i, n = scores.most_common(1)[0]
    return i, round(n/len(g), 4), "CANDIDATO_4GRAMAS"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, required=True)
    ap.add_argument("--integral", type=Path, required=True)
    ap.add_argument("--manifesto", type=Path, required=True)
    ap.add_argument("--referencias", type=Path)
    ap.add_argument("--texto", action="store_true", help="Extrair texto dos PDF de referencia e sugerir paginas de correspondencia")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    v = json.loads(a.manifesto.read_text(encoding="utf-8"))
    if sha(a.corpus) != v["input_sha256"] or sha(a.integral) != v["input_integral_sha256"]:
        raise SystemExit("ZIP diferente do snapshot V3; interrompido")
    if a.texto and (not a.referencias or not shutil.which("pdftotext")):
        raise SystemExit("--texto requer --referencias e pdftotext")
    with zipfile.ZipFile(a.corpus) as z:
        rows = load_zip(z, "meta_matriz.csv")
        obs = load_zip(z, "auditoria_extratos.csv")
        cur = load_zip(z, "curadoria_status_extrato.csv")
    with zipfile.ZipFile(a.integral) as z:
        docs = load_zip(z, "documentos.csv")
        sources = load_zip(z, "fontes.csv")
    doc_hash = defaultdict(list)
    doc_size = defaultdict(list)
    urls = defaultdict(set)
    for d in docs:
        doc_hash[(d["uf"], d["sha256"])].append(d)
        doc_size[(d["uf"], d["bytes"])].append(d)
    for s in sources:
        urls[s["id_documento"]].add(s["url"])
    bymat = defaultdict(list)
    for r in rows:
        bymat[r["id_matriz"]].append(r)
    oi = {r["id_observacao"]: r for r in obs}
    latest = {r["uf"]: oi[r["id_observacao_recente_portal"]] for r in cur}
    base = {r["uf"]: r["ultima_aprovada_declarada_id_matriz"] or latest[r["uf"]]["id_matriz"] for r in cur}
    base["PE"] = v["PE"]["id_matriz"]
    base["TO"] = v["TO"]["id_matriz"]
    to_codes = set(v["TO"]["codigos_conciliados"])
    selected = {uf: [r for r in bymat[mid] if uf != "TO" or r["codigo_meta"] in to_codes] for uf, mid in base.items()}
    if {uf: len(rr) for uf, rr in selected.items()} != v["revisao_uf"]:
        raise SystemExit("Selecao V2 divergente do manifesto")
    a.out.mkdir(parents=True, exist_ok=False)
    refs = []
    hashes = []
    if a.referencias:
        refs = sorted(a.referencias.glob("*.pdf"))
        if not refs:
            raise SystemExit("Nenhum PDF encontrado na pasta de referencias")
    for path in refs:
        uf = path.name[:2].upper()
        h = sha(path)
        identical = doc_hash[(uf, h)]
        same_size = doc_size[(uf, str(path.stat().st_size))]
        hits = identical or same_size
        hashes.append(dict(uf=uf, arquivo_referencia=path.name, bytes=path.stat().st_size, sha256=h,
                           resultado="SHA256_IDENTICO" if identical else "APENAS_TAMANHO" if same_size else "SEM_CORRESPONDENCIA_EXATA",
                           candidatos="|".join(d["arquivo"] for d in hits),
                           urls="|".join(sorted({u for d in hits for u in urls[d["id_documento"]]}))))
    write(a.out/"conferencia_hash.csv", ["uf","arquivo_referencia","bytes","sha256","resultado","candidatos","urls"], hashes)
    versions = []
    for o in sorted(obs, key=lambda r:(r["uf"],r["data_portal"],r["url"])):
        rr = bymat[o["id_matriz"]]
        versions.append(dict(o, n_enunciados_distintos=len({norm(r["meta_original"]) for r in rr}),
                             n_pares_distintos=len({(norm(r["meta_original"]),norm(r["indicador_original"])) for r in rr}),
                             n_codigos_distintos=len({r["codigo_meta"] for r in rr}),
                             n_selecao_v2=len(selected[o["uf"]]) if o["id_matriz"] == base[o["uf"]] else 0,
                             e_recente=int(o["id_observacao"]==latest[o["uf"]]["id_observacao"])))
    write(a.out/"versoes_uf.csv", list(versions[0]), versions)
    fields = ["meta_original","indicador_original","linha_base_valor","linha_base_ano","linha_base_unidade","meta_quadriênio","meta_unidade","meta_2024","meta_2025","meta_2026","meta_2027"]
    diffs = []
    changes = Counter()
    for uf in sorted(base):
        old = defaultdict(list)
        new = defaultdict(list)
        for r in selected[uf]: old[r["codigo_meta"]].append(r)
        for r in bymat[latest[uf]["id_matriz"]]: new[r["codigo_meta"]].append(r)
        for code in sorted(old.keys() | new.keys()):
            x,y = old[code],new[code]
            if len(x)>1 or len(y)>1: status = "CODIGO_MULTIPLO_REVER"
            elif not x: status = "SOMENTE_RECENTE"
            elif not y: status = "SOMENTE_V2"
            else: status = "ALTERADO_MESMO_CODIGO" if any(value_norm(f,x[0][f])!=value_norm(f,y[0][f]) for f in fields) else "SEM_ALTERACAO_NORMALIZADA"
            if status == "SEM_ALTERACAO_NORMALIZADA": continue
            changes[uf] += 1
            diffs.append(dict(uf=uf,codigo_meta=code,situacao=status,campos_alterados="|".join(f for f in fields if len(x)==len(y)==1 and value_norm(f,x[0][f])!=value_norm(f,y[0][f])),
                              id_v2="|".join(r["id_meta_matriz"] for r in x),id_recente="|".join(r["id_meta_matriz"] for r in y),
                              texto_v2=json.dumps([{f:r[f] for f in fields} for r in x],ensure_ascii=False),texto_recente=json.dumps([{f:r[f] for f in fields} for r in y],ensure_ascii=False),url_recente=latest[uf]["url"]))
    write(a.out/"diferencas_v2_recente.csv", ["uf","codigo_meta","situacao","campos_alterados","id_v2","id_recente","texto_v2","texto_recente","url_recente"], diffs)
    patterns = {
        "comparacao": r"\b(?:desigualdad\w*|iniquidad\w*|disparidad\w*|diferenca\w*|razao|diferencial|hiato|brecha)\b",
        "grupo_social": r"\b(?:indigen\w*|quilombol\w*|cigan\w*|negra\w*|negro\w*|raca|etnia|lgbt\w*|prisional|privad\w* de liberdade|situacao de rua|bolsa familia|violencia|vulnerab\w*)\b",
        "territorio": r"\b(?:capital|interior|fronteira|vazio\w* assistencia\w*|dificil acesso|pequeno porte|rural|ribeirinh\w*|regiao|regioes|macrorregi\w*|territori\w*)\b",
        "processo": r"\b(?:equidade|estratific\w*|desagreg\w*|iniquidad\w*|desigualdad\w*)\b",
        "sensibilidade_deficiencia": r"\b(?:deficiencia|deficient\w*|pcd|reabilit\w*)\b",
    }
    triage=[]
    for uf,rr in sorted(selected.items()):
        for r in rr:
            t=norm(r["meta_original"]+" "+r["indicador_original"])
            marks={k:int(bool(re.search(rx,t))) for k,rx in patterns.items()}
            triage.append(dict(r,**marks,triagem="REVISAR_PRIORITARIAMENTE" if any(marks.values()) else "REVISAR_TAMBEM",classe_equidade=""))
    triage_fields=["uf","id_meta_matriz","id_matriz","codigo_meta","arquivo","pagina","diretriz_original","objetivo_original",*fields,*patterns,"triagem","classe_equidade"]
    write(a.out/"triagem_equidade.csv", triage_fields,triage)
    # Comparacao textual por pagina: somente candidatos, nunca prova de identidade ou vigencia.
    if a.texto:
        with (a.out/"vinculos_candidatos.csv").open("w",encoding="utf-8",newline="") as f:
            vf=["uf","arquivo_referencia","id_meta_matriz","codigo_meta","coorte","pagina_meta","score_meta","metodo_meta","pagina_indicador","score_indicador","metodo_indicador","status"]
            w=csv.DictWriter(f,fieldnames=vf,delimiter=";"); w.writeheader()
            for path in refs:
                uf=path.name[:2].upper()
                if uf not in selected: continue
                try:
                    proc=subprocess.run(["pdftotext","-layout",str(path),"-"],capture_output=True,check=True,timeout=180)
                    pages=[norm(p) for p in proc.stdout.decode("utf-8",errors="replace").split("\f")]
                    index=defaultdict(list)
                    for i,p in enumerate(pages,1):
                        for g in grams(p): index[g].append(i)
                    candidates={r["id_meta_matriz"]:(r,"V2") for r in selected[uf]}
                    for r in bymat[latest[uf]["id_matriz"]]:
                        k=r["id_meta_matriz"]
                        candidates[k]=(r,"V2_E_RECENTE" if k in candidates else "RECENTE")
                    for r,cohort in candidates.values():
                        pm,sm,mm=compare_page(r["meta_original"],pages,index)
                        pi,si,mi=compare_page(r["indicador_original"],pages,index)
                        w.writerow(dict(uf=uf,arquivo_referencia=path.name,id_meta_matriz=r["id_meta_matriz"],codigo_meta=r["codigo_meta"],coorte=cohort,pagina_meta=pm,score_meta=sm,metodo_meta=mm,pagina_indicador=pi,score_indicador=si,metodo_indicador=mi,status="REVER_PAGINA"))
                except (subprocess.SubprocessError,OSError) as e:
                    w.writerow(dict(uf=uf,arquivo_referencia=path.name,status="FALHA_EXTRACAO:"+str(e)))
    print("V2:",len(triage),"pares em",len(selected),"UF")
    print("HASH:",dict(Counter(h["resultado"] for h in hashes)))
    for h in hashes:
        if h["resultado"]!="SHA256_IDENTICO": print("REVER HASH:",h["uf"],h["arquivo_referencia"],h["resultado"])
    print("UF;V2;recente;alteracoes_normalizadas;status_recente;url")
    for uf in sorted(base):
        print(uf,len(selected[uf]),len(bymat[latest[uf]["id_matriz"]]),changes[uf],latest[uf]["status_extrato"],latest[uf]["url"],sep=";")
    print("TRIAGEM:",dict(Counter(r["triagem"] for r in triage)))
    print("MARCADORES:",{k:sum(r[k] for r in triage) for k in patterns})
    print("Saida privada:",a.out)

if __name__=="__main__":
    main()
