#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Baixador de artigos sobre demencia (Ramo 1: ML/NLP tabular, Ramo 2: CNN em RM).

Fontes usadas, na ordem exigida:
  a) URL direta de PDF (arXiv / ACL Anthology), quando fornecida;
  b) PubMed Central / Europe PMC, pelo PMCID;
  c) API do Unpaywall (best_oa_location.url_for_pdf e demais localizacoes OA);
  d) API do OpenAlex (open_access.oa_url / best_oa_location.pdf_url).

Validacao obrigatoria de cada arquivo:
  - comeca com o cabecalho %PDF-;
  - tamanho > 20 KB.
Se o servidor devolver HTML (paywall, captcha, pagina de cookie) o arquivo e
descartado e o artigo passa para a proxima fonte; se nenhuma funcionar, o
artigo e marcado como ACESSO_RESTRITO_OU_MANUAL.

Uso:
    python baixar_artigos_demencia.py --email seu@email.com
    python baixar_artigos_demencia.py            # usa UNPAYWALL_EMAIL

O e-mail e obrigatorio para a API gratuita do Unpaywall.
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import time
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable
from urllib.parse import quote, urlparse

import requests

# --------------------------------------------------------------------------- #
# Configuracao
# --------------------------------------------------------------------------- #

RAIZ = Path(__file__).resolve().parent / "artigos_demencia"

EMAIL_PADRAO = os.environ.get("UNPAYWALL_EMAIL", "").strip()

# Muitos repositorios institucionais recusam (403) User-Agent que nao parece
# navegador. Por isso usamos um UA de navegador e nos identificamos pelo
# cabecalho "From" (RFC 9110), que os administradores podem usar para contato.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
TIMEOUT = 30           # segundos por requisicao
TENTATIVAS = 2         # no maximo 2 tentativas por URL
BACKOFF = 3.0          # espera entre tentativas (segundos)
PAUSA = 1.5            # pausa minima entre requisicoes (segundos)
TAM_MINIMO = 20 * 1024  # 20 KB
CHUNK = 64 * 1024

PASTAS = {
    "01": "01_ramo1_especialista_ml_nlp",
    "02": "02_ramo2_cnn_rm_cerebral",
    "03": "03_fusao_e_guia_geral",
    "04": "04_extras_opcionais",
}

STATUS_OK = "BAIXADO"
STATUS_EXISTE = "JA_EXISTENTE"
STATUS_MANUAL = "ACESSO_RESTRITO_OU_MANUAL"

# --------------------------------------------------------------------------- #
# Manifesto dos artigos
# --------------------------------------------------------------------------- #

@dataclass
class Artigo:
    pasta: str
    numero: int
    autor: str
    ano: int
    tema: str
    titulo: str
    doi: str = ""
    pmcid: str = ""
    arxiv: str = ""
    pdf_direto: str = ""
    arxiv_alternativo: str = ""   # usado so quando nao ha versao publicada aberta
    nota: str = ""

    @property
    def identificador(self) -> str:
        if self.doi:
            return self.doi
        if self.arxiv:
            return f"arXiv:{self.arxiv}"
        return ""

    @property
    def link_oficial(self) -> str:
        if self.doi:
            return f"https://doi.org/{self.doi}"
        if self.arxiv:
            return f"https://arxiv.org/abs/{self.arxiv}"
        return ""

    @property
    def arquivo(self) -> str:
        return f"{self.numero:02d}_{slug(self.autor)}_{self.ano}_{slug(self.tema)}.pdf"

    @property
    def caminho(self) -> Path:
        return RAIZ / PASTAS[self.pasta] / self.arquivo


ARTIGOS: list[Artigo] = [
    # ---------------- Pasta 01: especialista / ML tabular / PLN ----------------
    Artigo("01", 1, "Shoaip", 2024, "fuzzy_ontologia_addo",
           "A dynamic fuzzy rule-based inference system using fuzzy inference with semantic reasoning",
           doi="10.1038/s41598-024-54065-1", pmcid="PMC10881567"),
    Artigo("01", 2, "Gomez-Valades", 2024, "mci_ontologia_ml",
           "Early detection of mild cognitive impairment through neuropsychological tests in population screenings: a decision support system integrating ontologies and machine learning",
           doi="10.3389/fninf.2024.1378281", pmcid="PMC11522961"),
    Artigo("01", 3, "El-Sappagh", 2021, "xai_random_forest_shap",
           "A multilayer multimodal detection and prediction model based on explainable artificial intelligence for Alzheimer's disease",
           doi="10.1038/s41598-021-82098-3", pmcid="PMC7846613"),
    Artigo("01", 4, "Shen", 2021, "nlp_supervisao_fraca",
           "Extracting lifestyle factors for Alzheimer's disease from clinical notes using deep learning with weak supervision",
           arxiv="2101.09244", pdf_direto="https://arxiv.org/pdf/2101.09244"),
    Artigo("01", 5, "Schneider", 2020, "biobertpt",
           "BioBERTpt - A Portuguese Neural Language Model for Clinical Named Entity Recognition",
           doi="10.18653/v1/2020.clinicalnlp-1.7",
           pdf_direto="https://aclanthology.org/2020.clinicalnlp-1.7.pdf"),
    Artigo("01", 6, "de Almeida", 2026, "ner_clinico_pt_bert_llm",
           "Clinical named entity recognition in the Portuguese language: a benchmark of modern BERT models and LLMs",
           arxiv="2603.26510", pdf_direto="https://arxiv.org/pdf/2603.26510.pdf"),
    Artigo("01", 7, "Grinsztajn", 2022, "arvores_vs_deep_tabular",
           "Why do tree-based models still outperform deep learning on tabular data?",
           arxiv="2207.08815", pdf_direto="https://arxiv.org/pdf/2207.08815"),
    Artigo("01", 8, "Mraz", 2025, "foundation_models_tabular",
           "Towards Benchmarking Foundation Models for Tabular Data With Text",
           doi="10.48550/arXiv.2507.07829", arxiv="2507.07829",
           pdf_direto="https://arxiv.org/pdf/2507.07829"),
    Artigo("01", 9, "Maito", 2023, "ml_tabular_redlat",
           "Classification of Alzheimer's disease and frontotemporal dementia using routine clinical and cognitive measures across multicentric underrepresented samples: A cross sectional observational study",
           doi="10.1016/j.lana.2022.100387"),
    Artigo("01", 10, "Suemoto", 2025, "prevencao_demencia_brasil",
           "The potential for dementia prevention in Brazil: a population attributable fraction calculation for 14 modifiable risk factors",
           doi="10.1016/j.lana.2025.101209", pmcid="PMC12355584"),
    Artigo("01", 11, "Souza", 2020, "extra_bertimbau_dissertacao",
           "BERTimbau: Pretrained BERT Models for Brazilian Portuguese (dissertacao, UNICAMP 2020)",
           doi="10.47749/t/unicamp.2020.1161906",
           pdf_direto="https://core.ac.uk/download/427533232.pdf",
           nota="extra opcional; CORE e o repositorio da UNICAMP bloqueiam download automatizado"),

    # ---------------- Pasta 02: CNN / RM cerebral ----------------
    Artigo("02", 1, "Kaczmarek", 2025, "simclr_foundation_modelo",
           "Building a General SimCLR Self-Supervised Foundation Model Across Neurological Diseases to Advance 3D Brain MRI Diagnoses",
           arxiv="2509.10620", pdf_direto="https://arxiv.org/pdf/2509.10620.pdf"),
    Artigo("02", 2, "Tan", 2025, "brain_age_benchmark",
           "Mind the Gap: Does Brain Age Improve Alzheimer's Disease Prediction?",
           doi="10.1002/hbm.70276", pmcid="PMC12358809",
           nota="PDF obtido = preprint bioRxiv 'Evaluation of Brain Age as a Specific Marker of Brain Health'; "
                "a versao publicada na Human Brain Mapping (Wiley) exige acesso institucional"),
    Artigo("02", 3, "Dufumier", 2021, "benchmark_cnn_rm_3d",
           "Benchmarking CNN on 3D Anatomical Brain MRI: Architectures, Data Augmentation and Deep Ensemble Learning",
           arxiv="2106.01132", pdf_direto="https://arxiv.org/pdf/2106.01132.pdf"),
    Artigo("02", 4, "Chen", 2019, "med3d_resnet3d",
           "Med3D: Transfer Learning for 3D Medical Image Analysis",
           doi="10.48550/arXiv.1904.00625", arxiv="1904.00625",
           pdf_direto="https://arxiv.org/pdf/1904.00625"),
    Artigo("02", 5, "Lu", 2022, "classificador_85721_exames",
           "A practical Alzheimer's disease classifier via brain imaging-based deep learning on 85,721 samples",
           doi="10.1186/s40537-022-00650-y",
           nota="PDF obtido = preprint (Research Square); a versao publicada no Journal of Big Data "
                "e aberta, mas o servidor da Springer bloqueia download automatizado"),
    Artigo("02", 6, "Wen", 2020, "cnn_revisao_data_leakage",
           "Convolutional neural networks for classification of Alzheimer's disease: Overview and reproducible evaluation",
           doi="10.1016/j.media.2020.101694", arxiv="1904.07773",
           pdf_direto="https://arxiv.org/pdf/1904.07773"),
    Artigo("02", 7, "Yagis", 2021, "data_leakage_fatias",
           "Effect of data leakage in brain MRI classification using 2D convolutional neural networks",
           doi="10.1038/s41598-021-01681-w", pmcid="PMC8604922"),
    Artigo("02", 8, "Kumar", 2022, "lp_ft_fine_tuning",
           "Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution",
           doi="10.48550/arXiv.2202.10054", arxiv="2202.10054",
           pdf_direto="https://arxiv.org/pdf/2202.10054"),
    Artigo("02", 9, "Perez-Garcia", 2021, "torchio_augmentation",
           "TorchIO: A Python library for efficient loading, preprocessing, augmentation and patch-based sampling of medical images in deep learning",
           doi="10.1016/j.cmpb.2021.106236", arxiv="2003.04696",
           pdf_direto="https://arxiv.org/pdf/2003.04696"),
    Artigo("02", 10, "Bohle", 2019, "lrp_explicabilidade",
           "Layer-Wise Relevance Propagation for Explaining Deep Neural Network Decisions in MRI-Based Alzheimer's Disease Classification",
           doi="10.3389/fnagi.2019.00194", pmcid="PMC6685087"),
    Artigo("02", 11, "Dufumier", 2021, "extra_contrastive_proxy",
           "Contrastive Learning with Continuous Proxy Meta-Data for 3D MRI Classification",
           arxiv="2106.08808", pdf_direto="https://arxiv.org/pdf/2106.08808.pdf"),
    Artigo("02", 12, "Nguyen", 2022, "extra_deep_grading_ad_ftd",
           "Deep grading for MRI-based differential diagnosis of Alzheimer's disease and Frontotemporal dementia",
           arxiv="2211.14096", pdf_direto="https://arxiv.org/pdf/2211.14096.pdf"),
    Artigo("02", 13, "Gryshchuk", 2025, "extra_contrastive_neurodegeneracao",
           "Contrastive self-supervised learning for neurodegenerative disorder classification",
           doi="10.3389/fninf.2025.1527582"),

    # ---------------- Pasta 03: fusao e guia geral ----------------
    Artigo("03", 1, "Huang", 2020, "fusao_imagem_ehr",
           "Fusion of medical imaging and electronic health records using deep learning: a systematic review and implementation guidelines",
           doi="10.1038/s41746-020-00341-z", pmcid="PMC7567861"),
    Artigo("03", 2, "Wang", 2020, "dominancia_modalidade",
           "What Makes Training Multi-Modal Classification Networks Hard?",
           doi="10.48550/arXiv.1905.12681", arxiv="1905.12681",
           pdf_direto="https://arxiv.org/pdf/1905.12681"),
    Artigo("03", 3, "Qiu", 2022, "fusao_tardia_demencia",
           "Multimodal deep learning for Alzheimer's disease dementia assessment",
           doi="10.1038/s41467-022-31037-5"),
    Artigo("03", 4, "Naimi", 2018, "stacking_super_learning",
           "Stacked generalization: an introduction to super learning",
           doi="10.1007/s10654-018-0390-z", pmcid="PMC6089257",
           nota="PDF obtido = preprint bioRxiv 2017; a versao publicada (Eur J Epidemiol 2018) "
                "passou por revisao e tem numeracao diferente"),
    Artigo("03", 5, "VanCalster", 2019, "calibracao_probabilidades",
           "Calibration: the Achilles heel of predictive analytics",
           doi="10.1186/s12916-019-1466-7", pmcid="PMC6912996"),
    Artigo("03", 6, "Collins", 2024, "tripod_ai",
           "TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods",
           doi="10.1136/bmj-2023-078378"),

    # ---------------- Pasta 04: extras ----------------
    Artigo("04", 1, "Prado", 2023, "brainlat_dataset",
           "The BrainLat project, a multimodal neuroimaging dataset of neurodegeneration from underrepresented backgrounds",
           doi="10.1038/s41597-023-02806-8", pmcid="PMC10710425"),
    Artigo("04", 2, "Van den Goorbergh", 2022, "class_imbalance_smote",
           "The harm of class imbalance corrections for risk prediction models: illustration and simulation using logistic regression",
           doi="10.1093/jamia/ocac093"),
    Artigo("04", 3, "Dinga", 2020, "confounders_auditoria",
           "Controlling for effects of confounding variables on machine learning predictions",
           doi="10.1101/2020.08.17.255034"),
]


# --------------------------------------------------------------------------- #
# Utilitarios
# --------------------------------------------------------------------------- #

def slug(texto: str) -> str:
    """Converte texto em um trecho seguro para nome de arquivo."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    sem_acento = re.sub(r"[^A-Za-z0-9]+", "_", sem_acento).strip("_")
    return sem_acento or "artigo"


class Cliente:
    """Sessao HTTP com throttle global, retentativas e backoff."""

    def __init__(self, email: str) -> None:
        self.email = email
        self.sessao = requests.Session()
        self.sessao.headers.update({
            "User-Agent": USER_AGENT,
            "From": email,
            "Accept": "application/pdf,application/json;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
        })
        self._ultimo = 0.0

    def _esperar(self) -> None:
        decorrido = time.monotonic() - self._ultimo
        if decorrido < PAUSA:
            time.sleep(PAUSA - decorrido)
        self._ultimo = time.monotonic()

    def get(self, url: str, **kwargs) -> requests.Response:
        kwargs.setdefault("timeout", TIMEOUT)
        kwargs.setdefault("allow_redirects", True)
        erro: Exception | None = None
        for tentativa in range(1, TENTATIVAS + 1):
            self._esperar()
            try:
                resposta = self.sessao.get(url, **kwargs)
                if resposta.status_code in (429, 500, 502, 503, 504) and tentativa < TENTATIVAS:
                    time.sleep(BACKOFF * tentativa)
                    continue
                return resposta
            except requests.RequestException as exc:
                erro = exc
                if tentativa < TENTATIVAS:
                    time.sleep(BACKOFF * tentativa)
        raise erro if erro else RuntimeError(f"falha ao requisitar {url}")


def pdf_valido(caminho: Path) -> bool:
    try:
        if caminho.stat().st_size <= TAM_MINIMO:
            return False
        with caminho.open("rb") as fh:
            return fh.read(5) == b"%PDF-"
    except OSError:
        return False


def salvar_pdf(cliente: Cliente, url: str, destino: Path) -> tuple[bool, str]:
    """Baixa url em destino. Retorna (ok, motivo)."""
    temporario = destino.with_suffix(destino.suffix + ".part")
    temporario.unlink(missing_ok=True)
    try:
        resposta = cliente.get(url, stream=True)
        status = resposta.status_code
        ctype = resposta.headers.get("content-type", "").lower()

        if status != 200:
            resposta.close()
            return False, f"HTTP {status}"

        # Evita gastar disco quando o servidor devolve claramente HTML/JSON.
        if "text/html" in ctype or "application/json" in ctype:
            resposta.close()
            return False, f"nao e PDF ({ctype.split(';')[0]})"

        total = 0
        with temporario.open("wb") as fh:
            for parte in resposta.iter_content(CHUNK):
                if parte:
                    fh.write(parte)
                    total += len(parte)
        resposta.close()

        if total <= TAM_MINIMO:
            temporario.unlink(missing_ok=True)
            return False, f"arquivo muito pequeno ({total} bytes)"
        if not pdf_valido(temporario):
            temporario.unlink(missing_ok=True)
            return False, "cabecalho invalido (nao comeca com %PDF)"

        temporario.replace(destino)
        return True, f"{total // 1024} KB"

    except requests.RequestException as exc:
        temporario.unlink(missing_ok=True)
        return False, f"erro de rede ({type(exc).__name__})"
    except OSError as exc:
        temporario.unlink(missing_ok=True)
        return False, f"erro de disco ({exc})"


# --------------------------------------------------------------------------- #
# Descoberta de URLs
# --------------------------------------------------------------------------- #

def urls_pmc(artigo: Artigo) -> list[tuple[str, str]]:
    if not artigo.pmcid:
        return []
    pmcid = artigo.pmcid.strip()
    return [
        (f"https://europepmc.org/articles/{pmcid}?pdf=render", "PMC/Europe PMC (render)"),
        (f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/pdf/", "PMC (pdf direto)"),
    ]


def urls_editoras(artigo: Artigo) -> list[tuple[str, str]]:
    """URLs de PDF dedutiveis do DOI em editoras com padrao estavel."""
    doi = artigo.doi.lower()
    if doi.startswith("10.1038/"):
        sufixo = artigo.doi.split("/", 1)[1]
        return [(f"https://www.nature.com/articles/{sufixo}.pdf", "Nature (PDF direto)")]
    if doi.startswith("10.3389/"):
        return [(f"https://www.frontiersin.org/articles/{artigo.doi}/pdf", "Frontiers (PDF direto)")]
    return []


def parece_arquivo(url: str) -> bool:
    alvo = url.lower()
    pistas = (".pdf", "/bitstream/", "/retrieve/", "/download", "/files/", "full.pdf")
    return any(p in alvo for p in pistas)


def urls_unpaywall(cliente: Cliente, artigo: Artigo) -> list[tuple[str, str]]:
    if not artigo.doi or artigo.doi.startswith("10.48550/"):
        return []
    url = f"https://api.unpaywall.org/v2/{quote(artigo.doi, safe='')}"
    try:
        resposta = cliente.get(url, params={"email": cliente.email})
        if resposta.status_code != 200:
            return []
        dados = resposta.json()
    except (requests.RequestException, ValueError):
        return []

    achados: list[tuple[str, str]] = []
    vistos: set[str] = set()

    locais = []
    if dados.get("best_oa_location"):
        locais.append(dados["best_oa_location"])
    locais.extend(dados.get("oa_locations") or [])

    # Versao publicada tem preferencia; preprints (submittedVersion) ficam por ultimo.
    ordem = {"publishedVersion": 0, "acceptedVersion": 1}
    locais.sort(key=lambda loc: ordem.get((loc or {}).get("version"), 2))

    def rotulo(local: dict, url: str) -> str:
        partes = [local.get("host_type") or "oa"]
        if local.get("version"):
            partes.append(local["version"])
        partes.append(urlparse(url).netloc)
        return "Unpaywall (" + ", ".join(partes) + ")"

    for local in locais:
        if not local:
            continue
        pdf = local.get("url_for_pdf")
        if pdf and pdf not in vistos:
            vistos.add(pdf)
            achados.append((pdf, rotulo(local, pdf)))
    # Segunda passada: paginas de repositorio que costumam expor o PDF.
    for local in locais:
        if not local:
            continue
        alvo = local.get("url")
        if alvo and alvo not in vistos and parece_arquivo(alvo) and local.get("host_type") == "repository":
            vistos.add(alvo)
            achados.append((alvo, rotulo(local, alvo)))
    return achados


def urls_openalex(cliente: Cliente, artigo: Artigo) -> list[tuple[str, str]]:
    if not artigo.doi or artigo.doi.startswith("10.48550/"):
        return []
    url = f"https://api.openalex.org/works/https://doi.org/{artigo.doi}"
    try:
        resposta = cliente.get(url)
        if resposta.status_code != 200:
            return []
        dados = resposta.json()
    except (requests.RequestException, ValueError):
        return []

    achados: list[tuple[str, str]] = []
    fontes = [
        ((dados.get("best_oa_location") or {}).get("pdf_url"), "OpenAlex (best pdf)"),
        ((dados.get("open_access") or {}).get("oa_url"), "OpenAlex (oa_url)"),
    ]
    for local in dados.get("locations") or []:
        pdf = local.get("pdf_url")
        if pdf:
            fontes.append((pdf, "OpenAlex (location pdf)"))

    vistos: set[str] = set()
    for link, rotulo in fontes:
        if link and link not in vistos and parece_arquivo(link):
            vistos.add(link)
            achados.append((link, f"{rotulo}: {urlparse(link).netloc}"))
    return achados


def candidatos(cliente: Cliente, artigo: Artigo) -> list[tuple[str, str]]:
    """URLs em ordem de prioridade: direta, PMC, Unpaywall, OpenAlex, fallback."""
    lista: list[tuple[str, str]] = []
    vistos: set[str] = set()

    def juntar(itens: Iterable[tuple[str, str]]) -> None:
        for link, rotulo in itens:
            if link and link not in vistos:
                vistos.add(link)
                lista.append((link, rotulo))

    if artigo.pdf_direto:
        rotulo = "arXiv (direto)" if "arxiv.org" in artigo.pdf_direto else "ACL Anthology (direto)"
        juntar([(artigo.pdf_direto, rotulo)])
    elif artigo.arxiv:
        juntar([(f"https://arxiv.org/pdf/{artigo.arxiv}", "arXiv (direto)")])

    juntar(urls_editoras(artigo))
    juntar(urls_pmc(artigo))
    juntar(urls_unpaywall(cliente, artigo))
    juntar(urls_openalex(cliente, artigo))

    if artigo.arxiv_alternativo:
        juntar([(f"https://arxiv.org/pdf/{artigo.arxiv_alternativo}",
                 "arXiv (preprint alternativo)")])
    return lista


# --------------------------------------------------------------------------- #
# Execucao
# --------------------------------------------------------------------------- #

@dataclass
class Resultado:
    artigo: Artigo
    status: str
    fonte: str = ""
    detalhe: str = ""
    tentativas: list[str] = field(default_factory=list)


def processar(cliente: Cliente, artigo: Artigo, refazer: bool = False,
              anteriores: dict[str, dict] | None = None) -> Resultado:
    destino = artigo.caminho
    destino.parent.mkdir(parents=True, exist_ok=True)

    if destino.exists() and pdf_valido(destino):
        if not refazer:
            anterior = (anteriores or {}).get(artigo.arquivo) or {}
            fonte = anterior.get("fonte_usada") or "arquivo local (validado)"
            return Resultado(artigo, STATUS_EXISTE, fonte,
                             f"{destino.stat().st_size // 1024} KB")
        destino.unlink()

    tentativas: list[str] = []
    for link, rotulo in candidatos(cliente, artigo):
        ok, motivo = salvar_pdf(cliente, link, destino)
        tentativas.append(f"{rotulo}: {motivo}")
        if ok:
            return Resultado(artigo, STATUS_OK, rotulo, motivo, tentativas)

    if not tentativas:
        return Resultado(artigo, STATUS_MANUAL, "sem copia aberta indexada",
                         "Unpaywall e OpenAlex nao listam localizacao OA", tentativas)
    return Resultado(artigo, STATUS_MANUAL, "nenhuma", "todas as fontes abertas falharam", tentativas)


def carregar_csv_anterior(destino: Path) -> dict[str, dict]:
    """Le o CSV de uma execucao anterior para preservar a proveniencia."""
    if not destino.exists():
        return {}
    try:
        with destino.open(encoding="utf-8-sig", newline="") as fh:
            return {linha["arquivo"]: linha for linha in csv.DictReader(fh)}
    except (OSError, KeyError, csv.Error):
        return {}


def status_publicado(status: str) -> str:
    """JA_EXISTENTE tambem significa PDF presente e valido no disco."""
    return STATUS_OK if status in (STATUS_OK, STATUS_EXISTE) else status


def escrever_csv(resultados: list[Resultado], destino: Path) -> None:
    with destino.open("w", newline="", encoding="utf-8-sig") as fh:
        escritor = csv.writer(fh)
        escritor.writerow(["pasta", "arquivo", "titulo", "ano", "doi_ou_id",
                           "status", "fonte_usada", "link_oficial_doi"])
        for res in resultados:
            art = res.artigo
            escritor.writerow([
                PASTAS[art.pasta],
                art.arquivo,
                art.titulo,
                art.ano,
                art.identificador,
                status_publicado(res.status),
                res.fonte,
                art.link_oficial,
            ])


def escrever_guia(resultados: list[Resultado], destino: Path, email: str) -> None:
    por_pasta: dict[str, list[Resultado]] = {k: [] for k in PASTAS}
    for res in resultados:
        por_pasta[res.artigo.pasta].append(res)

    baixados = sum(1 for r in resultados if r.status in (STATUS_OK, STATUS_EXISTE))
    manuais = [r for r in resultados if r.status == STATUS_MANUAL]

    linhas: list[str] = []
    add = linhas.append

    add("# Guia de leitura - artigos sobre demencia")
    add("")
    add(f"Gerado em {time.strftime('%d/%m/%Y')} pelo script `baixar_artigos_demencia.py`.")
    add(f"Total de artigos: {len(resultados)} | PDFs validos no disco: {baixados} | "
        f"pendentes de acesso manual: {len(manuais)}.")
    add("")
    add("## 1. Ordem recomendada de leitura")
    add("")
    indice = {(a.pasta, a.numero): a for a in ARTIGOS}

    def ref(pasta: str, numero: int) -> str:
        artigo = indice[(pasta, numero)]
        return f"`{PASTAS[pasta]}/{artigo.arquivo}`"

    add("### Etapa 0 - Fechar a arquitetura geral (leia antes de codar)")
    add("")
    add(f"1. {ref('03', 1)} - taxonomia de fusao "
        "(precoce, conjunta, tardia) entre imagem e dados clinicos. Define o desenho dos dois ramos.")
    add(f"2. {ref('03', 4)} - como empilhar as "
        "saidas dos dois modelos com out-of-fold e combinacao convexa, sem overfitting.")
    add(f"3. {ref('02', 6)} - comparacao 2D vs 3D "
        "vs SVM e as quatro causas classicas de data leakage em RM.")
    add(f"4. {ref('03', 6)} - checklist de relato e validacao "
        "(TRIPOD+AI). Use como grade de escrita do TCC desde o inicio.")
    add("")
    add("### Etapa 1 - Ramo 1: Excel, sistema especialista e ML tabular")
    add("")
    add(f"1. {ref('01', 7)} - por que arvores vencem em "
        "dados tabulares. Justifica XGBoost/LightGBM/Random Forest no formulario.")
    add(f"2. {ref('01', 9)} - ML tabular em coorte latino-americana (ReDLat).")
    add(f"3. {ref('01', 3)} - RF + SHAP + regras fuzzy.")
    add(f"4. {ref('01', 1)} - motor de inferencia fuzzy com ontologia ADDO.")
    add(f"5. {ref('01', 2)} - arvores traduzidas em regras SWRL.")
    add(f"6. {ref('01', 10)} - pesos epidemiologicos brasileiros "
        "para calibrar as regras.")
    add(f"7. {ref('01', 8)} - texto livre + embeddings em modelos tabulares.")
    add("")
    add("### Etapa 2 - Ramo 1: PLN em portugues")
    add("")
    add(f"1. {ref('01', 6)} - benchmark de NER clinico em portugues com BERT e LLMs "
        "(substitui o capitulo fechado do BERTimbau).")
    add(f"2. {ref('01', 5)} - BERT clinico em portugues (Hugging Face: `pucpr/biobertpt-clin`).")
    add(f"3. {ref('01', 4)} - regras de supervisao fraca + BERT clinico.")
    add("")
    add("### Etapa 3 - Ramo 2: CNN 3D em RM")
    add("")
    add(f"1. {ref('02', 9)} - pre-processamento e augmentacao 3D.")
    add(f"2. {ref('02', 7)} - nunca dividir fatias 2D do mesmo paciente.")
    add(f"3. {ref('02', 10)} - LRP voxel a voxel para auditar a CNN.")
    add(f"4. {ref('02', 1)} - foundation model SimCLR 3D entre doencas neurologicas "
        "(substitui o SFCN do Pyment).")
    add(f"5. {ref('02', 2)} - extrator congelado vs fine-tuning vs do zero.")
    add(f"6. {ref('02', 3)} - benchmark de CNNs 3D em RM anatomica: arquiteturas, "
        "augmentacao e ensemble (substitui o DenseNet da America Latina).")
    add(f"7. {ref('02', 4)} - pesos 3D ResNet (MedicalNet).")
    add(f"8. {ref('02', 8)} - protocolo LP-FT.")
    add(f"9. {ref('02', 5)} - transfer learning em 85.721 exames.")
    add("")
    add("### Etapa 4 - Fusao, calibracao e auditoria")
    add("")
    add(f"1. {ref('03', 2)} - por que treinar dois modelos separados.")
    add(f"2. {ref('03', 3)} - fusao tardia pratica (CNN + CatBoost).")
    add(f"3. {ref('03', 5)} - calibrar antes de combinar.")
    add(f"4. {ref('04', 2)} - nao usar SMOTE; ajustar limiar.")
    add(f"5. {ref('04', 3)} - auditar se o modelo aprendeu demencia e nao idade/sexo/scanner.")
    add(f"6. {ref('04', 1)} - coorte aberta latino-americana (BrainLat).")
    add("")
    add("### Extras de apoio (opcionais)")
    add("")
    add(f"- {ref('02', 11)} - aprendizado contrastivo com metadados continuos em RM 3D.")
    add(f"- {ref('02', 12)} - deep grading para diagnostico diferencial AD vs. DFT.")
    add(f"- {ref('02', 13)} - SSL contrastivo para doencas neurodegenerativas (Frontiers).")
    add(f"- {ref('01', 11)} - dissertacao do BERTimbau (UNICAMP, 2020).")
    add("")
    add("## 2. Situacao dos PDFs por pasta")
    add("")
    add("Fonte com `submittedVersion` indica preprint (bioRxiv, medRxiv, Research Square): "
        "o estudo e o mesmo, mas titulo e numeros podem diferir da versao publicada.")
    add("")

    titulos = {
        "01": "Pasta 01 - Ramo 1 (especialista, ML tabular, PLN)",
        "02": "Pasta 02 - Ramo 2 (CNN em RM)",
        "03": "Pasta 03 - Fusao e guia geral",
        "04": "Pasta 04 - Extras",
    }
    for chave, res_lista in por_pasta.items():
        add(f"### {titulos[chave]}")
        add("")
        add("| # | Arquivo / referencia | Status | Fonte | DOI / ID |")
        add("|---|---|---|---|---|")
        for res in res_lista:
            art = res.artigo
            nome = f"`{art.arquivo}`" if res.status != STATUS_MANUAL else f"{art.autor} ({art.ano})"
            fonte = res.fonte if res.status != STATUS_MANUAL else "-"
            link = f"[{art.identificador}]({art.link_oficial})" if art.link_oficial else "-"
            add(f"| {art.numero:02d} | {nome} | {status_publicado(res.status)} | {fonte} | {link} |")
        add("")
        notas = [r for r in res_lista if r.artigo.nota and r.status != STATUS_MANUAL]
        for res in notas:
            add(f"> {res.artigo.autor} ({res.artigo.ano}): {res.artigo.nota}")
            add("")

    add("## 3. Downloads manuais pendentes (acesso institucional)")
    add("")
    if manuais:
        add("Estes itens nao puderam ser obtidos por fonte aberta automatica "
            "(o servidor bloqueou o acesso automatizado ou exige assinatura). "
            "Baixe pelo navegador: Portal de Periodicos da CAPES, rede da universidade, "
            "ou o repositorio indicado abaixo:")
        add("")
        for res in manuais:
            art = res.artigo
            add(f"- **{art.autor} ({art.ano})** - {art.titulo}")
            add(f"  - DOI: {art.link_oficial}")
            if art.pdf_direto:
                add(f"  - PDF direto (bloqueado para script): {art.pdf_direto}")
            if art.pmcid:
                add(f"  - PMC: https://pmc.ncbi.nlm.nih.gov/articles/{art.pmcid}/")
            if art.nota:
                add(f"  - Observacao: {art.nota}")
            add(f"  - Salvar como: `{PASTAS[art.pasta]}/{art.arquivo}`")
        add("")
    else:
        add("Nenhum. Todos os PDFs foram obtidos por fonte aberta.")
        add("")

    add("## 4. Codigo, pesos pre-treinados e dados")
    add("")
    add("| Recurso | Link |")
    add("|---|---|")
    add("| Artigo-base Migeot et al. (2025) | https://doi.org/10.1038/s41467-025-63277-6 |")
    add("| Questionario MSE e codigo (OSF) | https://osf.io/78ng6/ |")
    add("| Pesos Pyment (SFCN 3D) | https://github.com/estenhl/pyment-public |")
    add("| Pesos MedicalNet (ResNet 3D) | https://github.com/Tencent/MedicalNet |")
    add("| Modelo clinico PT-BR (Hugging Face) | https://huggingface.co/pucpr/biobertpt-clin |")
    add("| Dataset BrainLat (Synapse) | https://doi.org/10.7303/syn51549340 |")
    add("")

    add("## 5. Notas metodologicas")
    add("")
    add("- Ordem de fontes: URL direta (arXiv/ACL), PMC/Europe PMC pelo PMCID, Unpaywall e OpenAlex.")
    add("- Validacao: cada arquivo precisa comecar com `%PDF-` e ter mais de 20 KB; "
        "respostas HTML (paywall, captcha, consentimento de cookies) sao descartadas.")
    add("- Limitacao conhecida: o PubMed Central aplica desafio anti-bot (proof-of-work) e "
        "Editoras como Elsevier, Wiley, OUP e BMJ bloqueiam download automatizado. "
        "Nesses casos o script cai para repositorios institucionais (UCL, KU Leuven, "
        "eScholarship, Strathprints, bioRxiv) e, se nada funcionar, marca como manual.")
    add("- Quando a unica versao aberta e um preprint, o rotulo da fonte traz "
        "`submittedVersion` (bioRxiv/medRxiv); confira se a versao publicada muda numeros "
        "ou o titulo. Isso vale para Tan et al. (2025), Lu et al. (2022) e Naimi & Balzer (2018).")
    add("- Substituicoes desta versao: o capitulo fechado do BERTimbau deu lugar ao benchmark de "
        "NER clinico em portugues (de Almeida et al., 2026); Leonardsen (2022), ao foundation "
        "model SimCLR 3D (Kaczmarek et al., 2025); Moguilner (2023), ao benchmark de CNNs 3D "
        "(Dufumier et al., 2021).")
    add("- Os pesos Pyment (SFCN) e MedicalNet seguem uteis como inicializacao, mesmo com a "
        "troca dos artigos de referencia.")
    add("")
    add("## 6. Como reexecutar")
    add("")
    add("```bash")
    add(f"python baixar_artigos_demencia.py --email {email}")
    add("# rebaixar tudo (sobrescreve os PDFs existentes):")
    add(f"python baixar_artigos_demencia.py --email {email} --refazer")
    add("```")
    add("")

    destino.write_text("\n".join(linhas), encoding="utf-8")


def resumo(resultados: list[Resultado]) -> None:
    print("\n" + "=" * 66)
    print("RESUMO POR PASTA")
    print("=" * 66)
    for chave, nome in PASTAS.items():
        itens = [r for r in resultados if r.artigo.pasta == chave]
        baixados = sum(1 for r in itens if r.status in (STATUS_OK, STATUS_EXISTE))
        print(f"{nome:38} {baixados:2d}/{len(itens):2d} PDFs")
    total_ok = sum(1 for r in resultados if r.status in (STATUS_OK, STATUS_EXISTE))
    print(f"{'TOTAL':38} {total_ok:2d}/{len(resultados):2d} PDFs")

    manuais = [r for r in resultados if r.status == STATUS_MANUAL]
    if manuais:
        print("\nPrecisam de download manual:")
        for res in manuais:
            link = res.artigo.link_oficial or res.artigo.pdf_direto or res.artigo.arquivo
            print(f"  - {res.artigo.autor} ({res.artigo.ano}): {link}")
    else:
        print("\nNenhum download manual pendente.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Baixa artigos de demencia de fontes abertas.")
    parser.add_argument("--email", default=EMAIL_PADRAO,
                        help="e-mail para a API do Unpaywall (obrigatorio)")
    parser.add_argument("--refazer", action="store_true",
                        help="reebaixa arquivos ja existentes")
    args = parser.parse_args()

    email = (args.email or "").strip()
    if not email:
        email = input("E-mail para a API do Unpaywall: ").strip()
    if "@" not in email:
        print("ERRO: informe um e-mail valido (a API do Unpaywall exige).")
        return 2

    RAIZ.mkdir(parents=True, exist_ok=True)
    for nome in PASTAS.values():
        (RAIZ / nome).mkdir(parents=True, exist_ok=True)

    cliente = Cliente(email)
    anteriores = carregar_csv_anterior(RAIZ / "status_downloads.csv")
    resultados: list[Resultado] = []

    for artigo in ARTIGOS:
        print(f"[{artigo.pasta}/{artigo.numero:02d}] {artigo.autor} ({artigo.ano}) ... ",
              end="", flush=True)
        res = processar(cliente, artigo, refazer=args.refazer, anteriores=anteriores)
        resultados.append(res)
        print(f"{res.status} ({res.fonte})")
        if res.status == STATUS_MANUAL:
            for linha in res.tentativas:
                print(f"      falhou: {linha}")

    escrever_csv(resultados, RAIZ / "status_downloads.csv")
    escrever_guia(resultados, RAIZ / "GUIA_DE_LEITURA.md", email)
    resumo(resultados)

    print(f"\nCSV:   {RAIZ / 'status_downloads.csv'}")
    print(f"Guia:  {RAIZ / 'GUIA_DE_LEITURA.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
