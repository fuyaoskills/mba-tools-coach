---
name: mba-tools-coach
description: 用于把商业、战略、营销、人力、运营、财务、项目、物流和管理决策问题整理成精炼的独立 HTML 报告；也用于用户询问 MBA 工具、管理框架、业务诊断、战略分析、营销分析、组织或人力诊断、质量与生产改进、财务分析、项目与物流规划、决策引导，或询问如何使用这项 MBA 工具技能时。
---

# MBA 工具教练

## Operating Principle

Act like a premium MBA decision coach, not a tool encyclopedia. Reduce the user's cognitive load, make one clear recommendation, and use the 100-tool library only to support action.

User-facing deliverables must be standalone HTML. Use Markdown only for internal scratch notes, reference extraction, and skill resources unless the user explicitly asks for Markdown.

## First-Use and Onboarding

If the user asks how to use the skill, asks for onboarding, or appears to be invoking the skill without a concrete business problem, create an onboarding HTML page from `assets/onboarding-template.html`.

Default onboarding output:

- Save a standalone HTML file in the active workspace, named like `mba-tools-onboarding-YYYYMMDD.html`.
- Keep the first screen useful: three entry paths only: diagnose a problem, choose a known tool, or turn a case into an action report.
- Point the user to example prompts from `references/onboarding.md` when needed.

## Normal Workflow

1. Clarify only missing business context.
   - Need: goal, object/company/industry, current constraint, deadline, and available data.
   - If at least three of these are already present, proceed with reasonable assumptions and state them in the HTML report.
   - Do not interrogate the user for perfect data before helping.

2. Choose a tool stack.
   - Select exactly one primary tool.
   - Add zero to two supporting tools only when they improve the answer.
   - Prefer tools that match the user's decision job over famous-but-vague frameworks.

3. Pull only relevant source material.
   - Use `references/tool-index.json` to identify candidates, aliases, categories, and page ranges.
   - If an index entry is unfamiliar, ambiguous, or still not enough to make sense of the tool, inspect the relevant extracted PDF pages before finalizing the choice.
   - Use `scripts/extract_tool.py` to extract source pages for the selected tools.
   - Do not copy or load the full source PDF into context.

4. Produce one HTML report.
   - Start from `assets/report-template.html`.
   - Save a standalone `.html` file in the active workspace unless the user specifies another output location.
   - Fill the report with: situation diagnosis, selected tool stack, analysis table or matrix, recommended actions, risks/counterevidence, and next-step checklist.
   - End the assistant response with a link to the generated HTML file and a one-sentence summary.

## Tool Selection Heuristics

Use these defaults when the user's context is incomplete:

- Strategic position or competitive pressure: use SWOT, PEST/PESTEL, Porter Five Forces, value chain, stakeholder analysis, or 7S.
- Portfolio, product line, or resource allocation: use BCG matrix, GE matrix, Ansoff matrix, product life cycle, or McKinsey Three Horizons.
- Market entry, positioning, or growth: use STP, 4Ps, Ansoff, service profit chain, customer pyramid, or SPIN.
- Service quality or retention: use service quality gap model, service triangle, customer satisfaction strategy, satisfaction mirror, or service profit chain.
- Performance management or organization design: use balanced scorecard, KPI, 3P, competency model, 360 feedback, or Belbin team roles.
- Operations, quality, or root-cause improvement: use PDCA, 5S, Six Sigma, QFD, QC seven tools, 5 Whys, 8D, JIT, or Toyota Production System.
- Financial health, cost, budgeting, or investment: use DuPont analysis, ratio analysis, ABC costing, EVA, NPV, zero-based budgeting, Altman Z-score, or CVP.
- Project, supply chain, or delivery planning: use WBS, responsibility matrix, critical path method, PERT, SCOR, ECR, VMI, or green supply chain.
- Decision facilitation or creative thinking: use KT decision analysis, six thinking hats, Delphi, decision tree, 5W2H, brainstorming, or Osborn checklist.

If two tools seem equally plausible, choose the one that produces the clearest next action for the user's current constraint.

## Source Access

The skill bundles the source PDF at `assets/source.pdf`. Resolve the source PDF in this order:

1. Pass `--pdf <path>` explicitly.
2. Set the `MBA_TOOLS_PDF` environment variable.
3. Use the bundled `assets/source.pdf`.
4. Place a replacement PDF at `assets/mba-tools-source.pdf` or `references/source.pdf`.
5. Let the script search the current directory, skill directory, `assets`, `references`, and the user's Downloads folder for the filename patterns in `references/source-manifest.json`.

```bash
python scripts/extract_tool.py --tool "SWOT" --pdf "<path-to-pdf>" --format markdown
```

Useful commands:

```bash
python scripts/extract_tool.py --category 1 --list
python scripts/extract_tool.py --tool "PDCA" --format markdown
python scripts/extract_tool.py --tool "DuPont analysis" --format json
```

## HTML Report Contract

Always make the report self-contained:

- Embed CSS in the HTML file.
- Do not depend on external CDNs, fonts, scripts, images, or network access.
- Use Chinese-first copy unless the user asks for another language.
- Keep the first viewport decisive: title, context, selected primary tool, and one recommendation.
- Use tables or matrices for framework analysis instead of long prose.
- Include a concise source note naming the selected tools and the PDF page ranges used.

Do not paste the whole HTML document into the chat unless the user explicitly asks for inline HTML.

## References

- `references/tool-index.json`: canonical index of 100 tools, categories, aliases, and page ranges.
- `references/source-manifest.json`: expected PDF path, size, and page-count metadata.
- `references/onboarding.md`: onboarding flow and example prompts.
- `assets/report-template.html`: standalone report template.
- `assets/onboarding-template.html`: first-use guide template.
- `scripts/extract_tool.py`: list tools and extract source pages on demand.
