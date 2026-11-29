"""Three-arm runs: the flag value names the arm, and each skill arm installs its own skill folder."""

from runner.config import ARM_SKILL_DIRS, REPO_ROOT, STAGES
from runner.flags import resolve_variant


def test_arm_names_resolve_and_map_to_existing_skill_folders():
    assert resolve_variant("skill_v1", None) == "skill_v1"
    assert resolve_variant("SKILL_V2", "ignored") == "skill_v2"
    assert resolve_variant("prompt", "control") == "prompt"
    assert resolve_variant("something-else", None) is None
    for arm, rel in ARM_SKILL_DIRS.items():
        assert (REPO_ROOT / rel / "SKILL.md").is_file(), arm
    assert ARM_SKILL_DIRS["skill_v1"] != ARM_SKILL_DIRS["skill_v2"]


def test_threearm_is_a_stage_and_two_arm_values_still_resolve():
    assert "threearm" in STAGES
    assert resolve_variant("skill", None) == "skill"
