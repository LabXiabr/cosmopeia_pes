# Cosmopeia PES — corpus dos Planos Estaduais de Saúde

Projeto da LabX.ia.br para aquisição, preservação, estruturação e exploração dos Planos Estaduais e Distrital de Saúde (PES/PDS) do SUS, inicialmente no ciclo 2024–2027. Fonte primária: [DigiSUS Gestor — Módulo Planejamento](https://digisusgmp.saude.gov.br/v1.5/transparencia/downloads).

O corpus é tematicamente neutro. Cada estudo produz um recorte derivado, sem alterar a base de origem. A organização é complementar à [Curadoria de Dados SUS](https://github.com/LabXiabr/curadoria_dados_sus), cuja ETL de bases administrativas não é modificada por este projeto.

## Organização

| Diretório | Finalidade |
|---|---|
| `etl/` | Aquisição dos anexos e extração integral de texto, blocos e tabelas |
| `corpus/` | Estruturação das DOMI (diretrizes, objetivos, metas e indicadores), correções rastreáveis e versionamento |
| `analises/saude_digital/` | Índice temático e reaplicação das decisões semânticas |
| `publicacao/` | Preparação e sincronização de datasets para o servidor de dados |
| `docs/` | Contratos, proveniência, exploração e limitações |

**Raw:** PDFs oficiais e inventário, preservados por UF e SHA-256. **Bronze:** texto integral e tabelas extraídas, com página, blocos, identificadores e QC. **Silver:** DOMI estruturadas e versionadas, sem filtro temático. **Gold:** datasets de análises específicas, com critérios, versão da Silver e classificação rastreável.

Código, documentação e insumos leves de curadoria são versionados no Git; PDFs, bancos SQLite, ZIPs e datasets volumosos ficam no servidor de dados. Os recortes não substituem a Silver.

## Reprodução e exploração

Consulte [ETL](etl/README.md), [corpus](corpus/README.md), [saúde digital](analises/saude_digital/README.md) e [publicação](publicacao/README.md). Execute os scripts a partir da raiz de dados PES (não da raiz do repositório), usando caminhos absolutos para o código ou o orquestrador.

Snapshot de referência coletado em novembro de 2026: 27 UFs, 551 registros de origem, 334 PDFs, 25.870 páginas, 140 matrizes documentais, 109 assinaturas de matrizes, 20.105 metas documentais e 15.523 metas nas matrizes distintas. Esses números são controles de reprodução do snapshot, não limites de futuros ciclos.

**Limitações:** rótulo e data do portal não certificam vigência; versões aprovadas declaradas são coortes exploratórias; OCR não foi aplicado; conferência visual das células e validação normativa permanecem necessárias. Ausência de marcador ou revisão semântica não prova ausência de proposta. Metas planejadas não são resultados executados. Veja os QC e as evidências de cada camada.

## Referência metodológica do recorte de saúde digital

FERRÉ, Felipe (org.). *Saúde digital*. 1. ed. Brasília, DF: CONASS, 2026. (Conass Debate, 9). ISBN 978-65-88631-57-7.

FERRÉ, Felipe; MANSANO, Nereu Henrique. Oficina para análise situacional e expectativas para transformação digital no SUS. In: FERRÉ, Felipe (org.). *Saúde digital*. 1. ed. Brasília, DF: CONASS, 2026. p. 268. (Conass Debate, 9). ISBN 978-65-88631-57-7.

## Uso responsável

Cite a fonte oficial, UF, documento, página, identificador/hash e versão do dataset. O acervo deriva de documentos publicamente acessíveis; a disponibilização de cópias e texto integral requer conferência de dados pessoais, direitos e condições de redistribuição. Não se atribui licença aos documentos de terceiros. A publicação LabX não é uma certificação de aprovação, vigência ou qualidade das metas pelo Ministério da Saúde ou pelos Conselhos de Saúde.

## Revisão documental de 29/11/2026

[Conciliação do recorte de saúde digital](analises/saude_digital/conciliacao_20261129/README.md) e [manifesto de curadoria](corpus/curadoria/20261129/manifesto.json): revisão incremental PE e TO; versões históricas preservadas. Para materializar a seleção derivada, execute `python3 corpus/curadoria/20261129/construir_recorte.py --corpus /caminho/corpus_domi_versionado.zip --out /caminho/revisao_20261129`. O recorte provisório contém 3.654 registros, dos quais 341 temáticos.
