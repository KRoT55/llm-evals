import pandas as pd

from llm_evals import cli, providers, runner


def test_cases_file_is_valid():
    cases = runner.load_cases()
    assert len(cases) >= 30
    assert len({c["id"] for c in cases}) == len(cases)
    assert all("message" in c and "expect" in c for c in cases)


def test_run_with_stub():
    judge = providers.StubProvider()
    df = runner.run(providers.StubProvider("v2"), judge, "v2")
    assert len(df) == len(runner.load_cases())
    assert df["json_ok"].all()
    s = runner.summarize(df)
    assert 0 <= s.loc["v2", "passed"] <= 100


def test_regression_gate():
    df = pd.DataFrame({"id": ["a", "b", "a", "b"], "version": ["v1", "v1", "v2", "v2"],
                       "passed": [True, True, True, False]})
    assert list(runner.regressions(df, "v1", "v2")["id"]) == ["b"]


def test_cli_stub_end_to_end(tmp_path, monkeypatch):
    monkeypatch.setattr(cli.cfg, "REPORTS", tmp_path)
    monkeypatch.setattr(cli.cfg, "FIGURES", tmp_path)
    code = cli.main(["--provider", "stub", "--no-readme", "--gate", "--compare", "v1", "v2"])
    assert (tmp_path / "results.csv").exists() and (tmp_path / "cover.png").exists()
    assert code in (0, 1)
