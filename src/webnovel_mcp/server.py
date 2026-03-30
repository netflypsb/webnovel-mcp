"""Webnovel MCP Server — Plan, write, and manage webnovel projects with AI.

A freemium MCP server for webnovel authors and fanfiction enthusiasts.
Free tier: project scaffolding, character/chapter/world management, style guide.
Pro tier: foreshadowing tracking, timeline, LitRPG stats, romance arcs, export.
"""

import json
import os
import sys
import logging
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from webnovel_mcp.license import require_license

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger("webnovel-mcp")

TEMPLATES_DIR = Path(__file__).parent / "templates"

mcp = FastMCP(
    "webnovel-mcp",
    instructions=(
        "MCP server for planning, writing, and managing webnovel projects. "
        "Supports xianxia, LitRPG, progression fantasy, romance, and all serial fiction. "
        "Free tier includes project scaffolding, character/chapter/world management. "
        "Pro tier adds foreshadowing tracking, timeline, LitRPG stats, romance arcs, and export."
    ),
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _load_template(name: str) -> str:
    """Load a template file from the embedded templates directory."""
    path = TEMPLATES_DIR / name
    return path.read_text(encoding="utf-8")


def _project_root() -> Path:
    """Get the project root — uses WEBNOVEL_PROJECT_DIR env var or cwd."""
    env_dir = os.environ.get("WEBNOVEL_PROJECT_DIR")
    if env_dir:
        return Path(env_dir)
    return Path.cwd()


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _read_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: dict) -> None:
    _ensure_dir(path.parent)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    _ensure_dir(path.parent)
    path.write_text(text, encoding="utf-8")


def _read_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def _slug(name: str) -> str:
    """Convert a name to a filesystem-safe slug."""
    return name.lower().strip().replace(" ", "-").replace("'", "").replace('"', "")


# ---------------------------------------------------------------------------
# FREE TOOLS — Project Management
# ---------------------------------------------------------------------------

@mcp.tool()
def init_project(
    title: str,
    author: str,
    genre: str = "progression fantasy",
    total_planned_chapters: int = 200,
    total_planned_arcs: int = 5,
    perspective: str = "third-person limited",
    words_per_chapter: int = 2500,
) -> str:
    """Initialize a new webnovel project with complete folder structure and config files.

    Creates novel.json, litconfig.json, and folders for characters, chapters,
    worldbuilding, arcs, and metadata. This is the first step for any new project.

    Args:
        title: The title of your webnovel
        author: Author name or pen name
        genre: Primary genre (e.g. xianxia, litrpg, progression fantasy, romance, fanfiction)
        total_planned_chapters: How many chapters you plan to write
        total_planned_arcs: Number of story arcs
        perspective: Narrative perspective (first-person, third-person limited, etc.)
        words_per_chapter: Target word count per chapter
    """
    root = _project_root()

    # Create directories
    for folder in ["characters", "chapters", "worldbuilding", "arcs", "metadata"]:
        _ensure_dir(root / folder)

    # Create novel.json
    novel = json.loads(_load_template("novel.json"))
    novel["title"] = title
    novel["author"] = author
    novel["genre"] = genre
    novel["total_planned_chapters"] = total_planned_chapters
    novel["total_planned_arcs"] = total_planned_arcs
    novel["perspective"] = perspective
    novel["words_per_chapter_target"] = words_per_chapter
    novel["metadata"]["created"] = _today()
    novel["metadata"]["last_updated"] = _today()
    _write_json(root / "novel.json", novel)

    # Create litconfig.json
    litconfig = json.loads(_load_template("litconfig.json"))
    litconfig["title"] = title
    litconfig["author"] = [author]
    litconfig["fiction"]["genre"] = genre
    litconfig["fiction"]["total_arcs"] = total_planned_arcs
    litconfig["fiction"]["chapters_per_arc"] = total_planned_chapters // max(total_planned_arcs, 1)
    litconfig["last_modified"] = _now()
    _write_json(root / "litconfig.json", litconfig)

    # Create outline.md
    outline = f"# {title} — Master Outline\n\n"
    outline += f"**Author**: {author}\n"
    outline += f"**Genre**: {genre}\n"
    outline += f"**Planned Chapters**: {total_planned_chapters}\n"
    outline += f"**Planned Arcs**: {total_planned_arcs}\n\n"
    outline += "## Story Premise\n\n[Write your one-paragraph premise here]\n\n"
    outline += "## Arc Outlines\n\n"
    for i in range(1, total_planned_arcs + 1):
        outline += f"### Arc {i}: [Title]\n\n"
        outline += f"- **Chapters**: {(i-1) * (total_planned_chapters // total_planned_arcs) + 1}"
        outline += f"-{i * (total_planned_chapters // total_planned_arcs)}\n"
        outline += "- **Summary**: \n- **Key Events**: \n- **Character Growth**: \n\n"
    _write_text(root / "outline.md", outline)

    return json.dumps({
        "status": "success",
        "message": f"Project '{title}' initialized successfully!",
        "created_files": [
            "novel.json", "litconfig.json", "outline.md",
            "characters/", "chapters/", "worldbuilding/", "arcs/", "metadata/"
        ],
        "next_steps": [
            "Create characters with create_character",
            "Add world-building entries with create_world_entry",
            "Start writing with create_chapter_outline",
        ]
    })


@mcp.tool()
def get_project_status() -> str:
    """Get current project status including chapter count, word count, and arc progress.

    Reads novel.json and scans the project directory for current statistics.
    """
    root = _project_root()
    novel_path = root / "novel.json"

    if not novel_path.exists():
        return json.dumps({
            "error": "no_project",
            "message": "No webnovel project found. Run init_project first."
        })

    novel = _read_json(novel_path)

    # Count actual files
    chapters_dir = root / "chapters"
    chars_dir = root / "characters"
    world_dir = root / "worldbuilding"

    chapter_count = len(list(chapters_dir.glob("*.md"))) if chapters_dir.exists() else 0
    character_count = len(list(chars_dir.glob("*.md"))) if chars_dir.exists() else 0
    world_count = len(list(world_dir.glob("*.md"))) if world_dir.exists() else 0

    return json.dumps({
        "title": novel.get("title", "Untitled"),
        "author": novel.get("author", "Unknown"),
        "genre": novel.get("genre", ""),
        "current_chapter": novel.get("current_chapter", 0),
        "total_planned_chapters": novel.get("total_planned_chapters", 0),
        "total_words": novel.get("total_words", 0),
        "current_arc": novel.get("current_arc", 1),
        "current_arc_name": novel.get("current_arc_name", ""),
        "total_planned_arcs": novel.get("total_planned_arcs", 0),
        "files_on_disk": {
            "chapters": chapter_count,
            "characters": character_count,
            "world_entries": world_count,
        },
        "perspective": novel.get("perspective", ""),
        "words_per_chapter_target": novel.get("words_per_chapter_target", 2500),
        "last_updated": novel.get("metadata", {}).get("last_updated", ""),
    })


# ---------------------------------------------------------------------------
# FREE TOOLS — Character Management
# ---------------------------------------------------------------------------

@mcp.tool()
def create_character(
    name: str,
    role: str = "supporting",
    age: str = "",
    gender: str = "",
    species: str = "Human",
    origin: str = "",
    power_level: str = "",
    personality: str = "",
    motivation: str = "",
    introduced_chapter: int = 1,
) -> str:
    """Create a new character sheet from template.

    Generates a character markdown file and a change-log JSON file for tracking.

    Args:
        name: Character's full name
        role: Role in story (protagonist, antagonist, supporting, mentor, love_interest)
        age: Character's starting age
        gender: Character's gender
        species: Species or race
        origin: Where the character is from
        power_level: Starting power level or tier
        personality: Brief personality description
        motivation: Character's primary motivation
        introduced_chapter: Chapter number where character first appears
    """
    root = _project_root()
    slug = _slug(name)
    char_path = root / "characters" / f"{slug}.md"

    if char_path.exists():
        return json.dumps({"error": "exists", "message": f"Character '{name}' already exists."})

    # Create character sheet
    template = _load_template("character-sheet.md")
    sheet = template.replace("{name}", name)
    sheet = sheet.replace("{role}", role)
    sheet = sheet.replace("{chapter}", str(introduced_chapter))

    # Fill in provided fields
    if age:
        sheet = sheet.replace("- **Age**: \n", f"- **Age**: {age}\n")
    if gender:
        sheet = sheet.replace("- **Gender**: \n", f"- **Gender**: {gender}\n")
    if species:
        sheet = sheet.replace("- **Species/Race**: \n", f"- **Species/Race**: {species}\n")
    if origin:
        sheet = sheet.replace("- **Origin**: \n", f"- **Origin**: {origin}\n")
    if power_level:
        sheet = sheet.replace("- **Power Level/Tier**: \n", f"- **Power Level/Tier**: {power_level}\n")
    if personality:
        sheet = sheet.replace("- **Core Traits**: \n", f"- **Core Traits**: {personality}\n")
    if motivation:
        sheet = sheet.replace("- **Motivations**: \n", f"- **Motivations**: {motivation}\n")

    _write_text(char_path, sheet)

    # Create change log
    change_log = {
        "character_name": name,
        "changes": [{
            "chapter": introduced_chapter,
            "arc": 1,
            "timestamp": f"Chapter {introduced_chapter}",
            "changes": [
                {"attribute": "introduced", "old_value": "N/A", "new_value": "Created", "reason": "Character introduction"}
            ],
            "notes": "Character created"
        }],
        "current_state": {
            "age": age,
            "power_level": power_level,
            "last_updated_chapter": introduced_chapter
        },
        "timeline_notes": ""
    }
    _write_json(root / "metadata" / f"{slug}-changelog.json", change_log)

    return json.dumps({
        "status": "success",
        "message": f"Character '{name}' created.",
        "files": [f"characters/{slug}.md", f"metadata/{slug}-changelog.json"],
    })


@mcp.tool()
def get_character(name: str) -> str:
    """Read a character sheet by name.

    Args:
        name: Character name (or filename slug)
    """
    root = _project_root()
    slug = _slug(name)
    char_path = root / "characters" / f"{slug}.md"

    if not char_path.exists():
        # Try to find by partial match
        chars_dir = root / "characters"
        if chars_dir.exists():
            for f in chars_dir.glob("*.md"):
                if slug in f.stem:
                    char_path = f
                    break

    if not char_path.exists():
        return json.dumps({"error": "not_found", "message": f"Character '{name}' not found."})

    content = _read_text(char_path)

    # Also try to load change log
    changelog_path = root / "metadata" / f"{char_path.stem}-changelog.json"
    changelog = None
    if changelog_path.exists():
        changelog = _read_json(changelog_path)

    return json.dumps({
        "name": name,
        "sheet": content,
        "changelog": changelog,
    })


@mcp.tool()
def list_characters() -> str:
    """List all characters in the project with their roles."""
    root = _project_root()
    chars_dir = root / "characters"

    if not chars_dir.exists():
        return json.dumps({"characters": [], "message": "No characters directory found."})

    characters = []
    for f in sorted(chars_dir.glob("*.md")):
        content = f.read_text(encoding="utf-8")
        # Extract role from meta info
        role = ""
        for line in content.split("\n"):
            if "**Role**:" in line:
                role = line.split("**Role**:")[-1].strip()
                break
        characters.append({"name": f.stem.replace("-", " ").title(), "file": f.name, "role": role})

    return json.dumps({"characters": characters, "count": len(characters)})


@mcp.tool()
def update_character(
    name: str,
    chapter: int,
    changes: str,
    reason: str = "",
) -> str:
    """Update a character's attributes after story events.

    Records changes in the character's changelog for continuity tracking.

    Args:
        name: Character name
        chapter: Chapter number where this change occurs
        changes: JSON string of attribute changes, e.g. '{"age": "17", "power_level": "Golden Core"}'
        reason: Why this change happened in the story
    """
    root = _project_root()
    slug = _slug(name)
    char_path = root / "characters" / f"{slug}.md"
    changelog_path = root / "metadata" / f"{slug}-changelog.json"

    if not char_path.exists():
        return json.dumps({"error": "not_found", "message": f"Character '{name}' not found."})

    try:
        change_dict = json.loads(changes)
    except json.JSONDecodeError:
        return json.dumps({"error": "invalid_json", "message": "Changes must be valid JSON."})

    # Update changelog
    if changelog_path.exists():
        changelog = _read_json(changelog_path)
    else:
        changelog = {"character_name": name, "changes": [], "current_state": {}, "timeline_notes": ""}

    change_entries = []
    for attr, new_val in change_dict.items():
        old_val = changelog.get("current_state", {}).get(attr, "unknown")
        change_entries.append({
            "attribute": attr,
            "old_value": str(old_val),
            "new_value": str(new_val),
            "reason": reason
        })
        changelog.setdefault("current_state", {})[attr] = new_val

    changelog["changes"].append({
        "chapter": chapter,
        "timestamp": f"Chapter {chapter}",
        "changes": change_entries,
        "notes": reason
    })
    changelog["current_state"]["last_updated_chapter"] = chapter

    _write_json(changelog_path, changelog)

    # Update character sheet — add a note at the bottom
    content = _read_text(char_path)
    update_line = f"\n**Last Updated**: Chapter {chapter}\n"
    if "**Last Updated**:" in content:
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if "**Last Updated**:" in line:
                lines[i] = f"**Last Updated**: Chapter {chapter}"
                break
        content = "\n".join(lines)
    else:
        content += update_line
    _write_text(char_path, content)

    return json.dumps({
        "status": "success",
        "message": f"Character '{name}' updated at chapter {chapter}.",
        "changes_recorded": change_entries,
    })


# ---------------------------------------------------------------------------
# FREE TOOLS — Chapter Management
# ---------------------------------------------------------------------------

@mcp.tool()
def create_chapter_outline(
    chapter_number: int,
    title: str = "",
    arc: str = "",
    pov: str = "",
    summary: str = "",
) -> str:
    """Create a chapter outline from the webnovel chapter template.

    Generates a structured chapter file with scene sections ready to fill in.

    Args:
        chapter_number: The chapter number
        title: Chapter title (can be added later)
        arc: Which arc this chapter belongs to
        pov: POV character for this chapter
        summary: Brief summary of what happens in this chapter
    """
    root = _project_root()
    filename = f"chapter-{chapter_number:03d}.md"
    chapter_path = root / "chapters" / filename

    if chapter_path.exists():
        return json.dumps({"error": "exists", "message": f"Chapter {chapter_number} already exists."})

    template = _load_template("chapter-template.md")
    content = template.replace("{number}", str(chapter_number))
    content = content.replace("{title}", title or "[Title]")
    content = content.replace("{arc}", arc or "[Arc]")
    content = content.replace("{pov}", pov or "[POV Character]")

    if summary:
        content += f"\n## Summary\n\n{summary}\n"

    _write_text(chapter_path, content)

    return json.dumps({
        "status": "success",
        "message": f"Chapter {chapter_number} outline created.",
        "file": f"chapters/{filename}",
    })


@mcp.tool()
def save_chapter(
    chapter_number: int,
    content: str,
    title: str = "",
    word_count: int = 0,
) -> str:
    """Save a written chapter to the project and update novel.json stats.

    Args:
        chapter_number: The chapter number
        content: The full chapter content (markdown)
        title: Chapter title
        word_count: Word count (auto-calculated if 0)
    """
    root = _project_root()
    filename = f"chapter-{chapter_number:03d}.md"
    chapter_path = root / "chapters" / filename

    if word_count == 0:
        word_count = len(content.split())

    _write_text(chapter_path, content)

    # Update novel.json
    novel_path = root / "novel.json"
    if novel_path.exists():
        novel = _read_json(novel_path)
        novel["current_chapter"] = max(novel.get("current_chapter", 0), chapter_number)
        novel["total_words"] = novel.get("total_words", 0) + word_count
        novel["metadata"]["last_updated"] = _today()
        _write_json(novel_path, novel)

    return json.dumps({
        "status": "success",
        "message": f"Chapter {chapter_number} saved ({word_count} words).",
        "file": f"chapters/{filename}",
        "word_count": word_count,
    })


@mcp.tool()
def get_chapter(chapter_number: int) -> str:
    """Read a chapter by number.

    Args:
        chapter_number: The chapter number to read
    """
    root = _project_root()
    filename = f"chapter-{chapter_number:03d}.md"
    chapter_path = root / "chapters" / filename

    if not chapter_path.exists():
        return json.dumps({"error": "not_found", "message": f"Chapter {chapter_number} not found."})

    content = _read_text(chapter_path)
    word_count = len(content.split())

    return json.dumps({
        "chapter_number": chapter_number,
        "content": content,
        "word_count": word_count,
        "file": f"chapters/{filename}",
    })


@mcp.tool()
def list_chapters() -> str:
    """List all chapters in the project with word counts."""
    root = _project_root()
    chapters_dir = root / "chapters"

    if not chapters_dir.exists():
        return json.dumps({"chapters": [], "message": "No chapters directory found."})

    chapters = []
    total_words = 0
    for f in sorted(chapters_dir.glob("chapter-*.md")):
        content = f.read_text(encoding="utf-8")
        wc = len(content.split())
        total_words += wc
        # Extract title from first line
        first_line = content.split("\n")[0] if content else ""
        chapters.append({
            "file": f.name,
            "title": first_line.lstrip("# ").strip(),
            "word_count": wc,
        })

    return json.dumps({
        "chapters": chapters,
        "count": len(chapters),
        "total_words": total_words,
    })


# ---------------------------------------------------------------------------
# FREE TOOLS — World Building
# ---------------------------------------------------------------------------

@mcp.tool()
def create_world_entry(
    name: str,
    entry_type: str = "location",
    content: str = "",
) -> str:
    """Create a world-building entry (location, faction, magic system, etc.).

    Args:
        name: Name of the world-building element
        entry_type: Type of entry (location, faction, magic_system, culture, history, species, item)
        content: Detailed description content (markdown)
    """
    root = _project_root()
    slug = _slug(name)
    entry_path = root / "worldbuilding" / f"{slug}.md"

    if entry_path.exists():
        return json.dumps({"error": "exists", "message": f"World entry '{name}' already exists."})

    if not content:
        content = f"# {name}\n\n"
        content += f"**Type**: {entry_type}\n\n"
        content += "## Description\n\n[Describe this element]\n\n"

        if entry_type == "location":
            content += "## Geography\n\n\n## Notable Features\n\n\n## History\n\n\n## Current Control\n\n"
        elif entry_type == "faction":
            content += "## Leadership\n\n\n## Members\n\n\n## Goals\n\n\n## Relationships\n\n"
        elif entry_type == "magic_system":
            content += "## Rules\n\n\n## Stages/Tiers\n\n\n## Limitations\n\n\n## Cost\n\n"
        elif entry_type == "culture":
            content += "## Customs\n\n\n## Beliefs\n\n\n## Social Structure\n\n"
        elif entry_type == "species":
            content += "## Traits\n\n\n## Abilities\n\n\n## Culture\n\n\n## Lifespan\n\n"
        elif entry_type == "item":
            content += "## Properties\n\n\n## Origin\n\n\n## Current Owner\n\n"

    _write_text(entry_path, content)

    return json.dumps({
        "status": "success",
        "message": f"World entry '{name}' ({entry_type}) created.",
        "file": f"worldbuilding/{slug}.md",
    })


@mcp.tool()
def get_world_entry(name: str) -> str:
    """Read a world-building entry by name.

    Args:
        name: Name of the world-building element
    """
    root = _project_root()
    slug = _slug(name)
    entry_path = root / "worldbuilding" / f"{slug}.md"

    if not entry_path.exists():
        # Try partial match
        world_dir = root / "worldbuilding"
        if world_dir.exists():
            for f in world_dir.glob("*.md"):
                if slug in f.stem:
                    entry_path = f
                    break

    if not entry_path.exists():
        return json.dumps({"error": "not_found", "message": f"World entry '{name}' not found."})

    return json.dumps({
        "name": name,
        "content": _read_text(entry_path),
        "file": entry_path.name,
    })


@mcp.tool()
def list_world_entries() -> str:
    """List all world-building entries in the project."""
    root = _project_root()
    world_dir = root / "worldbuilding"

    if not world_dir.exists():
        return json.dumps({"entries": [], "message": "No worldbuilding directory found."})

    entries = []
    for f in sorted(world_dir.glob("*.md")):
        content = f.read_text(encoding="utf-8")
        # Extract type
        entry_type = ""
        for line in content.split("\n"):
            if "**Type**:" in line:
                entry_type = line.split("**Type**:")[-1].strip()
                break
        entries.append({
            "name": f.stem.replace("-", " ").title(),
            "file": f.name,
            "type": entry_type,
        })

    return json.dumps({"entries": entries, "count": len(entries)})


@mcp.tool()
def get_style_guide() -> str:
    """Get the webnovel writing style guide with pacing, prose, and cliffhanger advice.

    Returns the complete style guide covering chapter length, scene structure,
    show-don't-tell, dialogue rules, cliffhanger types, and common mistakes.
    """
    return _load_template("style-guide.md")


# ---------------------------------------------------------------------------
# PRO TOOLS — Foreshadowing (requires license)
# ---------------------------------------------------------------------------

@mcp.tool()
def track_foreshadowing(
    element_id: str,
    description: str,
    planted_chapter: int,
    element_type: str = "chekhov_gun",
    payoff_planned_chapter: int = 0,
    hint: str = "",
) -> str:
    """[PRO] Add or update a foreshadowing element for tracking.

    Track planted seeds, hints, and planned payoffs to ensure nothing is forgotten
    across hundreds of chapters.

    Args:
        element_id: Unique ID for this element (e.g. 'jade-pendant', 'prophecy-1')
        description: What was planted or hinted at
        planted_chapter: Chapter where this was first planted
        element_type: Type (chekhov_gun, mystery_box, prophecy, promise, red_herring)
        payoff_planned_chapter: Chapter where payoff is planned (0 if undecided)
        hint: The specific hint text planted in this chapter
    """
    err = require_license("track_foreshadowing")
    if err:
        return err

    root = _project_root()
    tracker_path = root / "metadata" / "foreshadowing.json"

    if tracker_path.exists():
        tracker = _read_json(tracker_path)
    else:
        tracker = json.loads(_load_template("foreshadowing-tracker.json"))

    # Check if element exists
    existing = None
    for i, el in enumerate(tracker["foreshadowing_elements"]):
        if el["id"] == element_id:
            existing = i
            break

    if existing is not None:
        # Add hint to existing element
        if hint:
            tracker["foreshadowing_elements"][existing]["hints"].append({
                "chapter": planted_chapter,
                "hint": hint,
            })
        if payoff_planned_chapter:
            tracker["foreshadowing_elements"][existing]["payoff_planned_chapter"] = payoff_planned_chapter
    else:
        # Create new element
        new_element = {
            "id": element_id,
            "type": element_type,
            "planted_chapter": planted_chapter,
            "description": description,
            "hints": [],
            "payoff_planned_chapter": payoff_planned_chapter,
            "payoff_delivered_chapter": None,
            "resolution": "",
            "status": "planted",
        }
        if hint:
            new_element["hints"].append({"chapter": planted_chapter, "hint": hint})
        tracker["foreshadowing_elements"].append(new_element)

    _write_json(tracker_path, tracker)

    return json.dumps({
        "status": "success",
        "message": f"Foreshadowing '{element_id}' tracked.",
        "element_id": element_id,
        "total_elements": len(tracker["foreshadowing_elements"]),
    })


@mcp.tool()
def get_foreshadowing_report(
    status_filter: str = "",
    chapter: int = 0,
) -> str:
    """[PRO] Get a report of all foreshadowing elements, due payoffs, and resolved items.

    Args:
        status_filter: Filter by status (planted, resolved, abandoned) or empty for all
        chapter: If provided, highlights elements due for payoff around this chapter
    """
    err = require_license("get_foreshadowing_report")
    if err:
        return err

    root = _project_root()
    tracker_path = root / "metadata" / "foreshadowing.json"

    if not tracker_path.exists():
        return json.dumps({"elements": [], "message": "No foreshadowing tracker found."})

    tracker = _read_json(tracker_path)
    elements = tracker.get("foreshadowing_elements", [])

    if status_filter:
        elements = [e for e in elements if e.get("status") == status_filter]

    due_soon = []
    if chapter:
        for e in elements:
            planned = e.get("payoff_planned_chapter", 0)
            if planned and abs(planned - chapter) <= 10 and e.get("status") == "planted":
                due_soon.append(e)

    return json.dumps({
        "elements": elements,
        "total": len(elements),
        "planted": len([e for e in elements if e.get("status") == "planted"]),
        "resolved": len([e for e in elements if e.get("status") == "resolved"]),
        "due_soon": due_soon,
        "plot_threads": tracker.get("plot_threads", []),
    })


@mcp.tool()
def run_continuity_check() -> str:
    """[PRO] Scan the project for potential continuity issues.

    Checks for: overdue foreshadowing, stale characters, timeline gaps,
    and characters not updated in many chapters.
    """
    err = require_license("run_continuity_check")
    if err:
        return err

    root = _project_root()
    issues = []

    # Check novel.json exists
    novel_path = root / "novel.json"
    if not novel_path.exists():
        return json.dumps({"error": "no_project", "message": "No project found."})

    novel = _read_json(novel_path)
    current_ch = novel.get("current_chapter", 0)

    # Check foreshadowing for overdue payoffs
    fs_path = root / "metadata" / "foreshadowing.json"
    if fs_path.exists():
        tracker = _read_json(fs_path)
        for el in tracker.get("foreshadowing_elements", []):
            if el.get("status") == "planted":
                planned = el.get("payoff_planned_chapter", 0)
                if planned and current_ch > planned + 5:
                    issues.append({
                        "type": "overdue_foreshadowing",
                        "severity": "warning",
                        "element": el["id"],
                        "message": f"Foreshadowing '{el['id']}' was due at chapter {planned}, now at {current_ch}.",
                    })

    # Check for stale character sheets
    meta_dir = root / "metadata"
    if meta_dir.exists():
        for f in meta_dir.glob("*-changelog.json"):
            changelog = _read_json(f)
            last_ch = changelog.get("current_state", {}).get("last_updated_chapter", 0)
            if current_ch - last_ch > 20:
                issues.append({
                    "type": "stale_character",
                    "severity": "info",
                    "character": changelog.get("character_name", f.stem),
                    "message": f"Character '{changelog.get('character_name', f.stem)}' hasn't been updated since chapter {last_ch}.",
                })

    # Check chapter sequence for gaps
    chapters_dir = root / "chapters"
    if chapters_dir.exists():
        chapter_nums = []
        for f in chapters_dir.glob("chapter-*.md"):
            try:
                num = int(f.stem.split("-")[1])
                chapter_nums.append(num)
            except (IndexError, ValueError):
                pass
        chapter_nums.sort()
        for i in range(len(chapter_nums) - 1):
            if chapter_nums[i + 1] - chapter_nums[i] > 1:
                issues.append({
                    "type": "chapter_gap",
                    "severity": "warning",
                    "message": f"Gap between chapter {chapter_nums[i]} and {chapter_nums[i+1]}.",
                })

    return json.dumps({
        "current_chapter": current_ch,
        "issues": issues,
        "issue_count": len(issues),
        "status": "clean" if not issues else "issues_found",
    })


# ---------------------------------------------------------------------------
# PRO TOOLS — Timeline
# ---------------------------------------------------------------------------

@mcp.tool()
def track_timeline(
    chapter: int,
    story_date: str,
    events: str,
    time_elapsed: str = "",
    notes: str = "",
) -> str:
    """[PRO] Add a timeline entry for story chronology tracking.

    Args:
        chapter: Chapter number
        story_date: In-story date (e.g. "Year 1, Month 3, Day 15")
        events: JSON array of events, e.g. '["Battle at the gate", "Hero meets mentor"]'
        time_elapsed: Time elapsed since story start (e.g. "45 days")
        notes: Additional notes
    """
    err = require_license("track_timeline")
    if err:
        return err

    root = _project_root()
    timeline_path = root / "metadata" / "timeline.json"

    if timeline_path.exists():
        timeline = _read_json(timeline_path)
    else:
        timeline = json.loads(_load_template("timeline.json"))

    try:
        event_list = json.loads(events)
    except json.JSONDecodeError:
        event_list = [events]

    entry = {
        "chapter": chapter,
        "story_date": story_date,
        "events": event_list,
        "time_elapsed_since_story_start": time_elapsed,
        "notes": notes,
    }

    timeline["story_timeline"].append(entry)
    timeline["time_tracking"]["current_date"] = story_date
    if time_elapsed:
        timeline["time_tracking"]["total_time_elapsed"] = time_elapsed

    _write_json(timeline_path, timeline)

    return json.dumps({
        "status": "success",
        "message": f"Timeline entry for chapter {chapter} added.",
        "total_entries": len(timeline["story_timeline"]),
    })


@mcp.tool()
def get_timeline() -> str:
    """[PRO] Get the full story timeline with all events and time tracking."""
    err = require_license("get_timeline")
    if err:
        return err

    root = _project_root()
    timeline_path = root / "metadata" / "timeline.json"

    if not timeline_path.exists():
        return json.dumps({"timeline": [], "message": "No timeline found. Use track_timeline to start."})

    return json.dumps(_read_json(timeline_path))


# ---------------------------------------------------------------------------
# PRO TOOLS — LitRPG Stats
# ---------------------------------------------------------------------------

@mcp.tool()
def create_litrpg_stats(
    character_name: str,
    system_name: str = "The System",
    level: int = 1,
    character_class: str = "None",
    race: str = "Human",
    custom_stats: str = "",
) -> str:
    """[PRO] Create a LitRPG stat block for a character with full RPG tracking.

    Tracks level, stats, skills, inventory, equipment, quests, and progression history.

    Args:
        character_name: Character name
        system_name: Name of the game/system (e.g. "The System", "Akashic Records")
        level: Starting level
        character_class: Starting class
        race: Character race
        custom_stats: Optional JSON of custom primary stats to override defaults
    """
    err = require_license("create_litrpg_stats")
    if err:
        return err

    root = _project_root()
    slug = _slug(character_name)
    stats_dir = root / "metadata" / "litrpg-stats"
    stats_path = stats_dir / f"{slug}.json"

    if stats_path.exists():
        return json.dumps({"error": "exists", "message": f"LitRPG stats for '{character_name}' already exist."})

    stats = json.loads(_load_template("litrpg-stats.json"))
    stats["character_name"] = character_name
    stats["system_name"] = system_name
    stats["basic_info"]["level"] = level
    stats["basic_info"]["class"] = character_class
    stats["basic_info"]["race"] = race

    if custom_stats:
        try:
            custom = json.loads(custom_stats)
            stats["primary_stats"].update(custom)
        except json.JSONDecodeError:
            pass

    _write_json(stats_path, stats)

    return json.dumps({
        "status": "success",
        "message": f"LitRPG stats for '{character_name}' created.",
        "file": f"metadata/litrpg-stats/{slug}.json",
    })


@mcp.tool()
def update_litrpg_stats(
    character_name: str,
    chapter: int,
    changes: str,
    event_description: str = "Stats updated",
) -> str:
    """[PRO] Update LitRPG stats after level-ups, equipment changes, skill gains, etc.

    Args:
        character_name: Character name
        chapter: Chapter where changes occur
        changes: JSON of changes, e.g. '{"level": 5, "strength.base": 15, "new_skill": {"name": "Fireball", "level": 1}}'
        event_description: What caused the change (e.g. "Defeated Goblin King, level up")
    """
    err = require_license("update_litrpg_stats")
    if err:
        return err

    root = _project_root()
    slug = _slug(character_name)
    stats_path = root / "metadata" / "litrpg-stats" / f"{slug}.json"

    if not stats_path.exists():
        return json.dumps({"error": "not_found", "message": f"No LitRPG stats for '{character_name}'."})

    stats = _read_json(stats_path)
    try:
        change_dict = json.loads(changes)
    except json.JSONDecodeError:
        return json.dumps({"error": "invalid_json", "message": "Changes must be valid JSON."})

    change_record = {"chapter": chapter, "event": event_description, "changes": {}}

    for key, value in change_dict.items():
        if key == "level":
            old = stats["basic_info"]["level"]
            stats["basic_info"]["level"] = value
            change_record["changes"]["level"] = {"old": old, "new": value}
        elif key == "class":
            stats["basic_info"]["class"] = value
        elif "." in key:
            # Handle nested keys like "strength.base"
            parts = key.split(".")
            if parts[0] in stats.get("primary_stats", {}):
                old = stats["primary_stats"][parts[0]].get(parts[1], 0)
                stats["primary_stats"][parts[0]][parts[1]] = value
                # Recalculate total
                s = stats["primary_stats"][parts[0]]
                s["total"] = s.get("base", 0) + s.get("bonus", 0)
                change_record["changes"][key] = {"old": old, "new": value}
        elif key == "new_skill":
            if isinstance(value, dict):
                stats["skills"].append(value)
                change_record["changes"]["new_skill"] = value.get("name", "unknown")

    stats["stat_history"].append(change_record)
    stats["last_updated_chapter"] = chapter
    _write_json(stats_path, stats)

    return json.dumps({
        "status": "success",
        "message": f"LitRPG stats for '{character_name}' updated at chapter {chapter}.",
        "changes": change_record,
    })


# ---------------------------------------------------------------------------
# PRO TOOLS — Romance Tracker
# ---------------------------------------------------------------------------

@mcp.tool()
def create_romance_tracker(
    character_1: str,
    character_2: str,
    arc_type: str = "slow_burn",
    target_chapters: int = 200,
) -> str:
    """[PRO] Create a romance arc tracker for a character pairing.

    Tracks relationship stages, romantic moments, obstacles, and pacing
    for slow-burn and other romance arcs.

    Args:
        character_1: First character name
        character_2: Second character name
        arc_type: Romance arc type (slow_burn, enemies_to_lovers, friends_to_lovers, etc.)
        target_chapters: Target chapters to relationship resolution
    """
    err = require_license("create_romance_tracker")
    if err:
        return err

    root = _project_root()
    slug = f"{_slug(character_1)}-{_slug(character_2)}"
    tracker_dir = root / "metadata" / "romance-arcs"
    tracker_path = tracker_dir / f"{slug}.json"

    if tracker_path.exists():
        return json.dumps({"error": "exists", "message": f"Romance tracker for this pairing already exists."})

    tracker = json.loads(_load_template("romance-tracker.json"))
    tracker["romance_arc"]["pairing"]["character_1"] = character_1
    tracker["romance_arc"]["pairing"]["character_2"] = character_2
    tracker["romance_arc"]["arc_type"] = arc_type
    tracker["romance_arc"]["target_chapters_to_resolution"] = target_chapters

    _write_json(tracker_path, tracker)

    return json.dumps({
        "status": "success",
        "message": f"Romance tracker for '{character_1}' x '{character_2}' created.",
        "file": f"metadata/romance-arcs/{slug}.json",
    })


@mcp.tool()
def update_romance_tracker(
    character_1: str,
    character_2: str,
    chapter: int,
    stage: str = "",
    moment_type: str = "",
    moment_description: str = "",
    notes: str = "",
) -> str:
    """[PRO] Update a romance arc tracker with new developments.

    Args:
        character_1: First character name
        character_2: Second character name
        chapter: Chapter number
        stage: New relationship stage if changed (strangers, acquaintances, reluctant_allies, growing_respect, denial, tension, confession_or_revelation, together)
        moment_type: Type of romantic moment (tension, jealousy, vulnerability, comfort, almost_kiss, confession)
        moment_description: Description of what happened
        notes: Additional notes
    """
    err = require_license("update_romance_tracker")
    if err:
        return err

    root = _project_root()
    slug = f"{_slug(character_1)}-{_slug(character_2)}"
    tracker_path = root / "metadata" / "romance-arcs" / f"{slug}.json"

    if not tracker_path.exists():
        return json.dumps({"error": "not_found", "message": "Romance tracker not found."})

    tracker = _read_json(tracker_path)

    if stage:
        old_stage = tracker["romance_arc"]["current_relationship_stage"]
        if old_stage in tracker["stages"]:
            tracker["stages"][old_stage]["chapter_ended"] = chapter
        tracker["romance_arc"]["current_relationship_stage"] = stage
        if stage in tracker["stages"]:
            tracker["stages"][stage]["chapter_started"] = chapter

    if moment_type and moment_description:
        tracker["romantic_moments_log"].append({
            "chapter": chapter,
            "type": moment_type,
            "description": moment_description,
        })

    if notes:
        tracker["notes"] = notes

    _write_json(tracker_path, tracker)

    return json.dumps({
        "status": "success",
        "message": f"Romance tracker updated at chapter {chapter}.",
        "current_stage": tracker["romance_arc"]["current_relationship_stage"],
    })


# ---------------------------------------------------------------------------
# PRO TOOLS — Export
# ---------------------------------------------------------------------------

@mcp.tool()
def export_project_summary() -> str:
    """[PRO] Export a comprehensive project summary for backup or sharing.

    Generates a complete overview including project stats, all characters,
    world entries, chapter list, and metadata status.
    """
    err = require_license("export_project_summary")
    if err:
        return err

    root = _project_root()
    novel_path = root / "novel.json"

    if not novel_path.exists():
        return json.dumps({"error": "no_project", "message": "No project found."})

    novel = _read_json(novel_path)
    summary = {
        "exported_at": _now(),
        "project": {
            "title": novel.get("title"),
            "author": novel.get("author"),
            "genre": novel.get("genre"),
            "current_chapter": novel.get("current_chapter", 0),
            "total_words": novel.get("total_words", 0),
        },
        "characters": [],
        "world_entries": [],
        "chapters": [],
        "metadata_files": [],
    }

    # Characters
    chars_dir = root / "characters"
    if chars_dir.exists():
        for f in sorted(chars_dir.glob("*.md")):
            summary["characters"].append(f.stem.replace("-", " ").title())

    # World entries
    world_dir = root / "worldbuilding"
    if world_dir.exists():
        for f in sorted(world_dir.glob("*.md")):
            summary["world_entries"].append(f.stem.replace("-", " ").title())

    # Chapters
    chapters_dir = root / "chapters"
    if chapters_dir.exists():
        for f in sorted(chapters_dir.glob("chapter-*.md")):
            wc = len(f.read_text(encoding="utf-8").split())
            summary["chapters"].append({"file": f.name, "words": wc})

    # Metadata
    meta_dir = root / "metadata"
    if meta_dir.exists():
        for f in meta_dir.rglob("*.json"):
            summary["metadata_files"].append(str(f.relative_to(root)))

    # Write summary to file
    summary_path = root / "project-summary.json"
    _write_json(summary_path, summary)

    return json.dumps({
        "status": "success",
        "message": "Project summary exported.",
        "file": "project-summary.json",
        "summary": summary,
    })


# ---------------------------------------------------------------------------
# RESOURCES — Templates
# ---------------------------------------------------------------------------

@mcp.resource("template://novel-config")
def get_novel_template() -> str:
    """Template for novel.json project configuration file."""
    return _load_template("novel.json")


@mcp.resource("template://litconfig")
def get_litconfig_template() -> str:
    """Template for litconfig.json structural metadata file."""
    return _load_template("litconfig.json")


@mcp.resource("template://character-sheet")
def get_character_template() -> str:
    """Template for character sheet markdown file."""
    return _load_template("character-sheet.md")


@mcp.resource("template://chapter-structure")
def get_chapter_template() -> str:
    """Template for chapter structure with scene breakdown."""
    return _load_template("chapter-template.md")


@mcp.resource("template://world-state")
def get_world_state_template() -> str:
    """Template for world state tracking JSON file."""
    return _load_template("world-state.json")


@mcp.resource("template://style-guide")
def get_style_guide_resource() -> str:
    """Complete webnovel writing style guide with pacing and prose advice."""
    return _load_template("style-guide.md")


# ---------------------------------------------------------------------------
# PROMPTS — Writing Assistance
# ---------------------------------------------------------------------------

@mcp.prompt()
def write_chapter(
    chapter_number: int,
    pov_character: str = "",
    arc: str = "",
    key_events: str = "",
    cliffhanger_type: str = "",
) -> str:
    """Guided chapter writing prompt with consistency checks and structure.

    Args:
        chapter_number: The chapter number to write
        pov_character: POV character for this chapter
        arc: Current arc name
        key_events: Key events that should happen in this chapter
        cliffhanger_type: Type of cliffhanger (action_interruption, revelation_cut, question_raised, threat_arrival, choice_point, false_victory, time_bomb)
    """
    prompt = f"""Write Chapter {chapter_number} of the webnovel.

## Before Writing
1. Check the character sheets for all characters appearing in this chapter
2. Review the world state for consistency
3. Check the foreshadowing tracker for seeds to plant or pay off

## Chapter Requirements
- **POV**: {pov_character or '[Specify POV character]'}
- **Arc**: {arc or '[Current arc]'}
- **Key Events**: {key_events or '[Specify what should happen]'}
- **Cliffhanger**: {cliffhanger_type or 'Choose appropriate type'}
- **Word Count Target**: 2000-3000 words

## Structure
Follow the standard chapter template:
1. **Opening Hook** (1-2 paragraphs): Immediate action, dialogue, or intrigue
2. **Rising Action** (60%): Advance plot through action and dialogue
3. **Climax** (15%): Peak emotional or action moment
4. **Revelation/Twist** (10%): New information that reframes understanding
5. **Cliffhanger Ending** (15%): End at maximum tension

## Style Rules
- Show don't tell for emotions
- Action scenes: short sentences, visceral verbs
- Dialogue: character-specific speech patterns
- Balance: 60% action/dialogue, 30% world-building, 10% internal thought

## After Writing
1. Save the chapter with save_chapter
2. Update character sheets if any changes occurred
3. Update foreshadowing tracker if seeds were planted/paid off
4. Note any timeline events
"""
    return prompt


@mcp.prompt()
def create_character_prompt(
    name: str = "",
    role: str = "",
    genre: str = "",
) -> str:
    """Guided character creation prompt for detailed character development.

    Args:
        name: Character name (or empty to brainstorm)
        role: Character role (protagonist, antagonist, supporting, mentor, love_interest)
        genre: Genre context (xianxia, litrpg, romance, etc.)
    """
    return f"""Create a detailed character for the webnovel.

## Character Basics
- **Name**: {name or '[Create a fitting name]'}
- **Role**: {role or '[Specify: protagonist, antagonist, supporting, mentor, love_interest]'}
- **Genre Context**: {genre or '[Specify genre for appropriate tropes]'}

## Development Requirements
1. **Appearance**: Vivid, distinctive features that readers will remember
2. **Personality**: 3-4 core traits that create internal conflict
3. **Motivation**: A compelling goal that drives the character's actions
4. **Background**: History that explains who they are now
5. **Speech Pattern**: How they talk differently from other characters
6. **Relationships**: Key connections to other characters
7. **Growth Arc**: How they will change through the story
8. **Power/Abilities**: If applicable, their starting abilities and progression path

## After Creation
Use create_character to save the character sheet to the project.
"""


@mcp.prompt()
def plan_arc(
    arc_number: int = 1,
    arc_name: str = "",
    chapter_range: str = "",
) -> str:
    """Arc planning prompt for structuring story arcs.

    Args:
        arc_number: The arc number
        arc_name: Name/theme of the arc
        chapter_range: Chapter range (e.g. "1-40")
    """
    return f"""Plan Arc {arc_number}: {arc_name or '[Arc Name]'}

## Arc Overview
- **Chapters**: {chapter_range or '[Start-End]'}
- **Theme**: What is the core theme/conflict of this arc?

## Arc Structure
1. **Setup** (first 20%): Establish the arc's central conflict and stakes
2. **Rising Action** (next 30%): Escalate through challenges and revelations
3. **Midpoint Twist** (middle): Major revelation or reversal that raises stakes
4. **Complications** (next 30%): Everything gets harder, allies tested, new threats
5. **Climax** (last 15%): Final confrontation or resolution of arc conflict
6. **Aftermath** (last 5%): Set up next arc, show consequences

## Key Questions
- What is the protagonist's goal in this arc?
- What is the main obstacle?
- Which characters are introduced or developed?
- What foreshadowing seeds should be planted?
- How does the protagonist grow or change?
- What is the arc's major twist?
- How does it connect to the overall series plot?

## Deliverables
After planning, create an arc outline file in the arcs/ folder.
"""


@mcp.prompt()
def brainstorm_story(
    genre: str = "",
    tropes: str = "",
    setting: str = "",
) -> str:
    """Story concept brainstorming prompt for new webnovel ideas.

    Args:
        genre: Target genre (xianxia, litrpg, progression fantasy, romance, fanfiction)
        tropes: Desired tropes (comma-separated)
        setting: World setting preference
    """
    return f"""Brainstorm a webnovel concept.

## Parameters
- **Genre**: {genre or '[Specify: xianxia, litrpg, progression fantasy, romance, fanfiction, etc.]'}
- **Desired Tropes**: {tropes or '[e.g., weak-to-strong, hidden talent, enemies-to-lovers]'}
- **Setting**: {setting or '[e.g., ancient China-inspired, game world, modern fantasy]'}

## Brainstorm These Elements
1. **Premise**: One-sentence hook that would make readers click
2. **Protagonist**: Who are they, what makes them unique?
3. **Power System**: How does power work in this world? (if applicable)
4. **Central Conflict**: What is the overarching series conflict?
5. **Opening Scene**: How does Chapter 1 start?
6. **First Arc**: What happens in the first major arc?
7. **Unique Selling Point**: What makes this different from similar stories?
8. **Target Audience**: Who will love this story?

## Platform Considerations
- **RoyalRoad**: Emphasize progression, stats, game elements
- **Webnovel**: Emphasize cultivation, face-slapping, power fantasy
- **ScribbleHub**: Diverse genres welcome, isekai popular
- **Wattpad/AO3**: Romance, fanfiction, character-driven stories

## After Brainstorming
Use init_project to set up the project structure.
"""


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main():
    """Run the webnovel MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
