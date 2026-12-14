# SEO Audit Skill for Codex and Claude Code

[![Visit AI Builzone](https://img.shields.io/badge/AI_Builzone-Visit_website-6243e8)](https://aibuilzone.top/?utm_source=github&utm_medium=referral&utm_campaign=seo-audit-skill&utm_content=readme_badge) ![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab)

Find indexing conflicts, duplicate metadata and missing image descriptions. Get a prioritized report with evidence, suggested fixes and steps to verify each change.

[Install the skill](#install) · [View the sample audit](example/report.md) · [Run offline](#run-offline)

Use a web-enabled agent for live URLs or run the Python helper locally on saved HTML and static exports.

## Install

From this repository's root, copy the complete skill folder to your project's agent directory. Check for an existing installation first.

**Codex** (project scope)

```sh
mkdir -p .agents/skills
cp -Rn skills/seo-audit .agents/skills/
```

**Claude Code** (project scope)

```sh
mkdir -p .claude/skills
cp -Rn skills/seo-audit .claude/skills/
```

For another project use its absolute destination path in both commands. Start a fresh session in the target project. Other Agent Skills clients can load [SKILL.md](skills/seo-audit/SKILL.md) with its scripts directory.

## Try it

> Use seo-audit on example/index.html. Assume this is the production homepage and should appear in search. Give me the first fix and a retest plan.

[See a sample report](example/report.md).

> Audit the built pages in dist. Group duplicate metadata by template and point me to the source files. Do not edit anything.

> Review my public homepage and two product URLs for indexing conflicts. Compare response headers with the rendered page and list any checks you could not perform.

## Run offline

Python 3.10+ with no external dependencies. Run from the repository root.

```sh
python3 skills/seo-audit/scripts/audit.py example
python3 -B -m unittest discover -s tests -v
```

Replace example with a UTF-8 HTML file or trusted export directory. Redirect stdout to a JSON file to retain the evidence. Exit 0 means collection succeeded even when review flags exist. Invalid input exits 2.

Directory mode scans .html and .htm files recursively, groups matching titles and descriptions, and reads root robots.txt and sitemap.xml when present. The helper uses a lightweight HTML parser. It does not execute JavaScript, make network requests, validate schema eligibility or measure search performance. Use a browser or HTTP-capable agent for live checks. Reports can include page text and URLs. Review them before sharing.

---

Working on your next website? [Explore AI tools at AI Builzone](https://aibuilzone.top/?utm_source=github&utm_medium=referral&utm_campaign=seo-audit-skill&utm_content=readme_footer).
