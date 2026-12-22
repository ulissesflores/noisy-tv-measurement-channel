<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-es-dark.svg">
  <img alt="noisy-tv-measurement-channel: Solo el remuestreo ya mueve la puntuación de recuperación de un embedder de hash (d = 32) en 2,211× un día de decaimiento de recencia." src="assets/brand/banner-es-light.svg" width="100%">
</picture>

**Ruido de instrumento sin presupuestar en la instrumentación de motivación intrínseca de agentes de LLM: el problema de la noisy TV, un paso antes de la recompensa.**

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Italiano](README.it.md) · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22112679.svg)](https://doi.org/10.5281/zenodo.22112679)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-37_passing-brightgreen.svg)](tests/)
[![Reproducible](https://img.shields.io/badge/provenance-SHA--256%20chain-success.svg)](REPRODUCIBILITY.md)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18556/badge)](https://www.bestpractices.dev/projects/18556)

</div>

> [!IMPORTANT]
> **Hallazgo.** Un embedder, una métrica de desplazamiento y una temperatura de muestreo forman un *instrumento*, y ese
> instrumento tiene un piso de ruido. Bajo un estímulo idéntico, el embedder de hashing de características con *d* = 32
> (la configuración de un agente en producción) mueve el término de puntuación de la recuperación en **0,2507
> RMS**: **2,211×** un día de decaimiento de recencia y **2,507×** un punto de importancia. Un umbral de novedad
> desnudo, numéricamente igual a un punto de importancia (θ = 0,10), se dispara solo por remuestreo en **15,3% y
> 8,1%** de los pares de dos particiones disjuntas (paridad *p* = 0,028), e incluso un encoder semántico bien
> dimensionado gasta **0,576** de un día de decaimiento solo en remuestreo. En una muestra de conveniencia de
> 8 bases de código públicas de memoria de agentes, ninguna expresa su gate en unidades del piso de su propio
> instrumento (un «ninguna» acotado a una búsqueda de cuatro términos).

> [!WARNING]
> **Alcance.** Un acervo de 60 notas, un estímulo, una máquina. El mensurando se fijó en una enmienda posterior
> a los datos y fechada; por eso estos números son exploratorios, no prerregistrados.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-es-dark.svg">
  <img alt="2,211× un día de decaimiento de recencia: piso de remuestreo de la puntuación (hash, d=32); 15,3% / 8,1% de los pares alcanzan o superan un umbral de 0,10 por puro remuestreo (particiones disjuntas: 23/150, 12/149); 0,576 de un día de decaimiento gastados solo en remuestreo por un encoder semántico bien dimensionado (ONNX, d = 384); 0/8 sistemas de memoria de agentes auditados expresan su gate en unidades del piso de su propio instrumento" src="assets/brand/cards-es-light.svg" width="100%">
</picture>

Paquete de replicación del artículo *The Noisy TV in the Measurement Channel: Unbudgeted Instrument Noise in the
Intrinsic-Motivation Instrumentation of LLM Agents* (Codex Hash Research Laboratory). El artículo existe solo en inglés
y se entrega aquí en [PDF](docs/paper/paper-final-en.pdf) y [DOCX](docs/paper/paper-final-en.docx); no hay edición en
español.

## Qué aporta

1. **Un encuadre, un nombre y un protocolo transportado.** Captura de ruido en el canal de *medición*, antes de que
   exista cualquier recompensa: un agente de LLM calcula la novedad con un embedder de frases sobre texto muestreado con
   temperatura, y ese instrumento puede disparar el disparador por sí solo. El protocolo es el nulo de repetición (fijar el
   estímulo, dejar variar solo el instrumento, publicar el piso, expresar todo umbral en unidades de él), traído de la
   metrología, de los límites de detección de la química analítica y del índice de cambio fiable; nada de eso se inventa
   aquí.
2. **Una demostración sellada en sala limpia y una auditoría.** Corpus, código, prerregistro, puntuaciones y figuras
   están encadenados por hash en un orden fijo, con una enmienda posterior a los datos declarada y fechada en lugar de
   absorbida. Ocho sistemas públicos de memoria de agentes se leyeron en commits fijados en cuanto al gate que gobierna qué se escribe, qué se recupera y sobre qué reflexiona el agente (seis con una constante fija en el código; dos, Letta y Voyager, sin ningún umbral de similitud); los permalinks están en [`docs/audit-receipts.md`](docs/audit-receipts.md).
3. **Una herramienta de calibración.** [`code/calibrate.py`](code/calibrate.py) recibe un embedder, un acervo y un corpus de generaciones repetidas de un estímulo y emite el piso y el piso en unidades de señal; con `--trigger-threshold`, emite además el umbral en unidades de piso. Salió sellada, con sus cinco
   defectos conocidos publicados como cola de correcciones y luego corregidos en el re-sellado fechado del 2026-08-13.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-es-dark.svg">
  <img alt="Piso del término de puntuación de recuperación en remuestreo puro, en días de decaimiento de recencia: Un día de decaimiento de recencia (referencia) 1,000; Embedder de hash, d = 32 (en producción) 2,211; Embedder de hash, d = 384 (control) 0,638; Encoder semántico (ONNX), d = 384 0,576" src="assets/brand/chart-es-light.svg" width="100%">
</picture>

## Véalo funcionar

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Grabación de terminal: python3 scripts/verify_chain.py imprime CHAIN INTACT; luego python3 run_all.py ejecuta las pruebas, redibuja las figuras y verifica la cadena otra vez" src="assets/demo/verify-light.gif" width="760">
</picture>
</p>

## De un vistazo

| | |
|---|---|
| Estímulo | un prompt fijo, 300 generaciones, temperatura 0,8, motor `deepseek/deepseek-v4-flash-0731` con el proveedor fijado; generado una vez y congelado |
| Acervo | 60 notas; 299 pares consecutivos, o 150 y 149 en las dos particiones disjuntas |
| Instrumentos | hashing de características con *d* = 32 (la configuración en producción), hashing de características con *d* = 384 (control dimensional), el encoder de frases ONNX `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` con *d* = 384 |
| Señales | un día de decaimiento de recencia = 0,1133; un punto de importancia = 0,100; umbral θ = 0,10 |
| Sello | ejecución `20260825T042253Z`, 68 archivos en 10 etapas |
| Pruebas | 37 (pytest); `run_all.py` ejecuta 19 de ellas |
| Dependencias | Vía 1: biblioteca estándar y matplotlib; vía 2: numpy, onnxruntime, tokenizers y la descarga de un modelo de 470 MB |

## Inicio rápido

```bash
git clone https://github.com/ulissesflores/noisy-tv-measurement-channel.git
cd noisy-tv-measurement-channel
python3 -m pip install -r requirements.txt   # Vía 1: solo matplotlib
set -o pipefail
python3 run_all.py 2>&1 | grep -E 'INTACT|passed|written'
```

Salida esperada:

```text
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
14 harness tests passed
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
5 reproducibility-guard tests passed
[figures] 3 written to output/figures-replicated/
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
All replication steps passed (chain verified before AND after).
```

`run_all.py` escribe solo en destinos que las pruebas selladas declaran y afirman disjuntos de todo glob sellado
(`output/figures-replicated/` en la vía 1; la vía pesada y los scripts de análisis añaden `output/rederived/`,
`models/` y `analysis/replicated/`); así una replicación nunca se confunde con una manipulación.
Ejecuta 19 de las 37 pruebas; para ejecutarlas todas: `python3 -m pip install pytest && python3 -m pytest
tests`. La vía pesada (`python3 run_all.py --with-rederive`) está descrita en
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Resultados

| Instrumento | Piso del término de puntuación (RMS) | En días de decaimiento | En puntos de importancia | Tasa de disparo de θ = 0,10 en el nulo de repetición |
|---|---:|---:|---:|---|
| hashing de características, *d* = 32 (la configuración en producción) | 0,2507 | 2,211 | 2,507 | **15,3% y 8,1%**: las dos particiones disjuntas (23/150 y 12/149), la presentación principal porque la prueba de paridad rechaza la intercambiabilidad (*p* = 0,028); agregado de 11,7% sobre pares consecutivos (35/299) |
| encoder semántico ONNX, *d* = 384 | 0,0653 | 0,576 | 0,653 | **5,7%** (17/299; paridad *p* = 0,889, por lo que la prueba no encuentra diferencia entre las dos particiones) |
| hashing de características, *d* = 384 (control dimensional) | 0,0723 | 0,638 | 0,723 | **0%** (0/299) |

Cada cifra de esta tabla, de las imágenes y del Hallazgo se lee de [`output/calibration.json`](output/calibration.json) y
de [`analysis/v3_disjoint_ci.json`](analysis/v3_disjoint_ci.json) mediante
[`assets/brand/make_brand.py`](assets/brand/make_brand.py) y queda fijada por
[`tests_readme/test_brand_numbers.py`](tests_readme/test_brand_numbers.py). Los dos valores *p* de paridad son la
excepción: ningún script de este repositorio los calcula; los imprime el artículo sellado (Sección 7.1), y la prueba los
lee del DOCX. El mapa afirmación-archivo del análisis posterior a los datos es [`analysis/README.md`](analysis/README.md). El umbral θ = 0,10 y el veredicto 0/8 de la auditoría son constantes declaradas, no calculadas.

Las dos medidas difieren: las columnas de piso son la variación RMS de un coseno consulta-nota; la columna de disparo es la tasa a la que la variación de la *cobertura top-4* (media de las cuatro mayores similitudes, acotada a [0; 1]) alcanza θ. En hashing de atributos con *d* = 32 esa cobertura tiene su propio piso de 0,0647 RMS, de modo que θ = 0,10 equivale a 1,545 pisos de cobertura, no a 0,399 pisos de puntuación.

## Qué se afirma y qué no

**Se afirma.** En este acervo, con estos instrumentos, bajo este protocolo: el piso de remuestreo del término de
puntuación es medible, predecible analíticamente en ‖δ‖/√*d* cuando el encoder es isótropo (medido/predicho 0,997 y 1,001 en los dos instrumentos de hash; el piso del encoder semántico es 1,82× su predicción isótropa) y mayor que las señales con las que se compara en *d* = 32;
un umbral desnudo igual a un punto de importancia se dispara solo por remuestreo a una tasa incompatible con cero; las ordenaciones de los disparadores muestran, entre instrumentos, solo correlaciones de rangos pequeñas y no significativas (ρ de Spearman de −0,18 a 0,14, *p*
de permutación ≥ 0,26); y ninguno de los 8 sistemas auditados expresa su gate en unidades del piso.

**No se afirma.** Que un agente en producción esté *capturado* en lazo cerrado: esta medición vuelve comprobable la
hipótesis, no la demuestra. Nada sobre anisotropía de embeddings, hubness o el linaje all-but-the-top es nuevo aquí; la
Sección 3 del artículo traza esa frontera referencia por referencia. Las cifras principales se calculan bajo una
**enmienda posterior a los datos** al mensurando y son exploratorias, no prerregistradas. La auditoría es una muestra de
conveniencia, no un censo; su «ninguna» está acotada a cuatro términos de búsqueda, y LangChain, LlamaIndex y AutoGPT no
se barrieron. Una máquina, un embedder de producción, una familia de encoder, un acervo congelado: todo intervalo es
condicional a ese acervo.

**Congelado.** Los corpus se generaron una vez, con el motor fijado en la línea de motor enmendada de la prerregistro,
y se leen como bytes: re-derivar no llama a ninguna API. El texto bruto generado por la instancia medida nunca se
publica, solo derivados numéricos con esquema con contrato verificable, con el SHA-256 de cada original privado fijado en el manifiesto
de la ejecución.

## La instancia medida

La pregunta salió de un sistema en funcionamiento: una base de código privada de agente autónomo cuyo instrumento de
recuperación en producción es un embedder de hashing de características con *d* = 32, y cuyo código fuente registra un
ruido de coseno medido de σ = 0,177 frente a 0,108 de un día de decaimiento y 0,100 de un punto de importancia.
Esa instancia es **corroboración, no el ancla**: el arnés de sala limpia de este repositorio mide 0,1795 para la misma
familia de instrumento, sin acceso al código privado. La instancia aporta solo derivados numéricos higienizados
([`data/frozen/instance-evidence/`](data/frozen/instance-evidence/), esquema que solo admite campos autorizados y rechaza los datos si falla la validación en
[`schema/dataset_schema.md`](schema/dataset_schema.md)), cada uno liberado por inspección humana antes del sello. El
artefacto de software público anterior de esa instancia está archivado en
[10.5281/zenodo.21764607](https://doi.org/10.5281/zenodo.21764607).

## Integridad

```bash
python3 scripts/verify_chain.py   # código de salida = número de discrepancias de hash
```

Sello publicado: ejecución `20260825T042253Z`, raíz `53ffd351b13d5203…`, cabeza de la cadena `5c84bcfebad69c49…`; 68 archivos en 10
etapas, cada etapa plegada en la siguiente, de modo que un solo byte alterado en cualquier punto mueve la cabeza. El
mecanismo está en [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). El sello no cubre los README, el arte de `assets/` ni
`tests_readme/`; esos los comprueba la prueba que lee los datos sellados, y el CI la ejecuta.

## Estructura

```text
docs/paper/              paper-final-en.{pdf,docx}, el artículo tal como se publicó
docs/audit-receipts.md   permalinks y commits fijados de los 8 sistemas auditados
code/                    arnés (embedders, disparador, estadísticos de permutación), analizadores, calibrate.py
scripts/                 cadena de procedencia (construir, verificar), higienizador, especificación de esquema, figuras
analysis/                análisis posterior a los datos: especificaciones verbatim, scripts adaptados, resultados sellados
tests/                   37 pruebas: arnés, cifras publicadas, fijaciones de la calibración (selladas)
tests_readme/            la prueba que fija las cifras y el arte del README (fuera del sello)
assets/brand/            banner, tarjetas y gráfico en cinco idiomas, dibujados por make_brand.py
assets/demo/             grabaciones de terminal (fuera del sello: imprimen el sello)
data/PREREGISTRATION.md  prerregistro, sellada antes de cualquier etapa de datos
data/AMENDMENT-*.md      enmiendas posteriores a los datos: sustituyen, nunca editan
data/frozen/             los corpus y los derivados higienizados de la instancia
output/                  puntuaciones, calibración y las 3 figuras publicadas
runs/<id>/               manifest.json (raíz, cabeza de la cadena, pip freeze, hashes de origen)
LICENSES/                Apache-2.0 (código), CC BY 4.0 (artículo, figuras), aviso de la evidencia congelada
```

## Contribuir, seguridad, licencia

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) (informe las
vulnerabilidades en privado); las traducciones de los archivos de la comunidad están en
[`docs/community/`](docs/community/). Código bajo [Apache-2.0](LICENSES/Apache-2.0.txt); texto y figuras del artículo
bajo [CC BY 4.0](LICENSES/CC-BY-4.0.txt); evidencia congelada generada por modelo bajo
[aviso propio](LICENSES/FROZEN-EVIDENCE.md), nunca bajo la licencia CC BY. La marca del laboratorio queda fuera de esas
licencias; véase el [`NOTICE`](NOTICE).

## Autoría

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory, Codex Hash Ltda., Brasil.

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39.svg)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-blue.svg)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-green.svg)](http://lattes.cnpq.br/6905246706890561)

## Cómo citar

Cite el DOI del proyecto en Zenodo, [`10.5281/zenodo.22112679`](https://doi.org/10.5281/zenodo.22112679): el DOI-concepto
(de todas las versiones), que siempre resuelve a la versión más reciente.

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

Metadatos legibles por máquina: [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json),
[`.zenodo.json`](.zenodo.json).

## Referencias ancla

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
