import json
from datetime import date
from decimal import Decimal
from importlib.resources import files

import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

import naijaclean as nc
from naijaclean.cli import main
from naijaclean.geography import key

data = json.loads(files("naijaclean").joinpath("areas.json").read_text("utf8"))


def test_snapshot():
    assert len({s for s, _, _ in data}) == 37
    assert len({(s, l) for s, _, ls in data for l, _ in ls}) == 774


@pytest.mark.parametrize("s,l", [(s, l) for s, _, ls in data for l, _ in ls])
def test_area(s, l):
    r = nc.validate_location(s.upper(), l.lower())
    assert r.valid and (r.state, r.lga) == (s, l)
    assert r.original_lga == l.lower()


def test_geography():
    assert nc.validate_location("FCT", "AMAC").lga == "Abuja Municipal"
    assert nc.validate_location(None, "obi").status == "ambiguous"
    assert nc.validate_location("Ogun", "Ikeja").status == "mismatch"
    assert "Ikeja" in nc.validate_location("Lagos", "Ikejaa", cutoff=0.7).suggestions
    assert "Lagos" in nc.validate_location("Lags", "Ikeja", cutoff=0.7).suggestions
    with pytest.raises(ValueError):
        nc.validate_location("", "", cutoff=2)


@pytest.mark.parametrize(
    "v", ["0803 456 7890", "+234 (803)-456-7890", "2348034567890", "002348034567890"]
)
def test_phone(v):
    p = nc.clean_phone(v)
    assert p == nc.clean_phone(p) == "+2348034567890"


@pytest.mark.parametrize(
    "v", [None, pd.NA, "123", "+", "123-abc", "00000000000", "+14155552671", "(0803"]
)
def test_invalid(v):
    assert nc.clean_phone(v) is None


def test_dates():
    assert nc.clean_date("31/12/2025") == date(2025, 12, 31)
    assert nc.clean_date("29 Feb 2024") == date(2024, 2, 29)
    assert nc.clean_date("29/02/2023") is None
    assert nc.clean_date("2025-02-30") is None
    assert nc.clean_date("01/02/2025", order="mdy").day == 2
    with pytest.raises(ValueError):
        nc.clean_date("01/02/2025")
    with pytest.raises(ValueError):
        nc.clean_date("", order="x")
    assert nc.clean_date(pd.NaT) is None
    assert nc.clean_date(pd.Timestamp("2024-02-29")) == date(2024, 2, 29)


@given(st.dates())
def test_iso(d):
    assert nc.clean_date(nc.clean_date(d.isoformat())) == d


@given(st.text())
def test_unicode(s):
    v = nc.clean_name(s)
    assert nc.clean_name(v) == v
    assert key(s) == key(key(s))


def test_name():
    assert nc.clean_name(" Dr.  Ọlá-Jọ̀wọ́  O’Neil ", titles=["Dr"]) == "Ọlá-Jọ̀wọ́ O’Neil"


@given(st.integers(-(10**20), 10**20))
def test_currency(i):
    d = Decimal(i) / 100
    assert nc.clean_currency(nc.clean_currency(f"₦{d:,.2f}")) == d


def test_money():
    assert nc.clean_currency("(NGN 250,000.50)") == Decimal("-250000.50")
    for v in [None, "9" * 300, "12,00", "₦1.123", "--1", "(-2)", "NaN", "1e5", True]:
        assert nc.clean_currency(v) is None


def test_frame(tmp_path):
    df = pd.DataFrame(
        {
            "phone": ["08034567890", "bad", ""],
            "state": ["Lagos", "Ogun", "FCT"],
            "lga": ["Ikeja", "Ikeja", "AMAC"],
            "amount": ["₦1", "-2", "malformed"],
            "date": ["01/02/2020", "bad", None],
            "name": [" A ", "B", "B"],
        },
        index=[3, 3, 4],
    )
    orig = df.copy()
    assert df.naija.clean_phone("phone").iloc[0] == "+2348034567890"
    assert not df.naija.validate_location("state", "lga").iloc[1].valid
    r = df.naija.audit()
    assert r["invalid"] == {
        "phone": 1,
        "location": 1,
        "amount": 1,
        "date": 2,
        "name": 0,
    }
    assert df.naija.clean().date_status.tolist() == ["ambiguous", "invalid", "missing"]
    pd.testing.assert_frame_equal(df, orig)
    assert json.loads(r.export())["rows"] == 3
    assert "metric" in r.export("csv", tmp_path / "output")
    assert "<script>" not in nc.audit(pd.DataFrame({"<script>": [1]})).export("html")
    with pytest.raises(ValueError):
        r.export("x")
    for kw in [
        {"weights": {"x": 1}},
        {"threshold": 2},
        {"order": "bad"},
        {"columns": {"phone": "bad"}},
    ]:
        with pytest.raises(ValueError):
            nc.audit(df, **kw)
    assert nc.audit(df, columns={"phone": "phone"}, weights={"missing": 0})[
        "checked"
    ] == {"phone": 2}
    with pytest.raises(ValueError):
        nc.clean(nc.clean(df))
    with pytest.raises(ValueError):
        nc.audit(pd.DataFrame([[1, 2]], columns=["a", "a"]))


def test_empty():
    for df in (pd.DataFrame(), pd.DataFrame(columns=["phone"])):
        assert nc.audit(df)["score"] is None


def test_missing():
    df = pd.DataFrame({"a": [None, " X ", "ok"]})
    assert nc.completeness(df, placeholders=["x"]).excessive.iloc[0]
    assert len(nc.handle_missing(df, action="drop")) == 2
    assert nc.handle_missing(df, placeholders=["x"]).isna().sum().iloc[0] == 2
    with pytest.raises(ValueError):
        nc.handle_missing(df, action="replace")
    with pytest.raises(ValueError):
        nc.completeness(df, threshold=-1)


def test_dup():
    df = pd.DataFrame({"a": ["aba", "aba", "Abba", None], "b": [1, 2, 3, 4]})
    assert nc.duplicates(df, ["a"]).repeat.tolist() == [1]
    assert len(nc.duplicates(df, ["a"], cutoff=0.8)) == 3
    for opts in [{"columns": []}, {"cutoff": 2}, {"cutoff": 0.5, "max_pairs": 1}]:
        with pytest.raises(ValueError):
            nc.duplicates(df, **opts)


def test_large():
    r = nc.audit(pd.DataFrame({"amount": ["₦50"] * 100000}))
    assert r["duplicates"] == 99999 and r["formatting"]["amount"] == 100000


def test_cli(tmp_path, capsys):
    f = tmp_path / "a.csv"
    out = tmp_path / "b.csv"

    def run(cmd, *args):
        return main([cmd, str(f), *args])

    f.write_text("phone\n08034567890\nbad\n")
    assert run("validate") == 1
    assert run("audit", "--format", "html") == 0
    assert "bad" not in capsys.readouterr().out
    assert run("clean", "--output", str(out)) == 0
    assert "08034567890,+2348034567890" in out.read_text()
    with pytest.raises(SystemExit):
        run("clean", "--output", str(out))
    with pytest.raises(SystemExit):
        run("clean")
    for bad in ["", "a,a\n", "a\n1,2", 'a\n"bad', "a\n\x00", "a\nx"]:
        f.write_text(bad)
        with pytest.raises(SystemExit):
            run("validate")


def test_alias_conflicts():
    for state, name in [
        ("Kwara", "Ilorin West"),
        ("Oyo", "Ibadan North West"),
        ("Ondo", "Akoko South West"),
        ("Kaduna", "Kauru"),
    ]:
        assert nc.validate_location(state, name).lga.replace("-", " ") == name
    with pytest.raises(ValueError):
        nc.duplicates(pd.DataFrame({"name": ["a" * 513]}), cutoff=0.8)


def test_scores():
    frame = pd.DataFrame({"phone": ["08034567890", "bad", ""]})
    r = nc.audit(frame, weights={"formatting": 0, "missing": 0, "duplicates": 0})
    assert r["score"] == 50
    assert r["failures_and_opportunities"]["invalid"] == (1, 2)
    with pytest.raises(ValueError):
        nc.audit(frame, columns={"state": "phone"})
    with pytest.raises(ValueError):
        nc.clean(frame, columns={})
    assert nc.clean_phone("08034567890--") is None
    assert nc.clean_phone("1") is None


def test_privacy_and_validation(tmp_path, capsys):
    f = tmp_path / "input.csv"
    f.write_text("phone,name\n08034567890,PRIVATE_SAMPLE\n")
    assert main(["validate", str(f)]) == 0
    assert "PRIVATE_SAMPLE" not in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["clean", str(f), "--format", "html"])
    f.write_text("name,name_clean\nPRIVATE_SAMPLE,NA\n")
    with pytest.raises(SystemExit):
        main(["clean", str(f), "--output", str(tmp_path / "b")])
    assert "PRIVATE_SAMPLE" not in capsys.readouterr().err
