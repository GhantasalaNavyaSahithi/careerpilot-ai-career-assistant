from app.ai import ranking
from app.ai.agent import run_tool
from app.ai.skills_taxonomy import find_skills


def test_find_skills_word_boundaries():
    found = find_skills("Built REST API in Python and C++; used Git. Went to Gopher conference.")
    assert "python" in found and "c++" in found and "git" in found and "go" not in found


def test_overlap_and_combine():
    overlap, matched, missing = ranking.skill_overlap({"python"}, {"python", "sql"})
    assert overlap == 0.5 and matched == ["python"] and missing == ["sql"]
    assert ranking.combine(None, 0.5) == 50.0
    assert ranking.combine(1.0, 0.5) == 80.0


def test_cosine():
    assert round(ranking.cosine([1, 0], [1, 0]), 3) == 1.0
    assert ranking.cosine([1, 0], [0, 1]) == 0.0
    assert ranking.cosine(None, [1]) == 0.0


def test_agent_validates_tool_args():
    assert "error" in run_tool(None, None, "search_jobs", {"query": ""})
    assert "error" in run_tool(None, None, "delete_everything", {})
