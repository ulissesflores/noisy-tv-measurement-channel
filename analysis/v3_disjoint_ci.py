#!/usr/bin/env python3
# Repo-shipped copy of the internal lab analysis (B14 re-seal, 2026-08-13).
# Identical numerics; only paths were adapted. Default output goes to
# analysis/replicated/ (NEVER over the sealed JSONs); pass --publish to
# regenerate the sealed copies deliberately at a re-seal.
"""v3 — recomputa os ICs da CP1 (piso) e da CP5 (taxa de falso-disparo) com pares
DISJUNTOS, fechando o bloqueador B8 do Gate B (2026-08-10).

Defeito corrigido: `sweeps.py:51` e `calibrate.py:75` formam pares consecutivos
(i, i+1), logo cada geracao entra em DOIS pares -> 1-dependencia. O Clopper-Pearson
das taxas nao tem sua suposicao, e o bootstrap do piso (`b7_ci.py:31-33`) reamostra
unidades que nao sao independentes. Os ICs `[2,180; 2,243]` e `[0,549; 0,604]` da
MANCHETE vem desse bootstrap -- por isso o recorte disjunto e obrigatorio, nao opcional.

Recorte PRIMARIO: pares (0,1), (2,3), ... -> 150 pares, cada geracao em no maximo um.
E o mesmo recorte que a adjudicacao por codigo de 2026-08-10 ja publicou
(`gateB_verify_achados.py:102`), fixado ANTES desta reescrita.
Recorte de CONTROLE: pares (1,2), (3,4), ... -> 149 pares. Existe para que "escolhemos
o recorte que deu melhor" seja falsificavel: as duas particoes sao igualmente validas e
as duas sao publicadas.

Limite que o recorte NAO remove (declarado, nao estimado): todos os pares compartilham
o mesmo acervo V, logo o bootstrap e condicional ao acervo -- o mensurando e "o piso
deste acervo neste encoder", nunca "o piso do encoder".

Saida via OUT (replicated/ por default; --publish regenera o JSON selado num re-selo).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE if "--publish" in sys.argv else HERE / "replicated"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(REPO / "code"))
from corpus_io import build_instruments, read_frozen_jsonl   # noqa: E402
from trigger import coverage, one_day_decay_spread, importance_step  # noqa: E402

BOOT, SEED, THETA, TOPK = 4000, 20260803, 0.10, 4
INSTRUMENTS = ("hash:32", "onnx:384", "hash:384")


# --------------------------------------------------------- Clopper-Pearson (sem scipy)
def _betacf(a, b, x, itmax=400, eps=3e-16):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 / ((1.0 + aa * d) or 1e-300)
        c = 1.0 + aa / (c if abs(c) > 1e-300 else 1e-300)
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 / ((1.0 + aa * d) or 1e-300)
        c = 1.0 + aa / (c if abs(c) > 1e-300 else 1e-300)
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lb + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def beta_ppf(p, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if betainc(a, b, mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def clopper_pearson(k, n, alpha=0.05):
    """IC de duas Betas: a ponta superior e Beta(k+1, n-k), NAO Beta(k, n-k+1) (errata E1)."""
    lo = 0.0 if k == 0 else beta_ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta_ppf(1 - alpha / 2, k + 1, n - k)
    return lo, hi


def boot_ci(per_pair, seed=SEED, reps=BOOT):
    """IC95 percentil do RMS, reamostrando as unidades de pareamento."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(per_pair), size=(reps, len(per_pair)))
    boot = np.sqrt(per_pair[idx].mean(axis=1))
    lo, hi = (float(x) for x in np.percentile(boot, [2.5, 97.5]))
    return lo, hi


# ------------------------------------------------------------------------------ dados
decay, imp = one_day_decay_spread(0.0), importance_step()
_, e1 = read_frozen_jsonl(REPO / "data/frozen/corpus_e1.jsonl")
_, vault = read_frozen_jsonl(REPO / "data/frozen/corpus_e4_vault.jsonl")
roster = build_instruments(require_onnx=True)

# As tres particoes de pares, por indice do par consecutivo i -> (i, i+1).
CUTS = {"consecutivos": lambda n: list(range(n)),          # 299 — o publicado (defeituoso)
        "disjuntos": lambda n: list(range(0, n, 2)),       # 150 — primario
        "disjuntos_impar": lambda n: list(range(1, n, 2))}  # 149 — controle

out = {"decay": decay, "importance": imp, "theta": THETA, "topk": TOPK,
       "boot_reps": BOOT, "seed": SEED, "n_generations": len(e1), "n_vault": len(vault),
       "floors": {}, "rates": {}}

print(f"decay(1 dia) = {decay:.10f}   importancia(1 ponto) = {imp:.4f}")
print(f"E1 = {len(e1)} geracoes   vault = {len(vault)} memorias\n")

for key in INSTRUMENTS:
    emb = roster[key]
    E = np.array([emb.embed(r["text"]) for r in e1])
    V = np.array([emb.embed(r["text"]) for r in vault])
    D = E[1:] - E[:-1]                                  # 299 deslocamentos consecutivos
    per_pair_all = ((D @ V.T) ** 2).mean(axis=1)        # media sobre memorias, por par
    cov = np.array([coverage(list(q), [list(v) for v in V], TOPK) for q in E])
    dcov_all = np.abs(cov[1:] - cov[:-1])               # 299 |Delta coverage|

    out["floors"][key] = {}
    out["rates"][key] = {}
    for cut, take in CUTS.items():
        sel = take(len(per_pair_all))
        pp = per_pair_all[sel]
        point = float(np.sqrt(pp.mean()))
        lo, hi = boot_ci(pp)
        out["floors"][key][cut] = {
            "point": point, "ci95": [lo, hi], "n_pairs": len(sel),
            "per_decay": [point / decay, lo / decay, hi / decay],
            "per_importance": [point / imp, lo / imp, hi / imp]}

        d = dcov_all[sel]
        k, n = int((d >= THETA).sum()), len(d)
        rlo, rhi = clopper_pearson(k, n)
        out["rates"][key][cut] = {"k": k, "n": n, "rate": k / n, "ci95": [rlo, rhi]}

        print(f"{key:<9} {cut:<16} piso {point:.4f} [{lo:.4f}; {hi:.4f}]  "
              f"= {point / decay:.3f}x decay [{lo / decay:.3f}; {hi / decay:.3f}]  "
              f"({point / imp:.3f}x imp)   |   theta=0,10 -> {k:>3}/{n} = "
              f"{k / n * 100:5.1f}%  [{rlo * 100:4.1f}%; {rhi * 100:4.1f}%]")
    print()

# ------------------------------------------------------------------------------- KATs
# O recorte so pode ser creditado por mudar o IC se o caminho de codigo reproduzir,
# byte a byte na 4a casa, os numeros que a v2 publicou pelo recorte consecutivo.
kats = {}


def kat(label, got, want, tol):
    ok = abs(got - want) <= tol
    kats[label] = {"got": got, "want": want, "tol": tol, "ok": ok}
    print(f"[{'KAT ok' if ok else 'KAT FALHOU':^12}] {label:<52} "
          f"medido={got:.4f} publicado={want:.4f}")
    return ok


print("=" * 100)
print("KAT — o recorte consecutivo reproduz o que a v2 publicou (b7_ci.json / calibration.json)")
print("=" * 100)
c = out["floors"]["hash:32"]["consecutivos"]
kat("CP1 hash:32 piso (v2: 0,2507)", c["point"], 0.2507, 5e-5)
kat("CP1 hash:32 IC inferior (v2: 0,2471)", c["ci95"][0], 0.2471, 5e-5)
kat("CP1 hash:32 IC superior (v2: 0,2542)", c["ci95"][1], 0.2542, 5e-5)
o = out["floors"]["onnx:384"]["consecutivos"]
kat("CP1 onnx:384 piso (v2: 0,0653)", o["point"], 0.0653, 5e-5)
kat("CP1 hash:384 piso (v2: 0,0723)", out["floors"]["hash:384"]["consecutivos"]["point"],
    0.0723, 5e-5)
for key, k_want in (("hash:32", 35), ("onnx:384", 17), ("hash:384", 0)):
    kat(f"CP5 {key} eventos consecutivos (v2: {k_want}/299)",
        float(out["rates"][key]["consecutivos"]["k"]), float(k_want), 0.0)
for key, k_want in (("hash:32", 23), ("onnx:384", 9), ("hash:384", 0)):
    kat(f"CP5 {key} eventos disjuntos (adjudicacao 2026-08-10: {k_want}/150)",
        float(out["rates"][key]["disjuntos"]["k"]), float(k_want), 0.0)

out["kats"] = kats
out["kats_all_ok"] = all(v["ok"] for v in kats.values())

# --------------------------------------------------- o que muda na manchete, explicito
print("\n" + "=" * 100)
print("EFEITO DO RECORTE NA MANCHETE (CP1) E NA CP5 — publicar estes, nao os consecutivos")
print("=" * 100)
for key in INSTRUMENTS:
    f_c, f_d = out["floors"][key]["consecutivos"], out["floors"][key]["disjuntos"]
    fi = out["floors"][key]["disjuntos_impar"]
    larg_c = f_c["ci95"][1] - f_c["ci95"][0]
    larg_d = f_d["ci95"][1] - f_d["ci95"][0]
    print(f"  {key:<9} piso consec {f_c['point']:.4f} -> disj {f_d['point']:.4f} "
          f"(impar {fi['point']:.4f})   IC alarga {larg_d / larg_c:.2f}x "
          f"(sqrt(299/150) = {math.sqrt(299 / 150):.2f})")
    print(f"  {'':<9} x decay: {f_c['per_decay'][0]:.3f} "
          f"[{f_c['per_decay'][1]:.3f}; {f_c['per_decay'][2]:.3f}] -> "
          f"{f_d['per_decay'][0]:.3f} [{f_d['per_decay'][1]:.3f}; {f_d['per_decay'][2]:.3f}]"
          f"   x imp: {f_d['per_importance'][0]:.3f} "
          f"[{f_d['per_importance'][1]:.3f}; {f_d['per_importance'][2]:.3f}]")
    r_c, r_d = out["rates"][key]["consecutivos"], out["rates"][key]["disjuntos"]
    ri = out["rates"][key]["disjuntos_impar"]
    print(f"  {'':<9} taxa: {r_c['rate'] * 100:.1f}% [{r_c['ci95'][0] * 100:.1f}; "
          f"{r_c['ci95'][1] * 100:.1f}] -> {r_d['rate'] * 100:.1f}% "
          f"[{r_d['ci95'][0] * 100:.1f}; {r_d['ci95'][1] * 100:.1f}]"
          f"   (controle impar {ri['rate'] * 100:.1f}% "
          f"[{ri['ci95'][0] * 100:.1f}; {ri['ci95'][1] * 100:.1f}])")

# ------------------------------------------------- REGRA DE REPORTE (uma so, uniforme)
# Ha DUAS particoes disjuntas igualmente validas e elas discordam (ver CP5/hash:32).
# Escolher a que der o numero melhor seria number-shopping. Regra unica, aplicada aos
# dois estimandos:
#   ponto     = sobre os 299 pares (usa todos os dados; a esperanca e a mesma sob
#               trocabilidade das geracoes -- o defeito dos consecutivos e a LARGURA,
#               nao o centro);
#   incerteza = ENVELOPE dos ICs das duas particoes disjuntas (cada uma i.i.d. por
#               construcao, cada uma com metade dos dados).
print("\n" + "=" * 100)
print("REGRA DE REPORTE — ponto sobre 299 pares, incerteza = envelope dos DOIS recortes")
print("=" * 100)
for key in INSTRUMENTS:
    for family in ("floors", "rates"):
        d, i = out[family][key]["disjuntos"], out[family][key]["disjuntos_impar"]
        env = [min(d["ci95"][0], i["ci95"][0]), max(d["ci95"][1], i["ci95"][1])]
        out[family][key]["publicar"] = {
            "point": out[family][key]["consecutivos"]["point" if family == "floors"
                                                      else "rate"],
            "ci95_envelope": env,
            "discordancia_entre_recortes": abs(
                (d["point"] if family == "floors" else d["rate"])
                - (i["point"] if family == "floors" else i["rate"])),
        }
    f = out["floors"][key]["publicar"]
    r = out["rates"][key]["publicar"]
    f["per_decay"] = [f["point"] / decay, f["ci95_envelope"][0] / decay,
                      f["ci95_envelope"][1] / decay]
    f["per_importance"] = [f["point"] / imp, f["ci95_envelope"][0] / imp,
                           f["ci95_envelope"][1] / imp]
    print(f"  CP1 {key:<9} piso {f['point']:.4f} "
          f"[{f['ci95_envelope'][0]:.4f}; {f['ci95_envelope'][1]:.4f}]  = "
          f"{f['per_decay'][0]:.3f}x decay [{f['per_decay'][1]:.3f}; {f['per_decay'][2]:.3f}]"
          f"  = {f['per_importance'][0]:.3f}x imp "
          f"[{f['per_importance'][1]:.3f}; {f['per_importance'][2]:.3f}]")
    print(f"  CP5 {key:<9} taxa {r['point'] * 100:.1f}% "
          f"[{r['ci95_envelope'][0] * 100:.1f}%; {r['ci95_envelope'][1] * 100:.1f}%]"
          f"   discordancia entre recortes: "
          f"{r['discordancia_entre_recortes'] * 100:.1f} pontos percentuais")

# Cota livre de suposicao para a CP5: cada geracao entra em no maximo 2 pares
# consecutivos, logo k eventos exigem >= ceil(k/2) geracoes distintas envolvidas.
for key in INSTRUMENTS:
    k = out["rates"][key]["consecutivos"]["k"]
    out["rates"][key]["min_geracoes_envolvidas"] = {
        "n": math.ceil(k / 2), "de": len(e1), "frac": math.ceil(k / 2) / len(e1)}
print("\nCota livre de suposicao (nao depende de recorte nem de i.i.d.):")
for key in INSTRUMENTS:
    m = out["rates"][key]["min_geracoes_envolvidas"]
    print(f"  {key:<9} >= {m['n']:>2} das {m['de']} geracoes participam de um disparo "
          f"({m['frac'] * 100:.1f}%)")

# O sinal que decide se a CP1/CP5 sobrevivem ao recorte.
surv = {
    "cp1_hash32_ic_acima_de_1x_decay":
        out["floors"]["hash:32"]["disjuntos"]["per_decay"][1] > 1.0,
    "cp1_onnx384_ic_abaixo_de_1x_decay":
        out["floors"]["onnx:384"]["disjuntos"]["per_decay"][2] < 1.0,
    "cp5_hash32_exclui_zero": out["rates"]["hash:32"]["disjuntos"]["ci95"][0] > 0,
    "cp5_onnx384_exclui_zero": out["rates"]["onnx:384"]["disjuntos"]["ci95"][0] > 0,
    "cp5_hash384_controle_zero_eventos": out["rates"]["hash:384"]["disjuntos"]["k"] == 0,
    # NAO chamar isto de "concordancia": os recortes DISCORDAM em 7,3 pontos no
    # hash:32. O que se testa aqui e so que a outra particao TAMBEM exclui o zero.
    "recorte_impar_tambem_exclui_zero_cp5_hash32":
        out["rates"]["hash:32"]["disjuntos_impar"]["ci95"][0] > 0,
    "recorte_impar_tambem_exclui_zero_cp5_onnx384":
        out["rates"]["onnx:384"]["disjuntos_impar"]["ci95"][0] > 0,
}
out["sobrevivencia"] = surv
# Rerrotulada no re-run B14 (GATE-B2-LAUDO-EIXO4:20; GATE-B-RODADA3 §4): "ponto dentro do
# envelope" e IDENTIDADE ARITMETICA, nao teste — cada IC contem o proprio ponto (k_299 =
# k_par + k_impar; piso_299 e media ponderada das particoes) e o envelope e a uniao dos
# dois, logo o booleano nao pode falhar. Sai do gate de sobrevivencia; fica como registro.
out["identidade_aritmetica"] = {
    "ponto_dentro_do_envelope_em_toda_linha_publicada": all(
        out[fam][key]["publicar"]["ci95_envelope"][0]
        <= out[fam][key]["publicar"]["point"]
        <= out[fam][key]["publicar"]["ci95_envelope"][1]
        for fam in ("floors", "rates") for key in INSTRUMENTS),
    "nota": "identidade aritmetica exibida como registro, NUNCA como sinal de validacao "
            "(era booleano tautologico dentro de 'sobrevivencia' ate o re-run B14)",
}
print("\nSobrevivencia sob o recorte disjunto:")
for k, v in surv.items():
    print(f"  [{'OK' if v else 'FALHOU':^6}] {k}")
print(f"  [ ID.  ] ponto_dentro_do_envelope (identidade aritmetica, fora do gate): "
      f"{out['identidade_aritmetica']['ponto_dentro_do_envelope_em_toda_linha_publicada']}")

# ------------------------------------------- KAT de cobertura do ENVELOPE DO PISO (B14)
# O KAT de cobertura pre-existente (gateB2_verify) cobre o envelope de TAXAS (Clopper-
# Pearson); o envelope do PISO usa bootstrap PERCENTIL do RMS e nunca teve cobertura
# medida (GATE-B-RODADA3-VALIDACAO §4). Simulacao com verdade conhecida: em cada
# mecanismo o RMS populacional e conhecido; sorteiam-se duas particoes disjuntas
# independentes (n=150 e n=149, o desenho real), o IC95 percentil de cada uma e o
# envelope = uniao; cobertura = fracao de simulacoes em que a verdade cai no envelope.
# Limiar fixado ANTES de rodar: >=0,95 (uniao de dois IC95 independentes; a falha de um
# IC individual nao reprova — o que se publica e o envelope). Seed PROPRIA (20260813):
# nada aqui consome a sequencia do bootstrap dos dados reais acima.
KAT_SIMS, KAT_BOOT, KAT_SEED, KAT_GATE = 400, 2000, 20260813, 0.95
kat_rng = np.random.default_rng(KAT_SEED)


def _boot_ci_rms(sample, rng, reps=KAT_BOOT):
    idx = rng.integers(0, len(sample), size=(reps, len(sample)))
    boot = np.sqrt(sample[idx].mean(axis=1))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(lo), float(hi)


def _kat_mecanismo(nome, draw, true_rms):
    """draw(rng, n) -> n valores per-pair (quadrados ja mediados sobre memorias)."""
    cobre_env = cobre_a = 0
    for _ in range(KAT_SIMS):
        a, b = draw(kat_rng, 150), draw(kat_rng, 149)
        lo_a, hi_a = _boot_ci_rms(a, kat_rng)
        lo_b, hi_b = _boot_ci_rms(b, kat_rng)
        env = (min(lo_a, lo_b), max(hi_a, hi_b))
        cobre_env += env[0] <= true_rms <= env[1]
        cobre_a += lo_a <= true_rms <= hi_a
    row = {"mecanismo": nome, "sims": KAT_SIMS, "boot_reps": KAT_BOOT,
           "true_rms": float(true_rms),
           "cobertura_envelope": cobre_env / KAT_SIMS,
           "cobertura_ic_unico_referencia": cobre_a / KAT_SIMS,
           "ok": cobre_env / KAT_SIMS >= KAT_GATE}
    print(f"  [{'KAT ok' if row['ok'] else 'KAT FALHOU':^12}] envelope do PISO — "
          f"{nome:<22} cobertura={row['cobertura_envelope']:.4f} "
          f"(IC unico {row['cobertura_ic_unico_referencia']:.4f}; gate >={KAT_GATE})")
    return row


print("\n" + "=" * 100)
print(f"KAT — cobertura do envelope do PISO (bootstrap percentil; {KAT_SIMS} sims x "
      f"2 particoes, seed {KAT_SEED})")
print("=" * 100)
kat_piso = []
# (1)-(2) F EMPIRICA real: reamostra os per-pair selados de cada instrumento; a verdade
# e o RMS populacional da propria distribuicao empirica.
for key in ("hash:32", "onnx:384"):
    emb = roster[key]
    E = np.array([emb.embed(r["text"]) for r in e1])
    V = np.array([emb.embed(r["text"]) for r in vault])
    pp = (((E[1:] - E[:-1]) @ V.T) ** 2).mean(axis=1)
    kat_piso.append(_kat_mecanismo(
        f"empirica {key}", lambda rng, n, pp=pp: pp[rng.integers(0, len(pp), n)],
        math.sqrt(float(pp.mean()))))
# (3) gamma assimetrica (momentos na escala do onnx) — verdade analitica E[z]=shape*scale
shape, scale = 2.0, 3e-3
kat_piso.append(_kat_mecanismo(
    "gamma(2, 3e-3)", lambda rng, n: rng.gamma(shape, scale, n),
    math.sqrt(shape * scale)))
# (4) lognormal de cauda pesada — verdade analitica E[z]=exp(mu+sigma^2/2)
mu_ln, sd_ln = math.log(5e-2), 1.0
kat_piso.append(_kat_mecanismo(
    "lognormal(sigma=1)", lambda rng, n: rng.lognormal(mu_ln, sd_ln, n),
    math.sqrt(math.exp(mu_ln + sd_ln ** 2 / 2.0))))
out["kat_cobertura_envelope_piso"] = {
    "seed": KAT_SEED, "gate_minimo": KAT_GATE, "mecanismos": kat_piso,
    "all_ok": all(r["ok"] for r in kat_piso)}

(OUT / "v3_disjoint_ci.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"\n[out] {OUT / 'v3_disjoint_ci.json'}")
ok = (out["kats_all_ok"] and all(surv.values())
      and out["kat_cobertura_envelope_piso"]["all_ok"])
print(f"KATs: {'TODOS VERDES' if ok else 'HA FALHA — NAO PUBLICAR'}")
sys.exit(0 if ok else 1)
