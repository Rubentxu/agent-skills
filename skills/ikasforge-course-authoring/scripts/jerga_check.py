#!/usr/bin/env python3
"""Comprobación «jerga no presentada» (IKF-404): pasada local determinista.

Lee narración y rótulos en orden de aprendizaje (lección -> segmento -> frase),
separa el código literal y avisa cuando la primera mención de una sigla o de un
término del glosario llega sin definición previa, sin prerrequisito declarado y
sin definición inmediata en la misma frase. Sin GPU, navegador ni modelo de
lenguaje: solo expresiones regulares sobre el texto local.

Uso: python3 jerga_check.py <pieza.json>
Imprime el informe JSON y sale con código 1 si hay avisos, 0 si no hay.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Sigla en prosa: token en mayúsculas de 2+ letras (los límites de palabra lo
# aíslan de la capitalización normal de inicio de frase).
SIGLA = re.compile(r"\b[A-ZÁÉÍÓÚÑ]{2,}\b")
FRASE = re.compile(r"[^.!?\n]+(?:[.!?]+|$)")
# Patrones de definición en la misma frase que contiene la mención. El ejemplo
# aceptable fijado por IKF-404 es el paréntesis inmediato tras el término:
# «... desde la CLI (Command Line Interface, la interfaz de línea de comandos),
# es decir, desde la terminal». El resto son formas equivalentes del mismo acto.
PATRONES_DEFINICION = [
    r"{v}\b\s*\(",  # término + paréntesis inmediato
    r"{v}\b\s*,\s*es decir\b",  # término, es decir, ...
    r"{v}\b\s+(es|significa|son)\b",  # «La API es ...», «SSE significa ...»
    r"{v}\b\s*:\s*(es|son|significa)\b",  # «definimos SSE: son ...»
    r"\b(definimos|llamamos(?:\s+a)?|se\s+llama|denominamos)\s+{v}\b",
]


def _patron(variante: str, plantilla: str) -> re.Pattern:
    return re.compile(plantilla.format(v=re.escape(variante)), re.IGNORECASE)


def _variantes(termino: str, alias: list[str]) -> list[str]:
    return [termino, *alias]


def _ocurre(frase: str, variante: str) -> bool:
    return re.search(rf"\b{re.escape(variante)}\b", frase, re.IGNORECASE) is not None


def _define(frase: str, variantes: list[str]) -> bool:
    return any(
        _patron(v, p).search(frase)
        for v in variantes
        for p in PATRONES_DEFINICION
    )


def _sugerencia(termino: str, capitulo: str, segmento: str) -> str:
    return (
        f"Definir «{termino}» antes de su primera mención en {capitulo} "
        f"({segmento}) o declararlo como prerrequisito explícito de la "
        f"lección; una definición posterior no retira este aviso."
    )


def analizar_pieza(pieza: dict) -> dict:
    """Recorre la pieza en orden y clasifica cada término por lección."""
    glosario: dict[str, list[str]] = {}
    canon_por_variante: dict[str, str] = {}
    for entrada in pieza.get("glosario", []):
        termino = entrada["termino"]
        alias = list(entrada.get("alias", []))
        glosario[termino] = _variantes(termino, alias)
        canon_por_variante[termino.lower()] = termino
        for a in alias:
            canon_por_variante[a.lower()] = termino

    def canon_de(nombre: str) -> str:
        return canon_por_variante.get(nombre.lower(), nombre)

    informe: dict = {"titulo": pieza.get("titulo", ""), "lecciones": [], "avisos": []}

    for leccion in pieza.get("lecciones", []):
        capitulo = leccion.get("capitulo", "")
        prerreq = {canon_de(p) for p in leccion.get("prerrequisitos", [])}
        vistos: dict[str, dict] = {}
        definidos: set[str] = set()

        for segmento in leccion.get("segmentos", []):
            seg_id = segmento.get("id", "")
            # El código literal nunca cuenta como mención ni como definición.
            texto = segmento.get("texto", "")
            for frase in FRASE.findall(texto):
                presentes: dict[str, list[str]] = {}
                for termino, variantes in glosario.items():
                    if any(_ocurre(frase, v) for v in variantes):
                        presentes[termino] = variantes
                for token in SIGLA.findall(frase):
                    canon = canon_de(token)
                    if canon in presentes:
                        continue
                    presentes[canon] = glosario.get(canon, [canon])

                define_aqui = {
                    canon for canon, variantes in presentes.items()
                    if _define(frase, variantes)
                }
                for canon in presentes:
                    if canon in vistos:
                        if canon in define_aqui and vistos[canon]["estado"] == "SIN_DEFINIR":
                            vistos[canon]["definicion_posterior"] = seg_id
                        continue
                    registro = {
                        "termino": canon,
                        "primera_mencion": {"capitulo": capitulo, "segmento": seg_id},
                    }
                    if canon in prerreq:
                        registro["estado"] = "ASUMIDO"
                    elif canon in definidos or canon in define_aqui:
                        registro["estado"] = "DEFINIDO_EN_PIEZA"
                    else:
                        registro["estado"] = "SIN_DEFINIR"
                        registro["definicion_posterior"] = None
                        informe["avisos"].append({
                            "termino": canon,
                            "capitulo": capitulo,
                            "segmento": seg_id,
                            "sugerencia": _sugerencia(canon, capitulo, seg_id),
                        })
                    vistos[canon] = registro
                definidos |= define_aqui

        informe["lecciones"].append({
            "capitulo": capitulo,
            "prerrequisitos": sorted(prerreq),
            "terminos": sorted(vistos.values(), key=lambda r: r["termino"]),
            "sin_mencion_en_prosa": sorted(set(glosario) - set(vistos)),
        })
    return informe


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("uso: python3 jerga_check.py <pieza.json>", file=sys.stderr)
        return 2
    pieza = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    informe = analizar_pieza(pieza)
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    return 1 if informe["avisos"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
