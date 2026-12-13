"""Gera evidencias/README.md a partir dos XMLs do pytest e das capturas do E2E.

Uso: python scripts/gerar_relatorio_evidencias.py [pasta_de_evidencias]
"""

import os
import platform
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

LAYERS = {
    "tests.unit": "Unitário",
    "tests.integration": "Integração",
    "tests.api": "API e páginas",
    "tests.e2e": "E2E (Playwright)",
}
RESULT_ICON = {"aprovado": "✅ Aprovado", "falhou": "❌ Falhou", "ignorado": "⏭️ Ignorado"}


@dataclass
class Case:
    layer: str
    group: str
    name: str
    description: str
    result: str
    seconds: float
    message: str


def parse_cases(xml_file: Path) -> tuple[list[Case], str]:
    root = ET.parse(xml_file).getroot()
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError(f"Raiz JUnit inválida em {xml_file}: {root.tag}")
    timestamps = [node.get("timestamp") for node in root.iter("testsuite")]
    cases = [_to_case(node) for node in root.iter("testcase")]
    return cases, min((value for value in timestamps if value), default="")


def _to_case(node: ET.Element) -> Case:
    classname = node.get("classname", "")
    layer = next(
        (label for prefix, label in LAYERS.items() if classname.startswith(prefix)), "Outros"
    )
    props = {p.get("name"): p.get("value") for p in node.iter("property")}

    result, message = "aprovado", ""
    for tag, outcome in (("failure", "falhou"), ("error", "falhou"), ("skipped", "ignorado")):
        found = node.find(tag)
        if found is not None:
            result = outcome
            details = (found.get("message") or found.text or "").strip().splitlines()
            message = details[0][:160] if details else ""
            break

    return Case(
        layer=layer,
        group=classname.split(".")[-1],
        name=node.get("name", ""),
        description=props.get("descricao", ""),
        result=result,
        seconds=float(node.get("time", 0)),
        message=message,
    )


def _slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", text).strip("-").lower()


def build_report(folder: Path) -> str:
    cases: list[Case] = []
    timestamps: list[str] = []
    for xml_file in sorted((folder / "relatorios").glob("*.xml")):
        parsed, timestamp = parse_cases(xml_file)
        cases.extend(parsed)
        timestamps.append(timestamp)

    lines = ["# Evidências de teste · QA Portal", ""]
    lines += _execution_section(timestamps)
    lines += _summary_section(cases)
    lines += _e2e_section(folder, [c for c in cases if c.layer == "E2E (Playwright)"])
    lines += _backend_section([c for c in cases if c.layer != "E2E (Playwright)"])
    lines += _structure_section()
    return "\n".join(lines) + "\n"


def _execution_section(timestamps: list[str]) -> list[str]:
    run_url = ""
    if os.getenv("GITHUB_RUN_ID"):
        server = os.getenv("GITHUB_SERVER_URL", "https://github.com")
        run_url = (
            f"{server}/{os.getenv('GITHUB_REPOSITORY')}/actions/runs/{os.getenv('GITHUB_RUN_ID')}"
        )
    started = min(t for t in timestamps if t) if any(timestamps) else ""
    started_fmt = datetime.fromisoformat(started).strftime("%d/%m/%Y %H:%M") if started else "-"
    sha = os.getenv("GITHUB_SHA", "")[:7] or "-"

    rows = [
        ("Data da execução", f"{started_fmt} (UTC)" if run_url else started_fmt),
        ("Commit", f"`{sha}`"),
        ("Execução no CI", f"[GitHub Actions]({run_url})" if run_url else "Execução local"),
        (
            "Ambiente",
            f"{platform.system()} · Python {platform.python_version()} · Chromium headless",
        ),
    ]
    return (
        ["## Execução", "", "| Item | Valor |", "| --- | --- |"]
        + [f"| {k} | {v} |" for k, v in rows]
        + [""]
    )


def _summary_section(cases: list[Case]) -> list[str]:
    if not cases:
        return ["## Resumo", "", "**Nenhum resultado de teste disponível.**", ""]
    lines = [
        "## Resumo",
        "",
        "| Camada | Testes | Aprovados | Falhas | Ignorados | Tempo |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for layer in [*LAYERS.values(), "Outros"]:
        group = [c for c in cases if c.layer == layer]
        if group:
            lines.append(_summary_row(layer, group))
    lines.append(_summary_row("**Total**", cases))
    approved = sum(c.result == "aprovado" for c in cases)
    verdict = (
        "todos aprovados" if approved == len(cases) else f"{len(cases) - approved} com problema"
    )
    lines += ["", f"**Resultado:** {approved} de {len(cases)} testes aprovados ({verdict}).", ""]
    return lines


def _summary_row(label: str, group: list[Case]) -> str:
    count = lambda r: sum(c.result == r for c in group)  # noqa: E731
    seconds = sum(c.seconds for c in group)
    return (
        f"| {label} | {len(group)} | {count('aprovado')} | {count('falhou')} | "
        f"{count('ignorado')} | {seconds:.2f}s |"
    )


def _e2e_section(folder: Path, cases: list[Case]) -> list[str]:
    if not cases:
        return []
    lines = [
        "## Cenários E2E com capturas",
        "",
        "Quando disponíveis, as capturas numeradas de cada cenário aparecem abaixo.",
        "",
    ]
    for case in cases:
        lines += [
            f"### {case.description or case.name}",
            "",
            f"`{case.name}` · {RESULT_ICON[case.result]} · {case.seconds:.2f}s",
            "",
        ]
        if case.message:
            lines += [f"> {case.message}", ""]
        shots = sorted((folder / "e2e" / _slug(case.name)).glob("*.png"))
        for shot in shots:
            caption = shot.stem.split("-", 1)[-1].replace("-", " ")
            lines += [
                f"**{shot.stem[:2]} · {caption}**",
                "",
                f"![{caption}]({shot.relative_to(folder).as_posix()})",
                "",
            ]
    return lines


def _backend_section(cases: list[Case]) -> list[str]:
    lines = ["## Testes de unidade, integração e API", ""]
    for layer in [*LAYERS.values(), "Outros"]:
        group = [c for c in cases if c.layer == layer]
        if not group:
            continue
        lines += [
            f"### {layer}",
            "",
            "| Grupo | Teste | Resultado | Tempo |",
            "| --- | --- | --- | ---: |",
        ]
        lines += [
            f"| {c.group} | `{c.name}` | {RESULT_ICON[c.result]} | {c.seconds:.3f}s |"
            for c in group
        ]
        lines.append("")
    return lines


def _structure_section() -> list[str]:
    return [
        "## Conteúdo da pasta",
        "",
        "| Caminho | Conteúdo |",
        "| --- | --- |",
        "| `relatorios/backend.html` | Relatório HTML do pytest: unitário, integração e API |",
        "| `relatorios/e2e.html` | Relatório HTML do pytest dos cenários E2E |",
        "| `relatorios/*.xml` | Resultados em JUnit XML (usados para gerar este documento) |",
        "| `e2e/<cenário>/` | Capturas de tela numeradas por etapa |",
        "",
        "Gerado automaticamente por `scripts/gerar_relatorio_evidencias.py`.",
    ]


def main() -> None:
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "evidencias")
    report = build_report(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "README.md").write_text(report, encoding="utf-8")
    print(f"Relatório gerado em {folder / 'README.md'}")


if __name__ == "__main__":
    main()
