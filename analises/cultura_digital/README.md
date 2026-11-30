# Cultura digital e letramento nos PES 2024–2027

Recorte derivado para o capítulo de letramento em saúde digital, independente do manuscrito geral de saúde digital (V2). Não altera a Silver, o recorte original de saúde digital ou os resultados do artigo geral. Os manuscritos não são publicados neste diretório.

## Proveniência e reprodução

Fonte: [classificação de 341 pares](../saude_digital/conciliacao_20261129/classificacao_341.csv), blob Git `e751e9e27837058a089fdacc5e1ce038f8d7d677`, da [conciliação de 29/11/2026](../saude_digital/conciliacao_20261129/README.md). Unidade: par meta–indicador na matriz selecionada por UF. Selecionar registros cujo campo `macrotemas_propostos`, separado por `|`, contém exatamente `Cultura digital`. Preservar todas as colunas, os códigos e a proveniência. A classificação é multirrótulo.

O resultado está em [classificacao_14.csv](classificacao_14.csv): 14 pares distintos em oito UF, todos na classe capacidades informacionais e institucionais; 14/3.654 = 0,3831% do total selecionado; 14/341 = 4,1056% do recorte temático; 8/27 = 29,6296% das UF. AL 2; PB 3; PE 3; PI 1; PR 1; SC 1; SE 2; SP 1. Códigos de metas distintos com enunciados iguais não são somados como beneficiários únicos.

```python
import csv
from pathlib import Path
root = Path(__file__).resolve().parents[2] if '__file__' in globals() else Path.cwd()
src = root / 'analises/saude_digital/conciliacao_20261129/classificacao_341.csv'
out = root / 'analises/cultura_digital/classificacao_14.csv'
with src.open(encoding='utf-8', newline='') as f:
    reader = csv.DictReader(f, delimiter=';')
    rows = list(reader)
    fields = reader.fieldnames
subset = [r for r in rows if 'Cultura digital' in {m.strip() for m in r['macrotemas_propostos'].split('|')}]
assert len(rows) == 341 and len(subset) == 14
assert len({r['id_meta_matriz'] for r in subset}) == 14
with out.open('w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields, delimiter=';', lineterminator='\n')
    writer.writeheader()
    writer.writerows(subset)
```

## Limitações

Recorte exploratório e provisório, sem nova triagem exaustiva dos 3.654 pares. Marcadores lexicais podem gerar falsos positivos por polissemia e falsos negativos por sinonímia, perífrases e competências implícitas. A revisão semântica assistida por IA não elimina esses problemas. Os 27 PES/PDS integram o universo documental; o cotejamento com relatos de experiências do Conass Debate nº 9 abrange 23 UF (não se confunde com cobertura dos PES). Ausência de meta identificada não prova ausência de iniciativa. A contagem não mede competência, execução ou investimento. A seleção inclui revisões posteriores à criação do Programa SUS Digital. Não se estima efeito causal do programa. Os 120 PA Saúde Digital e respectivos atos de pactuação não foram auditados individualmente.

## Próximo ciclo

Proposta analítica: associar compromissos do PES, Plano Regional (PRI) e PA Saúde Digital a eixo e componente do programa; identificar a ação orçamentária e classificação funcional-programática, domínio e nível de competência da SBIS, evidências de desempenho no trabalho e resultados sanitários. Não altera a classificação oficial do orçamento. A curadoria analítica e a formação em economia da saúde devem subsidiar avaliação longitudinal de desfechos e custos no cuidado baseado em valor.
