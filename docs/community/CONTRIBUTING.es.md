<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# Cómo contribuir

[English](../../CONTRIBUTING.md) · [Português (Brasil)](CONTRIBUTING.pt-BR.md) · **Español** · [Italiano](CONTRIBUTING.it.md) · [עברית](CONTRIBUTING.he.md)

Gracias por tu interés. Este es un repositorio de investigación cuyos números publicados están sellados, por lo que algunas reglas difieren de las de un proyecto común.

## Preparación

```bash
pip install -r requirements.txt   # Python 3.11 or 3.12; the heavy track needs requirements-full.txt
```

## Comprobaciones obligatorias

Cada cambio debe superar las siguientes comprobaciones (las mismas que ejecuta el CI):

```bash
python run_all.py && \
python scripts/verify_chain.py
```

## Reglas

1. **Cada número publicado se verifica mediante una prueba.** Si un número cambia, cambia la prueba y explica el motivo en el pull request. Una funcionalidad nueva (un script, una verificación, un análisis) llega con una prueba en `tests/`, añadida en el mismo pull request; el CI ejecuta la suite en cada pull request.
2. **Nunca edites un archivo congelado.** Congelados: `env.json`, `code/`, `scripts/`, `tests/`, `run_all.py`, `data/`, `output/`, `analysis/`, `docs/audit-receipts.md`, `docs/paper/`, `runs/`. Publica cualquier corrección en una fe de erratas con fecha o en una nueva versión, sin modificar el original.
3. **Comprueba el sello antes y después de tu cambio** con `python scripts/verify_chain.py` (el código de salida es el número de discrepancias de hash; debe seguir siendo 0). Archivos bajo el sello: 68, registrados en `runs/20260825T042253Z/chain.json`. Bajo el sello: `env.json`, `code/`, `scripts/`, `tests/`, `run_all.py`, `data/`, `output/`, `analysis/`, `docs/audit-receipts.md`, `docs/paper/`. Congelados solo por esta regla, así que un cambio ahí no haría fallar la comprobación: `runs/` (archivos sellados: 0 de 39); `.github/` y los archivos de la comunidad quedan fuera de él; si un archivo sellado debe cambiar, dilo en el pull request, porque exige un sello nuevo y una versión nueva.
4. **Ningún dato privado.** Ninguna ruta personal, token ni correo electrónico privado; la única excepción son los metadatos públicos del autor.

## Contribuciones bienvenidas

Un comando de la documentación que falla; una comprobación de integridad que falla en una copia sin modificar; un número publicado que no coincide con su salida; un problema de dependencias; un desacuerdo científico o editorial, como issue público.

## Pull requests

Describe qué cambió y por qué en pocas líneas. Mantén los commits pequeños; los mensajes de commit van en inglés, en imperativo, con un título de 50 caracteres como máximo. Los cambios llegan a `main` solo mediante un pull request que pase las comprobaciones del CI.

Al contribuir aceptas que tu contribución se licencia bajo Apache-2.0 para el código y CC-BY-4.0 para texto y datos, como indica `LICENSE` and `LICENSES/`.

## Seguridad

Informa las vulnerabilidades en privado; consulta `SECURITY.md`.

La participación se rige por el [Código de Conducta](../../CODE_OF_CONDUCT.md).
