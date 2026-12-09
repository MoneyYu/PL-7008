"""Deterministic layout model and renderer for employee handbook PDFs."""

from __future__ import annotations

import io
import os
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any


MIN_HANDBOOK_PAGES = 10
MAX_HANDBOOK_PAGES = 12
PAGE_MARGIN = 46.0
CONTENT_BOTTOM = 58.0
CONTENT_TOP = 764.0
BODY_INK_COVERAGE_MINIMUM = 0.003


@dataclass(frozen=True)
class Heading:
    text: str
    level: int = 1


@dataclass(frozen=True)
class Paragraph:
    text: str


@dataclass(frozen=True)
class BulletList:
    items: tuple[str, ...]


@dataclass(frozen=True)
class NumberedList:
    items: tuple[str, ...]


@dataclass(frozen=True)
class Table:
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    widths: tuple[float, ...] | None = None
    font_size: float = 8.0


@dataclass(frozen=True)
class Callout:
    title: str
    paragraphs: tuple[str, ...]
    tone: str = "info"


@dataclass(frozen=True)
class Spacer:
    height: float = 6.0


@dataclass(frozen=True)
class HandbookPage:
    title: str
    blocks: tuple[object, ...]


@dataclass(frozen=True)
class HandbookDocument:
    locale: str
    title: str
    subtitle: str
    author: str
    document_id: str
    version: str
    effective_date: str
    owner: str
    review_cycle: str
    applies_to: str
    system_of_record: str
    pages: tuple[HandbookPage, ...]
    contract_phrases: tuple[str, ...] = ()
    min_pages: int = MIN_HANDBOOK_PAGES
    max_pages: int = MAX_HANDBOOK_PAGES
    classification: str | None = None
    banner_color: str = "#143A53"
    accent_color: str = "#2D9CDB"
    subheading_color: str = "#315B73"
    table_header_color: str = "#143A53"
    cover_header_gap: float = 0.0


def _page_label(locale: str, page: int, total: int) -> str:
    if locale == "zh-tw":
        return f"第 {page} 頁，共 {total} 頁"
    if locale == "zh-cn":
        return f"第 {page} 页，共 {total} 页"
    return f"Page {page} of {total}"


def _classification_label(locale: str) -> str:
    if locale == "zh-tw":
        return "內部 HR 政策"
    if locale == "zh-cn":
        return "内部 HR 政策"
    return "Internal HR policy"


def _document_control_labels(locale: str) -> tuple[str, str, str, str, str, str]:
    if locale == "zh-tw":
        return ("文件編號", "版本", "生效日", "政策負責人", "覆核週期", "適用對象")
    if locale == "zh-cn":
        return ("文件编号", "版本", "生效日", "政策负责人", "复核周期", "适用对象")
    return ("Document ID", "Version", "Effective date", "Policy owner", "Review cycle", "Applies to")


def _wrap_text(
    text: str,
    font: str,
    size: float,
    width: float,
    require: Callable[[bool, str], None],
) -> tuple[str, ...]:
    from reportlab.pdfbase.pdfmetrics import stringWidth

    if stringWidth(text, font, size) <= width:
        return (text,)
    lines: list[str] = []
    current = ""
    for char in text:
        candidate = f"{current}{char}"
        if current and stringWidth(candidate, font, size) > width:
            split = current.rfind(" ")
            if split >= max(4, len(current) // 2):
                lines.append(current[:split])
                current = f"{current[split + 1:]}{char}"
            else:
                lines.append(current)
                current = char
        else:
            current = candidate
    if current:
        lines.append(current)
    require(
        all(stringWidth(line, font, size) <= width + 0.01 for line in lines),
        f"could not wrap handbook text safely: {text!r}",
    )
    return tuple(lines)


def _all_document_text(document: HandbookDocument) -> tuple[str, ...]:
    values = [
        document.title,
        document.subtitle,
        document.author,
        document.document_id,
        document.version,
        document.effective_date,
        document.owner,
        document.review_cycle,
        document.applies_to,
        document.system_of_record,
    ]
    for page in document.pages:
        values.append(page.title)
        for block in page.blocks:
            if isinstance(block, (Heading, Paragraph)):
                values.append(block.text)
            elif isinstance(block, (BulletList, NumberedList)):
                values.extend(block.items)
            elif isinstance(block, Table):
                values.extend(block.headers)
                values.extend(cell for row in block.rows for cell in row)
            elif isinstance(block, Callout):
                values.append(block.title)
                values.extend(block.paragraphs)
    return tuple(value for value in values if value)


def _check_document(
    document: HandbookDocument,
    regular_font: str,
    bold_font: str,
    validate_text: Callable[[str, str], None],
    require: Callable[[bool, str], None],
) -> None:
    from reportlab.pdfbase.pdfmetrics import getFont

    require(
        1 <= document.min_pages <= document.max_pages,
        f"invalid handbook page bounds: {document.min_pages}-{document.max_pages}",
    )
    require(document.cover_header_gap >= 0, "handbook cover header gap must be non-negative")
    require(
        document.min_pages <= len(document.pages) <= document.max_pages,
        (
            f"handbook must contain {document.min_pages}-{document.max_pages} explicit pages; "
            f"found {len(document.pages)}"
        ),
    )
    require(document.locale in {"en", "zh-tw", "zh-cn"}, f"unknown handbook locale: {document.locale}")
    text_values = _all_document_text(document)
    for index, text in enumerate(text_values):
        require(bool(text.strip()), f"handbook text value {index} is blank")
        validate_text(text, f"handbook text value {index}")
    joined = " ".join(text_values)
    missing = [phrase for phrase in document.contract_phrases if phrase not in joined]
    require(not missing, f"handbook contract phrase(s) missing: {', '.join(missing)}")

    if document.locale == "en":
        for text in text_values:
            try:
                text.encode("cp1252")
            except UnicodeEncodeError as error:
                require(False, f"English handbook text is not WinAnsi compatible: {text!r}")
                raise error
    else:
        glyphs = getFont(regular_font).face.charToGlyph
        bold_glyphs = getFont(bold_font).face.charToGlyph
        for text in text_values:
            missing_codepoints = [char for char in text if ord(char) not in glyphs or ord(char) not in bold_glyphs]
            require(not missing_codepoints, f"missing CJK glyph in handbook text: {text!r}")


def _render_page(
    document: HandbookDocument,
    page_index: int,
    total_pages: int,
    canvas: Any | None,
    regular_font: str,
    bold_font: str,
    validate_text: Callable[[str, str], None],
    require: Callable[[bool, str], None],
) -> tuple[str, ...]:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4

    width, height = A4
    page = document.pages[page_index]
    expected: list[str] = []
    body_top = CONTENT_TOP
    y = body_top

    def draw_text(
        text: str,
        x: float,
        y_position: float,
        font: str,
        size: float,
        color: str = "#182734",
    ) -> None:
        validate_text(text, f"{document.document_id} page {page_index + 1}")
        expected.append(text)
        if canvas is not None:
            canvas.setFillColor(HexColor(color))
            canvas.setFont(font, size)
            canvas.drawString(x, y_position, text)

    def draw_lines(
        text: str,
        x: float,
        available: float,
        font: str,
        size: float,
        leading: float,
        color: str = "#182734",
    ) -> None:
        nonlocal y
        for line in _wrap_text(text, font, size, available, require):
            require(y - leading >= CONTENT_BOTTOM, f"handbook page {page_index + 1} overflowed")
            draw_text(line, x, y, font, size, color)
            y -= leading

    if canvas is not None:
        canvas.setFillColor(HexColor("#F7FAFC"))
        canvas.rect(0, 0, width, height, stroke=0, fill=1)

    if page_index == 0:
        if canvas is not None:
            canvas.setFillColor(HexColor(document.banner_color))
            canvas.rect(0, height - 190, width, 190, stroke=0, fill=1)
            canvas.setFillColor(HexColor(document.accent_color))
            canvas.rect(0, height - 196, width, 6, stroke=0, fill=1)
        y = height - 58
        draw_lines(document.author, PAGE_MARGIN, width - 2 * PAGE_MARGIN, bold_font, 10.5, 16, "#D6EAF5")
        y -= document.cover_header_gap
        draw_lines(document.title, PAGE_MARGIN, width - 2 * PAGE_MARGIN, bold_font, 22, 27, "#FFFFFF")
        draw_lines(document.subtitle, PAGE_MARGIN, width - 2 * PAGE_MARGIN, regular_font, 10.5, 18, "#E9F3F8")
        y = height - 224
        body_top = y
    else:
        if canvas is not None:
            canvas.setStrokeColor(HexColor("#A9C1D0"))
            canvas.setLineWidth(0.7)
            canvas.line(PAGE_MARGIN, height - 42, width - PAGE_MARGIN, height - 42)
        draw_lines(document.author, PAGE_MARGIN, width - 2 * PAGE_MARGIN, bold_font, 8.0, 12, "#436277")
        y = height - 68
        draw_lines(page.title, PAGE_MARGIN, width - 2 * PAGE_MARGIN, bold_font, 15.0, 19, document.banner_color)
        y -= 5
        body_top = y

    body_available = width - 2 * PAGE_MARGIN
    body_strings_before = len(expected)

    for block in page.blocks:
        if isinstance(block, Spacer):
            require(block.height > 0, "handbook spacer height must be positive")
            y -= block.height
            continue

        if isinstance(block, Heading):
            y -= 3
            if block.level == 1:
                draw_lines(block.text, PAGE_MARGIN, body_available, bold_font, 12.4, 17, document.banner_color)
            elif block.level == 2:
                draw_lines(block.text, PAGE_MARGIN, body_available, bold_font, 10.3, 15, document.subheading_color)
            else:
                draw_lines(block.text, PAGE_MARGIN, body_available, bold_font, 9.3, 13, document.subheading_color)
            y -= 3
            continue

        if isinstance(block, Paragraph):
            draw_lines(block.text, PAGE_MARGIN, body_available, regular_font, 8.75, 12.8)
            y -= 4
            continue

        if isinstance(block, (BulletList, NumberedList)):
            for index, item in enumerate(block.items, 1):
                prefix = f"{index}. " if isinstance(block, NumberedList) else "- "
                indent = 13.0
                lines = _wrap_text(item, regular_font, 8.6, body_available - indent, require)
                for line_index, line in enumerate(lines):
                    rendered = f"{prefix}{line}" if line_index == 0 else f"   {line}"
                    draw_lines(rendered, PAGE_MARGIN, body_available, regular_font, 8.6, 12.2)
                y -= 2
            y -= 2
            continue

        if isinstance(block, Callout):
            padding = 9.0
            body_lines = tuple(
                line
                for paragraph in block.paragraphs
                for line in _wrap_text(paragraph, regular_font, 8.35, body_available - 2 * padding, require)
            )
            title_lines = _wrap_text(block.title, bold_font, 9.1, body_available - 2 * padding, require)
            box_height = (len(title_lines) * 13.0) + (len(body_lines) * 11.8) + (2 * padding) + 4
            require(y - box_height >= CONTENT_BOTTOM, f"callout overflow on handbook page {page_index + 1}")
            if canvas is not None:
                fills = {
                    "info": ("#EAF4FA", "#2D9CDB"),
                    "warning": ("#FFF4DD", "#D88700"),
                    "policy": ("#EEF3F6", "#52788E"),
                }
                fill, border = fills.get(block.tone, fills["info"])
                canvas.setFillColor(HexColor(fill))
                canvas.setStrokeColor(HexColor(border))
                canvas.setLineWidth(1.0)
                canvas.roundRect(PAGE_MARGIN, y - box_height, body_available, box_height, 5, fill=1, stroke=1)
            y -= padding
            for line in title_lines:
                draw_text(line, PAGE_MARGIN + padding, y, bold_font, 9.1, "#143A53")
                y -= 13.0
            y -= 2
            for line in body_lines:
                draw_text(line, PAGE_MARGIN + padding, y, regular_font, 8.35, "#263B4A")
                y -= 11.8
            y -= padding + 16
            continue

        if isinstance(block, Table):
            require(len(block.headers) >= 2, "handbook table must have at least two columns")
            for row in block.rows:
                require(len(row) == len(block.headers), "handbook table row width differs from headers")
            weights = block.widths or tuple(1.0 for _ in block.headers)
            require(len(weights) == len(block.headers), "handbook table column widths differ from headers")
            require(sum(weights) > 0 and all(weight > 0 for weight in weights), "handbook table widths must be positive")
            column_widths = tuple(body_available * weight / sum(weights) for weight in weights)
            font_size = block.font_size
            leading = font_size + 2.6
            padding_x = 5.0
            padding_y = 4.0

            table_rows = (block.headers, *block.rows)
            wrapped_rows: list[tuple[tuple[str, ...], ...]] = []
            row_heights: list[float] = []
            for row_index, row in enumerate(table_rows):
                font = bold_font if row_index == 0 else regular_font
                cells = tuple(
                    _wrap_text(cell, font, font_size, column_widths[index] - 2 * padding_x, require)
                    for index, cell in enumerate(row)
                )
                wrapped_rows.append(cells)
                row_heights.append(max(len(lines) for lines in cells) * leading + 2 * padding_y)

            total_height = sum(row_heights)
            require(y - total_height >= CONTENT_BOTTOM, f"table overflow on handbook page {page_index + 1}")
            table_top = y
            current_y = table_top
            x_positions = [PAGE_MARGIN]
            for column_width in column_widths[:-1]:
                x_positions.append(x_positions[-1] + column_width)

            for row_index, (cells, row_height) in enumerate(zip(wrapped_rows, row_heights, strict=True)):
                row_bottom = current_y - row_height
                if canvas is not None:
                    fill = (
                        document.table_header_color
                        if row_index == 0
                        else ("#F2F7FA" if row_index % 2 == 0 else "#FFFFFF")
                    )
                    canvas.setFillColor(HexColor(fill))
                    canvas.setStrokeColor(HexColor("#C3D2DB"))
                    canvas.setLineWidth(0.55)
                    canvas.rect(PAGE_MARGIN, row_bottom, body_available, row_height, fill=1, stroke=1)
                    edge = PAGE_MARGIN
                    for column_width in column_widths[:-1]:
                        edge += column_width
                        canvas.line(edge, row_bottom, edge, current_y)
                for column_index, lines in enumerate(cells):
                    text_y = current_y - padding_y - font_size
                    for line in lines:
                        draw_text(
                            line,
                            x_positions[column_index] + padding_x,
                            text_y,
                            bold_font if row_index == 0 else regular_font,
                            font_size,
                            "#FFFFFF" if row_index == 0 else "#182734",
                        )
                        text_y -= leading
                current_y = row_bottom
            y -= total_height + 7
            continue

        require(False, f"unknown handbook block type: {type(block).__name__}")

    require(body_top - y >= 140, f"handbook page {page_index + 1} has too little body content")
    require(len(expected) - body_strings_before >= 6, f"handbook page {page_index + 1} has too little body text")

    footer_y = 36.0
    if canvas is not None:
        canvas.setStrokeColor(HexColor("#C3D2DB"))
        canvas.setLineWidth(0.5)
        canvas.line(PAGE_MARGIN, footer_y + 15, width - PAGE_MARGIN, footer_y + 15)
    draw_text(document.document_id, PAGE_MARGIN, footer_y, regular_font, 7.2, "#647D8B")
    classification = document.classification or _classification_label(document.locale)
    from reportlab.pdfbase.pdfmetrics import stringWidth

    classification_x = (
        (width / 2) - 31
        if document.classification is None
        else (width - stringWidth(classification, regular_font, 7.2)) / 2
    )
    draw_text(
        classification,
        classification_x,
        footer_y,
        regular_font,
        7.2,
        "#647D8B",
    )
    page_label = _page_label(document.locale, page_index + 1, total_pages)
    draw_text(
        page_label,
        width - PAGE_MARGIN - stringWidth(page_label, regular_font, 7.2),
        footer_y,
        regular_font,
        7.2,
        "#647D8B",
    )
    return tuple(expected)


def handbook_expected_pages(
    document: HandbookDocument,
    regular_font: str,
    bold_font: str,
    *,
    validate_text: Callable[[str, str], None],
    require: Callable[[bool, str], None],
) -> tuple[tuple[str, ...], ...]:
    _check_document(document, regular_font, bold_font, validate_text, require)
    return tuple(
        _render_page(
            document,
            page_index,
            len(document.pages),
            None,
            regular_font,
            bold_font,
            validate_text,
            require,
        )
        for page_index in range(len(document.pages))
    )


def build_handbook_pdf(
    document: HandbookDocument,
    regular_font: str,
    bold_font: str,
    *,
    fixed_time: datetime,
    validate_text: Callable[[str, str], None],
    require: Callable[[bool, str], None],
) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen.canvas import Canvas

    handbook_expected_pages(
        document,
        regular_font,
        bold_font,
        validate_text=validate_text,
        require=require,
    )
    output = io.BytesIO()
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    os.environ["SOURCE_DATE_EPOCH"] = str(int(fixed_time.timestamp()))
    try:
        canvas = Canvas(output, pagesize=A4, invariant=1, pageCompression=1)
    finally:
        if epoch is None:
            del os.environ["SOURCE_DATE_EPOCH"]
        else:
            os.environ["SOURCE_DATE_EPOCH"] = epoch
    canvas.setTitle(document.title)
    canvas.setAuthor(document.author)
    for page_index in range(len(document.pages)):
        _render_page(
            document,
            page_index,
            len(document.pages),
            canvas,
            regular_font,
            bold_font,
            validate_text,
            require,
        )
        if page_index + 1 < len(document.pages):
            canvas.showPage()
    canvas.save()
    return output.getvalue()
