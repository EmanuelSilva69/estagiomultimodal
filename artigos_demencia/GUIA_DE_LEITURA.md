# Guia de leitura - artigos sobre demencia

Gerado em 13/12/2026 pelo script `baixar_artigos_demencia.py`.
Total de artigos: 33 | PDFs validos no disco: 32 | pendentes de acesso manual: 1.

## 1. Ordem recomendada de leitura

### Etapa 0 - Fechar a arquitetura geral (leia antes de codar)

1. `03_fusao_e_guia_geral/01_Huang_2020_fusao_imagem_ehr.pdf` - taxonomia de fusao (precoce, conjunta, tardia) entre imagem e dados clinicos. Define o desenho dos dois ramos.
2. `03_fusao_e_guia_geral/04_Naimi_2018_stacking_super_learning.pdf` - como empilhar as saidas dos dois modelos com out-of-fold e combinacao convexa, sem overfitting.
3. `02_ramo2_cnn_rm_cerebral/06_Wen_2020_cnn_revisao_data_leakage.pdf` - comparacao 2D vs 3D vs SVM e as quatro causas classicas de data leakage em RM.
4. `03_fusao_e_guia_geral/06_Collins_2024_tripod_ai.pdf` - checklist de relato e validacao (TRIPOD+AI). Use como grade de escrita do TCC desde o inicio.

### Etapa 1 - Ramo 1: Excel, sistema especialista e ML tabular

1. `01_ramo1_especialista_ml_nlp/07_Grinsztajn_2022_arvores_vs_deep_tabular.pdf` - por que arvores vencem em dados tabulares. Justifica XGBoost/LightGBM/Random Forest no formulario.
2. `01_ramo1_especialista_ml_nlp/09_Maito_2023_ml_tabular_redlat.pdf` - ML tabular em coorte latino-americana (ReDLat).
3. `01_ramo1_especialista_ml_nlp/03_El_Sappagh_2021_xai_random_forest_shap.pdf` - RF + SHAP + regras fuzzy.
4. `01_ramo1_especialista_ml_nlp/01_Shoaip_2024_fuzzy_ontologia_addo.pdf` - motor de inferencia fuzzy com ontologia ADDO.
5. `01_ramo1_especialista_ml_nlp/02_Gomez_Valades_2024_mci_ontologia_ml.pdf` - arvores traduzidas em regras SWRL.
6. `01_ramo1_especialista_ml_nlp/10_Suemoto_2025_prevencao_demencia_brasil.pdf` - pesos epidemiologicos brasileiros para calibrar as regras.
7. `01_ramo1_especialista_ml_nlp/08_Mraz_2025_foundation_models_tabular.pdf` - texto livre + embeddings em modelos tabulares.

### Etapa 2 - Ramo 1: PLN em portugues

1. `01_ramo1_especialista_ml_nlp/06_de_Almeida_2026_ner_clinico_pt_bert_llm.pdf` - benchmark de NER clinico em portugues com BERT e LLMs (substitui o capitulo fechado do BERTimbau).
2. `01_ramo1_especialista_ml_nlp/05_Schneider_2020_biobertpt.pdf` - BERT clinico em portugues (Hugging Face: `pucpr/biobertpt-clin`).
3. `01_ramo1_especialista_ml_nlp/04_Shen_2021_nlp_supervisao_fraca.pdf` - regras de supervisao fraca + BERT clinico.

### Etapa 3 - Ramo 2: CNN 3D em RM

1. `02_ramo2_cnn_rm_cerebral/09_Perez_Garcia_2021_torchio_augmentation.pdf` - pre-processamento e augmentacao 3D.
2. `02_ramo2_cnn_rm_cerebral/07_Yagis_2021_data_leakage_fatias.pdf` - nunca dividir fatias 2D do mesmo paciente.
3. `02_ramo2_cnn_rm_cerebral/10_Bohle_2019_lrp_explicabilidade.pdf` - LRP voxel a voxel para auditar a CNN.
4. `02_ramo2_cnn_rm_cerebral/01_Kaczmarek_2025_simclr_foundation_modelo.pdf` - foundation model SimCLR 3D entre doencas neurologicas (substitui o SFCN do Pyment).
5. `02_ramo2_cnn_rm_cerebral/02_Tan_2025_brain_age_benchmark.pdf` - extrator congelado vs fine-tuning vs do zero.
6. `02_ramo2_cnn_rm_cerebral/03_Dufumier_2021_benchmark_cnn_rm_3d.pdf` - benchmark de CNNs 3D em RM anatomica: arquiteturas, augmentacao e ensemble (substitui o DenseNet da America Latina).
7. `02_ramo2_cnn_rm_cerebral/04_Chen_2019_med3d_resnet3d.pdf` - pesos 3D ResNet (MedicalNet).
8. `02_ramo2_cnn_rm_cerebral/08_Kumar_2022_lp_ft_fine_tuning.pdf` - protocolo LP-FT.
9. `02_ramo2_cnn_rm_cerebral/05_Lu_2022_classificador_85721_exames.pdf` - transfer learning em 85.721 exames.

### Etapa 4 - Fusao, calibracao e auditoria

1. `03_fusao_e_guia_geral/02_Wang_2020_dominancia_modalidade.pdf` - por que treinar dois modelos separados.
2. `03_fusao_e_guia_geral/03_Qiu_2022_fusao_tardia_demencia.pdf` - fusao tardia pratica (CNN + CatBoost).
3. `03_fusao_e_guia_geral/05_VanCalster_2019_calibracao_probabilidades.pdf` - calibrar antes de combinar.
4. `04_extras_opcionais/02_Van_den_Goorbergh_2022_class_imbalance_smote.pdf` - nao usar SMOTE; ajustar limiar.
5. `04_extras_opcionais/03_Dinga_2020_confounders_auditoria.pdf` - auditar se o modelo aprendeu demencia e nao idade/sexo/scanner.
6. `04_extras_opcionais/01_Prado_2023_brainlat_dataset.pdf` - coorte aberta latino-americana (BrainLat).

### Extras de apoio (opcionais)

- `02_ramo2_cnn_rm_cerebral/11_Dufumier_2021_extra_contrastive_proxy.pdf` - aprendizado contrastivo com metadados continuos em RM 3D.
- `02_ramo2_cnn_rm_cerebral/12_Nguyen_2022_extra_deep_grading_ad_ftd.pdf` - deep grading para diagnostico diferencial AD vs. DFT.
- `02_ramo2_cnn_rm_cerebral/13_Gryshchuk_2025_extra_contrastive_neurodegeneracao.pdf` - SSL contrastivo para doencas neurodegenerativas (Frontiers).
- `01_ramo1_especialista_ml_nlp/11_Souza_2020_extra_bertimbau_dissertacao.pdf` - dissertacao do BERTimbau (UNICAMP, 2020).

## 2. Situacao dos PDFs por pasta

Fonte com `submittedVersion` indica preprint (bioRxiv, medRxiv, Research Square): o estudo e o mesmo, mas titulo e numeros podem diferir da versao publicada.

### Pasta 01 - Ramo 1 (especialista, ML tabular, PLN)

| # | Arquivo / referencia | Status | Fonte | DOI / ID |
|---|---|---|---|---|
| 01 | `01_Shoaip_2024_fuzzy_ontologia_addo.pdf` | BAIXADO | Nature (PDF direto) | [10.1038/s41598-024-54065-1](https://doi.org/10.1038/s41598-024-54065-1) |
| 02 | `02_Gomez_Valades_2024_mci_ontologia_ml.pdf` | BAIXADO | Frontiers (PDF direto) | [10.3389/fninf.2024.1378281](https://doi.org/10.3389/fninf.2024.1378281) |
| 03 | `03_El_Sappagh_2021_xai_random_forest_shap.pdf` | BAIXADO | Nature (PDF direto) | [10.1038/s41598-021-82098-3](https://doi.org/10.1038/s41598-021-82098-3) |
| 04 | `04_Shen_2021_nlp_supervisao_fraca.pdf` | BAIXADO | arXiv (direto) | [arXiv:2101.09244](https://arxiv.org/abs/2101.09244) |
| 05 | `05_Schneider_2020_biobertpt.pdf` | BAIXADO | ACL Anthology (direto) | [10.18653/v1/2020.clinicalnlp-1.7](https://doi.org/10.18653/v1/2020.clinicalnlp-1.7) |
| 06 | `06_de_Almeida_2026_ner_clinico_pt_bert_llm.pdf` | BAIXADO | arXiv (direto) | [arXiv:2603.26510](https://arxiv.org/abs/2603.26510) |
| 07 | `07_Grinsztajn_2022_arvores_vs_deep_tabular.pdf` | BAIXADO | arXiv (direto) | [arXiv:2207.08815](https://arxiv.org/abs/2207.08815) |
| 08 | `08_Mraz_2025_foundation_models_tabular.pdf` | BAIXADO | arXiv (direto) | [10.48550/arXiv.2507.07829](https://doi.org/10.48550/arXiv.2507.07829) |
| 09 | `09_Maito_2023_ml_tabular_redlat.pdf` | BAIXADO | Unpaywall (repository, submittedVersion, escholarship.org) | [10.1016/j.lana.2022.100387](https://doi.org/10.1016/j.lana.2022.100387) |
| 10 | `10_Suemoto_2025_prevencao_demencia_brasil.pdf` | BAIXADO | Unpaywall (repository, submittedVersion, discovery.ucl.ac.uk) | [10.1016/j.lana.2025.101209](https://doi.org/10.1016/j.lana.2025.101209) |
| 11 | Souza (2020) | ACESSO_RESTRITO_OU_MANUAL | - | [10.47749/t/unicamp.2020.1161906](https://doi.org/10.47749/t/unicamp.2020.1161906) |

### Pasta 02 - Ramo 2 (CNN em RM)

| # | Arquivo / referencia | Status | Fonte | DOI / ID |
|---|---|---|---|---|
| 01 | `01_Kaczmarek_2025_simclr_foundation_modelo.pdf` | BAIXADO | arXiv (direto) | [arXiv:2509.10620](https://arxiv.org/abs/2509.10620) |
| 02 | `02_Tan_2025_brain_age_benchmark.pdf` | BAIXADO | Unpaywall (repository, submittedVersion, www.biorxiv.org) | [10.1002/hbm.70276](https://doi.org/10.1002/hbm.70276) |
| 03 | `03_Dufumier_2021_benchmark_cnn_rm_3d.pdf` | BAIXADO | arXiv (direto) | [arXiv:2106.01132](https://arxiv.org/abs/2106.01132) |
| 04 | `04_Chen_2019_med3d_resnet3d.pdf` | BAIXADO | arXiv (direto) | [10.48550/arXiv.1904.00625](https://doi.org/10.48550/arXiv.1904.00625) |
| 05 | `05_Lu_2022_classificador_85721_exames.pdf` | BAIXADO | Unpaywall (repository, submittedVersion, www.researchsquare.com) | [10.1186/s40537-022-00650-y](https://doi.org/10.1186/s40537-022-00650-y) |
| 06 | `06_Wen_2020_cnn_revisao_data_leakage.pdf` | BAIXADO | arXiv (direto) | [10.1016/j.media.2020.101694](https://doi.org/10.1016/j.media.2020.101694) |
| 07 | `07_Yagis_2021_data_leakage_fatias.pdf` | BAIXADO | Nature (PDF direto) | [10.1038/s41598-021-01681-w](https://doi.org/10.1038/s41598-021-01681-w) |
| 08 | `08_Kumar_2022_lp_ft_fine_tuning.pdf` | BAIXADO | arXiv (direto) | [10.48550/arXiv.2202.10054](https://doi.org/10.48550/arXiv.2202.10054) |
| 09 | `09_Perez_Garcia_2021_torchio_augmentation.pdf` | BAIXADO | arXiv (direto) | [10.1016/j.cmpb.2021.106236](https://doi.org/10.1016/j.cmpb.2021.106236) |
| 10 | `10_Bohle_2019_lrp_explicabilidade.pdf` | BAIXADO | Frontiers (PDF direto) | [10.3389/fnagi.2019.00194](https://doi.org/10.3389/fnagi.2019.00194) |
| 11 | `11_Dufumier_2021_extra_contrastive_proxy.pdf` | BAIXADO | arXiv (direto) | [arXiv:2106.08808](https://arxiv.org/abs/2106.08808) |
| 12 | `12_Nguyen_2022_extra_deep_grading_ad_ftd.pdf` | BAIXADO | arXiv (direto) | [arXiv:2211.14096](https://arxiv.org/abs/2211.14096) |
| 13 | `13_Gryshchuk_2025_extra_contrastive_neurodegeneracao.pdf` | BAIXADO | Frontiers (PDF direto) | [10.3389/fninf.2025.1527582](https://doi.org/10.3389/fninf.2025.1527582) |

> Tan (2025): PDF obtido = preprint bioRxiv 'Evaluation of Brain Age as a Specific Marker of Brain Health'; a versao publicada na Human Brain Mapping (Wiley) exige acesso institucional

> Lu (2022): PDF obtido = preprint (Research Square); a versao publicada no Journal of Big Data e aberta, mas o servidor da Springer bloqueia download automatizado

### Pasta 03 - Fusao e guia geral

| # | Arquivo / referencia | Status | Fonte | DOI / ID |
|---|---|---|---|---|
| 01 | `01_Huang_2020_fusao_imagem_ehr.pdf` | BAIXADO | Nature (PDF direto) | [10.1038/s41746-020-00341-z](https://doi.org/10.1038/s41746-020-00341-z) |
| 02 | `02_Wang_2020_dominancia_modalidade.pdf` | BAIXADO | arXiv (direto) | [10.48550/arXiv.1905.12681](https://doi.org/10.48550/arXiv.1905.12681) |
| 03 | `03_Qiu_2022_fusao_tardia_demencia.pdf` | BAIXADO | Nature (PDF direto) | [10.1038/s41467-022-31037-5](https://doi.org/10.1038/s41467-022-31037-5) |
| 04 | `04_Naimi_2018_stacking_super_learning.pdf` | BAIXADO | Unpaywall (repository, submittedVersion, www.biorxiv.org) | [10.1007/s10654-018-0390-z](https://doi.org/10.1007/s10654-018-0390-z) |
| 05 | `05_VanCalster_2019_calibracao_probabilidades.pdf` | BAIXADO | Unpaywall (repository, publishedVersion, lirias.kuleuven.be) | [10.1186/s12916-019-1466-7](https://doi.org/10.1186/s12916-019-1466-7) |
| 06 | `06_Collins_2024_tripod_ai.pdf` | BAIXADO | Unpaywall (repository, publishedVersion, lirias.kuleuven.be) | [10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378) |

> Naimi (2018): PDF obtido = preprint bioRxiv 2017; a versao publicada (Eur J Epidemiol 2018) passou por revisao e tem numeracao diferente

### Pasta 04 - Extras

| # | Arquivo / referencia | Status | Fonte | DOI / ID |
|---|---|---|---|---|
| 01 | `01_Prado_2023_brainlat_dataset.pdf` | BAIXADO | Nature (PDF direto) | [10.1038/s41597-023-02806-8](https://doi.org/10.1038/s41597-023-02806-8) |
| 02 | `02_Van_den_Goorbergh_2022_class_imbalance_smote.pdf` | BAIXADO | Unpaywall (repository, publishedVersion, lirias.kuleuven.be) | [10.1093/jamia/ocac093](https://doi.org/10.1093/jamia/ocac093) |
| 03 | `03_Dinga_2020_confounders_auditoria.pdf` | BAIXADO | Unpaywall (repository, submittedVersion, www.biorxiv.org) | [10.1101/2020.08.17.255034](https://doi.org/10.1101/2020.08.17.255034) |

## 3. Downloads manuais pendentes (acesso institucional)

Estes itens nao puderam ser obtidos por fonte aberta automatica (o servidor bloqueou o acesso automatizado ou exige assinatura). Baixe pelo navegador: Portal de Periodicos da CAPES, rede da universidade, ou o repositorio indicado abaixo:

- **Souza (2020)** - BERTimbau: Pretrained BERT Models for Brazilian Portuguese (dissertacao, UNICAMP 2020)
  - DOI: https://doi.org/10.47749/t/unicamp.2020.1161906
  - PDF direto (bloqueado para script): https://core.ac.uk/download/427533232.pdf
  - Observacao: extra opcional; CORE e o repositorio da UNICAMP bloqueiam download automatizado
  - Salvar como: `01_ramo1_especialista_ml_nlp/11_Souza_2020_extra_bertimbau_dissertacao.pdf`

## 4. Codigo, pesos pre-treinados e dados

| Recurso | Link |
|---|---|
| Artigo-base Migeot et al. (2025) | https://doi.org/10.1038/s41467-025-63277-6 |
| Questionario MSE e codigo (OSF) | https://osf.io/78ng6/ |
| Pesos Pyment (SFCN 3D) | https://github.com/estenhl/pyment-public |
| Pesos MedicalNet (ResNet 3D) | https://github.com/Tencent/MedicalNet |
| Modelo clinico PT-BR (Hugging Face) | https://huggingface.co/pucpr/biobertpt-clin |
| Dataset BrainLat (Synapse) | https://doi.org/10.7303/syn51549340 |

## 5. Notas metodologicas

- Ordem de fontes: URL direta (arXiv/ACL), PMC/Europe PMC pelo PMCID, Unpaywall e OpenAlex.
- Validacao: cada arquivo precisa comecar com `%PDF-` e ter mais de 20 KB; respostas HTML (paywall, captcha, consentimento de cookies) sao descartadas.
- Limitacao conhecida: o PubMed Central aplica desafio anti-bot (proof-of-work) e Editoras como Elsevier, Wiley, OUP e BMJ bloqueiam download automatizado. Nesses casos o script cai para repositorios institucionais (UCL, KU Leuven, eScholarship, Strathprints, bioRxiv) e, se nada funcionar, marca como manual.
- Quando a unica versao aberta e um preprint, o rotulo da fonte traz `submittedVersion` (bioRxiv/medRxiv); confira se a versao publicada muda numeros ou o titulo. Isso vale para Tan et al. (2025), Lu et al. (2022) e Naimi & Balzer (2018).
- Substituicoes desta versao: o capitulo fechado do BERTimbau deu lugar ao benchmark de NER clinico em portugues (de Almeida et al., 2026); Leonardsen (2022), ao foundation model SimCLR 3D (Kaczmarek et al., 2025); Moguilner (2023), ao benchmark de CNNs 3D (Dufumier et al., 2021).
- Os pesos Pyment (SFCN) e MedicalNet seguem uteis como inicializacao, mesmo com a troca dos artigos de referencia.

## 6. Como reexecutar

```bash
python baixar_artigos_demencia.py --email emanuelsilva.slz@gmail.com
# rebaixar tudo (sobrescreve os PDFs existentes):
python baixar_artigos_demencia.py --email emanuelsilva.slz@gmail.com --refazer
```
