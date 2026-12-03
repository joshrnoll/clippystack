<p align="center"><img src="assets/logo.png" alt="clippystack logo: a paperclip in uniform, saluting" width="200"></p>

# Clippystack

Skills for coding agents in `.agents/skills/`, with supporting scripts and references. Some skills require additional tools or local configuration; see each `SKILL.md`.

Start rigorous work with `/clippy`. It routes the task to a playbook in `clippy/playbooks/` and applies the `principle-*` skills the playbook names. The principle skills are not invoked directly.

## Why "clippy"?

I called it clippy because my nickname at work is "Sergeant Clippy." I came to the company through SkillBridge, the DoD program that lets service members intern at civilian companies before they leave the military, and the name stuck. That's also why the logo is a paperclip in uniform, saluting.

## Install

Skills reference each other by path, so install all of them.

### Skills CLI

Requires Node.js and Git. Use the [Skills CLI](https://github.com/vercel-labs/skills) to install every skill for all detected coding agents (such as Claude Code, Codex, pi, OpenCode, and Antigravity):

```sh
npx skills add https://github.com/joshrnoll/clippystack.git --global --skill '*' -y
```

To update installed skills, add new ones, and prompt to remove any deleted upstream, run `npx skills update --global --discover` (without `-y`). Pass `--agent <name>` (or `--agent '*'` for all supported agents) to target specific agents, omit `--global` to install into the current project, or replace `'*'` with a skill name to install one skill.

### Cursor team marketplace

On a Teams or Enterprise plan, a team admin imports this repository as a team marketplace.

1. Open **Dashboard -> Plugins & MCPs**.
2. Under **Team Marketplaces**, select **Add Marketplace**.
3. Select **Import from Repo** and paste the repository URL.
4. Review the `clippystack` plugin, choose who can install it, and save.

Teammates then install the plugin from **Customize**. Teams can also turn on **Serve marketplace from Cursor** to distribute the plugin through Cursor.

### Local install

Copy or clone this repository into `~/.cursor/plugins/local/clippystack`. Cursor skips a symlink that points at a checkout outside that folder, so use a real copy. Reload the window, then confirm the skills in **Customize**.

On Enterprise, an admin turns on **Allow Local Plugin Imports** under **Dashboard -> Settings -> Security & Identity -> Marketplace and Plugins**. When a marketplace plugin with the same name is already installed, Cursor uses the marketplace copy.
