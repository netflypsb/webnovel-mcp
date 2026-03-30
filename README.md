# webnovel-mcp

MCP server for planning, writing, and managing webnovel projects with AI assistants.

Supports **xianxia**, **LitRPG**, **progression fantasy**, **romance**, **fanfiction**, and all serial fiction formats. Works with any MCP-compatible client (Claude Desktop, Windsurf, Cursor, etc.).

## Features

### Free Tier
- **Project scaffolding** — Initialize a complete webnovel project with `novel.json`, `litconfig.json`, folders, and outline
- **Character management** — Create, read, update, and list character sheets with change tracking
- **Chapter management** — Create outlines, save chapters, track word counts
- **World-building** — Manage locations, factions, magic systems, cultures, and more
- **Style guide** — Built-in webnovel writing guide with pacing, prose, and cliffhanger advice
- **Templates** — Access templates for novels, characters, chapters, and world-building via MCP resources
- **Writing prompts** — Guided prompts for chapter writing, character creation, arc planning, and brainstorming

### Pro Tier ($9.99 one-time)
- **Foreshadowing tracker** — Track planted seeds, hints, and planned payoffs across hundreds of chapters
- **Continuity checker** — Scan your project for overdue foreshadowing, stale characters, and chapter gaps
- **Timeline tracker** — Manage story chronology with events, dates, and time skips
- **LitRPG stat blocks** — Full RPG character tracking (level, stats, skills, inventory, equipment, quests)
- **Romance arc tracker** — Track relationship stages, romantic moments, and pacing for slow-burn arcs
- **Project export** — Generate comprehensive project summaries for backup and sharing

## Installation

### With uvx (recommended)
```bash
uvx webnovel-mcp
```

### With pip
```bash
pip install webnovel-mcp
```

## Configuration

### Claude Desktop / Windsurf / Cursor
Add to your MCP config:

```json
{
  "mcpServers": {
    "webnovel-mcp": {
      "command": "uvx",
      "args": ["webnovel-mcp"]
    }
  }
}
```

### With Pro license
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

Get your license key at [MCP Marketplace](https://mcp-marketplace.io/server/webnovel-mcp).

## Quick Start

1. **Initialize a project**: "Create a new xianxia webnovel called 'Path of the Immortal'"
2. **Create characters**: "Create the protagonist Lin Wei, a 16-year-old cultivator"
3. **Build the world**: "Create a world entry for the Azure Sky Sect"
4. **Write chapters**: "Write Chapter 1 with a strong opening hook and cliffhanger"

## Tools Reference

### Free Tools (14)
| Tool | Description |
|------|-------------|
| `init_project` | Scaffold a complete webnovel project |
| `get_project_status` | View project stats and progress |
| `create_character` | Create a character sheet |
| `get_character` | Read a character sheet |
| `list_characters` | List all characters |
| `update_character` | Update character attributes |
| `create_chapter_outline` | Generate a chapter outline |
| `save_chapter` | Save a written chapter |
| `get_chapter` | Read a chapter |
| `list_chapters` | List all chapters |
| `create_world_entry` | Create a world-building entry |
| `get_world_entry` | Read a world-building entry |
| `list_world_entries` | List world-building entries |
| `get_style_guide` | Get the writing style guide |

### Pro Tools (10)
| Tool | Description |
|------|-------------|
| `track_foreshadowing` | Track planted seeds and planned payoffs |
| `get_foreshadowing_report` | View foreshadowing status report |
| `run_continuity_check` | Scan for continuity issues |
| `track_timeline` | Add timeline entries |
| `get_timeline` | View story timeline |
| `create_litrpg_stats` | Create LitRPG stat blocks |
| `update_litrpg_stats` | Update LitRPG stats |
| `create_romance_tracker` | Create romance arc tracker |
| `update_romance_tracker` | Update romance progression |
| `export_project_summary` | Export project summary |

## Resources
| URI | Description |
|-----|-------------|
| `template://novel-config` | novel.json template |
| `template://litconfig` | litconfig.json template |
| `template://character-sheet` | Character sheet template |
| `template://chapter-structure` | Chapter structure template |
| `template://world-state` | World state template |
| `template://style-guide` | Writing style guide |

## Prompts
| Prompt | Description |
|--------|-------------|
| `write-chapter` | Guided chapter writing with consistency checks |
| `create-character` | Guided character creation |
| `plan-arc` | Arc planning and structure |
| `brainstorm-story` | Story concept brainstorming |

## License

MIT License. See [LICENSE](LICENSE) for details.

## Links

- [MCP Marketplace Listing](https://mcp-marketplace.io/server/webnovel-mcp)
- [GitHub Repository](https://github.com/netflypsb/webnovel-mcp)
- [Model Context Protocol](https://modelcontextprotocol.io)
