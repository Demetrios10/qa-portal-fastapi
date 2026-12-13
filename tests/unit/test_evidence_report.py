from pathlib import Path

from scripts.gerar_relatorio_evidencias import build_report, parse_cases


def test_junit_sem_mensagem_registra_falha(tmp_path: Path) -> None:
    report = tmp_path / "report.xml"
    report.write_text(
        '<testsuite><testcase name="sem-detalhes"><failure/></testcase>'
        '<testcase name="erro"><error>Detalhe do erro</error></testcase>'
        '<testcase name="skip"><skipped message="Sem navegador"/></testcase></testsuite>',
        encoding="utf-8",
    )

    cases, _ = parse_cases(report)

    assert [(case.result, case.message) for case in cases] == [
        ("falhou", ""),
        ("falhou", "Detalhe do erro"),
        ("ignorado", "Sem navegador"),
    ]


def test_junit_agrega_todas_as_suites(tmp_path: Path) -> None:
    report = tmp_path / "report.xml"
    report.write_text(
        '<testsuites><testsuite timestamp="2026-12-13T07:00:00">'
        '<testcase name="primeiro"/></testsuite><testsuite timestamp="2026-12-13T08:00:00">'
        '<testcase name="segundo"/></testsuite></testsuites>',
        encoding="utf-8",
    )

    cases, timestamp = parse_cases(report)

    assert [case.name for case in cases] == ["primeiro", "segundo"]
    assert timestamp == "2026-12-13T07:00:00"


def test_relatorio_sem_xml_nao_anuncia_aprovacao(tmp_path: Path) -> None:
    report = build_report(tmp_path)

    assert "Nenhum resultado de teste disponível" in report
    assert "todos aprovados" not in report
