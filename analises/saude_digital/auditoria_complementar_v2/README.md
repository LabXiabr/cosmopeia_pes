# Revisão complementar da classificação semântica — Gold Saúde Digital V2

Insumos da revisão assistida por IA, pendente de validação humana independente. Não substituem a Silver V3 nem constituem uma nova Gold integral. A classificação DIRETA registra vínculo explícito com informatização, informática em saúde ou saúde digital; não comprova interoperabilidade semântica nem integração das Redes de Atenção à Saúde (RAS). AFIM identifica compromissos indiretos de qualidade dos dados, produção de informação e capacidades relacionadas. Os dois grupos são somados para a análise temática ampliada, sem equipará-los à transformação digital efetiva.

- `pes_auditoria_suplementar_gold_v2.csv`: 53 inclusões propostas, identificadas por id_meta_matriz, com fonte, página, texto original, classe e justificativa; 51 na coorte aprovada declarada (16 DIRETA, 35 AFIM), duas AFIM no Pará.
- `pes_resumo_auditoria_suplementar.csv`: 27 UF; comparação com Gold V2, contagem inicial e após revisão complementar. Arquivos CSV UTF-8, delimitador ponto e vírgula, campos textuais com aspas quando necessário. AFIM corresponde às metas indiretas do capítulo; `nao_revisadas` não significa exclusão.

| Seleção documental | Metas examinadas no denominador | Diretas | Indiretas | Relacionadas |
|---|---:|---:|---:|---:|
| Últimos extratos com aprovação declarada (26 UF) | 4.083 | 240 | 137 | 377 |
| Extrato recente do Pará, sem aprovação declarada | 72 | 1 | 6 | 7 |
| Seleção combinada (27 UF) | 4.155 | 241 | 143 | 384 |

Os números são ocorrências de metas nas matrizes selecionadas, não iniciativas únicas nem indicadores de maturidade digital. O complemento narrativo é independente e não deve ser somado sem conciliação de duplicidades. A seleção do Pará é exploratória, pois não foi confirmada a correspondência entre o ato de aprovação e os extratos disponíveis. Os totais das matrizes e as propostas não foram submetidos a revisão humana exaustiva. A coluna `pct_revisao` expressa 100 × relacionadas_revisao/n_metas. O índice artificial do leitor de CSV foi removido; conteúdo e identificadores originais preservados.

## Síntese dos macrotemas e percurso quantitativo

- `tabela_1.csv`: síntese das 27 UF, com as contagens e os destaques documentais apresentados no capítulo.
- `resumo_macrotemas.csv`: distribuição temática das 384 ocorrências incluídas na Tabela 1. A apuração utiliza `metas_recorte_semantico.csv` da Gold V2: selecionar DIRETA e AFIM na última aprovada declarada das 26 UF, e no extrato recente do PA (225 DIRETA + 106 AFIM); acrescentar as 53 ocorrências da auditoria complementar, sem interseção de `id_meta_matriz`. Contabilizar uma vez cada macrotema por ocorrência, separando os rótulos do campo `macrotemas_propostos` por `|`. Os macrotemas são não exclusivos, de modo que os totais das colunas não devem ser somados para obter o número de metas. O rótulo transversal registra propostas sem domínio específico.

Controles do percurso de constituição do corpus e revisão inicial:

| Unidade de contagem | Número |
|---|---:|
| Anexos cadastrados no DigiSUS | 551 |
| PDFs distintos | 334 |
| Páginas | 25.870 |
| Ocorrências de meta e respectivo indicador, antes da deduplicação das matrizes | 20.105 |
| Documentos contendo matrizes de metas | 140 |
| Previsões anuais estruturadas | 80.420 |
| Matrizes distintas por UF | 109 |
| Ocorrências de meta e indicador nessas matrizes | 15.523 |
| Páginas com pouco texto extraível | 688 |
| Pares distintos meta–indicador revisados na classificação inicial | 658 |
| Pares classificados inicialmente como DIRETA / AFIM / INCERTA / FORA | 314 / 136 / 16 / 192 |
| Ocorrências inicialmente classificadas como DIRETA em todas as matrizes distintas | 789 |
| Metas nas matrizes selecionadas para a síntese das 27 UF | 4.155 |
| Metas incluídas no recorte após auditoria complementar | 384 |

O último total inclui a revisão complementar de 53 ocorrências e não deve ser comparado diretamente ao número de pares distintos ou às ocorrências de todas as versões. A classificação em DIRETA/AFIM não discrimina, por si só, informatização de saúde digital em sentido estrito; essa distinção exigiria critérios adicionais e revisão específica das propostas.
