#!/usr/bin/env python3
# Repo-shipped copy of the internal lab analysis (B14 re-seal, 2026-08-13).
# Identical numerics; only paths were adapted. Reads the SEALED b3/b13 JSONs
# next to it; default output goes to analysis/replicated/ (NEVER over the
# sealed JSONs); pass --publish to regenerate the sealed copy at a re-seal.
"""v3 — harmoniza as escalas de "fatia do excesso" (erratas E2, E3, E4 do Gate B).

O problema: as mesmas quantidades circulam em DUAS escalas (fator linear vs aniso^2 =
fator^2) e sob DUAS convencoes de referencia (recomputada apos o remedio vs congelada
na de antes), e a v2 justapos numeros de escalas diferentes na mesma frase. Num paper
cujo tema E armadilha de medicao, o numero publicado tem de sair ROTULADO de uma saida
de codigo -- nunca da aritmetica mental de quem redige.

Este script imprime a matriz inteira com rotulo por celula, reproduz os valores citados
nos laudos e ADJUDICA a divergencia interna do laudo do eixo 1 (:52), que cita
"referencia congelada" com dois pares de numeros diferentes (33,0-38,2% e 39,5-45,1%)
sem dizer que estao em escalas distintas.

Saida via OUT (replicated/ por default; --publish regenera o JSON selado num re-selo).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE if "--publish" in sys.argv else HERE / "replicated"
OUT.mkdir(exist_ok=True)
b3 = json.loads((HERE / "b3_results.json").read_text())
b13 = json.loads((HERE / "b13_results.json").read_text())

S = b3["instruments"]["onnx:384"]["iii_spectra"]
A2 = S["aniso2_measured"]                     # 3.3127 — aniso^2 medido
EXC = A2 - 1.0                                # excesso sobre a previsao isotropica
LAM = S["lam_M_top10"]
CON = S["contrib_top10"]
RAW_F = b13["raw"]["factor"]                  # 1.8201 — fator linear
RAW_AN = b13["raw"]["analytic"]               # referencia isotropica ANTES do remedio
D_NOM = 384

out = {"aniso2": A2, "excesso": EXC, "fator_raw": RAW_F, "analytic_raw": RAW_AN}
print(f"aniso^2 = {A2:.6f}   excesso = {EXC:.6f}   fator = {RAW_F:.6f} "
      f"(fator^2 = {RAW_F ** 2:.6f})\n")

# ------------------------------------------------------------------ DECOMPOSICAO
# Sob isotropia a contribuicao esperada da direcao i e o proprio lambda_i (porque
# aniso^2 = d*tr(P^T M P)/k tem valor 1 e tr(M) = 1). Logo:
#   fatia em escala aniso^2 = contrib / aniso^2
#   fatia em escala EXCESSO = (contrib - lambda) / (aniso^2 - 1)
print("=" * 92)
print("DECOMPOSICAO — a mesma medicao em duas escalas (rotular SEMPRE)")
print("=" * 92)
print(f"{'objeto':<22} {'contrib':>10} {'cota iso':>10} "
      f"{'% de aniso^2':>14} {'% do EXCESSO':>14}")
dec = {}
for label, contrib, lam in (("v1 (dir. dominante)", CON[0], LAM[0]),
                            ("top-10 direcoes", sum(CON), sum(LAM))):
    p_an, p_ex = contrib / A2, (contrib - lam) / EXC
    dec[label] = {"contrib": contrib, "cota_isotropica": lam,
                  "pct_escala_aniso2": p_an, "pct_escala_excesso": p_ex}
    print(f"{label:<22} {contrib:>10.5f} {lam:>10.5f} {p_an * 100:>13.1f}% "
          f"{p_ex * 100:>13.1f}%")
out["decomposicao"] = dec

# ------------------------------------------------------------------ INTERVENCAO
# Duas convencoes de referencia:
#   recomputada = fator publicado pelo B13 (o remedio encolhe TAMBEM a referencia)
#   congelada   = piso pos-remedio dividido pela referencia isotropica de ANTES
# Duas escalas: linear (fator) e quadratica (aniso^2 = fator^2).
# E a correcao E4 do denominador: apos projetar D direcoes fora, a dimensao e d-D.
print("\n" + "=" * 92)
print("INTERVENCAO — 2 escalas x 2 convencoes de referencia x correcao E4 do denominador")
print("=" * 92)
print(f"{'variante':<14} {'D':>2} {'fator':>9} {'fator d-D':>10} "
      f"{'%exc linear':>12} {'%exc lin d-D':>13} {'%exc aniso^2':>13} {'%exc an. d-D':>13}")
inter = {}
for key, D in (("abtt_D1", 1), ("abtt_D3", 3), ("standardized", 0)):
    f = b13[key]["factor"]
    scale = math.sqrt((D_NOM - D) / D_NOM) if D else 1.0
    f_dD = f * scale
    row = {
        "D": D, "fator": f, "fator_d_menos_D": f_dD,
        "pct_excesso_linear": (RAW_F - f) / (RAW_F - 1),
        "pct_excesso_linear_dD": (RAW_F - f_dD) / (RAW_F - 1),
        "pct_excesso_aniso2": (A2 - f ** 2) / EXC,
        "pct_excesso_aniso2_dD": (A2 - f_dD ** 2) / EXC,
        # referencia CONGELADA: o piso pos-remedio contra a referencia isotropica de antes
        "fator_ref_congelada": b13[key]["floor"] / RAW_AN,
    }
    row["pct_excesso_linear_congelada"] = (
        (RAW_F - row["fator_ref_congelada"]) / (RAW_F - 1))
    row["pct_excesso_aniso2_congelada"] = (
        (A2 - row["fator_ref_congelada"] ** 2) / EXC)
    inter[key] = row
    print(f"{key:<14} {D:>2} {f:>9.5f} {f_dD:>10.5f} "
          f"{row['pct_excesso_linear'] * 100:>11.1f}% "
          f"{row['pct_excesso_linear_dD'] * 100:>12.1f}% "
          f"{row['pct_excesso_aniso2'] * 100:>12.1f}% "
          f"{row['pct_excesso_aniso2_dD'] * 100:>12.1f}%")
out["intervencao"] = inter

print(f"\n{'variante':<14} {'fator (ref congelada)':>22} {'%exc linear':>12} {'%exc aniso^2':>13}")
for key, row in inter.items():
    print(f"{key:<14} {row['fator_ref_congelada']:>22.5f} "
          f"{row['pct_excesso_linear_congelada'] * 100:>11.1f}% "
          f"{row['pct_excesso_aniso2_congelada'] * 100:>12.1f}%")
print(f"\n  (a referencia isotropica encolhe com o remedio: analytic "
      f"{RAW_AN:.5f} -> {b13['abtt_D1']['analytic']:.5f} em D=1, "
      f"{b13['standardized']['analytic']:.5f} sob z-score)")

# ----------------------------------------------------- reproducao dos valores citados
print("\n" + "=" * 92)
print("REPRODUCAO dos valores que circulam nos laudos (cada um com sua escala)")
print("=" * 92)
checks, fails = [], 0


def chk(label, got, want, tol=0.0005):
    global fails
    ok = abs(got - want) <= tol
    fails += 0 if ok else 1
    checks.append({"label": label, "got": got, "want": want, "ok": ok})
    print(f"[{'ok' if ok else 'FALHA':^7}] {label:<62} {got * 100:6.1f}% "
          f"(citado {want * 100:.1f}%)")


chk("v1, escala aniso^2 (B3-DIAGNOSTICO:133 '54,2%')",
    dec["v1 (dir. dominante)"]["pct_escala_aniso2"], 0.542)
chk("v1, escala EXCESSO (laudo eixo1:52 '58,1%')",
    dec["v1 (dir. dominante)"]["pct_escala_excesso"], 0.581)
chk("top-10, escala aniso^2 (B3-DIAGNOSTICO:134 '83,8%')",
    dec["top-10 direcoes"]["pct_escala_aniso2"], 0.838)
chk("intervencao D=1, linear, ref recomputada (gateB_arith '19,9%')",
    inter["abtt_D1"]["pct_excesso_linear"], 0.199)
chk("intervencao z, linear, ref recomputada (gateB_arith '23,6%')",
    inter["standardized"]["pct_excesso_linear"], 0.236)
chk("intervencao D=1, linear d-D (E4, gateB_verify '20,2%')",
    inter["abtt_D1"]["pct_excesso_linear_dD"], 0.202)
chk("intervencao D=1, aniso^2, ref recomputada (E3 '24,6%')",
    inter["abtt_D1"]["pct_excesso_aniso2"], 0.246)
chk("intervencao z, aniso^2, ref recomputada (E3 '28,9%')",
    inter["standardized"]["pct_excesso_aniso2"], 0.289)
chk("intervencao D=1, linear, ref CONGELADA (laudo eixo1:52 '33,0%')",
    inter["abtt_D1"]["pct_excesso_linear_congelada"], 0.330)
chk("intervencao z, linear, ref CONGELADA (laudo eixo1:52 '38,2%')",
    inter["standardized"]["pct_excesso_linear_congelada"], 0.382)
chk("intervencao D=1, aniso^2, ref CONGELADA (laudo eixo1:52 '39,5%')",
    inter["abtt_D1"]["pct_excesso_aniso2_congelada"], 0.395)
chk("intervencao z, aniso^2, ref CONGELADA (laudo eixo1:52 '45,1%')",
    inter["standardized"]["pct_excesso_aniso2_congelada"], 0.451)

# -------------------------------------------------------------------- adjudicacao
print("\n" + "=" * 92)
print("ADJUDICACAO — a divergencia interna do laudo do eixo 1 (:52)")
print("=" * 92)
print("O laudo cita 'referencia congelada' com DOIS pares: 39,5-45,1% e 33,0-38,2%.")
print("Nao e contradicao: sao a MESMA intervencao em escalas diferentes --")
print("  33,0-38,2% = escala LINEAR (fator)      | 39,5-45,1% = escala ANISO^2")
print("A correcao minima do proprio laudo manda publicar a comparacao canonica em")
print("escala de EXCESSO/aniso^2 (58,1% vs 24,6-28,9%); logo o contrafactual que entra")
print("AO LADO dela e o de MESMA escala: 39,5-45,1%. Colar '33-38%' ali repetiria a")
print("errata E3 -- misturar escalas -- com numeros novos.")
out["adjudicacao_ref_congelada"] = {
    "escala_linear": [inter["abtt_D1"]["pct_excesso_linear_congelada"],
                      inter["standardized"]["pct_excesso_linear_congelada"]],
    "escala_aniso2": [inter["abtt_D1"]["pct_excesso_aniso2_congelada"],
                      inter["standardized"]["pct_excesso_aniso2_congelada"]],
    "publicar_ao_lado_de_58_1_vs_24_6_28_9": "escala_aniso2",
}

# ------------------------------------------------- o mecanismo NAO e dimensao efetiva
# Bloqueador A2: para um subespaco ALEATORIO de qualquer k, E[d*tr(P^T M P)/k] = tr(M) = 1.
# Logo dimensao efetiva baixa, sozinha, produz excesso ZERO. Prova numerica direta.
print("\n" + "=" * 92)
print("BLOQUEADOR A2 — 'o mecanismo e dimensao efetiva' e falso por aritmetica")
print("=" * 92)
import numpy as np  # noqa: E402
rng = np.random.default_rng(20260810)
lam = np.array(LAM + [(1.0 - sum(LAM)) / (D_NOM - len(LAM))] * (D_NOM - len(LAM)))
M = np.diag(lam)                       # M na sua base propria; tr(M) = 1
a2_rows = []
for k in (1, 5, 18, 50, 100):
    vals = []
    for _ in range(200):
        P = np.linalg.qr(rng.normal(size=(D_NOM, k)))[0]
        vals.append(D_NOM * float(np.trace(P.T @ M @ P)) / k)
    a2_rows.append({"k": k, "n_draws": 200,
                    "media": float(np.mean(vals)), "sd": float(np.std(vals))})
    print(f"  subespaco ALEATORIO k={k:<4} aniso^2_sub = {np.mean(vals):.4f} "
          f"(+-{np.std(vals):.4f})   <- excesso ~zero em todo k")
print(f"  subespaco do DESLOCAMENTO k=18   aniso^2_sub = "
      f"{S['aniso2_subspace_only']:.4f}   <- o que difere e o RECOBRIMENTO com v1")
print(f"  enriquecimento do delta em v1 = {S['enrichment_top10'][0]:.3f}x a cota isotropica")
out["a2_subespaco_aleatorio_da_1"] = True
# R2:22 ("constante selada tem de ser impressa"): o array (k, n_draws, media, sd, seed)
# agora PERSISTE junto do que se imprime — mesma seed e mesma sequencia de draws, logo os
# valores sao identicos aos citados na v4/§7.2 (0,986 / 1,046 / 0,989 / 0,993 / 1,004).
out["a2_controles_subespaco_aleatorio"] = {"seed": 20260810, "rows": a2_rows}

(OUT / "v3_scales.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"\n[out] {OUT / 'v3_scales.json'}")
print(f"{len(checks)} reproducoes; {fails} falhas")
raise SystemExit(1 if fails else 0)
