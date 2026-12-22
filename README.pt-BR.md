<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-pt-BR-dark.svg">
  <img alt="noisy-tv-measurement-channel: Só a reamostragem já move o score de recuperação de um embedder de hash (d = 32) em 2,211× um dia de decaimento de recência." src="assets/brand/banner-pt-BR-light.svg" width="100%">
</picture>

**Ruído de instrumento sem orçamento na instrumentação de motivação intrínseca de agentes de LLM: o problema da noisy TV, um passo antes da recompensa.**

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22112679.svg)](https://doi.org/10.5281/zenodo.22112679)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-37_passing-brightgreen.svg)](tests/)
[![Reproducible](https://img.shields.io/badge/provenance-SHA--256%20chain-success.svg)](REPRODUCIBILITY.md)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18556/badge)](https://www.bestpractices.dev/projects/18556)

</div>

> [!IMPORTANT]
> **Achado.** Um embedder, uma métrica de deslocamento e uma temperatura de amostragem formam um *instrumento*, e esse
> instrumento tem um piso de ruído. Sob um estímulo idêntico, o embedder de hashing de atributos com *d* = 32 (a
> configuração de um agente em produção) move o termo de score da recuperação em **0,2507 RMS**: **2,211×** um
> dia de decaimento de recência e **2,507×** um ponto de importância. Um limiar de novidade nu, numericamente igual
> a um ponto de importância (θ = 0,10), dispara só por reamostragem em **15,3% e 8,1%** dos pares de duas
> partições disjuntas (paridade *p* = 0,028), e até um encoder semântico bem dimensionado gasta **0,576** de um dia
> de decaimento apenas com reamostragem. Numa amostra de conveniência de 8 bases de código públicas de memória
> de agentes, nenhuma expressa o seu gate em unidades do piso do próprio instrumento (um "nenhuma" limitado a uma busca
> de quatro termos).

> [!WARNING]
> **Escopo.** Um cofre de 60 notas, um estímulo, uma máquina. O mensurando foi fixado numa emenda pós-dados
> datada; por isso estes números são exploratórios, não pré-registrados.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-pt-BR-dark.svg">
  <img alt="2,211× um dia de decaimento de recência: o piso de reamostragem do termo de score (hash, d=32); 15,3% / 8,1% dos pares disparam um limiar de 0,10 só por reamostragem, nas duas partições disjuntas (23/150, 12/149); 0,576 de um dia de decaimento gastos só em reamostragem por um encoder semântico bem dimensionado (ONNX, d = 384); 0/8 sistemas de memória de agentes auditados exprimem o gate em unidades do piso do próprio instrumento" src="assets/brand/cards-pt-BR-light.svg" width="100%">
</picture>

Pacote de replicação do artigo *The Noisy TV in the Measurement Channel: Unbudgeted Instrument Noise in the
Intrinsic-Motivation Instrumentation of LLM Agents* (Codex Hash Research Laboratory). O artigo existe só em inglês e
vem aqui em [PDF](docs/paper/paper-final-en.pdf) e [DOCX](docs/paper/paper-final-en.docx); não há edição em português.

## O que isto contribui

1. **Um enquadramento, um nome e um protocolo transportado.** Captura de ruído no canal de *medição*, antes de existir
   qualquer recompensa: um agente de LLM calcula novidade por um embedder de frases sobre texto amostrado com
   temperatura, e esse instrumento pode disparar o gatilho sozinho. O protocolo é o nulo de repetição (fixar o estímulo,
   deixar variar só o instrumento, publicar o piso, expressar todo limiar em unidades dele), trazido da metrologia, dos
   limites de detecção da química analítica e do índice de mudança confiável; nada disso é invenção daqui.
2. **Uma demonstração selada em sala limpa e uma auditoria.** Corpus, código, pré-registro, escores e figuras estão
   encadeados por hash numa ordem fixa, com uma emenda pós-dados declarada e datada em vez de absorvida. Oito sistemas públicos de memória de agentes foram lidos em commits fixados quanto ao gate que governa o que se grava, o que se recupera e sobre o que o agente reflete (seis com constante fixa no código; dois, Letta e Voyager, sem nenhum limiar de similaridade); os permalinks
   estão em [`docs/audit-receipts.md`](docs/audit-receipts.md).
3. **Uma ferramenta de calibração.** [`code/calibrate.py`](code/calibrate.py) recebe um embedder, um cofre e um corpus de gerações repetidas de um estímulo e emite o piso e o piso em unidades de sinal; com `--trigger-threshold`, emite também o limiar em unidades de piso. Saiu selada, com os cinco
   defeitos conhecidos publicados como fila de correção e depois corrigidos no reselo datado de 2026-08-13.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-pt-BR-dark.svg">
  <img alt="Piso do termo de score de recuperação em reamostragem pura, em dias de decaimento de recência: Um dia de decaimento de recência (referência) 1,000; Embedder de hash, d = 32 (em produção) 2,211; Embedder de hash, d = 384 (controle) 0,638; Encoder semântico (ONNX), d = 384 0,576" src="assets/brand/chart-pt-BR-light.svg" width="100%">
</picture>

## Veja funcionando

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Gravação de terminal: python3 scripts/verify_chain.py imprime CHAIN INTACT; depois python3 run_all.py roda os testes, redesenha as figuras e verifica a cadeia de novo" src="assets/demo/verify-light.gif" width="760">
</picture>
</p>

## Em resumo

| | |
|---|---|
| Estímulo | um prompt fixo, 300 gerações, temperatura 0,8, motor `deepseek/deepseek-v4-flash-0731` com o provedor fixado; gerado uma vez e congelado |
| Cofre | 60 notas; 299 pares consecutivos, ou 150 e 149 nas duas partições disjuntas |
| Instrumentos | hashing de atributos com *d* = 32 (a configuração em produção), hashing de atributos com *d* = 384 (controle dimensional), o encoder de frases ONNX `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` com *d* = 384 |
| Sinais | um dia de decaimento de recência = 0,1133; um ponto de importância = 0,100; limiar θ = 0,10 |
| Selo | execução `20260825T042253Z`, 68 arquivos em 10 estágios |
| Testes | 37 (pytest); o `run_all.py` roda 19 deles |
| Dependências | Trilha 1: biblioteca padrão e matplotlib; Trilha 2: numpy, onnxruntime, tokenizers e o download de um modelo de 470 MB |

## Início rápido

```bash
git clone https://github.com/ulissesflores/noisy-tv-measurement-channel.git
cd noisy-tv-measurement-channel
python3 -m pip install -r requirements.txt   # Trilha 1: só matplotlib
set -o pipefail
python3 run_all.py 2>&1 | grep -E 'INTACT|passed|written'
```

Saída esperada:

```text
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
14 harness tests passed
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
5 reproducibility-guard tests passed
[figures] 3 written to output/figures-replicated/
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
All replication steps passed (chain verified before AND after).
```

O `run_all.py` escreve só em destinos que os testes selados declaram e afirmam disjuntos de todo glob selado
(`output/figures-replicated/` na Trilha 1; a trilha pesada e os scripts de análise acrescentam `output/rederived/`,
`models/` e `analysis/replicated/`); assim uma replicação nunca é confundida com adulteração. Ele
roda 19 dos 37 testes; para rodar todos: `python3 -m pip install pytest && python3 -m pytest tests`. A
trilha pesada (`python3 run_all.py --with-rederive`) está descrita em [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Resultados

| Instrumento | Piso do termo de score (RMS) | Em dias de decaimento | Em pontos de importância | Taxa de disparo de θ = 0,10 no nulo de repetição |
|---|---:|---:|---:|---|
| hashing de atributos, *d* = 32 (a configuração em produção) | 0,2507 | 2,211 | 2,507 | **15,3% e 8,1%**: as duas partições disjuntas (23/150 e 12/149), a apresentação principal porque o teste de paridade rejeita a permutabilidade (*p* = 0,028); agregado de 11,7% em pares consecutivos (35/299) |
| encoder semântico ONNX, *d* = 384 | 0,0653 | 0,576 | 0,653 | **5,7%** (17/299; paridade *p* = 0,889, então o teste não encontra diferença entre as duas partições) |
| hashing de atributos, *d* = 384 (controle dimensional) | 0,0723 | 0,638 | 0,723 | **0%** (0/299) |

Todo número desta tabela, das imagens e do Achado é lido de [`output/calibration.json`](output/calibration.json) e de
[`analysis/v3_disjoint_ci.json`](analysis/v3_disjoint_ci.json) por
[`assets/brand/make_brand.py`](assets/brand/make_brand.py) e travado por
[`tests_readme/test_brand_numbers.py`](tests_readme/test_brand_numbers.py). Os dois valores *p* de paridade são a
exceção: nenhum script deste repositório os calcula; quem os imprime é o artigo selado (Seção 7.1), e o teste os lê do
DOCX. O mapa afirmação-arquivo da análise pós-dados é [`analysis/README.md`](analysis/README.md). O limiar θ = 0,10 e o veredito 0/8 da auditoria são constantes declaradas, não calculadas.

As duas medidas diferem: as colunas de piso são a variação RMS de um cosseno consulta-nota; a coluna de disparo é a taxa em que a variação da *cobertura top-4* (média das quatro maiores similaridades, limitada a [0; 1]) alcança θ. Em hashing de atributos com *d* = 32 essa cobertura tem piso próprio de 0,0647 RMS, de modo que θ = 0,10 equivale a 1,545 pisos de cobertura, não a 0,399 pisos de score.

## O que é e o que não é afirmado

**Afirmado.** Neste cofre, com estes instrumentos, sob este protocolo: o piso de reamostragem do termo de score é
mensurável, previsível analiticamente em ‖δ‖/√*d* quando o encoder é isotrópico (medido/previsto 0,997 e 1,001 nos dois instrumentos de hash; o piso do encoder semântico é 1,82× a previsão isotrópica) e maior que os sinais com que é comparado em *d* = 32; um limiar nu
igual a um ponto de importância dispara só por reamostragem a uma taxa incompatível com zero; as ordenações dos gatilhos mostram, entre os instrumentos, apenas correlações de postos pequenas e não significativas (ρ de Spearman de −0,18 a 0,14, *p* de permutação ≥
0,26); e nenhum dos 8 sistemas auditados expressa o seu gate em unidades do piso.

**Não afirmado.** Que um agente em produção esteja *capturado* em circuito fechado: esta medição torna a hipótese
testável, não a demonstra. Nada sobre anisotropia de embeddings, hubness ou a linhagem all-but-the-top é novo aqui; a
Seção 3 do artigo traça essa fronteira referência por referência. Os números principais são calculados sob uma **emenda
pós-dados** ao mensurando e são exploratórios, não pré-registrados. A auditoria é amostra de conveniência, não censo; o
seu "nenhuma" é limitado a quatro termos de busca, e LangChain, LlamaIndex e AutoGPT não foram varridos. Uma máquina, um
embedder de produção, uma família de encoder, um cofre congelado: todo intervalo é condicional a esse cofre.

**Congelado.** Os corpora foram gerados uma vez, pelo motor fixado na linha de motor emendada do pré-registro, e são
lidos como bytes: re-derivar não chama nenhuma API. O texto bruto gerado pela instância medida nunca é publicado, só
derivados numéricos com esquema com contrato verificável, com o SHA-256 de cada original privado fixado no manifesto da execução.

## A instância medida

A pergunta saiu de um sistema em funcionamento: uma base de código privada de agente autônomo cujo instrumento de
recuperação em produção é um embedder de hashing de atributos com *d* = 32, e cujo código-fonte registra um ruído de
cosseno medido de σ = 0,177 contra 0,108 de um dia de decaimento e 0,100 de um ponto de importância. Essa
instância é **corroboração, não a âncora**: o arcabouço de sala limpa deste repositório mede 0,1795 para a mesma
família de instrumento, sem acesso ao código privado. A instância contribui só com derivados numéricos higienizados
([`data/frozen/instance-evidence/`](data/frozen/instance-evidence/), esquema que só aceita campos explicitamente autorizados e rejeita os dados em caso de falha na validação em
[`schema/dataset_schema.md`](schema/dataset_schema.md)), cada um liberado por inspeção humana antes do selo. O artefato
de software público anterior dessa instância está arquivado em
[10.5281/zenodo.21764607](https://doi.org/10.5281/zenodo.21764607).

## Integridade

```bash
python3 scripts/verify_chain.py   # código de saída = número de divergências de hash
```

Selo publicado: execução `20260825T042253Z`, raiz `53ffd351b13d5203…`, cabeça da cadeia `5c84bcfebad69c49…`; 68 arquivos em 10
estágios, cada estágio dobrado no seguinte, de modo que um único byte alterado em qualquer ponto move a cabeça. O
mecanismo está em [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). O selo não cobre os README, a arte de `assets/` nem
`tests_readme/`; esses são conferidos pelo teste que lê os dados selados, e o CI o executa.

## Estrutura

```text
docs/paper/              paper-final-en.{pdf,docx}, o artigo como publicado
docs/audit-receipts.md   permalinks e commits fixados dos 8 sistemas auditados
code/                    arcabouço (embedders, gatilho, estatísticas de permutação), analisadores, calibrate.py
scripts/                 cadeia de proveniência (construir, verificar), higienizador, especificação de esquema, figuras
analysis/                análise pós-dados: especificações verbatim, scripts adaptados, resultados selados
tests/                   37 testes: arcabouço, números publicados, travas da calibração (selados)
tests_readme/            o teste que trava os números e a arte do README (fora do selo)
assets/brand/            banner, cartões e gráfico em cinco idiomas, desenhados por make_brand.py
assets/demo/             gravações de terminal (fora do selo: imprimem o selo)
data/PREREGISTRATION.md  pré-registro, selado antes de qualquer estágio de dados
data/AMENDMENT-*.md      emendas pós-dados: substituem, nunca editam
data/frozen/             os corpora e os derivados higienizados da instância
output/                  escores, calibração e as 3 figuras publicadas
runs/<id>/               manifest.json (raiz, cabeça da cadeia, pip freeze, hashes de origem)
LICENSES/                Apache-2.0 (código), CC BY 4.0 (artigo, figuras), aviso da evidência congelada
```

## Contribuir, segurança, licença

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) (relate
vulnerabilidades em privado); as traduções dos arquivos da comunidade estão em [`docs/community/`](docs/community/).
Código sob [Apache-2.0](LICENSES/Apache-2.0.txt); texto e figuras do artigo sob [CC BY 4.0](LICENSES/CC-BY-4.0.txt);
evidência congelada gerada por modelo sob [aviso próprio](LICENSES/FROZEN-EVIDENCE.md), nunca sob a licença CC BY.
A marca do laboratório fica fora dessas licenças; veja o [`NOTICE`](NOTICE).

## Autoria

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory, Codex Hash Ltda., Brasil.

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39.svg)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-blue.svg)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-green.svg)](http://lattes.cnpq.br/6905246706890561)

## Como citar

Cite o DOI do projeto no Zenodo, [`10.5281/zenodo.22112679`](https://doi.org/10.5281/zenodo.22112679): o DOI-conceito
(de todas as versões), que sempre resolve para a versão mais recente.

```bibtex
@software{flores_noisy_tv_measurement_channel,
  author    = {Flores, Carlos Ulisses},
  title     = {The Noisy TV in the Measurement Channel --- replication package},
  year      = {2026},
  publisher = {Codex Hash Research Laboratory},
  doi       = {10.5281/zenodo.22112679},
  url       = {https://github.com/ulissesflores/noisy-tv-measurement-channel}
}
```

Metadados legíveis por máquina: [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json),
[`.zenodo.json`](.zenodo.json).

## Referências-âncora

- Pathak, D., Agrawal, P., Efros, A. A., & Darrell, T. (2017). Curiosity-driven exploration by self-supervised
  prediction. *ICML*, PMLR 70, 2778–2787. <https://proceedings.mlr.press/v70/pathak17a.html>
- Burda, Y., Edwards, H., Pathak, D., Storkey, A., Darrell, T., & Efros, A. A. (2019). Large-scale study of
  curiosity-driven learning. *ICLR*. <https://arxiv.org/abs/1808.04355>
- Welty, C., Paritosh, P., & Aroyo, L. (2019). Metrology for AI: From benchmarks to instruments.
  <https://arxiv.org/abs/1911.01875>
- Joint Committee for Guides in Metrology (2008). *Evaluation of measurement data: Guide to the expression of
  uncertainty in measurement* (JCGM 100:2008).
  <https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf>
- Currie, L. A. (1968). Limits for qualitative detection and quantitative determination: Application to radiochemistry.
  *Analytical Chemistry*, 40(3), 586–593. <https://doi.org/10.1021/ac60259a007>
- Jacobson, N. S., & Truax, P. (1991). Clinical significance: A statistical approach to defining meaningful change in
  psychotherapy research. *Journal of Consulting and Clinical Psychology*, 59(1), 12–19.
  <https://doi.org/10.1037/0022-006X.59.1.12>
- Mu, J., Bhat, S., & Viswanath, P. (2018). All-but-the-top: Simple and effective postprocessing for word
  representations. *ICLR*. <https://arxiv.org/abs/1702.01417>
- Bates, S., Candès, E., Lei, L., Romano, Y., & Sesia, M. (2023). Testing for outliers with conformal p-values. *The Annals
  of Statistics*, 51(1), 149–178. <https://doi.org/10.1214/22AOS2244>
- Haber, S., & Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of Cryptology*, 3(2), 99–111.
  <https://doi.org/10.1007/BF00196791>
- Laurie, B., Langley, A., & Kasper, E. (2013). *Certificate Transparency* (RFC 6962).
  <https://doi.org/10.17487/RFC6962>
