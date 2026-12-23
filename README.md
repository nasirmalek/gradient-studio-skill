# Gradient Studio (agent skill)

Gradients, animated gradients, logo tiles and posters, made by your AI agent for your brand.

- 5 styles: glow, mesh, linear, radial, conic, with any number of colors
- Animated gradients with pure CSS or video export
- Poster editor with text, images, per-word colors, undo and redo
- Works as a plain HTML tool too: open `gradient-studio/assets/studio.html`

## Install

**Claude Code**

```bash
git clone <this-repo-url>
mkdir -p ~/.claude/skills
cp -r <repo-folder>/gradient-studio ~/.claude/skills/
```

**Claude app:** zip the `gradient-studio` folder and upload it as a skill.

**Other agents:** copy the folder into your project and add this line to `AGENTS.md`
(or your agent's rules file):

```
For gradients, logos or posters, follow gradient-studio/SKILL.md.
```

## Use

> Make an animated gradient hero for my website.

The agent asks for your name, colors, style, font and so on, then builds the files.

## Without an agent

```bash
python3 gradient-studio/scripts/make.py gradient-studio/examples/brief.json --out out --export
```

Export needs `pip install playwright && playwright install chromium`.
