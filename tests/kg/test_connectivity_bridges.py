"""Regression tests for ConnectivityAnalyzer bridge detection."""

import networkx as nx
import pytest

from semantica.kg.connectivity_analyzer import ConnectivityAnalyzer
from semantica.kg.methods import analyze_connectivity

TRIANGLE = [("A", "B"), ("B", "C"), ("C", "A")]
JOINED_TRIANGLES = TRIANGLE + [("C", "D"), ("D", "E"), ("E", "F"), ("F", "D")]
SEPARATE_TRIANGLES = TRIANGLE + [("D", "E"), ("E", "F"), ("F", "D")]
PATH = [("A", "B"), ("B", "C")]


def _kg(edges, isolated=()):
    nodes = sorted({node for edge in edges for node in edge} | set(isolated))
    return {
        "entities": [{"id": node} for node in nodes],
        "relationships": [
            {"source": source, "target": target, "type": "LINKS"}
            for source, target in edges
        ],
    }


@pytest.mark.parametrize(
    "edges, expected",
    [
        (TRIANGLE, []),
        (JOINED_TRIANGLES, [("C", "D")]),
        (SEPARATE_TRIANGLES, []),
        (PATH, [("A", "B"), ("B", "C")]),
        (TRIANGLE + [("C", "D")], [("C", "D")]),
    ],
    ids=["triangle", "joined-triangles", "separate-triangles", "path", "pendant"],
)
def test_only_edges_whose_removal_adds_a_component_are_bridges(edges, expected):
    result = ConnectivityAnalyzer().identify_bridges(_kg(edges))

    assert sorted(result["bridges"]) == expected
    assert result["num_bridges"] == len(expected)
    assert (
        sorted((edge["source"], edge["target"]) for edge in result["bridge_edges"])
        == expected
    )


def test_an_isolated_node_does_not_turn_cycle_edges_into_bridges():
    result = ConnectivityAnalyzer().identify_bridges(_kg(TRIANGLE, isolated=["Z"]))

    assert result["bridges"] == []


def test_networkx_graph_input_matches_networkx_bridges():
    graph = nx.barbell_graph(4, 2)

    result = ConnectivityAnalyzer().identify_bridges(graph)

    assert sorted(result["bridges"]) == sorted(
        tuple(sorted(edge)) for edge in nx.bridges(graph)
    )


def test_bridge_callers_report_the_corrected_result():
    graph = _kg(JOINED_TRIANGLES)

    assert analyze_connectivity(graph, method="bridges")["bridges"] == [("C", "D")]
    structure = ConnectivityAnalyzer().analyze_graph_structure(graph)
    assert structure["bridges"] == [("C", "D")]
    assert structure["num_bridges"] == 1
