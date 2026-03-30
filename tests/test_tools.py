"""Comprehensive test of all webnovel-mcp tools."""

import json
import os
import sys
import shutil
import tempfile

# Set up test project directory before importing server
TEST_DIR = tempfile.mkdtemp(prefix="webnovel_test_")
os.environ["WEBNOVEL_PROJECT_DIR"] = TEST_DIR
# Ensure no license key is set for free tier testing
os.environ.pop("MCP_LICENSE_KEY", None)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from webnovel_mcp.server import (
    init_project, get_project_status,
    create_character, get_character, list_characters, update_character,
    create_chapter_outline, save_chapter, get_chapter, list_chapters,
    create_world_entry, get_world_entry, list_world_entries,
    get_style_guide,
    track_foreshadowing, get_foreshadowing_report, run_continuity_check,
    track_timeline, get_timeline,
    create_litrpg_stats, update_litrpg_stats,
    create_romance_tracker, update_romance_tracker,
    export_project_summary,
)

passed = 0
failed = 0
errors = []

def test(name, func, *args, **kwargs):
    global passed, failed
    try:
        result = func(*args, **kwargs)
        data = json.loads(result) if isinstance(result, str) and result.startswith("{") else result
        
        # Check for unexpected errors
        if isinstance(data, dict) and data.get("error") and "premium_required" not in str(data.get("error", "")):
            if "exists" not in str(data.get("error", "")):
                print(f"  FAIL: {name} -> {data.get('message', data.get('error'))}")
                failed += 1
                errors.append(f"{name}: {data}")
                return data
        
        print(f"  PASS: {name}")
        passed += 1
        return data
    except Exception as e:
        print(f"  FAIL: {name} -> {e}")
        failed += 1
        errors.append(f"{name}: {e}")
        return None

def test_pro_gating(name, func, *args, **kwargs):
    """Test that PRO tools are gated without license."""
    global passed, failed
    try:
        result = func(*args, **kwargs)
        data = json.loads(result)
        if data.get("error") == "premium_required":
            print(f"  PASS: {name} (correctly gated)")
            passed += 1
            return True
        else:
            print(f"  FAIL: {name} (should be gated but wasn't!)")
            failed += 1
            errors.append(f"{name}: PRO tool not gated!")
            return False
    except Exception as e:
        print(f"  FAIL: {name} -> {e}")
        failed += 1
        errors.append(f"{name}: {e}")
        return False


print(f"\n{'='*60}")
print(f"WEBNOVEL-MCP TEST SUITE")
print(f"Test directory: {TEST_DIR}")
print(f"{'='*60}\n")

# ---- FREE TOOLS: Project Management ----
print("--- Project Management (FREE) ---")
data = test("init_project", init_project, "Path of the Immortal", "Lin Feng", "xianxia", 500, 8)
assert isinstance(data, dict), "init_project should return dict"
assert data.get("status") == "success", f"Expected success, got {data}"

data = test("get_project_status", get_project_status)
assert data.get("title") == "Path of the Immortal"
assert data.get("genre") == "xianxia"
assert data.get("total_planned_chapters") == 500

# ---- FREE TOOLS: Character Management ----
print("\n--- Character Management (FREE) ---")
data = test("create_character (protagonist)", create_character,
    "Lin Wei", "protagonist", "16", "Male", "Human", "Azure Village",
    "Mortal", "Determined, resourceful, hot-tempered", "Become the strongest cultivator", 1)
assert data.get("status") == "success"

data = test("create_character (antagonist)", create_character,
    "Chen Hao", "antagonist", "22", "Male", "Human", "Imperial Capital",
    "Golden Core", "Arrogant, cunning, ambitious", "Dominate the sect", 5)
assert data.get("status") == "success"

data = test("create_character (love_interest)", create_character,
    "Yue Ling", "love_interest", "17", "Female", "Half-Spirit", "Moon Lake",
    "Foundation Establishment", "Calm, mysterious, compassionate", "Find her lost memories", 3)
assert data.get("status") == "success"

data = test("get_character", get_character, "Lin Wei")
assert "Lin Wei" in str(data)

data = test("list_characters", list_characters)
assert data.get("count") == 3

data = test("update_character", update_character,
    "Lin Wei", 10, '{"age": "17", "power_level": "Qi Condensation (Early)"}',
    "Breakthrough after finding ancient jade")
assert data.get("status") == "success"

# ---- FREE TOOLS: Chapter Management ----
print("\n--- Chapter Management (FREE) ---")
data = test("create_chapter_outline", create_chapter_outline,
    1, "The Awakening", "Arc 1 - Humble Beginnings", "Lin Wei")
assert data.get("status") == "success"

data = test("save_chapter", save_chapter, 1,
    "# Chapter 1: The Awakening\n\nThe morning mist clung to Azure Village like a shroud...\n\n"
    "Lin Wei stood at the edge of the cliff, his heart pounding. Today was the day of the Aptitude Test.\n\n"
    "\"You? A cultivator?\" Chen Hao sneered. \"Know your place, trash.\"\n\n"
    "But Lin Wei felt something stir within him — a warmth from the jade pendant his mother left behind...",
    "The Awakening", 0)
assert data.get("status") == "success"
assert data.get("word_count") > 0

data = test("get_chapter", get_chapter, 1)
assert data.get("chapter_number") == 1
assert "Azure Village" in data.get("content", "")

data = test("create_chapter_outline (ch2)", create_chapter_outline,
    2, "First Steps", "Arc 1 - Humble Beginnings", "Lin Wei",
    "Lin Wei begins cultivating after discovering his talent")

data = test("list_chapters", list_chapters)
assert data.get("count") == 2

# ---- FREE TOOLS: World Building ----
print("\n--- World Building (FREE) ---")
data = test("create_world_entry (location)", create_world_entry,
    "Azure Sky Sect", "faction")
assert data.get("status") == "success"

data = test("create_world_entry (magic)", create_world_entry,
    "Nine Heavens Cultivation", "magic_system",
    "# Nine Heavens Cultivation\n\n**Type**: magic_system\n\nCultivators absorb Qi...")
assert data.get("status") == "success"

data = test("get_world_entry", get_world_entry, "Azure Sky Sect")
assert "Azure Sky Sect" in str(data)

data = test("list_world_entries", list_world_entries)
assert data.get("count") == 2

# ---- FREE TOOLS: Style Guide ----
print("\n--- Style Guide (FREE) ---")
result = test("get_style_guide", get_style_guide)
assert "Cliffhanger" in str(result)

# ---- PRO TOOLS: License Gating ----
print("\n--- PRO Tools License Gating (no license) ---")
test_pro_gating("track_foreshadowing (gated)", track_foreshadowing,
    "jade-pendant", "Mother's jade pendant glows near Qi", 1)
test_pro_gating("get_foreshadowing_report (gated)", get_foreshadowing_report)
test_pro_gating("run_continuity_check (gated)", run_continuity_check)
test_pro_gating("track_timeline (gated)", track_timeline,
    1, "Year 1, Month 1", '["Story begins"]')
test_pro_gating("get_timeline (gated)", get_timeline)
test_pro_gating("create_litrpg_stats (gated)", create_litrpg_stats, "Lin Wei")
test_pro_gating("update_litrpg_stats (gated)", update_litrpg_stats,
    "Lin Wei", 1, '{"level": 2}')
test_pro_gating("create_romance_tracker (gated)", create_romance_tracker,
    "Lin Wei", "Yue Ling")
test_pro_gating("update_romance_tracker (gated)", update_romance_tracker,
    "Lin Wei", "Yue Ling", 3)
test_pro_gating("export_project_summary (gated)", export_project_summary)

# ---- Verify file system ----
print("\n--- File System Verification ---")
expected_files = [
    "novel.json", "litconfig.json", "outline.md",
    "characters/lin-wei.md", "characters/chen-hao.md", "characters/yue-ling.md",
    "chapters/chapter-001.md", "chapters/chapter-002.md",
    "worldbuilding/azure-sky-sect.md", "worldbuilding/nine-heavens-cultivation.md",
    "metadata/lin-wei-changelog.json", "metadata/chen-hao-changelog.json",
    "metadata/yue-ling-changelog.json",
]

for f in expected_files:
    path = os.path.join(TEST_DIR, f)
    if os.path.exists(path):
        print(f"  PASS: {f} exists")
        passed += 1
    else:
        print(f"  FAIL: {f} missing!")
        failed += 1
        errors.append(f"Missing file: {f}")

# ---- Summary ----
print(f"\n{'='*60}")
print(f"RESULTS: {passed} passed, {failed} failed")
if errors:
    print(f"\nErrors:")
    for e in errors:
        print(f"  - {e}")
print(f"{'='*60}")

# Cleanup
shutil.rmtree(TEST_DIR, ignore_errors=True)

sys.exit(0 if failed == 0 else 1)
