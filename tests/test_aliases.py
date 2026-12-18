import pytest

from esios_request.indicators import (
    archives,
    common_archives,
    common_indicators,
    indicators,
)


def test_indicator_alias_is_translated_to_id():
    assert common_indicators("p_pmd") == 600


def test_numeric_indicator_id_is_returned_unchanged():
    assert common_indicators(600) == 600


def test_archive_alias_is_translated_to_id():
    assert common_archives("uf") == 110


def test_numeric_archive_id_is_returned_unchanged():
    assert common_archives(110) == 110


def test_unknown_alias_raises_keyerror():
    with pytest.raises(KeyError):
        common_indicators("does_not_exist")


# Ids checked against the real API on 2026-12-18 (names from GET /indicators). The mFRR aliases are the
# author's list; 676/677 only have data until 2024-12-10 (MARI), the rest have recent values.
@pytest.mark.parametrize(("alias", "expected"), [
    ("e_mfrr_act_up", 675),
    ("e_mfrr_act_down", 674),
    ("ref_mfrr_up", 1788),
    ("ref_mfrr_down", 1789),
    ("p_mfrr_act_up_ap", 677),
    ("p_mfrr_act_down_ap", 676),
    ("p_mfrr_act_mari", 2197),
    ("p_imb_up", 686),
    ("p_imb_down", 687),
    ("p_imb_meas_up", 763),
    ("p_imb_meas_down", 764),
    ("e_imb_net", 1338),
])
def test_mfrr_and_imbalance_aliases(alias, expected):
    assert common_indicators(alias) == expected


def test_close_alias_suggests_new_aliases():
    with pytest.raises(KeyError, match="p_mfrr_act_mari"):
        common_indicators("p_mfrr_mari")


@pytest.mark.parametrize("catalogue", [indicators, archives])
def test_catalogues_have_no_repeated_ids(catalogue):
    ids = list(catalogue.values())
    assert len(ids) == len(set(ids))
