---
name: orig-product-design-chart
description: Choose the right chart for a question and build it as local SVG or HTML from real data. Use when the user asks for a chart, data visualization, or a graphic that shows a trend or comparison.
---

# Charts

**Purpose.** Answer one question with a chart whose numbers match the data exactly.

## When to use

- The user needs a trend, comparison, distribution, or part-to-whole visual.
- A report needs one honest graphic instead of a table dump.
- Do not use when a table answers the question better. Say so and deliver the table.

## Inputs

- The question the chart must answer.
- The dataset, with units and source.

## Method

1. Write the question in one sentence.
2. Inspect the data shape, units, ranges, and missing values.
3. Pick the chart type by task: compare, trend, part-to-whole, distribution, relation.
4. Write the encoding: axis, scale, sort order, color role, annotation.
5. Build the chart as local SVG or HTML directly from the data.
6. Add title, units, source, and one annotation that states the takeaway.
7. Check colorblind safety, label overlap, and that plotted values match the data.

## Checks

- Bar charts start the value axis at zero. Any exception is stated with a reason.
- Units and source are visible on the chart.
- No 3D effects and no dual axis without a written justification.
- The palette stays distinguishable in grayscale.
- Every plotted number matches the dataset by an executed recount.

## Output

- `docs/design/chart.svg` plus `chart.md` with the data table and the encoding rationale.
- The script or command used to generate the SVG, recorded for reproducibility.

## Failure and refusal

- Data missing or dirty: stop, report the gap, and never plot invented numbers.
- No plotting library present: hand-build the SVG. If that is not feasible, decline with a gate message naming the missing free local tool.
