"""Regression tests for per-creation scoping of template step overrides."""

from semantica.pipeline import PipelineTemplateManager


def _first_step_config(manager):
    return manager.get_template("kg_construction").steps[0]["config"]


def test_step_override_does_not_rewrite_the_template():
    manager = PipelineTemplateManager()
    step_name = manager.get_template("kg_construction").steps[0]["name"]
    before = dict(_first_step_config(manager))

    manager.create_pipeline_from_template(
        "kg_construction", **{step_name: {"sources": ["a.pdf"]}}
    )

    assert _first_step_config(manager) == before
    fresh = manager.create_pipeline_from_template("kg_construction").build("fresh")
    assert fresh.steps[0].config == before


def test_override_still_applies_to_the_pipeline_being_created():
    manager = PipelineTemplateManager()
    step_name = manager.get_template("kg_construction").steps[0]["name"]

    pipeline = manager.create_pipeline_from_template(
        "kg_construction", **{step_name: {"sources": ["a.pdf"]}}
    ).build("overridden")

    assert pipeline.steps[0].config == {"sources": ["a.pdf"]}
