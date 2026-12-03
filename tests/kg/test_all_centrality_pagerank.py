"""Regression tests for pagerank in calculate_all_centrality()."""

import pytest

from semantica.kg.centrality_calculator import CentralityCalculator


def _kg():
    return {
        "entities": [{"id": node} for node in "ABCD"],
        "relationships": [
            {"source": source, "target": target, "type": "LINKS"}
            for source, target in [("A", "B"), ("B", "C"), ("C", "D")]
        ],
    }


def test_default_summary_includes_every_supported_type():
    result = CentralityCalculator().calculate_all_centrality(_kg())

    assert sorted(result["types_calculated"]) == sorted(
        ["degree", "betweenness", "closeness", "eigenvector", "pagerank"]
    )
    assert sorted(result["centrality_measures"]) == sorted(result["types_calculated"])
    pagerank = result["centrality_measures"]["pagerank"]
    assert set(pagerank["centrality"]) == set("ABCD")
    assert sum(pagerank["centrality"].values()) == pytest.approx(1.0)


def test_requested_pagerank_is_computed_and_scores_sum_to_one():
    calculator = CentralityCalculator()

    result = calculator.calculate_all_centrality(_kg(), centrality_types=["pagerank"])
    direct = calculator.calculate_pagerank(_kg())

    assert result["types_calculated"] == ["pagerank"]
    assert result["centrality_measures"]["pagerank"] == direct
