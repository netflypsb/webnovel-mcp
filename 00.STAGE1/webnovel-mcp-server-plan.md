# Webnovel MCP Server — Development Plan

## 1. Project Overview

**Name**: `webnovel-mcp`  
**Marketplace Slug**: `webnovel-mcp`  
**Category**: Content & Media  
**Target Market**: Webnovel authors, fanfiction writers, serial fiction enthusiasts  
**Platforms Used By Audience**: RoyalRoad, Webnovel, ScribbleHub, Wattpad, AO3  
**Language**: Python 3.10+ (FastMCP SDK)  
**Transport**: stdio (local MCP server)  
**License Model**: Freemium (generous free tier + Pro tier via MCP Marketplace license keys)

## 2. Market Research Summary

### Target Audience
- **Webnovel authors** writing serial fiction (xianxia, cultivation, LitRPG, progression fantasy)
- **Fanfiction writers** on AO3, Wattpad, and similar platforms
- **Indie authors** publishing on RoyalRoad and ScribbleHub
- **Writing hobbyists** who want structured project management for long-form fiction

### Pain Points Solved
1. **Continuity errors** across hundreds of chapters (forgotten character details, power level inconsistencies)
2. **No structured project scaffolding** for webnovels — authors use ad-hoc folders or nothing
3. **Foreshadowing tracking** — planted seeds get forgotten and never pay off
4. **Character sheet management** — tracking dozens of characters across arcs
5. **World-building consistency** — political states, geography, timeline contradictions
6. **Genre-specific needs** — cultivation systems, LitRPG stats, romance arc pacing

### Competitive Landscape
- No existing MCP server targets creative/fiction writing
- General writing tools (Scrivener, Campfire) cost $40-200 but are not AI-integrated
- AI writing assistants (NovelAI, Sudowrite) cost $10-25/mo but lack project structure
- **Gap**: No MCP tool that gives AI assistants structured webnovel project management

## 3. Freemium Tier Design

### Pricing Decision
- **Free tier**: Generous — covers core project management, basic templates, chapter writing support
- **Pro tier**: $9.99 one-time purchase — advanced features for serious authors
- **Rationale**: $9.99 is below the impulse-buy threshold, competitive with writing tool add-ons, and one-time removes subscription fatigue for hobbyists

### Free Tier (14 tools, 6 resources, 4 prompts)
Core tools that are genuinely useful on their own:

**Tools (FREE)**:
1. `init_project` — Scaffold a complete webnovel project structure
2. `get_project_status` — View current project stats (chapters, word count, arc progress)
3. `create_character` — Create a new character sheet from template
4. `get_character` — Read a character sheet
5. `list_characters` — List all characters in the project
6. `update_character` — Update a character's attributes after story events
7. `create_chapter_outline` — Generate a chapter outline from template
8. `save_chapter` — Save a written chapter to the project
9. `get_chapter` — Read a chapter from the project
10. `list_chapters` — List all chapters
11. `create_world_entry` — Create a world-building entry (location, faction, magic system)
12. `get_world_entry` — Read a world-building entry
13. `list_world_entries` — List all world-building entries
14. `get_style_guide` — Get the webnovel writing style guide

**Resources (FREE)**:
1. `template://novel-config` — novel.json template
2. `template://litconfig` — litconfig.json template  
3. `template://character-sheet` — Character sheet markdown template
4. `template://chapter-structure` — Chapter structure template
5. `template://world-state` — World state JSON template
6. `template://style-guide` — Complete writing style guide

**Prompts (FREE)**:
1. `write-chapter` — Guided chapter writing prompt with consistency checks
2. `create-character` — Guided character creation prompt
3. `plan-arc` — Arc planning prompt
4. `brainstorm-story` — Story concept brainstorming prompt

### Pro Tier (10 additional tools — $9.99 one-time)
Advanced tools for power users writing 100+ chapter series:

**Tools (PRO)**:
1. `track_foreshadowing` — Add/update foreshadowing seeds with planned payoff chapters
2. `get_foreshadowing_report` — View all planted seeds, due payoffs, and resolved elements
3. `run_continuity_check` — Scan project for potential continuity errors
4. `track_timeline` — Manage story timeline events and time skips
5. `get_timeline` — View the chronological timeline
6. `create_litrpg_stats` — Create and manage LitRPG stat blocks for characters
7. `update_litrpg_stats` — Update stats after level-ups, equipment changes, etc.
8. `create_romance_tracker` — Create a romance arc tracker for character pairings
9. `update_romance_tracker` — Update romance progression stages and moments
10. `export_project_summary` — Export a comprehensive project summary for backups/sharing

### Why This Split Works
- **Free tier solves a real problem**: Authors can scaffold, write, and manage projects immediately
- **Pro tier is the natural next step**: Once you have 50+ chapters, you NEED foreshadowing tracking and continuity checks
- **Genre-specific trackers** (LitRPG, romance) are niche power-user features
- **Export** is a premium convenience feature

## 4. Technical Architecture

### Stack
- **Python 3.10+** with `mcp[cli]` (FastMCP)
- **mcp-marketplace-license** SDK for Pro tier gating
- **File-based storage** — all data stored as JSON/Markdown in user's project directory
- **No external APIs** — fully local, offline-capable (except license verification)

### Project Structure
```
webnovel-mcp/
├── src/
│   └── webnovel_mcp/
│       ├── __init__.py
│       ├── server.py          # Main MCP server entry point
│       ├── license.py         # License verification helper
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── project.py     # Project management tools (free)
│       │   ├── characters.py  # Character tools (free)
│       │   ├── chapters.py    # Chapter tools (free)
│       │   ├── worldbuilding.py # World-building tools (free)
│       │   ├── foreshadowing.py # Foreshadowing tools (pro)
│       │   ├── timeline.py    # Timeline tools (pro)
│       │   ├── litrpg.py      # LitRPG stats tools (pro)
│       │   ├── romance.py     # Romance tracker tools (pro)
│       │   └── export.py      # Export tools (pro)
│       ├── resources/
│       │   └── templates.py   # Template resources
│       ├── prompts/
│       │   └── writing.py     # Writing prompts
│       └── templates/         # Embedded template files
│           ├── novel.json
│           ├── litconfig.json
│           ├── character-sheet.md
│           ├── chapter-template.md
│           ├── world-state.json
│           ├── timeline.json
│           ├── foreshadowing-tracker.json
│           ├── litrpg-stats.json
│           ├── romance-tracker.json
│           └── style-guide.md
├── tests/
│   ├── test_free_tools.py
│   └── test_pro_tools.py
├── pyproject.toml
├── README.md
├── LAUNCHGUIDE.md
├── LICENSE
└── .env.example
```

### License Gating Implementation
Using `mcp-marketplace-license` SDK with per-tool gating:

```python
from mcp_marketplace_license import verify_license
import json

def require_license(tool_name: str) -> str | None:
    result = verify_license(slug="webnovel-mcp")
    if result.get("valid"):
        return None
    return json.dumps({
        "error": "premium_required",
        "message": f"'{tool_name}' requires a Pro license. "
                   "Get yours at https://mcp-marketplace.io/server/webnovel-mcp",
        "upgrade_url": "https://mcp-marketplace.io/server/webnovel-mcp"
    })
```

### MCP Server Config (for users)
```json
{
  "mcpServers": {
    "webnovel-mcp": {
      "command": "uvx",
      "args": ["webnovel-mcp"],
      "env": {
        "MCP_LICENSE_KEY": "mcp_live_..."
      }
    }
  }
}
```

Free users omit the `MCP_LICENSE_KEY` — all free tools work without it.

## 5. Implementation Plan

### Phase 1: Core Server Setup
1. Initialize Python project with pyproject.toml
2. Set up FastMCP server instance
3. Implement license verification helper
4. Embed all templates from webnovel-author skill

### Phase 2: Free Tools
5. Implement project management tools (init, status)
6. Implement character tools (create, get, list, update)
7. Implement chapter tools (outline, save, get, list)
8. Implement world-building tools (create, get, list)
9. Implement style guide tool

### Phase 3: Resources & Prompts
10. Register template resources
11. Register writing prompts

### Phase 4: Pro Tools
12. Implement foreshadowing tracking tools
13. Implement timeline tools
14. Implement LitRPG stats tools
15. Implement romance tracker tools
16. Implement export tool

### Phase 5: Testing & Polish
17. Test all tools with MCP Inspector
18. Test license gating (free tools work without key, pro tools gate correctly)
19. Write README.md
20. Fill LAUNCHGUIDE.md

### Phase 6: Publishing
21. Commit as v0.1.0
22. Push to GitHub
23. Submit to MCP Marketplace

## 6. File Storage Convention

All project data is stored in the user's working directory:
```
my-webnovel/
├── novel.json              # Master project config
├── litconfig.json          # Structural metadata
├── outline.md              # Master series outline
├── characters/
│   ├── protagonist.md      # Character sheets
│   └── antagonist.md
├── chapters/
│   ├── chapter-001.md      # Written chapters
│   └── chapter-002.md
├── worldbuilding/
│   ├── magic-system.md     # World entries
│   └── geography.md
├── metadata/
│   ├── foreshadowing.json  # PRO: Foreshadowing tracker
│   ├── timeline.json       # PRO: Timeline tracker
│   ├── litrpg-stats/       # PRO: LitRPG character stats
│   └── romance-arcs/       # PRO: Romance trackers
└── arcs/
    └── arc-001-outline.md  # Arc outlines
```

## 7. Success Metrics
- 100+ installs in first month (free tier drives discovery)
- 10%+ conversion to Pro tier
- 4.5+ star average rating
- Featured in Content & Media category on MCP Marketplace
