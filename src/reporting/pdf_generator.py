
from pathlib import Path
from datetime import datetime
import re
import html

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    ListFlowable,
    ListItem,
    Preformatted,
)


REPORT_DIR = Path("reports")


# --------------------------------------------------
# FONT CONFIGURATION
# --------------------------------------------------

def _find_font_files():
    """Find Unicode fonts that support Vietnamese characters."""

    candidates = [
        {
            "regular": Path("C:/Windows/Fonts/arial.ttf"),
            "bold": Path("C:/Windows/Fonts/arialbd.ttf"),
            "italic": Path("C:/Windows/Fonts/ariali.ttf"),
            "bold_italic": Path("C:/Windows/Fonts/arialbi.ttf"),
        },
        {
            "regular": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            "bold": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            "italic": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
            "bold_italic": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
        },
    ]

    for fonts in candidates:
        if fonts["regular"].exists():
            return fonts

    raise RuntimeError(
        "No supported Unicode font found. "
        "Please install Arial or DejaVu Sans."
    )


def _register_fonts():
    """Register Unicode fonts once; prefer Arial/DejaVu for broad glyph coverage."""
    fonts = _find_font_files()
    font_files = {
        "ReportFont": fonts["regular"],
        "ReportFont-Bold": fonts["bold"] if fonts["bold"].exists() else fonts["regular"],
        "ReportFont-Italic": fonts["italic"] if fonts["italic"].exists() else fonts["regular"],
        "ReportFont-BoldItalic": fonts["bold_italic"] if fonts["bold_italic"].exists() else fonts["regular"],
    }
    for name, path in font_files.items():
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(path)))

    pdfmetrics.registerFontFamily(
        "ReportFont",
        normal="ReportFont",
        bold="ReportFont-Bold",
        italic="ReportFont-Italic",
        boldItalic="ReportFont-BoldItalic",
    )


# --------------------------------------------------
# MARKDOWN INLINE FORMATTING
# --------------------------------------------------

def _format_inline(text: str) -> str:
    """Convert basic Markdown inline syntax into ReportLab markup."""

    text = text.replace("\u00a0", " ").replace("\u202f", " ").replace("\u200b", "")
    text = text.replace("–", "-").replace("—", "-").replace("−", "-").replace("‑", "-")
    text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    text = html.escape(text, quote=False)

    # Markdown links
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda match: (
            f'<link href="{html.escape(match.group(2), quote=True)}" '
            f'color="#2563EB">{match.group(1)}</link>'
        ),
        text,
    )

    # Inline code
    text = re.sub(
        r"`([^`]+)`",
        r'<font name="ReportFont">\1</font>',
        text,
    )

    # Bold
    text = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        text,
    )

    # Italic
    text = re.sub(
        r"(?<!\*)\*([^*]+)\*(?!\*)",
        r"<i>\1</i>",
        text,
    )

    return text


# --------------------------------------------------
# MARKDOWN TABLE HELPERS
# --------------------------------------------------

def _parse_table_row(line: str, expected_columns: int | None = None) -> list[str]:
    """Parse Markdown cells while respecting escaped pipes and inline code.

    If a generated row contains unescaped pipes in a cell, overflow is merged
    into the first cell when the expected table width is known. This matches
    the source-title/category tables emitted by the report generator.
    """
    raw = line.strip()
    if raw.startswith("|"):
        raw = raw[1:]
    if raw.endswith("|"):
        raw = raw[:-1]
    cells, current = [], []
    escaped = False
    in_code = False
    for char in raw:
        if escaped:
            current.append(char)
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if char == "`":
            in_code = not in_code
            current.append(char)
            continue
        if char == "|" and not in_code:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    if escaped:
        current.append("\\")
    cells.append("".join(current).strip())
    if expected_columns and len(cells) > expected_columns:
        overflow = len(cells) - expected_columns + 1
        cells = [" | ".join(cells[:overflow])] + cells[overflow:]
    return cells


def _is_table_separator(line: str) -> bool:
    cells = _parse_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def _build_table(lines: list[str], available_width: float):
    """Convert Markdown table lines into a ReportLab Table."""

    raw_rows = [line for line in lines if not _is_table_separator(line)]
    if not raw_rows:
        return Spacer(1, 4)

    column_count = len(_parse_table_row(raw_rows[0]))
    rows = [_parse_table_row(line, column_count) for line in raw_rows]

    data = []

    for row in rows:
        row += [""] * (column_count - len(row))

        data.append([
            Paragraph(
                _format_inline(cell),
                ParagraphStyle(
                    "TableCell",
                    fontName="ReportFont",
                    fontSize=8,
                    leading=11,
                    textColor=colors.HexColor("#333333"),
                ),
            )
            for cell in row
        ])

    column_width = available_width / column_count

    table = Table(
        data,
        colWidths=[column_width] * column_count,
        repeatRows=1,
        hAlign="LEFT",
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
            ("FONTNAME", (0, 0), (-1, 0), "ReportFont-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )

    return table


# --------------------------------------------------
# MARKDOWN TO PDF
# --------------------------------------------------

def _build_styles():
    """Create PDF paragraph styles."""

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            fontName="ReportFont-Bold",
            fontSize=22,
            leading=28,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=18,
        )
    )

    styles.add(
        ParagraphStyle(
            name="Heading2Custom",
            fontName="ReportFont-Bold",
            fontSize=15,
            leading=20,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=14,
            spaceAfter=8,
            keepWithNext=True,
        )
    )

    styles.add(
        ParagraphStyle(
            name="Heading3Custom",
            fontName="ReportFont-Bold",
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#24527A"),
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True,
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportBody",
            fontName="ReportFont",
            fontSize=9,
            leading=14,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#333333"),
            spaceAfter=7,
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportSmall",
            fontName="ReportFont",
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#555555"),
            spaceAfter=4,
        )
    )

    styles.add(ParagraphStyle(
        name="ReportCode", fontName="ReportFont", fontSize=8,
        leading=10, leftIndent=8, rightIndent=8,
        backColor=colors.HexColor("#F3F4F6"), spaceBefore=4, spaceAfter=6,
    ))

    return styles


def _markdown_to_story(markdown_content: str, available_width: float):
    """Convert Markdown blocks into ReportLab flowables."""

    lines = markdown_content.splitlines()

    styles = _build_styles()
    story = []

    index = 0
    in_code_block = False
    code_lines = []

    while index < len(lines):

        line = lines[index].strip()

        # Empty lines
        if not line:
            index += 1
            continue

        # Code blocks
        if line.startswith("```"):

            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                story.append(
                    Preformatted(
                        "\n".join(code_lines),
                        styles["ReportCode"],
                        maxLineLength=90,
                    )
                )
                story.append(Spacer(1, 6))
                in_code_block = False

            index += 1
            continue

        if in_code_block:
            code_lines.append(lines[index])
            index += 1
            continue

        # Horizontal rule
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", line):
            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.6,
                    color=colors.HexColor("#D1D5DB"),
                    spaceBefore=8,
                    spaceAfter=8,
                )
            )

            index += 1
            continue

        # Markdown table
        if (
            "|" in line
            and index + 1 < len(lines)
            and _is_table_separator(lines[index + 1].strip())
        ):
            table_lines = [line, lines[index + 1]]
            index += 2

            while index < len(lines) and "|" in lines[index]:
                table_lines.append(lines[index].strip())
                index += 1

            story.append(
                _build_table(table_lines, available_width)
            )
            story.append(Spacer(1, 8))
            continue

        # Headings
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)

        if heading_match:
            level = len(heading_match.group(1))
            heading_text = _format_inline(heading_match.group(2))

            if level == 1:
                style = styles["ReportTitle"]
            elif level == 2:
                style = styles["Heading2Custom"]
            else:
                style = styles["Heading3Custom"]

            story.append(
                Paragraph(heading_text, style)
            )

            index += 1
            continue

        # Bullet list
        if re.match(r"^[-*+]\s+", line):
            items = []

            while index < len(lines):
                current = lines[index].strip()

                match = re.match(r"^[-*+]\s+(.+)$", current)

                if not match:
                    break

                items.append(
                    ListItem(
                        Paragraph(
                            _format_inline(match.group(1)),
                            styles["ReportBody"],
                        )
                    )
                )

                index += 1

            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet",
                    start="circle",
                    leftIndent=18,
                )
            )

            story.append(Spacer(1, 4))
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", line):
            items = []

            while index < len(lines):
                current = lines[index].strip()

                match = re.match(r"^\d+\.\s+(.+)$", current)

                if not match:
                    break

                items.append(
                    ListItem(
                        Paragraph(
                            _format_inline(match.group(1)),
                            styles["ReportBody"],
                        )
                    )
                )

                index += 1

            story.append(
                ListFlowable(
                    items,
                    bulletType="1",
                    leftIndent=20,
                )
            )

            story.append(Spacer(1, 4))
            continue

        # Normal paragraph
        paragraph_lines = [line]
        index += 1

        while index < len(lines):
            next_line = lines[index].strip()

            if not next_line:
                break

            if (
                next_line.startswith("#")
                or next_line.startswith("```")
                or next_line.startswith("|")
                or re.match(r"^[-*+]\s+", next_line)
                or re.match(r"^\d+\.\s+", next_line)
                or re.match(r"^(-{3,}|\*{3,}|_{3,})$", next_line)
            ):
                break

            paragraph_lines.append(next_line)
            index += 1

        paragraph_text = " ".join(paragraph_lines)

        story.append(
            Paragraph(
                _format_inline(paragraph_text),
                styles["ReportBody"],
            )
        )

    # Handle an unclosed code block
    if in_code_block and code_lines:
        story.append(
            Preformatted(
                "\n".join(code_lines),
                styles["ReportCode"],
            )
        )

    return story


# --------------------------------------------------
# PDF PAGE FOOTER
# --------------------------------------------------

def _draw_page_footer(canvas, document):
    """Draw page number and footer."""

    canvas.saveState()

    canvas.setFont("ReportFont", 8)
    canvas.setFillColor(colors.HexColor("#777777"))

    canvas.drawString(
        20 * mm,
        12 * mm,
        "AI Research & Report Agent",
    )

    canvas.drawRightString(
        A4[0] - 20 * mm,
        12 * mm,
        f"Page {document.page}",
    )

    canvas.restoreState()


# --------------------------------------------------
# PUBLIC FUNCTION
# --------------------------------------------------

def generate_pdf_report(
    markdown_content: str,
    filename: str | None = None,
) -> Path:
    """Generate a PDF report from Markdown content."""

    if not markdown_content or not markdown_content.strip():
        raise ValueError("Markdown content cannot be empty.")

    _register_fonts()

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"research_report_{timestamp}.pdf"

    if not filename.lower().endswith(".pdf"):
        filename += ".pdf"

    file_path = REPORT_DIR / filename

    document = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="AI Research Report",
        author="AI Research & Report Agent",
    )

    story = _markdown_to_story(
        markdown_content,
        document.width,
    )

    document.build(
        story,
        onFirstPage=_draw_page_footer,
        onLaterPages=_draw_page_footer,
    )

    return file_path
