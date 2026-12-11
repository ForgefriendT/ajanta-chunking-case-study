"""
table_printer.py
----------------
Turns a list of rows into a neat Markdown table. The same text is printed on
screen AND saved into the outputs/ folder, so the report can copy it directly.
"""


def make_markdown_table(column_titles: list[str], rows: list[list]) -> str:
    all_rows = [column_titles] + [[str(cell) for cell in row] for row in rows]
    column_widths = [max(len(row[i]) for row in all_rows) for i in range(len(column_titles))]

    def format_row(row):
        return "| " + " | ".join(cell.ljust(column_widths[i]) for i, cell in enumerate(row)) + " |"

    separator = "|" + "|".join("-" * (width + 2) for width in column_widths) + "|"
    lines = [format_row(all_rows[0]), separator] + [format_row(row) for row in all_rows[1:]]
    return "\n".join(lines)


def rupees(amount: float) -> str:
    return f"Rs. {amount:,.2f}"


def percent(fraction: float, decimals: int = 1) -> str:
    return f"{fraction * 100:.{decimals}f}%"
