"""
Catalogue of readable aliases for e·sios indicators and archives.

Units come from the API metadata (``magnitud``, checked on 2026-11-10 and 2026-12-18). For energy and
power the API only gives the magnitude ("Energía", "Potencia"); MWh and MW are e·sios' usual units.
Only indicators whose magnitude maps to one of these units (EUR/MWh, EUR/MW, MWh, MW) get an alias;
the rest are still available by numeric id.

The mFRR and imbalance indicators are published for the peninsular system (``geo_id`` 8741, not 3):
filtering them with ``geo_ids=[3]`` returns an empty DataFrame (checked on 2026-12-18).
"""

import difflib
from dataclasses import asdict, dataclass

import pandas as pd

from .exceptions import EsiosConfigError, EsiosUnknownAlias


@dataclass(frozen=True)
class Indicator:
    alias: str
    id: int
    unit: str
    description: str


@dataclass(frozen=True)
class Archive:
    alias: str
    id: int
    description: str


INDICATORS: dict[str, Indicator] = {i.alias: i for i in (
    Indicator("p_pmd", 600, "EUR/MWh", "Marginal day-ahead market price."),
    Indicator("p_pmi1", 612, "EUR/MWh", "Marginal intraday session 1 market price."),
    Indicator("p_pmi2", 613, "EUR/MWh", "Marginal intraday session 2 market price."),
    Indicator("p_pmi3", 614, "EUR/MWh", "Marginal intraday session 3 market price."),
    Indicator("p_pmi4", 615, "EUR/MWh", "Marginal intraday session 4 market price."),
    Indicator("p_pmi5", 616, "EUR/MWh", "Marginal intraday session 5 market price."),
    Indicator("p_pmi6", 617, "EUR/MWh", "Marginal intraday session 6 market price."),
    Indicator("p_pmi7", 618, "EUR/MWh", "Marginal intraday session 7 market price."),
    Indicator("p_afrr_up", 2130, "EUR/MW", "aFRR up reserve price."),
    Indicator("p_afrr_down", 634, "EUR/MW", "aFRR down reserve price."),
    Indicator("p_afrr_act_up", 682, "EUR/MWh", "aFRR up activation price."),
    Indicator("p_afrr_act_down", 683, "EUR/MWh", "aFRR down activation price."),
    Indicator("e_pmd", 602, "MWh", "Energy traded, day-ahead market."),
    Indicator("e_pmi1", 605, "MWh", "Energy traded, intraday session 1."),
    Indicator("e_pmi2", 606, "MWh", "Energy traded, intraday session 2."),
    Indicator("e_pmi3", 607, "MWh", "Energy traded, intraday session 3."),
    Indicator("e_pmi4", 608, "MWh", "Energy traded, intraday session 4."),
    Indicator("e_pmi5", 609, "MWh", "Energy traded, intraday session 5."),
    Indicator("e_pmi6", 610, "MWh", "Energy traded, intraday session 6."),
    Indicator("e_pmi7", 611, "MWh", "Energy traded, intraday session 7."),
    Indicator("band_afrr_up", 632, "MW", "aFRR up allocated band."),
    Indicator("band_afrr_down", 633, "MW", "aFRR down allocated band."),
    Indicator("e_afrr_act_up", 680, "MWh", "aFRR up activated energy."),
    Indicator("e_afrr_act_down", 681, "MWh", "aFRR down activated energy."),
    # mFRR (tertiary regulation), scheduled activation. Energies and prices only have rows in the
    # quarter-hours with activation. Spain joined MARI on 2024-12-10: 676/677 stop that day and 2197 starts.
    Indicator("e_mfrr_act_up", 675, "MWh", "mFRR up allocated energy, scheduled activation."),
    Indicator("e_mfrr_act_down", 674, "MWh", "mFRR down allocated energy, scheduled activation."),
    Indicator("ref_mfrr_up", 1788, "MW", "mFRR up reserve requirement."),
    Indicator("ref_mfrr_down", 1789, "MW", "mFRR down reserve requirement."),
    Indicator("p_mfrr_act_up_ap", 677, "EUR/MWh", "mFRR up marginal price, scheduled activation."),
    Indicator("p_mfrr_act_down_ap", 676, "EUR/MWh", "mFRR down marginal price, scheduled activation."),
    Indicator("p_mfrr_act_mari", 2197, "EUR/MWh", "mFRR balancing energy price, scheduled activation (MARI)."),
    # Imbalances (desvíos), P.O. 14.4. 686/687 are published in real time and closed the next day;
    # 763/764 are the measured imbalance prices, revised with each settlement (they diverge afterwards).
    Indicator("p_imb_up", 686, "EUR/MWh", "Upward imbalance collection price."),
    Indicator("p_imb_down", 687, "EUR/MWh", "Downward imbalance payment price."),
    Indicator("p_imb_meas_up", 763, "EUR/MWh", "Measured upward imbalance price."),
    Indicator("p_imb_meas_down", 764, "EUR/MWh", "Measured downward imbalance price."),
    Indicator("e_imb_net", 1338, "MWh", "Net generation-demand imbalance volume."),
)}

ARCHIVES: dict[str, Archive] = {a.alias: a for a in (
    Archive("uf", 110, "Physical units (UF)."),
    Archive("up", 111, "Programming units (UP)."),
    Archive("brp", 112, "Balance responsible parties (BRP)."),
    Archive("entitled_participants", 113, "Entitled market participants."),
)}

# Backward compatible alias → id dicts (v1.x).
indicators: dict[str, int] = {alias: i.id for alias, i in INDICATORS.items()}
archives: dict[str, int] = {alias: a.id for alias, a in ARCHIVES.items()}


def _resolve(value: str | int, catalogue: dict[str, int], kind: str) -> int:
    if isinstance(value, bool):
        raise EsiosConfigError(f"Invalid {kind} id: {value!r}.")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        if value.isdigit():
            return int(value)
        if value in catalogue:
            return catalogue[value]
        close = difflib.get_close_matches(value, catalogue, n=3)
        hint = f" Did you mean: {', '.join(close)}?" if close else ""
        raise EsiosUnknownAlias(
            f"Unknown {kind} alias {value!r}.{hint} Use a numeric id or one of the aliases in "
            f"esios_request.indicators (see indicator_catalogue() / archive_catalogue())."
        )
    raise EsiosConfigError(f"The {kind} id must be an alias (str) or a numeric id (int); got {type(value).__name__}.")


def common_indicators(value: str | int) -> int:
    """Indicator alias or numeric id → numeric id. Unknown alias → ``EsiosUnknownAlias``."""
    return _resolve(value, indicators, "indicator")


def common_archives(value: str | int) -> int:
    """Archive alias or numeric id → numeric id. Unknown alias → ``EsiosUnknownAlias``."""
    return _resolve(value, archives, "archive")


def indicator_catalogue() -> pd.DataFrame:
    """Indicator aliases as a DataFrame (alias, id, unit, description), indexed by alias."""
    return pd.DataFrame([asdict(i) for i in INDICATORS.values()]).set_index("alias")


def archive_catalogue() -> pd.DataFrame:
    """Archive aliases as a DataFrame (alias, id, description), indexed by alias."""
    return pd.DataFrame([asdict(a) for a in ARCHIVES.values()]).set_index("alias")
