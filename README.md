# estagiomultimodal

Projeto de estágio sobre demência: sistema especialista com ML tabular, PLN clínico em
português e CNN 3D em RM cerebral. Este repositório reúne o script que baixa, valida e
organiza os artigos de referência, mais o status de cada PDF e o guia de leitura.

## O que faz

`baixar_artigos_demencia.py` percorre uma lista fixa de 33 artigos e tenta obter cada PDF
apenas em fontes oficiais de acesso aberto, nesta ordem:

1. URL direta de PDF (arXiv, ACL Anthology) ou PDF deduzido do DOI (Nature, Frontiers);
2. PubMed Central / Europe PMC, pelo PMCID;
3. API do Unpaywall (`url_for_pdf` e demais localizações OA);
4. API do OpenAlex (`oa_url`, `pdf_url`).

Cada arquivo só é aceito se começar com `%PDF-` e tiver mais de 20 KB. Respostas HTML
(paywall, captcha, página de consentimento) são descartadas e o artigo passa para a
próxima fonte. Se nada funcionar, ele é marcado como `ACESSO_RESTRITO_OU_MANUAL` e o
link oficial vai para o CSV e para o guia.

## Estrutura

```
artigos_demencia/
  01_ramo1_especialista_ml_nlp/
  02_ramo2_cnn_rm_cerebral/
  03_fusao_e_guia_geral/
  04_extras_opcionais/
  status_downloads.csv
  GUIA_DE_LEITURA.md
baixar_artigos_demencia.py
```

Os PDFs **não** são versionados: são conteúdo de terceiros (licenças variam entre
CC BY, preprints e cópias de repositório) e somam ~75 MB. O script os regenera.

## Como rodar

Requer Python 3.10+ e `requests` (testado com Python 3.12 e requests 2.32).

```bash
pip install requests
python baixar_artigos_demencia.py --email seu@email.com
```

O e-mail é obrigatório: a API gratuita do Unpaywall exige um endereço válido.

- `--refazer` rebaixa todos os PDFs, sobrescrevendo os existentes.
- Sem `--refazer`, arquivos válidos são mantidos e a proveniência é lida do CSV anterior.

## Saída

- `artigos_demencia/status_downloads.csv` — uma linha por artigo
  (`pasta, arquivo, titulo, ano, doi_ou_id, status, fonte_usada, link_oficial_doi`).
- `artigos_demencia/GUIA_DE_LEITURA.md` — ordem de leitura em etapas, situação de cada
  PDF, pendências de acesso manual e links de código/pesos (Pyment, MedicalNet,
  `pucpr/biobertpt-clin`, BrainLat, OSF).

## Estado atual

32 de 33 PDFs obtidos por fonte aberta. A única pendência é a dissertação do BERTimbau
(UNICAMP, 2020): CORE e o repositório da universidade bloqueiam download automatizado.
