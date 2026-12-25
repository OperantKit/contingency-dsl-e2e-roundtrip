"""`e2e run` says why nothing ran instead of exiting silently.

No network / LLM calls: the corpus holds only unclassified entries, so no
paper is round-tripped.
"""

from __future__ import annotations

import json

from contingency_dsl_e2e_roundtrip import cli, config


def test_run_without_doi_or_all_is_an_error(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(config, "_corpus_root", config._corpus_root)
    rc = cli.main(["--corpus", str(tmp_path), "run"])
    captured = capsys.readouterr()
    assert rc == 2
    assert "--doi is required unless --all is given" in captured.err
    assert captured.out == ""


def test_run_all_on_unclassified_corpus_reports_skipped_count(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(config, "_corpus_root", config._corpus_root)
    (tmp_path / "state.json").write_text(
        json.dumps({
            "version": 1,
            "entries": {
                "10.0000/demo-a": {},
                "10.0000/demo-b": {"procedures": []},
                "10.0000/demo-c": {"procedures": [], "out_of_scope_reason": "review"},
            },
        }),
        encoding="utf-8",
    )
    rc = cli.main(["--corpus", str(tmp_path), "run", "--all"])
    captured = capsys.readouterr()
    assert rc == 0
    lines = [line for line in captured.err.splitlines() if line.strip()]
    assert len(lines) == 1
    assert "ran 0 paper(s)" in lines[0]
    assert "skipped 3 entr" in lines[0]
    assert "--doi" in lines[0]


def test_run_all_on_empty_corpus_still_reports(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(config, "_corpus_root", config._corpus_root)
    rc = cli.main(["--corpus", str(tmp_path), "run", "--all"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "ran 0 paper(s)" in captured.err
    assert "skipped 0 entr" in captured.err
