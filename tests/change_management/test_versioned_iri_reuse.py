"""Regression tests for reusing an ontology dict across create_version()."""

from semantica.change_management import VersionManager


def _ontology(uri="https://example.org/onto"):
    return {"uri": uri, "classes": []}


def test_reused_dict_generates_one_version_suffix():
    manager = VersionManager()
    ontology = _ontology()

    manager.create_version("1.0", ontology)
    second = manager.create_version("2.0", ontology)

    assert second.ontology_iri == "https://example.org/onto/v2.0"
    assert ontology["uri"] == second.ontology_iri


def test_repeating_the_same_version_keeps_the_iri():
    manager = VersionManager()
    ontology = _ontology()

    first = manager.create_version("1.0", ontology)
    repeat = manager.create_version("1.0", ontology)

    assert first.ontology_iri == repeat.ontology_iri == "https://example.org/onto/v1.0"


def test_uri_without_a_version_segment_is_untouched():
    manager = VersionManager()
    ontology = _ontology("https://example.org/base/ontology")

    version = manager.create_version("3.0", ontology)

    assert version.ontology_iri == "https://example.org/base/ontology/v3.0"
