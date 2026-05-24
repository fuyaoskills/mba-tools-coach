# MBA 工具教练上手指南

Use this reference when the user asks how to start, asks for examples, or gives a vague request such as "帮我用 MBA 工具分析一下".

## First Response Pattern

If no concrete business problem is present, generate the onboarding HTML from `assets/onboarding-template.html` and include a short message linking to it.

If a partial problem is present, ask for only the highest-impact missing item:

- Goal: what decision or improvement is needed?
- Object: company, product, department, project, team, market, or personal career issue?
- Constraint: time, budget, resources, competition, regulation, leadership alignment, or data quality?
- Data: metrics, customer feedback, financial numbers, process logs, competitors, interview notes, or case text?

## Three Entry Paths

1. Diagnose a problem
   - User does not know the right tool.
   - Agent selects one primary MBA tool and up to two supporting tools.
   - Best for strategy, growth, churn, cost, quality, delivery, organizational, or decision problems.

2. Choose a known tool
   - User names a tool such as SWOT, STP, KPI, PDCA, DuPont, CPM, or six thinking hats.
   - Agent extracts that tool's source pages and applies it to the user's context.

3. Turn a case into an action report
   - User provides a business case, meeting notes, market description, financial table, or operating symptoms.
   - Agent synthesizes the case into a standalone HTML decision report.

## Example Prompts

```text
用 $mba-tools-coach 分析我们新能源零部件公司是否应该进入东南亚市场。目标是 6 周内形成董事会建议，已有数据包括竞品、价格和渠道访谈。
```

```text
用 $mba-tools-coach 基于 STP 和 4Ps，帮我为一个高端宠物健康 App 设计首个细分市场和上市策略，输出 HTML 报告。
```

```text
用 $mba-tools-coach 分析一家制造工厂返工率上升的问题。已有数据：返工集中在夜班，主要缺陷是尺寸偏差，预算有限。
```

```text
用 $mba-tools-coach 把下面的会议纪要整理成一页经营决策报告，并告诉我应该先用哪个 MBA 工具。
```

## Question Discipline

Ask one concise clarifying question only when the missing answer would change the selected primary tool. Otherwise proceed with assumptions and make those assumptions visible inside the HTML report.

## Output Discipline

Do not hand the user a long framework lecture. The final artifact should help them decide what to do next.
