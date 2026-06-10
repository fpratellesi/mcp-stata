"""Unit tests for the coefficient-table helpers behind stata_export_table."""

from mcp_stata.server import _coef_rows_from_table, _format_coef_table, _fmt_num


def _sample_table_mat():
    # r(table) shape: rows are statistics, columns are terms.
    return {
        "rownames": ["b", "se", "t", "pvalue", "ll", "ul", "df", "crit", "eform"],
        "colnames": ["mpg", "weight", "_cons"],
        "values": [
            [-49.51, 1.75, 1946.07],          # b
            [86.16, 0.64, 3597.05],           # se
            [-0.57, 2.72, 0.54],              # t
            [0.567, 0.008, 0.590],            # pvalue
            [-221.30, 0.47, -5226.24],        # ll
            [122.28, 3.03, 9118.38],          # ul
            [71, 71, 71],                      # df
            [1.99, 1.99, 1.99],                # crit
            [0, 0, 0],                         # eform
        ],
    }


def test_rows_from_r_table():
    rows = _coef_rows_from_table(_sample_table_mat())
    assert [r["term"] for r in rows] == ["mpg", "weight", "_cons"]
    weight = rows[1]
    assert weight["b"] == 1.75
    assert weight["se"] == 0.64
    assert weight["stat"] == 2.72
    assert weight["p"] == 0.008
    assert weight["ll"] == 0.47
    assert weight["ul"] == 3.03


def test_rows_fall_back_to_z():
    mat = _sample_table_mat()
    mat["rownames"][2] = "z"  # e.g. logit reports z, not t
    rows = _coef_rows_from_table(mat)
    assert rows[0]["stat"] == -0.57


def test_markdown_format():
    rows = _coef_rows_from_table(_sample_table_mat())
    out = _format_coef_table(rows, "markdown", title="my model")
    assert "**my model**" in out
    assert "| term |" in out
    assert "| mpg |" in out


def test_csv_format():
    rows = _coef_rows_from_table(_sample_table_mat())
    out = _format_coef_table(rows, "csv")
    lines = [l for l in out.splitlines() if l.strip()]
    assert lines[0].startswith("term,coef")
    assert len(lines) == 4  # header + 3 terms


def test_latex_format():
    rows = _coef_rows_from_table(_sample_table_mat())
    out = _format_coef_table(rows, "latex")
    assert out.splitlines()[1].startswith("\\begin{tabular}")
    assert "\\end{tabular}" in out


def test_fmt_num_edge_cases():
    assert _fmt_num(None) == ""
    assert _fmt_num(float("nan")) == ""
    assert _fmt_num(1.23456789) == "1.23457"
    assert _fmt_num("text") == "text"
