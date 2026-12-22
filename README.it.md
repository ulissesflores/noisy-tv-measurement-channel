<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-it-dark.svg">
  <img alt="noisy-tv-measurement-channel: Il solo ricampionamento sposta il punteggio di recupero di un embedder hash (d = 32) di 2,211× un giorno di decadimento di recenza." src="assets/brand/banner-it-light.svg" width="100%">
</picture>

**Rumore di strumento non messo a budget nella strumentazione della motivazione intrinseca degli agenti LLM: il problema della noisy TV, un passo prima della ricompensa.**

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Italiano** · [עברית](README.he.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22112679.svg)](https://doi.org/10.5281/zenodo.22112679)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-37_passing-brightgreen.svg)](tests/)
[![Reproducible](https://img.shields.io/badge/provenance-SHA--256%20chain-success.svg)](REPRODUCIBILITY.md)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18556/badge)](https://www.bestpractices.dev/projects/18556)

</div>

> [!IMPORTANT]
> **Risultato.** Un embedder, una metrica di spostamento e una temperatura di campionamento formano uno *strumento*, e
> questo strumento ha un rumore di fondo. Sotto uno stimolo identico, l'embedder a feature hashing con *d* = 32 (la
> configurazione di un agente in produzione) sposta il termine di punteggio del recupero di **0,2507 RMS**:
> **2,211×** un giorno di decadimento di recenza e **2,507×** un punto di importanza. Una soglia di novità
> nuda, numericamente pari a un punto di importanza (θ = 0,10), scatta per solo ricampionamento nel **15,3% e
> 8,1%** delle coppie di due partizioni disgiunte (parità *p* = 0,028), e perfino un encoder semantico ben
> dimensionato spende **0,576** di un giorno di decadimento soltanto in ricampionamento. In un campione di convenienza di
> 8 basi di codice pubbliche di memoria per agenti, nessuna esprime il proprio gate in unità del rumore di fondo del
> proprio strumento (un «nessuna» limitato a una ricerca con quattro termini).

> [!WARNING]
> **Ambito.** Un archivio di 60 note, uno stimolo, una macchina. Il misurando è stato fissato in un emendamento
> successivo ai dati e datato; perciò questi numeri sono esplorativi, non preregistrati.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-it-dark.svg">
  <img alt="2,211× un giorno di decadimento di recenza: rumore di fondo da ricampionamento del punteggio (hash, d=32); 15,3% / 8,1% delle coppie raggiungono la soglia di 0,10 per solo ricampionamento (partizioni disgiunte: 23/150, 12/149); 0,576 di un giorno di decadimento spesi per solo ricampionamento da un encoder semantico ben dimensionato (ONNX, d = 384); 0/8 sistemi di memoria verificati esprimono il gate in unità del rumore di fondo del proprio strumento" src="assets/brand/cards-it-light.svg" width="100%">
</picture>

Pacchetto di replicazione dell'articolo *The Noisy TV in the Measurement Channel: Unbudgeted Instrument Noise in the
Intrinsic-Motivation Instrumentation of LLM Agents* (Codex Hash Research Laboratory). L'articolo esiste solo in inglese
e qui è disponibile in [PDF](docs/paper/paper-final-en.pdf) e [DOCX](docs/paper/paper-final-en.docx); non c'è
un'edizione in italiano.

## Contributi del lavoro

1. **Un inquadramento concettuale, un nome e un protocollo mutuato da altre discipline.** Cattura di rumore nel canale di *misura*, prima che esista
   qualsiasi ricompensa: un agente LLM calcola la novità con un embedder di frasi su testo campionato con temperatura, e
   questo strumento può far scattare il trigger da solo. Il protocollo è il nullo di ripetizione (fissare lo stimolo,
   far variare solo lo strumento, pubblicare il rumore di fondo, esprimere ogni soglia nelle sue unità), importato dalla
   metrologia, dai limiti di rilevabilità della chimica analitica e dall'indice di cambiamento affidabile; nulla di
   tutto ciò è inventato qui.
2. **Una dimostrazione sigillata in sala pulita e un audit.** Corpus, codice, preregistrazione, punteggi e figure sono
   concatenati per hash in un ordine fisso, con un emendamento successivo ai dati dichiarato e datato invece che
   assorbito. Otto sistemi pubblici di memoria per agenti sono stati letti a commit fissati per il gate che governa che cosa viene scritto, che cosa viene recuperato e su che cosa riflette l'agente (sei con una costante fissa nel codice; due, Letta e Voyager, senza alcuna soglia di similarità); i permalink sono in [`docs/audit-receipts.md`](docs/audit-receipts.md).
3. **Uno strumento di calibrazione.** [`code/calibrate.py`](code/calibrate.py) riceve un embedder, un archivio e un corpus di generazioni ripetute di uno stimolo ed emette il rumore di fondo e il rumore di fondo in unità di segnale; con `--trigger-threshold` emette anche la soglia in unità di rumore di fondo. È uscito sigillato, con i
   suoi cinque difetti noti pubblicati come coda di correzioni e poi corretti nel risigillo datato del 2026-08-13.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-it-dark.svg">
  <img alt="Rumore di fondo del termine di punteggio di recupero con solo ricampionamento, in giorni di decadimento di recenza: Un giorno di decadimento di recenza (riferimento) 1,000; Embedder hash, d = 32 (in produzione) 2,211; Embedder hash, d = 384 (controllo) 0,638; Encoder semantico (ONNX), d = 384 0,576" src="assets/brand/chart-it-light.svg" width="100%">
</picture>

## Guardalo all'opera

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="Registrazione del terminale: python3 scripts/verify_chain.py stampa CHAIN INTACT; poi python3 run_all.py esegue i test, ridisegna le figure e verifica di nuovo la catena" src="assets/demo/verify-light.gif" width="760">
</picture>
</p>

## In breve

| | |
|---|---|
| Stimolo | un prompt fisso, 300 generazioni, temperatura 0,8, motore `deepseek/deepseek-v4-flash-0731` con il provider fissato; generato una volta e congelato |
| Archivio | 60 note; 299 coppie consecutive, oppure 150 e 149 nelle due partizioni disgiunte |
| Strumenti | feature hashing con *d* = 32 (la configurazione in produzione), feature hashing con *d* = 384 (controllo dimensionale), l'encoder di frasi ONNX `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` con *d* = 384 |
| Segnali | un giorno di decadimento di recenza = 0,1133; un punto di importanza = 0,100; soglia θ = 0,10 |
| Sigillo | esecuzione `20260825T042253Z`, 68 file in 10 stadi |
| Test | 37 (pytest); `run_all.py` ne esegue 19 |
| Dipendenze | Percorso 1: libreria standard e matplotlib; percorso 2: numpy, onnxruntime, tokenizers e il download di un modello da 470 MB |

## Avvio rapido

```bash
git clone https://github.com/ulissesflores/noisy-tv-measurement-channel.git
cd noisy-tv-measurement-channel
python3 -m pip install -r requirements.txt   # Percorso 1: solo matplotlib
set -o pipefail
python3 run_all.py 2>&1 | grep -E 'INTACT|passed|written'
```

Output atteso:

```text
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
14 harness tests passed
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
5 reproducibility-guard tests passed
[figures] 3 written to output/figures-replicated/
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
All replication steps passed (chain verified before AND after).
```

`run_all.py` scrive solo in destinazioni che i test sigillati dichiarano e affermano disgiunte da ogni glob sigillato
(`output/figures-replicated/` nel percorso 1; il percorso pesante e gli script di analisi aggiungono
`output/rederived/`, `models/` e `analysis/replicated/`); così una replicazione non si confonde mai con una
manomissione. Esegue 19 dei 37 test; per eseguirli tutti: `python3 -m pip install pytest && python3 -m
pytest tests`. Il percorso pesante (`python3 run_all.py --with-rederive`) è descritto in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Risultati

| Strumento | Rumore di fondo del termine di punteggio (RMS) | In giorni di decadimento | In punti di importanza | Frequenza di scatto di θ = 0,10 sul nullo di ripetizione |
|---|---:|---:|---:|---|
| feature hashing, *d* = 32 (la configurazione in produzione) | 0,2507 | 2,211 | 2,507 | **15,3% e 8,1%**: le due partizioni disgiunte (23/150 e 12/149), la presentazione principale perché il test di parità respinge la scambiabilità (*p* = 0,028); aggregato 11,7% su coppie consecutive (35/299) |
| encoder semantico ONNX, *d* = 384 | 0,0653 | 0,576 | 0,653 | **5,7%** (17/299; parità *p* = 0,889, quindi il test non trova differenze tra le due partizioni) |
| feature hashing, *d* = 384 (controllo dimensionale) | 0,0723 | 0,638 | 0,723 | **0%** (0/299) |

Ogni cifra di questa tabella, delle immagini e del Risultato è letta da [`output/calibration.json`](output/calibration.json)
e da [`analysis/v3_disjoint_ci.json`](analysis/v3_disjoint_ci.json) tramite
[`assets/brand/make_brand.py`](assets/brand/make_brand.py) ed è bloccata da
[`tests_readme/test_brand_numbers.py`](tests_readme/test_brand_numbers.py). I due valori *p* di parità sono
l'eccezione: nessuno script di questo repository li calcola; li stampa l'articolo sigillato (Sezione 7.1), e il test li
legge dal DOCX. La mappa affermazione-file dell'analisi successiva ai dati è [`analysis/README.md`](analysis/README.md). La soglia θ = 0,10 e il verdetto 0/8 dell'audit sono costanti dichiarate, non calcolate.

Le due misure differiscono: le colonne del rumore di fondo sono la variazione RMS di un coseno interrogazione-nota; la colonna di scatto è la frequenza con cui la variazione della *copertura top-4* (media delle quattro similarità maggiori, limitata a [0; 1]) raggiunge θ. Per il feature hashing a *d* = 32 questa copertura ha un proprio rumore di fondo di 0,0647 RMS, per cui θ = 0,10 equivale a 1,545 volte il rumore di fondo della copertura, non a 0,399 volte quello del punteggio.

## Che cosa si afferma e che cosa no

**Affermato.** In questo archivio, con questi strumenti, sotto questo protocollo: il rumore di fondo da ricampionamento del termine di punteggio è misurabile, prevedibile analiticamente in ‖δ‖/√*d* quando l'encoder è isotropo (misurato/previsto 0,997 e 1,001 nei due strumenti di hash; il rumore di fondo dell'encoder semantico è 1,82× la previsione isotropa) e maggiore dei segnali con cui è confrontato a
*d* = 32; una soglia nuda pari a un punto di importanza scatta per solo ricampionamento con una frequenza incompatibile
con zero; le graduatorie dei trigger mostrano, tra gli strumenti, solo correlazioni di rango piccole e non significative (ρ di Spearman da −0,18 a
0,14, *p* di permutazione ≥ 0,26); e nessuno degli 8 sistemi verificati esprime il proprio gate in
unità del rumore di fondo.

**Non affermato.** Che un agente in produzione sia *catturato* in anello chiuso: questa misura rende l'ipotesi
verificabile, non la dimostra. Nulla sull'anisotropia degli embedding, sull'hubness o sulla linea all-but-the-top è
nuovo qui; la Sezione 3 dell'articolo traccia questo confine riferimento per riferimento. Le cifre principali sono
calcolate sotto un **emendamento successivo ai dati** al misurando e sono esplorative, non preregistrate. L'audit è un
campione di convenienza, non un censimento; il suo «nessuno» è limitato a quattro termini di ricerca, e LangChain, LlamaIndex
e AutoGPT non sono stati esaminati. Una macchina, un embedder di produzione, una famiglia di encoder, un archivio
congelato: ogni intervallo è condizionato a quell'archivio.

**Congelato.** I corpus sono stati generati una volta, dal motore fissato nella riga di motore emendata della
preregistrazione, e si leggono come byte: ri-derivare non chiama nessuna API. Il testo grezzo generato dall'istanza
misurata non è mai pubblicato, solo derivati numerici con schema con contratto verificabile, con lo SHA-256 di ogni originale privato
fissato nel manifesto dell'esecuzione.

## L'istanza misurata

La domanda è nata da un sistema in funzione: una base di codice privata di agente autonomo il cui strumento di
recupero in produzione è un embedder a feature hashing con *d* = 32, e il cui codice sorgente registra un rumore di
coseno misurato di σ = 0,177 contro 0,108 per un giorno di decadimento e 0,100 per un punto di importanza.
Quell'istanza è **corroborazione, non l'ancora**: il banco di prova in sala pulita di questo repository misura 0,1795
per la stessa famiglia di strumento, senza accesso al codice privato. L'istanza contribuisce solo con derivati numerici
sanificati ([`data/frozen/instance-evidence/`](data/frozen/instance-evidence/), schema che ammette soltanto i campi autorizzati e rifiuta i dati in caso di errore di validazione in [`schema/dataset_schema.md`](schema/dataset_schema.md)), ciascuno approvato da ispezione umana prima del
sigillo. L'artefatto software pubblico precedente di quell'istanza è archiviato in
[10.5281/zenodo.21764607](https://doi.org/10.5281/zenodo.21764607).

## Integrità

```bash
python3 scripts/verify_chain.py   # codice di uscita = numero di discrepanze di hash
```

Sigillo pubblicato: esecuzione `20260825T042253Z`, radice `53ffd351b13d5203…`, testa della catena `5c84bcfebad69c49…`; 68 file in
10 stadi, ogni stadio ripiegato nel successivo, così un solo byte alterato in qualunque punto sposta la testa. Il
meccanismo è in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Il sigillo non copre i README, la grafica di `assets/` né
`tests_readme/`; questi sono verificati dal test che legge i dati sigillati, e la CI lo esegue.

## Struttura

```text
docs/paper/              paper-final-en.{pdf,docx}, l'articolo come pubblicato
docs/audit-receipts.md   permalink e commit fissati degli 8 sistemi verificati
code/                    banco di prova (embedder, trigger, statistiche di permutazione), analizzatori, calibrate.py
scripts/                 catena di provenienza (costruire, verificare), sanificatore, specifica di schema, figure
analysis/                analisi successiva ai dati: specifiche verbatim, script adattati, risultati sigillati
tests/                   37 test: banco di prova, cifre pubblicate, blocchi della calibrazione (sigillati)
tests_readme/            il test che blocca le cifre e la grafica del README (fuori dal sigillo)
assets/brand/            banner, schede e grafico in cinque lingue, disegnati da make_brand.py
assets/demo/             registrazioni del terminale (fuori dal sigillo: stampano il sigillo)
data/PREREGISTRATION.md  preregistrazione, sigillata prima di qualsiasi stadio di dati
data/AMENDMENT-*.md      emendamenti successivi ai dati: sostituiscono, non modificano mai
data/frozen/             i corpus e i derivati sanificati dell'istanza
output/                  punteggi, calibrazione e le 3 figure pubblicate
runs/<id>/               manifest.json (radice, testa della catena, pip freeze, hash di origine)
LICENSES/                Apache-2.0 (codice), CC BY 4.0 (articolo, figure), avviso sull'evidenza congelata
```

## Contribuire, sicurezza, licenza

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) (segnala le
vulnerabilità in privato); le traduzioni dei file della comunità sono in [`docs/community/`](docs/community/). Codice
sotto [Apache-2.0](LICENSES/Apache-2.0.txt); testo e figure dell'articolo sotto [CC BY 4.0](LICENSES/CC-BY-4.0.txt);
evidenza congelata generata da modello sotto [un avviso proprio](LICENSES/FROZEN-EVIDENCE.md), mai sotto la licenza CC BY. Il marchio del laboratorio è escluso da queste licenze; vedi il [`NOTICE`](NOTICE).

## Autore

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory, Codex Hash Ltda., Brasile.

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39.svg)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-blue.svg)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-green.svg)](http://lattes.cnpq.br/6905246706890561)

## Come citare

Cita il DOI del progetto su Zenodo, [`10.5281/zenodo.22112679`](https://doi.org/10.5281/zenodo.22112679): il DOI-concetto
(di tutte le versioni), che risolve sempre alla versione più recente.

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

Metadati leggibili da macchina: [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json),
[`.zenodo.json`](.zenodo.json).

## Riferimenti di ancoraggio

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
