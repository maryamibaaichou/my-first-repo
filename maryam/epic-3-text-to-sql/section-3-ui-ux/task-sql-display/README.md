# E3-M3 — Tabular Flight Results Renderer

**Story:** E3-M3 | **Assignee:** Maryam | **Difficulty:** Medium

## Subtasks Completed
- **147** — Scrollable table inside .table-scroll wrapper, max-height 280px
- **148** — Smart column formatting: fares → $XX.XX, airports → gold, isNonStop → NON-STOP/STOP badges, layover → Xh Ym
- **149** — Booking-site aesthetic: sticky headers, row hover highlight, row/col count badges
- **150** — Pagination at 15 rows/page with ← → buttons and X / Y counter via window._tableRegistry

## Implementation
scripts/table-renderer.js → enderResultsTable(rows, cols, tid) → called from chat.js::appendAI()
"@ | Set-Content "maryam\epic-3-text-to-sql\section-3-ui-ux\task-results-table\README.md" -Encoding UTF8

@"
# E3-M2 — SQL Syntax-Highlighted Display

**Story:** E3-M2 | **Assignee:** Maryam | **Difficulty:** Medium

## Subtasks Completed
- **144** — HiveQL rendered in pre block: keywords (navy bold), functions (gold), strings (green), numbers (brown), comments (italic)
- **145** — Copy-to-clipboard with navigator.clipboard.writeText(), "copied" feedback, 2s auto-reset
- **146** — Collapsible toggle switching collapse/expand via .sql-collapsed CSS class

## Implementation
scripts/sql-renderer.js -> renderSQLBlock(sql, id) -> called from chat.js::appendAI()
