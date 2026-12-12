#!/usr/bin/env python3
"""Fail-closed verification for the generated PL-7008 GitHub Pages artifact."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Iterable
from unittest import mock
from urllib.parse import SplitResult, unquote, urljoin, urlsplit


BASE_URL = "/PL-7008"
ORIGIN = "https://moneyyu.github.io"
ORIGIN_HOST = "moneyyu.github.io"
LAB_SLUGS = (
    "standard-01-create-agents",
    "standard-02-manage-topics",
    "standard-03-manage-knowledge",
    "standard-04-workflow-tools",
    "standard-05-multi-agent-a2a",
    "copilot-01-policy-agent",
    "copilot-02-knowledge-tools-skills",
    "copilot-03-workflow-automation",
    "copilot-04-evaluate-publish",
    "copilot-05-multi-agent-a2a",
)
COPY_BLOCK_SLUGS = (
    "standard-01-create-agents",
    "copilot-01-policy-agent",
    "copilot-04-evaluate-publish",
)
BUSINESS_UNITS = {
    "retail": {
        "shared": (
            "Employee-Leave-and-Benefits-Guide.pdf",
            "Mega-Sale-FAQ.docx",
            "Mega-Sale-Playbook.pdf",
            "Store-Execution-Guide.docx",
        ),
        "catalog": "Mega-Sale-Product-Catalog.csv",
        "tracker": "Store-Issues-Tracker.xlsx",
        "inventory": "Store-Equipment-Inventory.csv",
        "policy": "Store-Equipment-Policy.pdf",
        "skill": "store-equipment-recommendation-skill.zip",
    },
    "electronics-manufacturing": {
        "shared": (
            "Employee-Leave-and-Benefits-Guide.pdf",
            "Line-Execution-Guide.docx",
            "Peak-Ramp-FAQ.docx",
            "Peak-Ramp-Playbook.pdf",
        ),
        "catalog": "FATP-Line-Catalog.csv",
        "tracker": "Line-Incidents-Tracker.xlsx",
        "inventory": "Plant-Fixture-Inventory.csv",
        "policy": "Fixture-and-ESD-Policy.pdf",
        "skill": "fixture-recommendation-skill.zip",
    },
    "automotive-manufacturing": {
        "shared": (
            "Employee-Leave-and-Benefits-Guide.pdf",
            "Plant-Assembly-Execution-Guide.docx",
            "Launch-Ramp-FAQ.docx",
            "Launch-Ramp-Playbook.pdf",
        ),
        "catalog": "EV-Program-Parts-Catalog.csv",
        "tracker": "Plant-Quality-Issues-Tracker.xlsx",
        "inventory": "Plant-Tooling-Inventory.csv",
        "policy": "Tooling-and-HV-Safety-Policy.pdf",
        "skill": "tooling-recommendation-skill.zip",
    },
}
LOCALES = ("en", "zh-tw", "zh-cn")
SITE_CSS_VERSION = "20261210-1"
DATAVERSE_IMPORT_PATH_TABLES = {
    "retail/copilot-02-knowledge-tools-skills": "Store Equipment Inventory",
    "retail/standard-03-manage-knowledge": "Mega Sale Product Catalog",
    "electronics-manufacturing/copilot-02-knowledge-tools-skills": "Plant Fixture Inventory",
    "electronics-manufacturing/standard-03-manage-knowledge": "FATP Line Catalog",
    "automotive-manufacturing/copilot-02-knowledge-tools-skills": "Plant Tooling Inventory",
    "automotive-manufacturing/standard-03-manage-knowledge": "EV Program Parts Catalog",
}
DATAVERSE_IMPORT_MARKDOWN_TABLES = {
    f"{base}/{locale}/index.md": table
    for base, table in DATAVERSE_IMPORT_PATH_TABLES.items()
    for locale in LOCALES
}
DATAVERSE_IMPORT_HTML_TABLES = {
    source.removesuffix("index.md") + "index.html": table
    for source, table in DATAVERSE_IMPORT_MARKDOWN_TABLES.items()
}
DATAVERSE_FALLBACK_SUMMARIES = {
    "en": "Alternative import paths (use only if the Data workspace path is unavailable)",
    "zh-tw": "備用匯入方式（僅當 Data workspace 入口不同或無法選既有 Primary column 時展開，擇一使用）",
    "zh-cn": "备用导入方式（仅当 Data workspace 入口不同或无法选择现有 Primary column 时展开，择一使用）",
}
PUBLIC_WEBSITE_COPY_BLOCKS = {
    ("retail", "standard-01-create-agents"): (
        "https://www.gov.uk/consumer-protection-rights",
        "GOV.UK consumer rights",
        "Official UK government consumer guidance on buying goods and services, including faulty goods, "
        "returns, and refunds.",
    ),
    ("retail", "copilot-01-policy-agent"): (
        "https://www.gov.uk/holiday-entitlement-rights",
        "GOV.UK holiday entitlement and leave rights",
        "Official public holiday-entitlement reference for general context, not Tailwind Traders policy.",
    ),
    ("electronics-manufacturing", "standard-01-create-agents"): (
        "https://www.nist.gov/mep/iso-and-quality-management",
        "NIST ISO and quality management",
        "Official NIST public overview of ISO quality management. It contains no Tailwind Traders plant policy.",
    ),
    ("electronics-manufacturing", "copilot-01-policy-agent"): (
        "https://www.ilo.org/topics-and-sectors/working-time-and-work-organization",
        "ILO working time and work organization",
        "Official ILO public guidance for general working-time context; it is not Tailwind Traders policy.",
    ),
    ("automotive-manufacturing", "standard-01-create-agents"): (
        "https://www.aiag.org/quality/iatf-16949-2016",
        "AIAG IATF 16949 public overview",
        "Official public IATF 16949 overview; not Tailwind Traders operating policy.",
    ),
    ("automotive-manufacturing", "copilot-01-policy-agent"): (
        "https://www.ilo.org/topics-and-sectors/working-time-and-work-organization",
        "ILO working time and work organization",
        "Official public labor context; not Tailwind Traders policy.",
    ),
}


@dataclass(frozen=True)
class RefinementCopyContract:
    section: str
    observe_subsection: str
    refinement_subsection: str
    prompt: str
    instruction: str
    instruction_leadin: str
    list_items: tuple[int | None, int | None, int | None]
    retest_introduction: str
    followup_markers: tuple[str, ...]


def instruction_leadin(heading: str, locale: str) -> str:
    if locale == "zh-tw":
        return (
            f"Instructions，移到 {heading} 區段最後一個項目尾端，按 Enter "
            "建立新 bullet，貼上以下單行內容，不要再加 - ："
        )
    if locale == "zh-cn":
        return (
            f"Instructions，移到 {heading} 区段最后一项末尾，按 Enter "
            "新建 bullet，贴上以下单行内容，不要再加 - ："
        )
    return (
        f"Instructions, move to the end of the last item under {heading}, "
        "press Enter to create a new bullet, and paste this single line "
        "without adding another - :"
    )


REFINEMENT_COPY_BLOCKS = {
    ("electronics-manufacturing", "en"): RefinementCopyContract(
        "Exercise 6 - Observe and refine clarification",
        "Task 6.1 - Observe",
        "Task 6.2 - Make one focused refinement",
        "Can I take annual leave from 18 to 19 October?",
        (
            "When an answer depends on Production Line versus Office/R&D and the role is not "
            "already established in the conversation, ask \"Are you Production Line or "
            "Office/R&D?\" Do not guess. For Office/R&D inside 12-21 October, ask whether the "
            "employee supports Peak Shipment Week before selecting the approver."
        ),
        instruction_leadin("# HR operations", "en"),
        (None, None, None),
        "Select Save, start a new Preview, and repeat the same prompt:",
        (),
    ),
    ("electronics-manufacturing", "zh-tw"): RefinementCopyContract(
        "練習 6 - 觀察並微調釐清行為",
        "任務 6.1 - 觀察缺口",
        "任務 6.2 - 追加一條聚焦指示",
        "我可以在 10 月 18-19 日請 annual leave 嗎？",
        (
            "當回答取決於使用者是 Production Line 還是 Office/R&D，且對話中尚未確認時，"
            "詢問「你是 Production Line 還是 Office/R&D？」不要猜測。若使用者是 12-21 "
            "October 期間的 Office/R&D，請在決定核准者前先詢問是否支援 Peak Shipment Week。"
        ),
        instruction_leadin("# HR operations", "zh-tw"),
        (None, None, None),
        "選取 Save，開啟全新的 Preview，再送同一題：",
        (),
    ),
    ("electronics-manufacturing", "zh-cn"): RefinementCopyContract(
        "练习 6 - 观察并微调澄清行为",
        "任务 6.1 - 观察缺口",
        "任务 6.2 - 追加一条聚焦指示",
        "我可以在 10 月 18-19 日请 annual leave 吗？",
        (
            "当回答取决于用户是 Production Line 还是 Office/R&D，且对话中尚未确认时，"
            "询问“你是 Production Line 还是 Office/R&D？”不要猜测。若用户是 12-21 "
            "October 期间的 Office/R&D，请在决定审批人前先询问是否支持 Peak Shipment Week。"
        ),
        instruction_leadin("# HR operations", "zh-cn"),
        (None, None, None),
        "选择 Save，打开全新的 Preview，再次发送同一题：",
        (),
    ),
    ("retail", "en"): RefinementCopyContract(
        "Exercise 5 - Refine one instruction from evidence",
        "Task 5.1 - Observe the gap",
        "Task 5.2 - Add the single refinement",
        "Can I take annual leave next week?",
        (
            "When an answer depends on Store staff or Head office and that fact is not already "
            "known, ask exactly: \"Do you work in a store or at head office?\" Do not infer it."
        ),
        instruction_leadin("# Conversation", "en"),
        (None, None, None),
        "Select Save, open a new Preview conversation, and repeat the prompt:",
        (),
    ),
    ("retail", "zh-tw"): RefinementCopyContract(
        "Exercise 5 - 依測試缺口微調一條 instruction",
        "",
        "",
        "Can I take annual leave next week?",
        (
            "When an answer depends on Store staff or Head office and that fact is not already "
            "known, ask exactly: \"Do you work in a store or at head office?\" Do not infer it."
        ),
        instruction_leadin("# Conversation", "zh-tw"),
        (None, None, None),
        "選取 Save，開啟全新的 Preview，再送同一 prompt：",
        (),
    ),
    ("retail", "zh-cn"): RefinementCopyContract(
        "练习 5 - 根据证据微调一条 instruction",
        "",
        "",
        "Can I take annual leave next week?",
        (
            "When an answer depends on Store staff or Head office and that fact is not already "
            "known, ask exactly: \"Do you work in a store or at head office?\" Do not infer it."
        ),
        instruction_leadin("# Conversation", "zh-cn"),
        (None, None, None),
        "选择 Save，新建 Preview，再次发送同一 prompt：",
        (),
    ),
    ("automotive-manufacturing", "en"): RefinementCopyContract(
        "Exercise 4 - Test and refine one natural instruction",
        "",
        "",
        "Can I take annual leave on March 19-20?",
        (
            "For a planned annual or personal leave question in March 12-21, reuse the supplied "
            "leave type and dates. Ask for the missing role first: \"Are you Shop Floor or "
            "HQ / Vehicle Engineering?\" For HQ / Vehicle Engineering, ask about Launch Ramp "
            "support only when that fact is not stated. Treat only an explicit No as not "
            "supporting Launch Ramp."
        ),
        instruction_leadin("# HR conversation", "en"),
        (1, 3, 4),
        "Save, start three fresh Preview sessions, and send the fixed prompt in each:",
        (
            "answer Shop Floor",
            "answer HQ / Vehicle Engineering, then Yes",
            "answer HQ / Vehicle Engineering, then No",
        ),
    ),
    ("automotive-manufacturing", "zh-tw"): RefinementCopyContract(
        "練習 4 - 微調自然澄清指令",
        "",
        "",
        "Can I take annual leave on March 19-20?",
        (
            "For a planned annual or personal leave question in March 12-21, reuse the supplied "
            "leave type and dates. Ask for the missing role first: \"Are you Shop Floor or "
            "HQ / Vehicle Engineering?\" For HQ / Vehicle Engineering, ask about Launch Ramp "
            "support only when that fact is not stated. Treat only an explicit No as not "
            "supporting Launch Ramp."
        ),
        instruction_leadin("# HR conversation", "zh-tw"),
        (1, 3, 4),
        "選取 Save，開啟三個全新的 Preview session，各自送出：",
        (
            "回答 Shop Floor",
            "回答 HQ / Vehicle Engineering，再回答 Yes",
            "回答 HQ / Vehicle Engineering，再回答 No",
        ),
    ),
    ("automotive-manufacturing", "zh-cn"): RefinementCopyContract(
        "练习 4 - 微调自然 Clarification Instruction",
        "",
        "",
        "Can I take annual leave on March 19-20?",
        (
            "For a planned annual or personal leave question in March 12-21, reuse the supplied "
            "leave type and dates. Ask for the missing role first: \"Are you Shop Floor or "
            "HQ / Vehicle Engineering?\" For HQ / Vehicle Engineering, ask about Launch Ramp "
            "support only when that fact is not stated. Treat only an explicit No as not "
            "supporting Launch Ramp."
        ),
        instruction_leadin("# HR conversation", "zh-cn"),
        (1, 3, 4),
        "选择 Save，打开三个全新的 Preview session，各自发送：",
        (
            "回答 Shop Floor",
            "回答 HQ / Vehicle Engineering，再回答 Yes",
            "回答 HQ / Vehicle Engineering，再回答 No",
        ),
    ),
}
PUBLIC_WEBSITE_MARKER = re.compile(r"(?i)public websites?|公開網站|公开网站")
ADD_KNOWLEDGE_MARKER = re.compile(r"(?i)\+?\s*add knowledge")
COPY_BLOCK_SECTIONS = {
    ("retail", "standard-01-create-agents"): (2, 4),
    ("electronics-manufacturing", "standard-01-create-agents"): (2, 5),
    ("automotive-manufacturing", "standard-01-create-agents"): (2, 5),
    ("retail", "copilot-01-policy-agent"): (3,),
    ("electronics-manufacturing", "copilot-01-policy-agent"): (4,),
    ("automotive-manufacturing", "copilot-01-policy-agent"): (1,),
    ("retail", "copilot-04-evaluate-publish"): (7,),
    ("electronics-manufacturing", "copilot-04-evaluate-publish"): (8,),
    ("automotive-manufacturing", "copilot-04-evaluate-publish"): (7,),
}
EXERCISE_HEADING = re.compile(
    r"(?i)^(?:Exercise|練習|练习)\s+(?P<number>\d+)(?=\s|[-:—–]|$)"
)
ATX_HEADING = re.compile(
    r"(?m)^(?P<marks>#{1,6})[ \t]+(?P<title>[^\n]+?)[ \t]*$"
)
ORDERED_LIST_ITEM = re.compile(r"^(?P<indent> *)(?P<number>\d+)[.)][ \t]+")
MARKDOWN_FENCE = re.compile(
    r"^(?P<indent> *)(?P<marker>`{3,}|~{3,})(?P<info>.*)$"
)
MARKDOWN_QUOTE = re.compile(r"^ {0,3}>[ \t]?")
CLAUSE_BOUNDARY = re.compile(r"[.!?;:。！？；：]+")
CONDITIONAL_BOUNDARY = re.compile(r"[,，、]+")
SEARCH_ALL_WEBSITES = re.compile(r"(?i)search all websites")
SEARCH_ALL_DISABLE_DIRECT = (
    re.compile(
        r"(?i)(?:"
        r"(?:turn|switch)\s+off\s+(?:the\s+)?search all websites"
        r"(?:\s+(?:setting|toggle))?(?:\s+first)?"
        r"|(?:turn|switch)\s+(?:the\s+)?search all websites"
        r"(?:\s+(?:setting|toggle))?\s+off(?:\s+first)?"
        r"|disable\s+(?:the\s+)?search all websites"
        r"(?:\s+(?:setting|toggle))?(?:\s+first)?"
        r")"
    ),
    re.compile(
        r"(?:請)?(?:先)?(?:關閉|停用)\s*(?:the\s+)?search all websites"
        r"(?:\s*(?:開關|設定))?"
        r"|(?:請)?(?:先)?(?:將|把)\s*search all websites"
        r"(?:\s*(?:開關|設定))?\s*(?:關閉|停用)",
        re.I,
    ),
    re.compile(
        r"(?:请)?(?:先)?(?:关闭|停用|禁用)\s*(?:the\s+)?search all websites"
        r"(?:\s*(?:开关|设置))?"
        r"|(?:请)?(?:先)?(?:将|把)\s*search all websites"
        r"(?:\s*(?:开关|设置))?\s*(?:关闭|停用|禁用)",
        re.I,
    ),
)
SEARCH_ALL_DISABLE_CONDITIONS = (
    (
        re.compile(
            r"(?i)if\s+(?:the\s+)?search all websites"
            r"(?:\s+(?:setting|toggle))?\s+is\s+(?:turned\s+)?on"
        ),
        re.compile(
            r"(?i)(?:then\s+)?(?:please\s+)?(?:"
            r"(?:turn|switch)\s+(?:it|the\s+(?:setting|toggle))\s+off"
            r"|disable\s+(?:it|the\s+(?:setting|toggle))"
            r")(?:\s+first)?"
        ),
    ),
    (
        re.compile(
            r"(?:若|如果)\s*search all websites(?:\s*(?:開關|設定))?\s*"
            r"(?:目前)?(?:已|為|是|處於)?\s*(?:開啟|啟用)",
            re.I,
        ),
        re.compile(
            r"(?:請)?(?:先)?(?:"
            r"(?:關閉|停用)\s*(?:它|此開關|該開關|此設定|該設定|search all websites)"
            r"|(?:將|把)\s*(?:它|此開關|該開關|此設定|該設定|search all websites)"
            r"\s*(?:關閉|停用))",
            re.I,
        ),
    ),
    (
        re.compile(
            r"(?:若|如果)\s*search all websites(?:\s*(?:开关|设置))?\s*"
            r"(?:目前|当前)?(?:已|为|是|处于)?\s*(?:开启|启用)",
            re.I,
        ),
        re.compile(
            r"(?:请)?(?:先)?(?:"
            r"(?:关闭|停用|禁用)\s*(?:它|此开关|该开关|此设置|该设置|search all websites)"
            r"|(?:将|把)\s*(?:它|此开关|该开关|此设置|该设置|search all websites)"
            r"\s*(?:关闭|停用|禁用))",
            re.I,
        ),
    ),
)
SEARCH_ALL_ENABLE_DIRECT = (
    re.compile(
        r"(?i)(?:turn|switch)\s+on\s+(?:the\s+)?search all websites"
        r"(?:\s+(?:setting|toggle))?(?:\s+again)?"
        r"(?:\s*,?\s*(?:then|and)\s+.+)?"
        r"|(?:turn|switch)\s+(?:the\s+)?search all websites"
        r"(?:\s+(?:setting|toggle))?\s+on(?:\s+again)?"
        r"(?:\s*,?\s*(?:then|and)\s+.+)?"
        r"|enable\s+(?:the\s+)?search all websites"
        r"(?:\s+(?:setting|toggle))?(?:\s+again)?"
        r"(?:\s*,?\s*(?:then|and)\s+.+)?"
    ),
    re.compile(
        r"(?:請)?(?:開啟|啟用)\s*search all websites(?:\s*(?:開關|設定))?"
        r"|(?:請)?(?:將|把)\s*search all websites(?:\s*(?:開關|設定))?\s*(?:開啟|啟用)",
        re.I,
    ),
    re.compile(
        r"(?:请)?(?:开启|启用)\s*search all websites(?:\s*(?:开关|设置))?"
        r"|(?:请)?(?:将|把)\s*search all websites(?:\s*(?:开关|设置))?\s*(?:开启|启用)",
        re.I,
    ),
)
OBSOLETE_SEARCH_ALL_WORDING = (
    re.compile(
        r"(?i)\b(?:uncheck|unchecked|clear(?:\s+or\s+disable)?)"
        r"\s+(?:the\s+)?search all websites\b"
    ),
    re.compile(
        r"(?i)\b(?:do\s+not|don't)\s+check\s+(?:the\s+)?search all websites\b"
    ),
    re.compile(r"(?:不勾選|不要勾選|取消勾選|清除)\s*(?:the\s+)?search all websites", re.I),
    re.compile(r"(?:不勾选|不要勾选|取消勾选|清除)\s*(?:the\s+)?search all websites", re.I),
    re.compile(
        r"(?i)search all websites(?:\s+(?:checkbox|toggle|setting))?"
        r"\s*(?:is|remains|stays|keep)?\s*(?:unchecked|uncleared)"
    ),
    re.compile(
        r"(?i)search all websites\s*[:：]\s*(?:uncheck|clear|disable)"
    ),
    re.compile(
        r"search all websites(?:\s*(?:開關|設定|复选框|选项))?\s*"
        r"(?:不勾選|未勾選|不要勾選|取消勾選|不勾选|未勾选|不要勾选|取消勾选|清除)",
        re.I,
    ),
    re.compile(
        r"(?:將|把|将)\s*search all websites"
        r"(?:\s*(?:開關|設定|复选框|选项))?\s*"
        r"(?:取消勾選|不勾選|不要勾選|取消勾选|不勾选|不要勾选)",
        re.I,
    ),
)
TRAINER_DOCS = frozenset(
    {
        "teaching-guide.md",
        "teaching-guide.zh-TW.md",
        "demo-environment.md",
        "demo-environment.zh-TW.md",
    }
)
TRAINER_REFERENCE_MARKERS = TRAINER_DOCS | frozenset(
    {"teaching-guide", "demo-environment"}
)
SOURCE_SPECIAL_FILES = frozenset({"_config.yml", "_layouts/default.html"})
GENERATED_OUTPUT_FILES = frozenset(
    {
        "assets/main.css",
        "assets/minima-social-icons.svg",
        "feed.xml",
    }
)


class VerificationError(ValueError):
    """The Pages source or build artifact failed a publication gate."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise VerificationError(message)


def expected_markdown_files() -> set[str]:
    paths = {"index.md", "zh-tw/index.md", "zh-cn/index.md"}
    for directory in BUSINESS_UNITS:
        paths.update(
            {
                f"{directory}/index.md",
                f"{directory}/zh-tw/index.md",
                f"{directory}/zh-cn/index.md",
            }
        )
        for slug in LAB_SLUGS:
            paths.add(f"{directory}/{slug}/index.md")
            paths.update(f"{directory}/{slug}/{locale}/index.md" for locale in LOCALES)
    return paths


def expected_static_files() -> set[str]:
    paths = {"assets/favicon.svg", "assets/site.css", "assets/site.js"}
    for directory, assets in BUSINESS_UNITS.items():
        for locale in LOCALES:
            paths.update(f"{directory}/assets/{locale}/{name}" for name in assets["shared"])
            paths.add(
                f"{directory}/standard-03-manage-knowledge/{locale}/{assets['catalog']}"
            )
            paths.add(
                f"{directory}/standard-04-workflow-tools/{locale}/{assets['tracker']}"
            )
            paths.add(
                f"{directory}/copilot-02-knowledge-tools-skills/{locale}/{assets['inventory']}"
            )
            paths.add(
                f"{directory}/copilot-02-knowledge-tools-skills/{locale}/{assets['policy']}"
            )
            paths.add(
                f"{directory}/copilot-02-knowledge-tools-skills/{locale}/{assets['skill']}"
            )
    return paths


EXPECTED_MARKDOWN_FILES = expected_markdown_files()
EXPECTED_STATIC_FILES = expected_static_files()
DOWNLOADABLE_EXTENSIONS = frozenset(
    {".csv", ".doc", ".docx", ".pdf", ".ppt", ".pptx", ".xls", ".xlsx", ".zip"}
)
DOWNLOADABLE_STATIC_FILES = frozenset(
    relative
    for relative in EXPECTED_STATIC_FILES
    if Path(relative).suffix.casefold() in DOWNLOADABLE_EXTENSIONS
)
EXPECTED_HTML_FILES = {
    path.removesuffix("index.md") + "index.html" for path in EXPECTED_MARKDOWN_FILES
}
EXPECTED_SOURCE_FILES = (
    EXPECTED_MARKDOWN_FILES
    | EXPECTED_STATIC_FILES
    | TRAINER_DOCS
    | SOURCE_SPECIAL_FILES
)
PUBLISHABLE_SOURCE_FILES = EXPECTED_MARKDOWN_FILES | EXPECTED_STATIC_FILES | SOURCE_SPECIAL_FILES
EXPECTED_SITE_FILES = EXPECTED_HTML_FILES | EXPECTED_STATIC_FILES | GENERATED_OUTPUT_FILES

ALLOWED_CONFIG_KEYS = {
    "baseurl",
    "defaults",
    "description",
    "exclude",
    "header_pages",
    "markdown",
    "permalink",
    "plugins",
    "relative_links",
    "theme",
    "title",
    "url",
}
EXPECTED_DEFAULTS_BLOCK = (
    (2, "- scope:"),
    (6, 'path: ""'),
    (4, "values:"),
    (6, "layout: default"),
)


def parse_scalar(raw: str, context: str) -> str:
    value = re.sub(r" +#.*$", "", raw.strip()).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        value = value[1:-1]
    require(bool(value), f"{context}: YAML scalar cannot be empty")
    return value


@dataclass(frozen=True)
class SiteConfig:
    scalar: dict[str, str]
    lists: dict[str, tuple[str, ...]]
    nested: dict[tuple[str, str], str]


def parse_site_config(path: Path) -> SiteConfig:
    try:
        raw = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeError) as error:
        raise VerificationError(f"{path}: cannot read _config.yml: {error}") from error

    require(
        all(not char.isspace() or char in {" ", "\n", "\r"} for char in raw),
        f"{path}: only ASCII space and CR/LF newlines are supported in _config.yml",
    )
    require("\r" not in raw.replace("\r\n", ""), f"{path}: bare carriage returns are not supported")
    lines = raw.replace("\r\n", "\n").split("\n")
    scalars: dict[str, str] = {}
    lists: dict[str, tuple[str, ...]] = {}
    nested: dict[tuple[str, str], str] = {}
    list_values: dict[str, list[str]] = {}
    defaults_block: list[tuple[int, str]] = []
    seen_keys: set[str] = set()
    current_key = ""
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        require(stripped not in {"---", "...", "%YAML"}, f"{path}:{number}: multiple YAML documents are not supported")
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            match = re.fullmatch(r"([A-Za-z_][\w-]*):(?:\s*(.*))?", line)
            require(match is not None, f"{path}:{number}: unsupported top-level YAML syntax")
            key = match[1]
            require(key in ALLOWED_CONFIG_KEYS, f"{path}:{number}: unsupported _config.yml key {key}")
            require(key not in seen_keys, f"{path}:{number}: duplicate YAML key {key}")
            seen_keys.add(key)
            raw = (match[2] or "").strip()
            current_key = key
            if raw:
                require(
                    key not in {"plugins", "relative_links", "exclude", "defaults"},
                    f"{path}:{number}: {key} must use the expected block syntax",
                )
                scalars[key] = parse_scalar(raw, f"{path}:{number}")
            elif key in {"exclude", "plugins"}:
                list_values[key] = []
                lists[key] = ()
            elif key in {"relative_links", "defaults"}:
                pass
            else:
                raise VerificationError(f"{path}:{number}: {key} requires a scalar value")
            continue

        if current_key in list_values:
            require(indent == 2, f"{path}:{number}: {current_key} entries must use two-space indentation")
            match = re.fullmatch(r"  - (.+?)\s*", line)
            require(match is not None, f"{path}:{number}: unsupported list syntax under {current_key}")
            value = parse_scalar(match[1], f"{path}:{number}")
            require(value not in list_values[current_key], f"{path}:{number}: duplicate {current_key} entry {value}")
            list_values[current_key].append(value)
            lists[current_key] = tuple(list_values[current_key])
            continue

        if current_key == "relative_links":
            require(indent == 2, f"{path}:{number}: relative_links entries must use two-space indentation")
            match = re.fullmatch(r"  ([A-Za-z_][\w-]*):\s*(.+?)\s*", line)
            require(match is not None, f"{path}:{number}: unsupported relative_links syntax")
            nested_key = (current_key, match[1])
            require(nested_key not in nested, f"{path}:{number}: duplicate nested YAML key {match[1]}")
            nested[nested_key] = parse_scalar(match[2], f"{path}:{number}")
            continue

        if current_key == "defaults":
            defaults_block.append((indent, stripped))
            continue

        raise VerificationError(f"{path}:{number}: unsupported indentation or mapping syntax")

    lists.update({key: tuple(values) for key, values in list_values.items()})
    require(seen_keys == ALLOWED_CONFIG_KEYS, (
        f"{path}: _config.yml keys differ: "
        f"missing={sorted(ALLOWED_CONFIG_KEYS - seen_keys)}, "
        f"unexpected={sorted(seen_keys - ALLOWED_CONFIG_KEYS)}"
    ))
    require(tuple(defaults_block) == EXPECTED_DEFAULTS_BLOCK, "_config.yml: defaults block differs from the publishable layout")
    return SiteConfig(scalars, lists, nested)


def verify_config(docs_dir: Path) -> None:
    config = parse_site_config(docs_dir / "_config.yml")
    expected_scalars = {
        "url": ORIGIN,
        "baseurl": BASE_URL,
        "theme": "minima",
        "markdown": "kramdown",
        "permalink": "pretty",
        "header_pages": "[]",
    }
    for key, expected in expected_scalars.items():
        require(config.scalar.get(key) == expected, f"_config.yml: {key} must be {expected!r}")
    require(bool(config.scalar.get("title")), "_config.yml: title must not be empty")
    require(bool(config.scalar.get("description")), "_config.yml: description must not be empty")
    require(
        config.lists.get("plugins") == ("jekyll-relative-links",),
        "_config.yml: plugins must contain exactly jekyll-relative-links",
    )
    require(
        set(config.lists.get("exclude", ())) == TRAINER_DOCS
        and len(config.lists.get("exclude", ())) == len(TRAINER_DOCS),
        "_config.yml: exclude must contain exactly the four trainer documents once each",
    )
    require(
        config.nested.get(("relative_links", "enabled")) == "true",
        "_config.yml: relative_links.enabled must be true",
    )
    require(
        config.nested.get(("relative_links", "collections")) == "true",
        "_config.yml: relative_links.collections must be true",
    )


@dataclass(frozen=True)
class TreeInventory:
    files: frozenset[str]
    directories: frozenset[str]


def tree_inventory(root: Path) -> TreeInventory:
    require(root.exists(), f"missing directory: {root}")
    require(root.is_dir(), f"expected directory: {root}")
    require(not root.is_symlink(), f"symlink root is not allowed: {root}")
    files: set[str] = set()
    directories: set[str] = set()

    def walk_error(error: OSError) -> None:
        raise VerificationError(f"cannot inspect {error.filename or root}: {error.strerror or error}")

    for current, directory_names, file_names in os.walk(root, followlinks=False, onerror=walk_error):
        current_path = Path(current)
        relative_current = current_path.relative_to(root)
        if relative_current != Path("."):
            directories.add(relative_current.as_posix())
        for name in directory_names:
            child = current_path / name
            require(not child.is_symlink(), f"symlink directory is not allowed: {child}")
        for name in file_names:
            child = current_path / name
            require(not child.is_symlink(), f"symlink file is not allowed: {child}")
            require(child.is_file(), f"non-regular source entry is not allowed: {child}")
            files.add(child.relative_to(root).as_posix())
    return TreeInventory(frozenset(files), frozenset(directories))


def summarize_paths(paths: Iterable[str], limit: int = 8) -> str:
    ordered = sorted(paths)
    rendered = ", ".join(ordered[:limit])
    if len(ordered) > limit:
        rendered += f", ... ({len(ordered) - limit} more)"
    return rendered


def verify_exact_inventory(label: str, actual: frozenset[str], expected: set[str]) -> None:
    missing = expected - actual
    unexpected = actual - expected
    if missing or unexpected:
        details = []
        if missing:
            details.append(f"missing={summarize_paths(missing)}")
        if unexpected:
            details.append(f"unexpected={summarize_paths(unexpected)}")
        raise VerificationError(f"{label}: {'; '.join(details)}")


def verify_file_link_enhancer(docs_dir: Path) -> None:
    path = docs_dir / "assets/site.js"
    source = path.read_text(encoding="utf-8")
    require(
        len(re.findall(r"\bfunction\s+enhanceFileDownloadLinks\s*\(", source)) == 1,
        "assets/site.js: missing file-download enhancer function",
    )
    require(
        'doc.querySelectorAll(".markdown-body a[href]")' in source,
        "assets/site.js: file-download enhancer must target .markdown-body a[href]",
    )
    require(
        'anchor.setAttribute("target", "_blank")' in source,
        "assets/site.js: file-download enhancer must set target=_blank",
    )
    require(
        'anchor.removeAttribute("download")' in source,
        "assets/site.js: file-download enhancer must remove the download attribute",
    )
    require(
        'for (const token of ["noopener", "noreferrer"])' in source,
        "assets/site.js: file-download enhancer must add noopener and noreferrer",
    )
    require(
        re.search(r"\.setAttribute\(\s*['\"]download['\"]", source) is None,
        "assets/site.js: file-download enhancer must not set the download attribute",
    )
    initialize_match = re.search(
        r"function\s+initializePage\s*\([^)]*\)\s*\{(?P<body>.*?)\n\s*\}",
        source,
        re.S,
    )
    require(initialize_match is not None, "assets/site.js: missing initializePage")
    require(
        initialize_match["body"].count("enhanceFileDownloadLinks(win, doc)") == 1,
        "assets/site.js: initializePage must invoke enhanceFileDownloadLinks exactly once",
    )
    require(
        "function enhanceFileDownloadLinks" not in (
            docs_dir / "_layouts/default.html"
        ).read_text(encoding="utf-8"),
        "_layouts/default.html: file-download logic must remain centralized in assets/site.js",
    )

    pattern_match = re.search(
        r"\bconst\s+DOWNLOAD_FILE_EXT_RE\s*=\s*/(?P<pattern>[^/\n]+)/(?P<flags>[A-Za-z]*)\s*;",
        source,
    )
    require(
        pattern_match is not None,
        "assets/site.js: missing DOWNLOAD_FILE_EXT_RE",
    )
    flags = pattern_match["flags"]
    require(
        set(flags) <= {"i"} and "i" in flags,
        "assets/site.js: DOWNLOAD_FILE_EXT_RE must use only the i flag",
    )
    try:
        pattern = re.compile(pattern_match["pattern"], re.I)
    except re.error as error:
        raise VerificationError(
            f"assets/site.js: invalid DOWNLOAD_FILE_EXT_RE: {error}"
        ) from error
    required_extensions = DOWNLOADABLE_EXTENSIONS | {
        Path(relative).suffix.casefold() for relative in DOWNLOADABLE_STATIC_FILES
    }
    for extension in sorted(required_extensions):
        require(
            pattern.search(f"fixture{extension}") is not None,
            f"assets/site.js: DOWNLOAD_FILE_EXT_RE does not match {extension}",
        )
    for non_download in ("fixture.html", "fixture.md", "fixture.pdf.html", "/PL-7008/retail/"):
        require(
            pattern.search(non_download) is None,
            f"assets/site.js: DOWNLOAD_FILE_EXT_RE unexpectedly matches {non_download}",
        )


DATAVERSE_ROW_COUNT_CONFIRMATION = re.compile(
    r"(?m)^ {0,3}(?:\d+[.)]|[-+*])[ \t]+[^\n]*"
    r"\*\*1,500 (?:imported )?rows\*\*"
)
DATAVERSE_ROW_COUNT_STRONG_TEXTS = {"1,500 rows", "1,500 imported rows"}
DATAVERSE_REMOVED_MARKERS = (
    "API link to table data",
    "?$count=true&$top=1",
    "@odata.count",
)


def find_dataverse_removed_marker(value: str) -> str | None:
    decoded = unescape(value)
    candidates = (value, decoded, unquote(decoded))
    return next(
        (
            marker
            for marker in DATAVERSE_REMOVED_MARKERS
            for candidate in candidates
            if marker in candidate
        ),
        None,
    )


def verify_dataverse_import_source(
    relative: str,
    source: str,
    table: str,
) -> None:
    locale = next(locale for locale in LOCALES if f"/{locale}/" in relative)
    details_matches = tuple(re.finditer(r"(?m)^<details>$", source))
    require(
        len(details_matches) == 1,
        f"{relative}: expected exactly one un-attributed <details> block",
    )
    require(
        len(re.findall(r"(?m)^<details(?:\s|>)", source)) == 1,
        f"{relative}: unexpected additional or attributed <details> element",
    )
    details_start = details_matches[0].start()
    close_matches = tuple(re.finditer(r"(?m)^</details>$", source))
    require(len(close_matches) == 1, f"{relative}: missing or duplicate </details>")
    details_end = close_matches[0].end()
    require(details_start < details_end, f"{relative}: malformed <details> ordering")
    primary = source[:details_start]
    fallback = source[details_start:details_end]
    post_import = source[details_end:]
    next_exercise = re.search(r"(?m)^##\s+", post_import)
    post_acceptance = (
        post_import[: next_exercise.start()]
        if next_exercise is not None
        else post_import
    )
    post_leadin = post_acceptance.lstrip().split("\n\n", 1)[0]

    summary = DATAVERSE_FALLBACK_SUMMARIES[locale]
    require(
        fallback.count(f"<summary>{summary}</summary>") == 1,
        f"{relative}: fallback summary must use the exact localized text",
    )
    require(
        fallback.count('<div markdown="1">') == 1,
        f"{relative}: fallback must parse Markdown through one <div markdown=\"1\">",
    )
    require(
        "<details open" not in source and "<details open=" not in source,
        f"{relative}: fallback <details> must be collapsed by default",
    )
    require(
        re.search(
            r"(?m)^Complete only this primary \*\*Data workspace\*\*|"
            r"^本 Lab 只需完成這個主要 \*\*Data workspace\*\*|"
            r"^本实验只需完成这个主要 \*\*Data workspace\*\*",
            primary,
        ),
        f"{relative}: primary Data workspace path needs explicit one-method guidance",
    )
    primary_list_items = re.findall(
        r"(?m)^\d+[.)][ \t]+[^\n]+$",
        primary,
    )
    primary_import_steps = [
        item
        for item in primary_list_items
        if "Create with Excel or .CSV file" in item
        or "Import an Excel file or .CSV" in item
    ]
    require(
        len(primary_import_steps) == 1,
        f"{relative}: expected exactly one primary Data workspace ordered-list entry; "
        f"found {len(primary_import_steps)}",
    )
    require(
        all(marker in primary_import_steps[0] for marker in (
            "Create with Excel or .CSV file",
            "Import an Excel file or .CSV",
        )),
        f"{relative}: canonical primary Data workspace entry must show both supported labels",
    )
    require("Save and exit" in primary, f"{relative}: primary path is missing Save and exit")
    table_fence = re.compile(
        rf"(?m)^[ \t]*```text\n[ \t]*{re.escape(table)}\n[ \t]*```[ \t]*$"
    )
    require(
        len(tuple(table_fence.finditer(primary))) == 1,
        f"{relative}: exact table Display name copy fence must appear once in the primary path",
    )
    for action in ("Create with external data", "> **Import data** >"):
        require(action not in primary, f"{relative}: fallback action leaked into the primary path: {action}")
        require(action not in post_import, f"{relative}: fallback action leaked after </details>: {action}")
        require(action in fallback, f"{relative}: fallback action is missing from <details>: {action}")
    for marker in (
        "File (Excel, .CSV)",
        "Power Query",
        "Text/CSV",
        "Load to new table",
        "Unique primary name column",
    ):
        require(marker in fallback, f"{relative}: <details> is missing {marker}")
    power_query_lines = re.findall(
        r"(?m)^(?:\d+[.)][ \t]+)?(?:Select|選|选择)[^\n]*"
        r"\*\*Tables\*\*[^\n]*>[^\n]*\*\*Import data\*\*[^\n]*$",
        fallback,
    )
    require(
        len(power_query_lines) == 1,
        f"{relative}: Power Query actions must be in one top-level paragraph or ordered-list item",
    )
    for marker in ("Solutions", "Lab Exercises"):
        require(
            marker in post_leadin,
            f"{relative}: post-import acceptance lead-in is missing {marker}",
        )
    removed_marker = find_dataverse_removed_marker(source)
    require(
        removed_marker is None,
        f"{relative}: removed Dataverse API marker reappeared: {removed_marker}",
    )
    require(
        DATAVERSE_ROW_COUNT_CONFIRMATION.search(
            visible_markdown_source(post_acceptance)
        ) is not None,
        f"{relative}: post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
    )
    if locale != "en":
        require(
            "### Main import path" not in source,
            f"{relative}: Main import path heading is not localized",
        )


def verify_dataverse_import_sources(docs_dir: Path) -> None:
    require(
        len(DATAVERSE_IMPORT_MARKDOWN_TABLES) == 18,
        "internal Dataverse import contract is not 18 pages",
    )
    for relative, table in sorted(DATAVERSE_IMPORT_MARKDOWN_TABLES.items()):
        path = docs_dir / relative
        verify_dataverse_import_source(
            relative,
            path.read_text(encoding="utf-8"),
            table,
        )


def verify_source(docs_dir: Path) -> None:
    require(len(EXPECTED_MARKDOWN_FILES) == 132, "internal page inventory is not 132 files")
    require(len(EXPECTED_STATIC_FILES) == 84, "internal static asset inventory is not 84 files")
    require(
        len(DOWNLOADABLE_STATIC_FILES) == 81,
        "internal downloadable static asset inventory is not 81 files",
    )
    inventory = tree_inventory(docs_dir)
    verify_exact_inventory("docs source inventory", inventory.files, EXPECTED_SOURCE_FILES)
    verify_config(docs_dir)
    layout = (docs_dir / "_layouts" / "default.html").read_text(encoding="utf-8")
    site_script = (docs_dir / "assets" / "site.js").read_text(encoding="utf-8")
    site_styles = (docs_dir / "assets" / "site.css").read_text(encoding="utf-8")
    require(
        f"/assets/site.css?v={SITE_CSS_VERSION}" in layout,
        f"_layouts/default.html must load assets/site.css?v={SITE_CSS_VERSION}",
    )
    for selector in (
        ".markdown-body details",
        ".markdown-body details > summary",
        ".markdown-body details > summary:focus-visible",
        ".markdown-body details > div",
    ):
        require(
            selector in site_styles,
            f"assets/site.css is missing details disclosure selector: {selector}",
        )
    require(
        "/assets/site.js" in layout and "defer" in layout,
        "_layouts/default.html must load the deferred assets/site.js Copy-button script",
    )
    verify_dataverse_import_sources(docs_dir)
    require(
        'querySelectorAll(".markdown-body pre")' in site_script,
        "assets/site.js is missing the .markdown-body pre Copy-button selector",
    )
    require(
        '.replace(/\\r\\n?/g, "\\n")' in site_script
        and '.replace(/\\n$/, "")' in site_script,
        "assets/site.js must strip one terminal newline before copying a text block",
    )
    for relative in sorted(PUBLISHABLE_SOURCE_FILES - {"_config.yml"}):
        path = docs_dir / relative
        if path.suffix.casefold() not in {".html", ".md", ".yml", ".js", ".css"}:
            continue
        source = path.read_text(encoding="utf-8").casefold()
        referenced = sorted(
            marker for marker in TRAINER_REFERENCE_MARKERS
            if marker.casefold() in source
        )
        require(
            not referenced,
            f"{relative}: publishable source references trainer document(s): {', '.join(referenced)}",
        )
    verify_file_link_enhancer(docs_dir)
    for relative in sorted(EXPECTED_STATIC_FILES):
        require((docs_dir / relative).stat().st_size > 0, f"empty source static file: {relative}")


def stage_source(docs_dir: Path, stage_dir: Path) -> None:
    verify_source(docs_dir)
    require(not stage_dir.exists(), f"staging directory must not exist before build: {stage_dir}")
    require(not stage_dir.is_symlink(), f"staging directory cannot be a symlink: {stage_dir}")
    stage_dir.mkdir(parents=True)
    for relative in sorted(PUBLISHABLE_SOURCE_FILES):
        source = docs_dir / relative
        destination = stage_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        require(sha256(source) == sha256(destination), f"staging SHA-256 mismatch: {relative}")
    inventory = tree_inventory(stage_dir)
    verify_exact_inventory("staged Pages source inventory", inventory.files, PUBLISHABLE_SOURCE_FILES)


def trainer_path(relative: str) -> bool:
    return any(
        part.startswith("teaching-guide") or part.startswith("demo-environment")
        for part in Path(relative).parts
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def structural_markdown(line: str, in_html_comment: bool) -> tuple[str, bool]:
    visible: list[str] = []
    position = 0
    while position < len(line):
        if in_html_comment:
            end = line.find("-->", position)
            if end < 0:
                return "".join(visible), True
            position = end + 3
            in_html_comment = False
            continue
        start = line.find("<!--", position)
        if start < 0:
            visible.append(line[position:])
            break
        visible.append(line[position:start])
        position = start + 4
        in_html_comment = True
    return "".join(visible), in_html_comment


def without_markdown_inline_code(source: str) -> str:
    visible: list[str] = []
    position = 0
    while position < len(source):
        opening = source.find("`", position)
        if opening < 0:
            visible.append(source[position:])
            break
        end_marker = opening + 1
        while end_marker < len(source) and source[end_marker] == "`":
            end_marker += 1
        marker = source[opening:end_marker]
        closing = source.find(marker, end_marker)
        if closing < 0:
            visible.append(source[position:])
            break
        visible.append(source[position:opening])
        visible.append(
            "".join(
                "\n" if character == "\n" else "x"
                for character in source[opening : closing + len(marker)]
            )
        )
        position = closing + len(marker)
    return "".join(visible)


def visible_markdown_source(source: str) -> str:
    visible: list[str] = []
    marker = ""
    indent = 0
    depth = 0
    opened = 0
    in_html_comment = False
    for number, raw in enumerate(source.replace("\r\n", "\n").splitlines(True), 1):
        content = raw
        level = 0
        while (not marker or level < depth) and (
            quote := MARKDOWN_QUOTE.match(content)
        ):
            content = content[quote.end():]
            level += 1
        fence = MARKDOWN_FENCE.fullmatch(content.rstrip("\n"))
        if marker:
            if (
                level == depth
                and fence
                and fence["marker"].startswith(marker)
                and not fence["info"].strip()
                and len(fence["indent"]) <= indent + 3
            ):
                marker = ""
            continue
        content, in_html_comment = structural_markdown(content, in_html_comment)
        fence = MARKDOWN_FENCE.fullmatch(content.rstrip("\n"))
        if fence and not (
            fence["marker"].startswith("`") and "`" in fence["info"]
        ):
            marker = fence["marker"]
            indent = len(fence["indent"])
            depth = level
            opened = number
            continue
        visible.append(content)
    require(marker == "", f"unclosed {marker} code fence at line {opened}")
    return without_markdown_inline_code("".join(visible))


def markdown_text_fence_payloads(source: str) -> tuple[str, ...]:
    payloads: list[str] = []
    block: list[str] | None = None
    marker = ""
    indent = 0
    depth = 0
    info = ""
    opened = 0
    in_html_comment = False
    for number, line in enumerate(source.replace("\r\n", "\n").splitlines(True), 1):
        content = line
        level = 0
        while (block is None or level < depth) and (quote := MARKDOWN_QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        structural_content = content
        if block is None:
            structural_content, in_html_comment = structural_markdown(
                content, in_html_comment,
            )
        fence = MARKDOWN_FENCE.fullmatch(structural_content.rstrip("\n"))
        if block is None:
            if fence and not (
                fence["marker"].startswith("`") and "`" in fence["info"]
            ):
                marker = fence["marker"]
                indent = len(fence["indent"])
                depth = level
                info = fence["info"].strip()
                opened = number
                block = []
            continue
        if (
            level == depth
            and fence
            and fence["marker"].startswith(marker)
            and not fence["info"].strip()
            and len(fence["indent"]) <= indent + 3
        ):
            if info == "text":
                payloads.append("".join(block))
            block = None
            continue
        offset = min(indent, len(content) - len(content.lstrip(" ")))
        block.append(content[offset:])
    require(block is None, f"unclosed {marker} code fence at line {opened}")
    return tuple(payloads)


def exercise_number(heading: str) -> int | None:
    match = EXERCISE_HEADING.match(heading)
    return int(match["number"]) if match else None


def markdown_exercise_section(text: str, number: int) -> str:
    headings = tuple(
        heading
        for heading in ATX_HEADING.finditer(text)
        if len(heading["marks"]) == 2
    )
    for index, heading in enumerate(headings):
        if exercise_number(heading["title"].strip()) != number:
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        return text[heading.start():end]
    raise VerificationError(f"missing Exercise {number} Markdown section")


def ordered_list_restarts(text: str) -> tuple[int, ...]:
    marker = ""
    indent = 0
    depth = 0
    list_open = False
    after_blank = False
    restarts: list[int] = []
    in_comment = False
    for raw in text.replace("\r\n", "\n").splitlines(keepends=True):
        content = raw
        level = 0
        while (not marker or level < depth) and (quote := MARKDOWN_QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = MARKDOWN_FENCE.fullmatch(content.rstrip("\n"))
        if marker:
            if (
                level == depth
                and fence
                and fence["marker"].startswith(marker)
                and not fence["info"].strip()
                and len(fence["indent"]) <= indent + 3
            ):
                marker = ""
            continue
        if in_comment:
            end = content.find("-->")
            if end >= 0:
                in_comment = False
                content = content[end + 3:]
            else:
                continue
        comment_start = content.find("<!--")
        if comment_start >= 0:
            comment_end = content.find("-->", comment_start + 4)
            if comment_end < 0:
                in_comment = True
                content = content[:comment_start]
            else:
                content = content[:comment_start] + content[comment_end + 3:]
            list_open = False
        if fence and not (
            fence["marker"].startswith("`") and "`" in fence["info"]
        ):
            marker = fence["marker"]
            indent = len(fence["indent"])
            depth = level
            if indent == 0:
                list_open = False
            after_blank = False
            continue
        line = content.removesuffix("\n")
        if not line.strip():
            after_blank = True
            continue
        item = ORDERED_LIST_ITEM.match(line)
        if item and not item["indent"]:
            number = int(item["number"])
            if number > 1 and not list_open:
                restarts.append(number)
            list_open = True
            after_blank = False
            continue
        if line.startswith((" ", "\t")):
            continue
        if (
            ATX_HEADING.match(line)
            or re.match(r"^(?:-{3,}|\*{3,}|_{3,})\s*$", line)
            or (after_blank and list_open)
            or re.match(r"^[-*+][ \t]+", line)
            or line.startswith("|")
        ):
            list_open = False
        after_blank = False
    return tuple(restarts)


def stranded_text_fences(text: str) -> tuple[int, ...]:
    marker = ""
    indent = 0
    depth = 0
    list_open = False
    after_blank = False
    stranded: list[int] = []
    in_comment = False
    for number, raw in enumerate(text.replace("\r\n", "\n").splitlines(keepends=True), 1):
        content = raw
        level = 0
        while (not marker or level < depth) and (quote := MARKDOWN_QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = MARKDOWN_FENCE.fullmatch(content.rstrip("\n"))
        if marker:
            if (
                level == depth
                and fence
                and fence["marker"].startswith(marker)
                and not fence["info"].strip()
                and len(fence["indent"]) <= indent + 3
            ):
                marker = ""
            continue
        if in_comment:
            end = content.find("-->")
            if end >= 0:
                in_comment = False
                content = content[end + 3:]
            else:
                continue
        comment_start = content.find("<!--")
        if comment_start >= 0:
            comment_end = content.find("-->", comment_start + 4)
            if comment_end < 0:
                in_comment = True
                content = content[:comment_start]
            else:
                content = content[:comment_start] + content[comment_end + 3:]
            list_open = False
        if fence and not (
            fence["marker"].startswith("`") and "`" in fence["info"]
        ):
            indent = len(fence["indent"])
            if indent > 0 and fence["info"].strip() == "text" and not list_open:
                stranded.append(number)
            marker = fence["marker"]
            depth = level
            if indent == 0:
                list_open = False
            after_blank = False
            continue
        line = content.removesuffix("\n")
        if not line.strip():
            after_blank = True
            continue
        item = ORDERED_LIST_ITEM.match(line)
        if item and not item["indent"]:
            list_open = True
            after_blank = False
            continue
        if line.startswith((" ", "\t")):
            continue
        if (
            ATX_HEADING.match(line)
            or re.match(r"^(?:-{3,}|\*{3,}|_{3,})\s*$", line)
            or (after_blank and list_open)
            or re.match(r"^[-*+][ \t]+", line)
            or line.startswith("|")
        ):
            list_open = False
        after_blank = False
    return tuple(stranded)


def copy_block_markdown_files() -> set[str]:
    return {
        f"{directory}/{slug}/{locale}/index.md"
        for directory in BUSINESS_UNITS
        for slug in COPY_BLOCK_SLUGS
        for locale in LOCALES
    }


def copy_block_sections(source: str) -> tuple[int, ...]:
    parts = source.replace("\\", "/").split("/")
    require(
        len(parts) == 4 and parts[2] in LOCALES and parts[3] == "index.md",
        f"unsupported copy-block source path: {source}",
    )
    return COPY_BLOCK_SECTIONS[(parts[0], parts[1])]


def verify_rendered_copy_blocks(
    relative: str,
    blocks: list[CopyablePreBlock],
    expected: tuple[str, ...],
) -> None:
    for index, block in enumerate(blocks):
        require(
            len(block.codes) == 1,
            f"{relative}: rendered .language-text pre #{index + 1} must contain exactly one "
            "<code> element because the Copy button uses the first code element",
        )
    actual = tuple(
        single_line_copy_payload(code.text)
        for block in blocks
        for code in block.codes
    )
    normalized_expected = tuple(single_line_copy_payload(value) for value in expected)
    require(
        actual == normalized_expected,
        f"{relative}: rendered .language-text pre payloads differ from Markdown text fences "
        f"(expected {len(normalized_expected)}, found {len(actual)})",
    )


@dataclass(frozen=True)
class Reference:
    kind: str
    url: str
    in_markdown_body: bool = False


@dataclass(frozen=True)
class CopyableCode:
    text: str
    visible: bool


@dataclass(frozen=True)
class CopyablePreBlock:
    codes: tuple[CopyableCode, ...]
    pre_visible: bool
    ordered_list_id: int | None
    section: str
    subsection: str
    ordered_list_item: int | None
    ordered_list_item_text_before: str
    prose_before: str
    ordering_prose_before: str
    inside_details: bool
    document_offset: int


@dataclass(frozen=True)
class RenderedParagraph:
    text: str
    inside_ordered_list: bool
    start_offset: int
    end_offset: int


@dataclass(frozen=True)
class DetailsParagraph:
    text: str
    inside_ordered_list: bool


@dataclass(frozen=True)
class DetailsBlock:
    has_open_attribute: bool
    summary_count: int
    direct_summary_count: int
    summary_text: str
    visible_text: str
    start_offset: int
    end_offset: int
    ordered_list_ids: tuple[int, ...]
    paragraphs: tuple[DetailsParagraph, ...]


@dataclass(frozen=True)
class ScriptReference:
    url: str
    deferred: bool
    nomodule: bool
    script_type: str


@dataclass
class ActiveDetails:
    has_open_attribute: bool
    start_offset: int
    summary_count: int = 0
    direct_summary_count: int = 0
    summary_parts: list[str] = field(default_factory=list)
    visible_parts: list[str] = field(default_factory=list)
    ordered_list_ids: list[int] = field(default_factory=list)
    paragraphs: list[DetailsParagraph] = field(default_factory=list)


class PageParser(HTMLParser):
    INERT_TAGS = frozenset({"noscript", "template"})
    NON_RENDERED_TEXT_TAGS = frozenset({"script", "style"})
    P_IMPLICIT_CLOSE_TAGS = frozenset(
        {
            "address",
            "article",
            "aside",
            "blockquote",
            "div",
            "dl",
            "fieldset",
            "footer",
            "form",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "header",
            "hr",
            "main",
            "nav",
            "ol",
            "p",
            "pre",
            "section",
            "table",
            "ul",
        }
    )
    VOID_TAGS = frozenset(
        {
            "area",
            "base",
            "br",
            "col",
            "embed",
            "hr",
            "img",
            "input",
            "link",
            "meta",
            "param",
            "source",
            "track",
            "wbr",
        }
    )

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.title = ""
        self.in_title = False
        self.inert_depth = 0
        self.head_depth = 0
        self.has_site_header = False
        self.has_site_main = False
        self.site_header_stack: list[bool] = []
        self.theme_bootstrap_count = 0
        self.theme_bootstrap_before_stylesheet = False
        self.site_stylesheet_seen = False
        self.theme_toggle_elements = 0
        self.enabled_theme_toggles = 0
        self.ids: set[str] = set()
        self.named_anchors: set[str] = set()
        self.references: list[Reference] = []
        self.icons: list[str] = []
        self.stylesheets: list[str] = []
        self.scripts: list[ScriptReference] = []
        self.has_base = False
        self.div_stack: list[bool] = []
        self.copyable_pre_blocks: list[CopyablePreBlock] = []
        self.details_blocks: list[DetailsBlock] = []
        self.rendered_markdown_attributes = 0
        self.visible_text_parts: list[str] = []
        self.pre_text_parts: list[str] = []
        self._visible_text_length = 0
        self._active_details: ActiveDetails | None = None
        self._summary_depth = 0
        self._paragraph_parts: list[str] | None = None
        self._paragraph_start_offset = 0
        self._paragraph_inside_ordered_list = False
        self.ordered_list_text: dict[int, list[str]] = {}
        self.ordered_list_item_text: dict[tuple[int, int], list[str]] = {}
        self.ordered_list_item_start_offsets: dict[tuple[int, int], int] = {}
        self.ordered_list_is_top_level: dict[int, bool] = {}
        self.paragraph_blocks: list[RenderedParagraph] = []
        self.ordered_list_direct_items: dict[int, list[str]] = {}
        self.ordered_list_item_all_prose: dict[int, list[str]] = {}
        self.ordered_list_all_prose: dict[int, list[str]] = {}
        self.list_item_strong_spans: list[tuple[int, str]] = []
        self._strong_stack: list[tuple[int, list[str], bool]] = []
        self._list_stack: list[tuple[str, int | None]] = []
        self._list_item_stack: list[tuple[int | None, int | None]] = []
        self._ordered_list_items: dict[int, int] = {}
        self._next_ordered_list_id = 1
        self._heading_level: int | None = None
        self._heading_parts: list[str] = []
        self._heading_start_offset = 0
        self.h2_heading_starts: list[int] = []
        self.section = ""
        self.subsection = ""
        self._visibility_stack: list[bool] = []
        self._open_tag_stack: list[str] = []
        self._pre_depth = 0
        self._non_rendered_text_depth = 0
        self._language_text_div_stack: list[bool] = []
        self._copyable_pre_codes: list[CopyableCode] | None = None
        self._copyable_pre_visible = False
        self._copyable_pre_ordered_list_id: int | None = None
        self._copyable_pre_ordered_list_item: int | None = None
        self._copyable_pre_section = ""
        self._copyable_pre_subsection = ""
        self._copyable_pre_ordered_list_item_text_before = ""
        self._copyable_pre_prose_before = ""
        self._copyable_pre_ordering_prose_before = ""
        self._copyable_pre_inside_details = False
        self._copyable_pre_document_offset = 0
        self._copyable_code: list[str] | None = None
        self._copyable_code_visible = False
        self._copyable_context: list[str] = []

    def _element_is_hidden(self) -> bool:
        return bool(self._visibility_stack and self._visibility_stack[-1])

    def _finish_details_block(self) -> None:
        require(self._active_details is not None, "</details> has no active <details>")
        active = self._active_details
        self.details_blocks.append(
            DetailsBlock(
                active.has_open_attribute,
                active.summary_count,
                active.direct_summary_count,
                "".join(active.summary_parts).strip(),
                "".join(active.visible_parts),
                active.start_offset,
                self._visible_text_length,
                tuple(active.ordered_list_ids),
                tuple(active.paragraphs),
            )
        )
        self._active_details = None
        self._summary_depth = 0

    def _finish_paragraph(self) -> None:
        if self._paragraph_parts is None:
            return
        text = "".join(self._paragraph_parts).strip()
        paragraph = RenderedParagraph(
            text,
            self._paragraph_inside_ordered_list,
            self._paragraph_start_offset,
            self._visible_text_length,
        )
        self.paragraph_blocks.append(paragraph)
        if self._active_details is not None:
            self._active_details.paragraphs.append(
                DetailsParagraph(text, self._paragraph_inside_ordered_list)
            )
        self._paragraph_parts = None

    def _current_ordered_list_item(self) -> tuple[int, int] | None:
        if (
            not self._list_stack
            or self._list_stack[-1][0] != "ol"
            or not self._list_item_stack
        ):
            return None
        list_id = self._list_stack[-1][1]
        item_list_id, item_index = self._list_item_stack[-1]
        if (
            list_id is None
            or item_list_id != list_id
            or item_index is None
        ):
            return None
        return list_id, item_index

    def _ordered_list_item_index(self, list_id: int) -> int | None:
        return next(
            (
                item_index
                for item_list_id, item_index in reversed(self._list_item_stack)
                if item_list_id == list_id and item_index is not None
            ),
            None,
        )

    def _append_ordered_item_boundaries(self) -> None:
        for list_name, list_id in self._list_stack:
            if list_name != "ol":
                continue
            require(list_id is not None, "ordered list is missing its owner id")
            item_index = self._ordered_list_item_index(list_id)
            if item_index is not None:
                self.ordered_list_item_all_prose[list_id][item_index] += ". "

    def _close_implicit_li_before_sibling(self) -> None:
        try:
            li_index = len(self._open_tag_stack) - 1 - self._open_tag_stack[::-1].index("li")
        except ValueError:
            return
        if any(
            tag in {"ol", "ul"}
            for tag in self._open_tag_stack[li_index + 1:]
        ):
            return
        closing = self._open_tag_stack[li_index:]
        require(
            "details" not in closing,
            "unclosed <details> cannot be implicitly closed before a sibling list item",
        )
        for tag in reversed(closing):
            self._open_tag_stack.pop()
            self._visibility_stack.pop()
            if tag == "li" and self._list_item_stack:
                self._append_ordered_item_boundaries()
                self._list_item_stack.pop()
            elif tag == "div":
                if self.div_stack:
                    self.div_stack.pop()
                if self._language_text_div_stack:
                    self._language_text_div_stack.pop()
            elif tag == "pre":
                self._pre_depth = max(0, self._pre_depth - 1)
            elif tag in self.NON_RENDERED_TEXT_TAGS:
                self._non_rendered_text_depth = max(
                    0,
                    self._non_rendered_text_depth - 1,
                )

    def _close_implicit_p_before_sibling(self) -> None:
        try:
            p_index = len(self._open_tag_stack) - 1 - self._open_tag_stack[::-1].index("p")
        except ValueError:
            return
        if any(
            tag in {"ol", "ul", "li", "div", "section", "article"}
            for tag in self._open_tag_stack[p_index + 1:]
        ):
            return
        closing = self._open_tag_stack[p_index:]
        if "p" in closing:
            self._finish_paragraph()
        for tag in reversed(closing):
            if tag == "details":
                raise VerificationError(
                    "unclosed <details> cannot be implicitly closed by a paragraph boundary"
                )
            self._open_tag_stack.pop()
            self._visibility_stack.pop()
            if tag == "pre":
                self._pre_depth = max(0, self._pre_depth - 1)
            elif tag in self.NON_RENDERED_TEXT_TAGS:
                self._non_rendered_text_depth = max(
                    0,
                    self._non_rendered_text_depth - 1,
                )

    def _close_open_elements_through(self, tag: str) -> None:
        try:
            target = len(self._open_tag_stack) - 1 - self._open_tag_stack[::-1].index(tag)
        except ValueError as error:
            raise VerificationError(f"unmatched </{tag}> element") from error
        closing = self._open_tag_stack[target:]
        if tag == "details":
            require(
                self._open_tag_stack[-1:] == ["details"],
                "<details> has an unclosed child before </details>",
            )
        elif "details" in closing:
            raise VerificationError(
                f"unclosed <details> cannot be closed implicitly by </{tag}>"
            )
        for closing_tag in reversed(closing):
            if closing_tag == "p":
                self._finish_paragraph()
            self._open_tag_stack.pop()
            self._visibility_stack.pop()
            if closing_tag == "strong":
                require(
                    self._strong_stack,
                    "unmatched </strong> element",
                )
                start_offset, parts, inside_list_item = self._strong_stack.pop()
                if inside_list_item:
                    self.list_item_strong_spans.append(
                        (start_offset, "".join(parts).strip())
                    )
            if closing_tag == "div":
                require(bool(self.div_stack), "unmatched </div> element")
                require(
                    bool(self._language_text_div_stack),
                    "unmatched copyable <div> element",
                )
                self.div_stack.pop()
                self._language_text_div_stack.pop()
            elif closing_tag == "li" and self._list_item_stack:
                self._append_ordered_item_boundaries()
                self._list_item_stack.pop()
            elif closing_tag in {"ol", "ul"} and self._list_stack:
                self._list_stack.pop()
            elif closing_tag == "pre":
                require(self._pre_depth > 0, "unmatched </pre> element")
                self._pre_depth -= 1
            elif closing_tag in self.NON_RENDERED_TEXT_TAGS:
                require(
                    self._non_rendered_text_depth > 0,
                    f"unmatched </{closing_tag}> element",
                )
                self._non_rendered_text_depth -= 1
            if closing_tag == "head":
                require(self.head_depth > 0, "unmatched </head> element")
                self.head_depth -= 1
            elif closing_tag == "header":
                require(self.site_header_stack, "unmatched </header> element")
                self.site_header_stack.pop()
            elif closing_tag == "title":
                self.in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        name = tag.casefold()
        if self._copyable_code is not None and name != "code":
            require(
                name != "br",
                "line-break markup inside copyable code is not supported",
            )
            raise VerificationError(
                "non-text markup inside copyable code is not supported"
            )
        if name in self.INERT_TAGS:
            self.inert_depth += 1
            return
        if self.inert_depth:
            return

        values = {key.casefold(): value or "" for key, value in attrs}
        attribute_names = {key.casefold() for key, _ in attrs}
        classes = values.get("class", "").split()
        if "markdown" in attribute_names:
            self.rendered_markdown_attributes += 1
        if name == "details":
            require(
                self._active_details is None,
                "nested <details> elements are not supported",
            )
            self._active_details = ActiveDetails(
                "open" in attribute_names,
                self._visible_text_length,
            )
        if name == "summary" and self._active_details is not None:
            self._active_details.summary_count += 1
            if self._open_tag_stack and self._open_tag_stack[-1] == "details":
                self._active_details.direct_summary_count += 1
            self._summary_depth += 1
        if name in {"h1", "h2", "h3"}:
            require(self._heading_level is None, "nested heading elements are not supported")
            self._heading_level = int(name[1])
            self._heading_parts = []
            self._heading_start_offset = self._visible_text_length
        if name == "li":
            self._close_implicit_li_before_sibling()
        if name in self.P_IMPLICIT_CLOSE_TAGS:
            self._close_implicit_p_before_sibling()
        if name == "p":
            require(
                self._paragraph_parts is None,
                "nested <p> elements are not supported",
            )
            self._paragraph_parts = []
            self._paragraph_start_offset = self._visible_text_length
            self._paragraph_inside_ordered_list = any(
                list_name == "ol" for list_name, _ in self._list_stack
            )
        hidden = self._element_is_hidden() or "hidden" in attribute_names
        if name not in self.VOID_TAGS:
            self._visibility_stack.append(hidden)
            self._open_tag_stack.append(name)
        if name == "strong":
            self._strong_stack.append(
                (
                    self._visible_text_length,
                    [],
                    bool(self._list_item_stack) and not self._element_is_hidden(),
                )
            )
        if name in self.NON_RENDERED_TEXT_TAGS:
            self._non_rendered_text_depth += 1
        if name == "div":
            self.div_stack.append("markdown-body" in classes)
            inherited = bool(
                self._language_text_div_stack and self._language_text_div_stack[-1]
            )
            self._language_text_div_stack.append(
                inherited or "language-text" in classes
            )
        if name in {"ol", "ul"}:
            list_id = self._next_ordered_list_id if name == "ol" else None
            if list_id is not None:
                self.ordered_list_text[list_id] = []
                self._ordered_list_items[list_id] = 0
                self.ordered_list_is_top_level[list_id] = not self._list_stack
                self.ordered_list_direct_items[list_id] = [""]
                self.ordered_list_item_all_prose[list_id] = [""]
                self.ordered_list_all_prose[list_id] = []
                self._next_ordered_list_id += 1
                if self._active_details is not None:
                    self._active_details.ordered_list_ids.append(list_id)
            self._list_stack.append((name, list_id))
        elif name == "li":
            list_id = self._list_stack[-1][1] if self._list_stack else None
            item = None
            for list_name, enclosing_list_id in self._list_stack:
                if list_name == "ol":
                    require(
                        enclosing_list_id is not None,
                        "ordered list is missing its owner id",
                    )
                    self.ordered_list_all_prose[enclosing_list_id].append("\n")
            self._append_ordered_item_boundaries()
            if self._list_stack and self._list_stack[-1][0] == "ol":
                require(list_id is not None, "ordered list is missing its owner id")
                self._ordered_list_items[list_id] += 1
                item = self._ordered_list_items[list_id]
                self.ordered_list_item_text[(list_id, item)] = []
                self.ordered_list_item_start_offsets[(list_id, item)] = (
                    self._visible_text_length
                )
                self.ordered_list_direct_items[list_id].append("")
                self.ordered_list_item_all_prose[list_id].append("")
            self._list_item_stack.append((list_id, item))
        if name == "pre":
            self._pre_depth += 1
        if name == "pre" and (
            self._language_text_div_stack and self._language_text_div_stack[-1]
        ):
            self._copyable_pre_codes = []
            self._copyable_pre_visible = not self._element_is_hidden()
            self._copyable_pre_inside_details = self._active_details is not None
            self._copyable_pre_document_offset = self._visible_text_length
            ordered_item = self._current_ordered_list_item()
            inside_ordered_list_item = ordered_item is not None
            self._copyable_pre_ordered_list_id = (
                ordered_item[0] if ordered_item is not None else None
            )
            self._copyable_pre_ordered_list_item = (
                ordered_item[1] if ordered_item is not None else None
            )
            self._copyable_pre_section = self.section
            self._copyable_pre_subsection = self.subsection
            self._copyable_pre_prose_before = "".join(self._copyable_context)
            self._copyable_context = []
            self._copyable_pre_ordering_prose_before = ""
            if inside_ordered_list_item:
                require(
                    self._copyable_pre_ordered_list_id is not None
                    and self._copyable_pre_ordered_list_item is not None,
                    "ordered copy block is missing its list item id",
                )
                item_key = (
                    self._copyable_pre_ordered_list_id,
                    self._copyable_pre_ordered_list_item,
                )
                self._copyable_pre_ordered_list_item_text_before = "".join(
                    self.ordered_list_item_text[item_key]
                )
                self._copyable_pre_ordering_prose_before = (
                    self.ordered_list_item_all_prose[
                        self._copyable_pre_ordered_list_id
                    ][self._copyable_pre_ordered_list_item]
                )
            else:
                self._copyable_pre_ordered_list_item_text_before = ""
        elif name == "code" and self._copyable_pre_codes is not None:
            require(
                self._copyable_code is None,
                "nested <code> elements inside a copyable <pre> are not supported",
            )
            self._copyable_code = []
            self._copyable_code_visible = not self._element_is_hidden()
        if name == "header" and "site-header" in classes:
            self.has_site_header = True
        if name == "head":
            self.head_depth += 1
        if name == "header":
            inside_site_header = any(self.site_header_stack)
            is_site_header = "site-header" in classes
            self.site_header_stack.append(inside_site_header or is_site_header)
            if is_site_header:
                self.has_site_header = True
        if name == "main" and "site-main" in classes:
            self.has_site_main = True
        if values.get("id"):
            self.ids.add(values["id"])
        if values.get("id") == "theme-toggle":
            self.theme_toggle_elements += 1
        if (
            name == "button"
            and values.get("id") == "theme-toggle"
            and any(self.site_header_stack)
            and values.get("type", "").casefold() == "button"
            and "disabled" not in attribute_names
            and "hidden" not in attribute_names
            and values.get("aria-disabled", "").casefold() != "true"
        ):
            self.enabled_theme_toggles += 1
        if name == "a" and values.get("name"):
            self.named_anchors.add(values["name"])
        if name == "html":
            self.lang = values.get("lang", "")
        elif name == "title":
            self.in_title = True
        elif name == "base":
            self.has_base = True
        elif name == "link":
            href = values.get("href")
            if href:
                self.references.append(Reference("link", href, any(self.div_stack)))
                relationships = values.get("rel", "").casefold().split()
                if "icon" in relationships:
                    self.icons.append(href)
                if "stylesheet" in relationships:
                    self.stylesheets.append(href)
                    if href.partition("?")[0].partition("#")[0].endswith(
                        "/assets/site.css"
                    ):
                        self.site_stylesheet_seen = True
        elif name in {"a", "area"}:
            href = values.get("href")
            if href:
                self.references.append(Reference("a", href, any(self.div_stack)))
        elif name == "script":
            source = values.get("src")
            if source:
                self.references.append(Reference("script", source))
                self.scripts.append(
                    ScriptReference(
                        url=source,
                        deferred="defer" in attribute_names,
                        nomodule="nomodule" in attribute_names,
                        script_type=values.get("type", "").strip().casefold(),
                    )
                )
            elif (
                self.head_depth
                and values.get("id") == "theme-init"
            ):
                self.theme_bootstrap_count += 1
                if not self.site_stylesheet_seen:
                    self.theme_bootstrap_before_stylesheet = True
        elif name in {"img", "iframe", "source"}:
            source = values.get("src")
            if source:
                self.references.append(Reference(name, source, any(self.div_stack)))
        elif name == "meta":
            http_equiv = values.get("http-equiv", "").casefold()
            content = values.get("content", "")
            if http_equiv == "refresh":
                match = re.fullmatch(
                    r"\s*[0-9]+(?:\.[0-9]+)?\s*;\s*url\s*=\s*(.+?)\s*",
                    content,
                    re.I,
                )
                require(match is not None, f"invalid meta refresh content: {content!r}")
                target = match[1].strip()
                require(
                    re.search(r";\s*url\s*=", target, re.I) is None,
                    f"ambiguous meta refresh content: {content!r}",
                )
                if target[:1] in {"'", '"'}:
                    require(
                        len(target) >= 2 and target[-1] == target[0],
                        f"mismatched meta refresh quotes: {content!r}",
                    )
                    target = target[1:-1].strip()
                else:
                    require(
                        "'" not in target and '"' not in target,
                        f"unexpected quote in meta refresh URL: {content!r}",
                    )
                require(bool(target), "empty meta refresh URL")
                self.references.append(Reference("meta-refresh", target, any(self.div_stack)))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        require(
            tag.casefold() not in self.INERT_TAGS,
            f"self-closing inert <{tag}> syntax is browser-ambiguous",
        )
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        name = tag.casefold()
        if name in self.INERT_TAGS:
            require(self.inert_depth > 0, f"unmatched </{name}> element")
            self.inert_depth -= 1
            return
        if self.inert_depth:
            return
        if name == "code" and self._copyable_code is not None:
            require(
                self._copyable_pre_codes is not None,
                "copyable <code> ended outside its <pre>",
            )
            self._copyable_pre_codes.append(
                CopyableCode(
                    "".join(self._copyable_code),
                    self._copyable_code_visible,
                )
            )
            self._copyable_code = None
        elif name == "pre" and self._copyable_pre_codes is not None:
            if self._copyable_code is not None:
                self._copyable_pre_codes.append(
                    CopyableCode(
                        "".join(self._copyable_code),
                        self._copyable_code_visible,
                    )
                )
                self._copyable_code = None
            self.copyable_pre_blocks.append(
                CopyablePreBlock(
                    tuple(self._copyable_pre_codes),
                    self._copyable_pre_visible,
                    self._copyable_pre_ordered_list_id,
                    self._copyable_pre_section,
                    self._copyable_pre_subsection,
                    self._copyable_pre_ordered_list_item,
                    self._copyable_pre_ordered_list_item_text_before,
                    self._copyable_pre_prose_before,
                    self._copyable_pre_ordering_prose_before,
                    self._copyable_pre_inside_details,
                    self._copyable_pre_document_offset,
                )
            )
            self._copyable_pre_codes = None
            self._copyable_pre_ordered_list_id = None
            self._copyable_pre_ordered_list_item = None
            self._copyable_pre_section = ""
            self._copyable_pre_subsection = ""
            self._copyable_pre_ordered_list_item_text_before = ""
            self._copyable_pre_prose_before = ""
            self._copyable_pre_ordering_prose_before = ""
            self._copyable_pre_inside_details = False
            self._copyable_pre_document_offset = 0
        if name == "summary" and self._summary_depth > 0:
            self._summary_depth -= 1
        if name == "details":
            self._finish_details_block()
        if name in {"h1", "h2", "h3"} and self._heading_level is not None:
            heading = "".join(self._heading_parts).strip()
            if self._heading_level == 1:
                self.section = heading
                self.subsection = ""
            elif self._heading_level == 2:
                self.section = heading
                self.subsection = ""
                self.h2_heading_starts.append(self._heading_start_offset)
            else:
                self.subsection = heading
            self._heading_level = None
            self._heading_parts = []
        if name not in self.INERT_TAGS and name not in self.VOID_TAGS:
            self._close_open_elements_through(name)

    def handle_data(self, data: str) -> None:
        if self.inert_depth:
            return
        if self._copyable_code is not None:
            self._copyable_code.append(data)
        if self._pre_depth:
            self.pre_text_parts.append(data)
        if (
            self._element_is_hidden()
            or self._copyable_pre_codes is not None
            or self._pre_depth
            or self._non_rendered_text_depth
        ):
            return
        for _, parts, _ in self._strong_stack:
            parts.append(data)
        self.visible_text_parts.append(data)
        self._visible_text_length += len(data)
        if self._active_details is not None:
            self._active_details.visible_parts.append(data)
            if self._summary_depth > 0:
                self._active_details.summary_parts.append(data)
        if self._paragraph_parts is not None:
            self._paragraph_parts.append(data)
        if self._list_stack and self._list_stack[-1][0] == "ol":
            list_id = self._list_stack[-1][1]
            require(list_id is not None, "ordered list is missing its owner id")
            self.ordered_list_text[list_id].append(data)
        ordered_item = next(
            (
                candidate
                for candidate in reversed(self._list_item_stack)
                if candidate[0] is not None and candidate[1] is not None
            ),
            None,
        )
        if ordered_item is not None:
            require(
                ordered_item in self.ordered_list_item_text,
                "ordered list item text is missing its owner",
            )
            self.ordered_list_item_text[ordered_item].append(data)
        if self._copyable_pre_codes is None:
            self._copyable_context.append(data)
        if self._heading_level is not None:
            self._heading_parts.append(data)
        for list_name, list_id in self._list_stack:
            if list_name == "ol":
                require(list_id is not None, "ordered list is missing its owner id")
                self.ordered_list_all_prose[list_id].append(data)
                item_index = self._ordered_list_item_index(list_id)
                if item_index is not None:
                    self.ordered_list_item_all_prose[list_id][item_index] += data
        direct_item = self._current_ordered_list_item()
        if direct_item is not None:
            list_id, item_index = direct_item
            self.ordered_list_direct_items[list_id][item_index] += data
        if self.in_title:
            self.title += data

    def close(self) -> None:
        super().close()
        require(
            self._active_details is None and "details" not in self._open_tag_stack,
            "unclosed <details> element at end of document",
        )


def expected_language(relative_html: str) -> str:
    parts = Path(relative_html).parts
    if "zh-tw" in parts:
        return "zh-Hant"
    if "zh-cn" in parts:
        return "zh-Hans"
    return "en"


def public_url(relative_html: str) -> str:
    require(relative_html == "index.html" or relative_html.endswith("/index.html"),
            f"non-index HTML route is unsupported: {relative_html}")
    route = relative_html.removesuffix("index.html")
    return f"{ORIGIN}{BASE_URL}/{route}"


def decode_url_path(path: str, raw_url: str) -> str:
    require(re.search(r"%(?![0-9A-Fa-f]{2})", path) is None, f"invalid percent escape in URL: {raw_url}")
    try:
        decoded = unquote(path, errors="strict")
    except UnicodeError as error:
        raise VerificationError(f"invalid URL encoding in {raw_url}") from error
    require("\\" not in decoded, f"backslash in URL path: {raw_url}")
    require(not any(ord(char) < 32 for char in decoded), f"control character in URL path: {raw_url}")
    return decoded


def split_url(value: str, current_html: str) -> tuple[SplitResult, str]:
    try:
        parsed = urlsplit(value)
        require(
            parsed.netloc.isascii(),
            f"{current_html}: non-ASCII URL authority is ambiguous: {value}",
        )
        hostname = (parsed.hostname or "").casefold()
        parsed.port
    except ValueError as error:
        raise VerificationError(f"{current_html}: invalid URL authority in {value!r}: {error}") from error
    return parsed, hostname


def internal_target(current_html: str, raw_url: str) -> tuple[str, str, str] | None:
    value = raw_url.strip()
    require(bool(value), f"{current_html}: empty URL")
    require("\\" not in value, f"{current_html}: backslash is ambiguous in URL: {value}")
    require(not any(ord(char) < 32 for char in value), f"{current_html}: control character in URL: {value}")
    require(not value.casefold().startswith(("javascript:", "data:")), f"{current_html}: unsafe URL {value}")
    parsed, _ = split_url(value, current_html)
    require("%" not in parsed.netloc, f"{current_html}: percent-encoded URL authority is ambiguous: {value}")
    if parsed.scheme and parsed.scheme.casefold() not in {"http", "https"}:
        return None
    absolute = urljoin(public_url(current_html), value)
    parts, hostname = split_url(absolute, current_html)
    require("%" not in parts.netloc, f"{current_html}: percent-encoded URL authority is ambiguous: {value}")
    if hostname != ORIGIN_HOST:
        require(
            hostname.rstrip(".") != ORIGIN_HOST,
            f"{current_html}: ambiguous same-origin hostname: {value}",
        )
        return None
    require(parts.scheme.casefold() == "https", f"{current_html}: same-origin URL must use HTTPS: {value}")
    require(parts.username is None and parts.password is None and parts.port in {None, 443},
            f"{current_html}: invalid same-origin authority: {value}")
    path = decode_url_path(parts.path, value)
    require(
        path == BASE_URL or path.startswith(f"{BASE_URL}/"),
        f"{current_html}: internal URL is missing {BASE_URL} baseurl: {value}",
    )
    require(not path.lower().endswith(".md"), f"{current_html}: unreplaced Markdown link: {value}")
    require(not trainer_path(path.removeprefix(f"{BASE_URL}/")), f"{current_html}: link to trainer document: {value}")

    relative = path.removeprefix(BASE_URL).lstrip("/")
    if not relative:
        target = "index.html"
    elif path.endswith("/"):
        target = f"{relative}index.html"
    elif relative.endswith(".html") or Path(relative).suffix:
        target = relative
    else:
        target = f"{relative}/index.html"
    fragment = unquote(parts.fragment, errors="strict")
    return target, fragment, value


@dataclass(frozen=True)
class ParsedPage:
    relative: str
    parser: PageParser


def parse_html_pages(site_dir: Path) -> dict[str, ParsedPage]:
    pages: dict[str, ParsedPage] = {}
    for relative in sorted(EXPECTED_HTML_FILES):
        path = site_dir / relative
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise VerificationError(f"cannot read rendered page {relative}: {error}") from error
        parser = PageParser()
        try:
            parser.feed(source)
            parser.close()
        except VerificationError:
            raise
        except Exception as error:
            raise VerificationError(f"{relative}: HTML parser failure: {error}") from error
        require(parser.lang == expected_language(relative), f"{relative}: html lang must be {expected_language(relative)}")
        require(bool(parser.title.strip()), f"{relative}: missing non-empty title")
        require(parser.has_site_header, f"{relative}: missing active <header class=\"site-header\"> shell")
        require(parser.has_site_main, f"{relative}: missing active <main class=\"site-main\"> shell")
        require(parser.inert_depth == 0, f"{relative}: unclosed inert element")
        require(not parser.div_stack, f"{relative}: unclosed <div> element")
        require(parser.head_depth == 0, f"{relative}: unclosed <head> element")
        require(not parser.site_header_stack, f"{relative}: unclosed <header> element")
        require(not parser.has_base, f"{relative}: <base> is not supported")
        require(
            parser.theme_bootstrap_count == 1
            and parser.theme_bootstrap_before_stylesheet,
            f"{relative}: missing active <script id=\"theme-init\"> before assets/site.css",
        )
        require(bool(parser.stylesheets), f"{relative}: missing stylesheet link")
        require(
            f"{BASE_URL}/assets/site.css?v={SITE_CSS_VERSION}" in parser.stylesheets,
            f"{relative}: missing {BASE_URL}/assets/site.css?v={SITE_CSS_VERSION}",
        )
        stylesheet_paths = {
            internal_target(relative, href)[0]
            for href in parser.stylesheets
            if internal_target(relative, href) is not None
        }
        require(
            "assets/site.css" in stylesheet_paths,
            f"{relative}: missing {BASE_URL}/assets/site.css stylesheet",
        )
        site_scripts: list[ScriptReference] = []
        for script in parser.scripts:
            target = internal_target(relative, script.url)
            if target is not None and target[0] == "assets/site.js":
                site_scripts.append(script)
        require(
            len(site_scripts) == 1,
            f"{relative}: missing or duplicate {BASE_URL}/assets/site.js script",
        )
        site_script = site_scripts[0]
        require(
            site_script.deferred
            and not site_script.nomodule
            and site_script.script_type
            in {"", "text/javascript", "application/javascript"},
            f"{relative}: assets/site.js must be an executable deferred classic script",
        )
        require(
            parser.theme_toggle_elements == 1
            and parser.enabled_theme_toggles == 1,
            f"{relative}: missing one enabled #theme-toggle inside the active site header",
        )
        require(bool(parser.icons), f"{relative}: missing icon link")
        icon_paths = {
            internal_target(relative, href)[0]
            for href in parser.icons
            if internal_target(relative, href) is not None
        }
        require(
            "assets/favicon.svg" in icon_paths,
            f"{relative}: missing {BASE_URL}/assets/favicon.svg icon",
        )
        pages[relative] = ParsedPage(relative, parser)
    return pages


def expected_public_website_copy_blocks(relative_html: str) -> tuple[str, str, str] | None:
    parts = relative_html.replace("\\", "/").split("/")
    if (
        len(parts) != 4
        or parts[2] not in LOCALES
        or parts[3] != "index.html"
    ):
        return None
    return PUBLIC_WEBSITE_COPY_BLOCKS.get((parts[0], parts[1]))


def expected_refinement_copy_blocks(
    relative_html: str,
) -> RefinementCopyContract | None:
    parts = relative_html.replace("\\", "/").split("/")
    if (
        len(parts) != 4
        or parts[1] != "copilot-01-policy-agent"
        or parts[2] not in LOCALES
        or parts[3] != "index.html"
    ):
        return None
    return REFINEMENT_COPY_BLOCKS.get((parts[0], parts[2]))


def single_line_copy_payload(text: str) -> str:
    return text[:-1] if text.endswith("\n") else text


def normalized_prose(text: str) -> str:
    compact = " ".join(text.split())
    return re.sub(
        r"(?<=[，。！？、；：])\s+|\s+(?=[，。！？、；：])",
        "",
        compact,
    )


def rendered_prose_clauses(text: str) -> tuple[str, ...]:
    normalized = " ".join(text.split())
    return tuple(
        clause.strip(" :-–—")
        for clause in CLAUSE_BOUNDARY.split(normalized)
        if clause.strip(" :-–—")
    )


def has_search_all_disable_action(text: str) -> bool:
    normalized = " ".join(text.split())
    negated_directive = re.search(
        r"(?i)\b(?:do\s+not|don't|never)\b"
        r"[^.!?;。！？；]*[:：]\s*"
        r"(?:(?:turn|switch)\s+(?:off\s+)?(?:the\s+)?search all websites"
        r"|disable\s+(?:the\s+)?search all websites)"
        r"|(?:不要|切勿|不可|不應|不应)[^。！？；]*[:：]\s*"
        r"(?:關閉|停用|关闭|禁用)\s*search all websites",
        normalized,
    )
    if negated_directive:
        return False
    clauses = rendered_prose_clauses(text)
    if any(
        pattern.fullmatch(clause)
        for clause in clauses
        for pattern in SEARCH_ALL_DISABLE_DIRECT
    ):
        return True
    for clause in clauses:
        conditional_parts = tuple(
            part.strip()
            for part in CONDITIONAL_BOUNDARY.split(clause)
            if part.strip()
        )
        if any(
            condition.fullmatch(current) and action.fullmatch(following)
            for condition, action in SEARCH_ALL_DISABLE_CONDITIONS
            for current, following in zip(
                conditional_parts,
                conditional_parts[1:],
            )
        ):
            return True
    return False


def has_search_all_enable_action(text: str) -> bool:
    return any(
        pattern.fullmatch(clause)
        for clause in rendered_prose_clauses(text)
        for pattern in SEARCH_ALL_ENABLE_DIRECT
    )


def has_obsolete_search_all_wording(text: str) -> bool:
    return any(
        SEARCH_ALL_WEBSITES.search(clause)
        and any(pattern.search(clause) for pattern in OBSOLETE_SEARCH_ALL_WORDING)
        for clause in rendered_prose_clauses(text)
    )


def has_add_knowledge_public_website(text: str) -> bool:
    return any(
        PUBLIC_WEBSITE_MARKER.search(text, match.end()) is not None
        for match in ADD_KNOWLEDGE_MARKER.finditer(text)
    )


def verify_copilot_public_website_order(
    relative: str,
    page: ParsedPage,
    setup_list_id: int,
    url_block: CopyablePreBlock,
) -> None:
    direct_items = page.parser.ordered_list_direct_items[setup_list_id]
    open_items = []
    for index, item in enumerate(direct_items):
        if has_add_knowledge_public_website(item):
            open_items.append(index)
    require(
        len(open_items) == 1,
        f"{relative}: Add knowledge > Public websites must be in one visible direct setup item",
    )
    require(
        url_block.ordered_list_item is not None,
        f"{relative}: rendered Public website URL copy block is not inside a direct ordered-list item",
    )
    open_index = open_items[0]
    url_index = url_block.ordered_list_item
    disable_items = [
        index
        for index, item in enumerate(direct_items)
        if open_index < index < url_index
        and has_search_all_disable_action(item)
    ]
    require(
        bool(disable_items),
        f"{relative}: Search all websites must be disabled in a separate visible direct item "
        "before the Public website URL",
    )
    require(
        not has_search_all_enable_action(
            ". ".join(
                page.parser.ordered_list_item_all_prose[setup_list_id][
                    open_index:url_index
                ]
                + [url_block.ordering_prose_before]
            )
        ),
        f"{relative}: Search all websites must not be enabled before the Public website URL",
    )
    require(
        not has_obsolete_search_all_wording(
            "".join(page.parser.ordered_list_all_prose[setup_list_id])
        ),
        f"{relative}: Search all websites setup contains obsolete checkbox or clear wording",
    )


def verify_public_website_copy_blocks(pages: dict[str, ParsedPage]) -> None:
    labels = ("URL", "Source Name", "Description")
    for relative, page in pages.items():
        expected = expected_public_website_copy_blocks(relative)
        if expected is None:
            continue
        matched_lists: list[int] = []
        for label, payload in zip(labels, expected, strict=True):
            matches = [
                block
                for block in page.parser.copyable_pre_blocks
                if any(
                    single_line_copy_payload(code.text) == payload
                    for code in block.codes
                )
            ]
            require(
                len(matches) == 1,
                f"{relative}: expected one rendered .language-text pre block for Public website {label}; "
                f"found {len(matches)}",
            )
            require(
                len(matches[0].codes) == 1,
                f"{relative}: rendered Public website {label} <pre> must contain exactly one visible <code> "
                "because the Copy button copies only the first code element",
            )
            require(
                matches[0].pre_visible and matches[0].codes[0].visible,
                f"{relative}: rendered Public website {label} <pre> and its sole <code> "
                "must be visible",
            )
            require(
                matches[0].ordered_list_id is not None
                and matches[0].ordered_list_item is not None,
                f"{relative}: rendered Public website {label} copy block must be inside an ordered-list item",
            )
            matched_lists.append(matches[0].ordered_list_id)
        require(
            len(set(matched_lists)) == 1,
            f"{relative}: Public website URL, Source Name, and Description must share one setup ordered list",
        )
        setup_list_id = matched_lists[0]
        require(
            page.parser.ordered_list_is_top_level.get(setup_list_id) is True,
            f"{relative}: rendered Public website copy blocks must be inside a top-level ordered list",
        )
        direct_list_text = "\n".join(
            page.parser.ordered_list_direct_items[setup_list_id]
        )
        require(
            PUBLIC_WEBSITE_MARKER.search(direct_list_text)
            and ADD_KNOWLEDGE_MARKER.search(direct_list_text),
            f"{relative}: rendered copy blocks are not inside the visible Public website/Add knowledge list",
        )
        parts = relative.replace("\\", "/").split("/")
        if parts[1] == "copilot-01-policy-agent":
            url_block = next(
                block
                for block in page.parser.copyable_pre_blocks
                if (
                    block.ordered_list_id == setup_list_id
                    and block.ordered_list_item is not None
                    and any(
                        single_line_copy_payload(code.text) == expected[0]
                        for code in block.codes
                    )
                )
            )
            verify_copilot_public_website_order(
                relative,
                page,
                setup_list_id,
                url_block,
            )


def verify_refinement_copy_blocks(pages: dict[str, ParsedPage]) -> None:
    for relative, page in pages.items():
        contract = expected_refinement_copy_blocks(relative)
        if contract is None:
            continue
        prompt_blocks = [
            block
            for block in page.parser.copyable_pre_blocks
            if any(
                single_line_copy_payload(code.text) == contract.prompt
                for code in block.codes
            )
        ]
        instruction_blocks = [
            block
            for block in page.parser.copyable_pre_blocks
            if any(
                single_line_copy_payload(code.text) == contract.instruction
                for code in block.codes
            )
        ]
        require(
            len(prompt_blocks) == 2,
            f"{relative}: expected exactly two rendered copy blocks for the refinement prompt; "
            f"found {len(prompt_blocks)}",
        )
        require(
            len(instruction_blocks) == 1,
            f"{relative}: expected one rendered copy block for the single-line focused "
            f"instruction; found {len(instruction_blocks)}",
        )
        observe_block, retest_block = prompt_blocks
        instruction_block = instruction_blocks[0]
        targets = (observe_block, instruction_block, retest_block)
        for label, block in zip(
            ("observe prompt", "focused instruction", "re-test prompt"),
            targets,
            strict=True,
        ):
            require(
                len(block.codes) == 1,
                f"{relative}: rendered {label} <pre> must contain exactly one visible "
                "<code> because the Copy button copies only the first code element",
            )
            payload = single_line_copy_payload(block.codes[0].text)
            require(
                "\n" not in payload,
                f"{relative}: rendered {label} copy payload must be one line",
            )
            require(
                block.section == contract.section,
                f"{relative}: rendered {label} copy block is outside "
                f"{contract.section!r}",
            )
        positions = [
            next(
                index
                for index, candidate in enumerate(page.parser.copyable_pre_blocks)
                if candidate is block
            )
            for block in targets
        ]
        require(
            positions == sorted(positions),
            f"{relative}: rendered refinement copy blocks must appear as observe prompt, "
            "focused instruction, re-test prompt",
        )
        instruction_local_context = (
            instruction_block.ordered_list_item_text_before
            if instruction_block.ordered_list_item is not None
            else instruction_block.prose_before
        )
        require(
            normalized_prose(instruction_local_context).endswith(
                normalized_prose(contract.instruction_leadin)
            ),
            f"{relative}: rendered focused instruction must immediately follow the "
            f"last-item/Enter/paste directions {contract.instruction_leadin!r}",
        )
        retest_local_context = (
            retest_block.ordered_list_item_text_before
            if retest_block.ordered_list_item is not None
            else retest_block.prose_before
        )
        require(
            normalized_prose(retest_local_context).endswith(
                normalized_prose(contract.retest_introduction)
            ),
            f"{relative}: rendered re-test prompt must immediately follow the "
            f"save/new-Preview/repeat directions {contract.retest_introduction!r}",
        )
        require(
            observe_block.subsection == contract.observe_subsection
            and instruction_block.subsection == contract.refinement_subsection
            and retest_block.subsection == contract.refinement_subsection,
            f"{relative}: rendered refinement copy blocks are in the wrong task subsection",
        )
        actual_items = (
            observe_block.ordered_list_item,
            instruction_block.ordered_list_item,
            retest_block.ordered_list_item,
        )
        require(
            actual_items == contract.list_items,
            f"{relative}: rendered refinement copy blocks are in the wrong ordered-list items; "
            f"expected {contract.list_items}, found {actual_items}",
        )
        if any(item is not None for item in contract.list_items):
            require(
                len({
                    observe_block.ordered_list_id,
                    instruction_block.ordered_list_id,
                    retest_block.ordered_list_id,
                }) == 1
                and observe_block.ordered_list_id is not None,
                f"{relative}: rendered Automotive refinement copy blocks must share one "
                "ordered list",
            )
            require(
                retest_block.ordered_list_id is not None
                and retest_block.ordered_list_item is not None,
                f"{relative}: rendered Automotive re-test prompt is missing list ownership",
            )
            item_key = (
                retest_block.ordered_list_id,
                retest_block.ordered_list_item,
            )
            item_text = "".join(page.parser.ordered_list_item_text[item_key])
            for marker in contract.followup_markers:
                require(
                    marker in item_text,
                    f"{relative}: rendered Automotive re-test item is missing follow-up "
                    f"branch {marker!r}",
                )
                require(
                    marker not in retest_block.ordered_list_item_text_before,
                    f"{relative}: rendered Automotive re-test prompt must appear before "
                    f"follow-up branch {marker!r}",
                )


def verify_copyable_text_blocks(
    docs_dir: Path,
    pages: dict[str, ParsedPage],
) -> None:
    source_files = copy_block_markdown_files()
    require(len(source_files) == 27, "copy-block contract must cover exactly 27 pages")
    for source in sorted(source_files):
        relative = source.removesuffix("index.md") + "index.html"
        page = pages.get(relative)
        require(page is not None, f"{relative}: missing rendered page for copy-block contract")
        text = (docs_dir / source).read_text(encoding="utf-8")
        for number in copy_block_sections(source):
            section = markdown_exercise_section(text, number)
            restarts = ordered_list_restarts(section)
            require(
                not restarts,
                f"{source}: Exercise {number} restarts an ordered list at step(s) "
                f"{', '.join(map(str, restarts))}",
            )
            stranded = stranded_text_fences(section)
            require(
                not stranded,
                f"{source}: Exercise {number} has indented text fence(s) outside an "
                f"ordered-list item at line(s) {', '.join(map(str, stranded))}",
            )
        expected = markdown_text_fence_payloads(text)
        require(
            expected,
            f"{source}: copy-block contract page has no Markdown text fences",
        )
        verify_rendered_copy_blocks(
            relative,
            page.parser.copyable_pre_blocks,
            expected,
        )


def verify_references(pages: dict[str, ParsedPage], site_files: frozenset[str]) -> None:
    linked_downloads: set[str] = set()
    for relative, page in pages.items():
        for reference in page.parser.references:
            target = internal_target(relative, reference.url)
            if target is None:
                continue
            target_file, fragment, raw_url = target
            require(
                target_file in site_files,
                f"{relative}: {reference.kind} target does not exist in _site: {raw_url}",
            )
            if target_file in DOWNLOADABLE_STATIC_FILES:
                require(
                    reference.kind == "a" and reference.in_markdown_body,
                    f"{relative}: download target is outside .markdown-body: {raw_url}",
                )
                linked_downloads.add(target_file)
            if fragment and target_file not in DOWNLOADABLE_STATIC_FILES:
                require(
                    target_file in pages,
                    f"{relative}: fragment points to a non-HTML file: {raw_url}",
                )
                anchors = pages[target_file].parser.ids | pages[target_file].parser.named_anchors
                require(fragment in anchors, f"{relative}: missing fragment target: {raw_url}")
    require(
        linked_downloads == DOWNLOADABLE_STATIC_FILES,
        "rendered pages must link every downloadable static file from .markdown-body; "
        f"missing={summarize_paths(DOWNLOADABLE_STATIC_FILES - linked_downloads)}; "
        f"unexpected={summarize_paths(linked_downloads - DOWNLOADABLE_STATIC_FILES)}",
    )


def verify_dataverse_import_pages(pages: dict[str, ParsedPage]) -> None:
    require(
        len(DATAVERSE_IMPORT_HTML_TABLES) == 18,
        "internal rendered Dataverse import contract is not 18 pages",
    )
    for relative, table in sorted(DATAVERSE_IMPORT_HTML_TABLES.items()):
        page = pages[relative]
        parser = page.parser
        locale = next(
            locale for locale in LOCALES if f"/{locale}/" in relative
        )
        require(
            len(parser.details_blocks) == 1,
            f"{relative}: expected exactly one rendered <details> block",
        )
        block = parser.details_blocks[0]
        require(
            not block.has_open_attribute,
            f"{relative}: rendered <details> must not contain an open attribute",
        )
        require(
            block.summary_count == 1 and block.direct_summary_count == 1,
            f"{relative}: rendered <summary> must be a single direct child of <details>",
        )
        require(
            block.summary_text == DATAVERSE_FALLBACK_SUMMARIES[locale],
            f"{relative}: rendered fallback summary text differs from the localized contract",
        )
        require(
            parser.rendered_markdown_attributes == 0,
            f"{relative}: rendered HTML leaked a markdown parsing attribute",
        )
        require(
            "**" not in block.visible_text
            and "`" not in block.visible_text
            and re.search(r"(?m)^\s*\d+[.)]\s", block.visible_text) is None,
            f"{relative}: raw Markdown leaked inside the rendered <details> block",
        )
        text = "".join(parser.visible_text_parts)
        require(
            0 <= block.start_offset <= block.end_offset <= len(text),
            f"{relative}: rendered <details> offsets are invalid",
        )
        before = text[: block.start_offset]
        inside = text[block.start_offset : block.end_offset]
        after_all = text[block.end_offset :]
        acceptance_end = next(
            (
                offset
                for offset in parser.h2_heading_starts
                if offset > block.end_offset
            ),
            len(text),
        )
        acceptance = text[block.end_offset : acceptance_end]
        for marker in (
            "Create with Excel or .CSV file",
            "Import an Excel file or .CSV",
            "Save and exit",
        ):
            require(marker in before, f"{relative}: primary path is missing {marker}")
        primary_import_lists = [
            list_id
            for list_id, prose_parts in parser.ordered_list_all_prose.items()
            if list_id not in block.ordered_list_ids
            and "Save and exit" in "".join(prose_parts)
            and any(
                marker in "".join(prose_parts)
                for marker in (
                    "Create with Excel or .CSV file",
                    "Import an Excel file or .CSV",
                )
            )
        ]
        require(
            len(primary_import_lists) == 1,
            f"{relative}: expected exactly one primary Data workspace ordered list; "
            f"found {len(primary_import_lists)}",
        )
        canonical_primary_text = "".join(
            parser.ordered_list_all_prose[primary_import_lists[0]]
        )
        require(
            all(
                marker in canonical_primary_text
                for marker in (
                    "Create with Excel or .CSV file",
                    "Import an Excel file or .CSV",
                )
            ),
            f"{relative}: canonical primary Data workspace list must show both supported entry labels",
        )
        for marker in (
            "Create with external data",
            "Import data",
            "Text/CSV",
            "Load to new table",
            "Unique primary name column",
            "Power Query",
        ):
            require(marker in inside, f"{relative}: rendered fallback is missing {marker}")
        for marker in ("Create with external data", "Import data"):
            require(
                marker not in before and marker not in after_all,
                f"{relative}: fallback action leaked outside <details>: {marker}",
            )
        direct_lists = [
            list_id
            for list_id in block.ordered_list_ids
            if "Create with external data"
            in "".join(parser.ordered_list_all_prose[list_id])
        ]
        require(
            len(direct_lists) == 1,
            f"{relative}: Direct external-data fallback must be one structured ordered list",
        )
        power_query_lists = [
            list_id
            for list_id in block.ordered_list_ids
            if all(
                marker in "".join(parser.ordered_list_all_prose[list_id])
                for marker in (
                    "Import data",
                    "Text/CSV",
                    "Load to new table",
                    "Unique primary name column",
                )
            )
        ]
        power_query_paragraphs = [
            paragraph
            for paragraph in block.paragraphs
            if not paragraph.inside_ordered_list
            and all(
                marker in paragraph.text
                for marker in (
                    "Import data",
                    "Text/CSV",
                    "Load to new table",
                    "Unique primary name column",
                )
            )
        ]
        require(
            len(power_query_lists) + len(power_query_paragraphs) == 1,
            f"{relative}: Power Query actions must be one structured paragraph or ordered list inside <details>",
        )
        row_count_acceptances = [
            (start_offset, strong_text)
            for start_offset, strong_text in parser.list_item_strong_spans
            if start_offset >= block.end_offset
            and start_offset < acceptance_end
            and strong_text.strip() in DATAVERSE_ROW_COUNT_STRONG_TEXTS
        ]
        require(
            row_count_acceptances,
            f"{relative}: post-import acceptance must confirm exactly 1,500 rows in a rendered list item",
        )
        row_count_start = min(start_offset for start_offset, _ in row_count_acceptances)
        for marker in ("Solutions", "Lab Exercises"):
            require(
                marker in acceptance,
                f"{relative}: post-import acceptance must follow </details> before the next Exercise: {marker}",
            )
            require(
                block.end_offset + acceptance.index(marker) < row_count_start,
                f"{relative}: {marker} placement must be confirmed before the row-count acceptance",
            )
        rendered_marker_values = [
            text,
            "".join(parser.pre_text_parts),
            *(reference.url for reference in parser.references),
            *(
                code.text
                for block in parser.copyable_pre_blocks
                for code in block.codes
            ),
        ]
        removed_marker = next(
            (
                marker
                for value in rendered_marker_values
                if (marker := find_dataverse_removed_marker(value)) is not None
            ),
            None,
        )
        require(
            removed_marker is None,
            f"{relative}: removed Dataverse API marker reappeared: {removed_marker}",
        )

        display_blocks = [
            copy_block
            for copy_block in parser.copyable_pre_blocks
            if any(
                single_line_copy_payload(code.text) == table
                for code in copy_block.codes
            )
        ]
        primary_display_blocks = [
            copy_block
            for copy_block in display_blocks
            if not copy_block.inside_details
            and copy_block.document_offset < block.start_offset
            and copy_block.ordered_list_id is not None
            and copy_block.ordered_list_item is not None
        ]
        require(
            len(primary_display_blocks) == 1,
            f"{relative}: exact table Display name copy block must belong to one primary ordered-list item",
        )
        require(
            not any(copy_block.inside_details for copy_block in display_blocks),
            f"{relative}: table Display name copy block leaked into <details>",
        )
        primary_display = primary_display_blocks[0]
        require(
            len(primary_display.codes) == 1
            and primary_display.pre_visible
            and primary_display.codes[0].visible,
            f"{relative}: table Display name copy block must expose one visible <code> element",
        )
        require(
            "Display name" in primary_display.ordered_list_item_text_before,
            f"{relative}: primary table copy block must follow Display name in its list item",
        )
        list_id = primary_display.ordered_list_id
        require(
            list_id is not None
            and list_id == primary_import_lists[0]
            and parser.ordered_list_is_top_level[list_id],
            f"{relative}: table Display name copy block is not in the single top-level primary list",
        )
        primary_list_text = "".join(parser.ordered_list_all_prose[list_id])
        for marker in ("Create with Excel or .CSV file", "Save and exit"):
            require(
                marker in primary_list_text,
                f"{relative}: primary ordered list is missing {marker}",
            )


def verify_site(docs_dir: Path, site_dir: Path) -> None:
    verify_source(docs_dir)
    inventory = tree_inventory(site_dir)
    trainer_paths = sorted(
        path for path in inventory.files | inventory.directories if trainer_path(path)
    )
    require(not trainer_paths, f"_site contains trainer-only output: {', '.join(trainer_paths[:8])}")
    verify_exact_inventory("_site output inventory", inventory.files, EXPECTED_SITE_FILES)

    for relative in sorted(EXPECTED_HTML_FILES):
        require((site_dir / relative).stat().st_size > 0, f"_site contains empty HTML: {relative}")
    for relative in sorted(GENERATED_OUTPUT_FILES):
        require((site_dir / relative).stat().st_size > 0, f"_site contains empty generated file: {relative}")
    for relative in sorted(EXPECTED_STATIC_FILES):
        source = docs_dir / relative
        output = site_dir / relative
        require(output.stat().st_size > 0, f"_site contains empty static file: {relative}")
        require(sha256(source) == sha256(output), f"_site static SHA-256 mismatch: {relative}")

    pages = parse_html_pages(site_dir)
    verify_dataverse_import_pages(pages)
    verify_public_website_copy_blocks(pages)
    verify_refinement_copy_blocks(pages)
    verify_copyable_text_blocks(docs_dir, pages)
    verify_references(pages, inventory.files)


def write_fixture_file(path: Path, data: bytes | str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        path.write_bytes(data)


def fixture_site_js() -> str:
    return r"""(function () {
  "use strict";
  const DOWNLOAD_FILE_EXT_RE = /\.(?:csv|docx?|pdf|pptx?|xlsx?|zip)$/i;
  function addCopyButtons(win, doc) {
    doc.querySelectorAll(".markdown-body pre");
    var text = "Fixture copy block\n";
    text.replace(/\r\n?/g, "\n").replace(/\n$/, "");
  }
  function enhanceFileDownloadLinks(win, doc) {
    doc.querySelectorAll(".markdown-body a[href]").forEach(function (anchor) {
      anchor.setAttribute("target", "_blank");
      anchor.removeAttribute("download");
      var relTokens = [];
      for (const token of ["noopener", "noreferrer"]) {
        relTokens.push(token);
      }
      anchor.setAttribute("rel", relTokens.join(" "));
    });
  }
  function runSafely() {}
  function initializePage(win, doc) {
    runSafely(win, "file download link enhancement failed", () =>
      enhanceFileDownloadLinks(win, doc));
  }
})();
"""


def fixture_layout() -> str:
    return f"""<!doctype html>
<html>
<head>
  <link rel="stylesheet" href="/PL-7008/assets/site.css?v={SITE_CSS_VERSION}">
</head>
<body>
  {{% comment %}}fixture layout{{% endcomment %}}
  <script defer src="/PL-7008/assets/site.js"></script>
</body>
</html>
"""


def fixture_site_css() -> str:
    return f"""/* fixture CSS v={SITE_CSS_VERSION} */
.markdown-body details {{ display: block; }}
.markdown-body details > summary {{ cursor: pointer; }}
.markdown-body details > summary:focus-visible {{ outline: auto; }}
.markdown-body details[open] > summary {{ font-weight: 700; }}
.markdown-body details > div {{ display: block; }}
"""


def dataverse_import_source_fixture(relative: str, table: str) -> str:
    locale = next(locale for locale in LOCALES if f"/{locale}/" in relative)
    summary = DATAVERSE_FALLBACK_SUMMARIES[locale]
    guidance = {
        "en": "Complete only this primary **Data workspace** path for the lab. Use an alternative only when necessary; do not run multiple import methods.",
        "zh-tw": "本 Lab 只需完成這個主要 **Data workspace** 路徑。必要時才展開備用方式並擇一使用；不要重複匯入。",
        "zh-cn": "本实验只需完成这个主要 **Data workspace** 路径。必要时才展开备用方式并择一使用；不要重复导入。",
    }[locale]
    return f"""## Exercise 1 - Import a Dataverse table

{guidance}

1. Open **Tables**, select **Create with Excel or .CSV file** or **Import an Excel file or .CSV**, and upload the supplied CSV.
2. On the Data workspace canvas, open **Properties** and set **Display name** to:

   ```text
   {table}
   ```

3. Select **Save**, then **Save and exit** after choosing the existing **Primary column**.

<details>
<summary>{summary}</summary>
<div markdown="1">

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Select **Create** only after confirming the existing **Primary column**.

**Power Query fallback**

Select **Tables** > **Import** > **Import data** > **Text/CSV**, choose **Load to new table**, select **Unique primary name column**, and publish.

</div>
</details>

After creation, open **Solutions** > **Lab Exercises** and confirm the table is listed.

1. Confirm exactly **1,500 rows**.

If fewer than 1,500 rows appear, wait and refresh again.
"""


def fixture_page(
    lang: str,
    copy_blocks: tuple[str, ...] | None = None,
    refinement: RefinementCopyContract | None = None,
    downloads: Iterable[str] = (),
    *,
    copilot_public_website: bool = False,
    dataverse_table: str | None = None,
) -> str:
    def copy_pre(payload: str) -> str:
        return (
            '<div class="language-text highlighter-rouge">'
            f'<div class="highlight"><pre class="highlight"><code>{escape(payload)}\n'
            "</code></pre></div></div>"
        )

    def render_instruction_leadin(contract: RefinementCopyContract) -> str:
        rendered = escape(contract.instruction_leadin)
        if any(item is not None for item in contract.list_items) and lang != "en":
            rendered = rendered.replace("bullet，", "bullet，\n")
        return rendered

    copy_fixture = ""
    if copy_blocks is not None:
        blocks = "\n".join(
            f"      <li>\n        {copy_pre(payload)}\n      </li>"
            for payload in copy_blocks
        )
        disable_search_all = ""
        if copilot_public_website:
            disable_search_all = """
      <li>Turn off <strong>Search all websites</strong> first. New agents enable this setting by default, and Copilot Studio cannot accept a specific website URL while it is on. Turn the toggle off here, or select <code>×</code> on the <strong>Search all websites</strong> chip in <strong>Knowledge</strong>.</li>"""
        copy_fixture = f"""  <h2>Public website</h2>
  <ol>
          <li>Open <strong>Add knowledge</strong> &gt; <strong>Public websites</strong>.</li>
{disable_search_all}
{blocks}
  </ol>"""
    refinement_fixture = ""
    if refinement is not None:
        if any(item is not None for item in refinement.list_items):
            branches = "".join(
                f"<li>{escape(marker)};</li>"
                for marker in refinement.followup_markers
            )
            refinement_fixture = f"""  <h2>{escape(refinement.section)}</h2>
  <ol>
    <li>Observe.
      {copy_pre(refinement.prompt)}
    </li>
    <li>Record behavior.</li>
    <li>Refine. {render_instruction_leadin(refinement)}
      {copy_pre(refinement.instruction)}
    </li>
    <li>{escape(refinement.retest_introduction)}
      {copy_pre(refinement.prompt)}
      <ul>{branches}</ul>
    </li>
    <li>Repeat regression prompts.</li>
  </ol>"""
        else:
            observe_heading = (
                f"  <h3>{escape(refinement.observe_subsection)}</h3>\n"
                if refinement.observe_subsection
                else ""
            )
            refinement_heading = (
                f"  <h3>{escape(refinement.refinement_subsection)}</h3>\n"
                if refinement.refinement_subsection
                else ""
            )
            refinement_fixture = (
                f"  <h2>{escape(refinement.section)}</h2>\n"
                f"{observe_heading}"
                f"{copy_pre(refinement.prompt)}\n"
                f"{refinement_heading}"
                f"<p>{render_instruction_leadin(refinement)}</p>\n"
                f"{copy_pre(refinement.instruction)}\n"
                f"<p>{escape(refinement.retest_introduction)}</p>\n"
                f"{copy_pre(refinement.prompt)}"
            )
    dataverse_fixture = ""
    if dataverse_table is not None:
        locale = "zh-tw" if lang == "zh-Hant" else "zh-cn" if lang == "zh-Hans" else "en"
        dataverse_fixture = f"""  <h2>Dataverse import</h2>
  <p>Complete only this primary Data workspace path for the lab.</p>
  <ol>
    <li>Open <strong>Tables</strong> and select <strong>Create with Excel or .CSV file</strong> or <strong>Import an Excel file or .CSV</strong>.</li>
    <li>Set <strong>Display name</strong> to:
      {copy_pre(dataverse_table)}
    </li>
    <li>Select <strong>Save</strong>, then <strong>Save and exit</strong>.</li>
  </ol>
  <details>
    <summary>{escape(DATAVERSE_FALLBACK_SUMMARIES[locale])}</summary>
    <div>
      <p><strong>Direct external-data preview path</strong></p>
      <ol><li>Select Tables &gt; New table &gt; <strong>Create with external data</strong> &gt; <strong>File (Excel, .CSV)</strong>.</li></ol>
      <p><strong>Power Query fallback</strong></p>
      <p>Select Tables &gt; Import &gt; <strong>Import data</strong> &gt; <strong>Text/CSV</strong>, choose <strong>Load to new table</strong>, select <strong>Unique primary name column</strong>, and publish.</p>
    </div>
  </details>
  <p>After creation, open <strong>Solutions</strong> &gt; <strong>Lab Exercises</strong>.</p>
  <ol><li>Open the table and confirm exactly <strong>1,500 rows</strong>.</li></ol>
  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>"""
    links = "".join(
        f'      <a href="{BASE_URL}/{relative}">Download {Path(relative).name}</a>\n'
        for relative in downloads
    )
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <title>Fixture Page</title>
  <link rel="canonical" href="{ORIGIN}{BASE_URL}/">
  <link rel="icon" href="{BASE_URL}/assets/favicon.svg" type="image/svg+xml">
  <script id="theme-init"></script>
  <link rel="stylesheet" href="{BASE_URL}/assets/site.css?v={SITE_CSS_VERSION}">
</head>
<body>
  <header class="site-header"><a href="{BASE_URL}/">Home</a><button id="theme-toggle" type="button">Auto</button></header>
  <main class="site-main">
    <div class="site-wrap markdown-body">
      <h1 id="fixture">Fixture</h1>
      <div class="nested-code"><span>Nested content</span></div>
{copy_fixture}
{refinement_fixture}
{dataverse_fixture}
{links}
    </div>
  </main>
  <script defer src="{BASE_URL}/assets/site.js?v=fixture"></script>
</body>
</html>
"""


def create_clean_fixture(root: Path) -> tuple[Path, Path]:
    docs_dir = root / "docs"
    site_dir = root / "_site"
    write_fixture_file(
        docs_dir / "_config.yml",
        """title: Fixture
description: Fixture GitHub Pages source
url: https://moneyyu.github.io
baseurl: /PL-7008
theme: minima
markdown: kramdown
permalink: pretty
plugins:
  - jekyll-relative-links
relative_links:
  enabled: true
  collections: true
header_pages: []
exclude:
  - teaching-guide.md
  - teaching-guide.zh-TW.md
  - demo-environment.md
  - demo-environment.zh-TW.md
defaults:
  - scope:
      path: ""
    values:
      layout: default
""",
    )
    write_fixture_file(docs_dir / "_layouts/default.html", fixture_layout())
    copy_sources = copy_block_markdown_files()
    for relative in TRAINER_DOCS | EXPECTED_MARKDOWN_FILES:
        lang = "zh-Hant" if "/zh-tw/" in relative else "zh-Hans" if "/zh-cn/" in relative else "en"
        relative_html = (
            relative.removesuffix("index.md") + "index.html"
            if relative.endswith("index.md")
            else ""
        )
        copy_blocks = expected_public_website_copy_blocks(relative_html)
        refinement = expected_refinement_copy_blocks(relative_html)
        if copy_blocks is None and relative in copy_sources:
            copy_blocks = ("Fixture copy block",)
        copy_source = ""
        if copy_blocks is not None:
            copy_source = "".join(
                f"\n## Exercise {number}\n"
                for number in copy_block_sections(relative)
            ) + "".join(
                f"\n```text\n{payload}\n```\n"
                for payload in copy_blocks
            )
        if refinement is not None:
            copy_source += (
                f"\n## {refinement.section}\n"
                f"\n```text\n{refinement.prompt}\n```\n"
                f"\n```text\n{refinement.instruction}\n```\n"
                f"\n```text\n{refinement.prompt}\n```\n"
            )
        dataverse_table = DATAVERSE_IMPORT_MARKDOWN_TABLES.get(relative)
        if dataverse_table is not None:
            copy_source += "\n" + dataverse_import_source_fixture(relative, dataverse_table)
        write_fixture_file(
            docs_dir / relative,
            f"---\nlayout: default\ntitle: Fixture\nlang: {lang}\n---\n\n# Fixture\n"
            f"{copy_source}",
        )
    for relative in EXPECTED_STATIC_FILES:
        if relative == "assets/site.js":
            source = fixture_site_js()
        elif relative == "assets/site.css":
            source = fixture_site_css()
        else:
            source = f"fixture:{relative}\n"
        write_fixture_file(docs_dir / relative, source)
    for relative in EXPECTED_STATIC_FILES:
        destination = site_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(docs_dir / relative, destination)
    for relative in GENERATED_OUTPUT_FILES:
        write_fixture_file(site_dir / relative, f"fixture-theme:{relative}\n")
    for relative in EXPECTED_HTML_FILES:
        downloads = DOWNLOADABLE_STATIC_FILES if relative == "index.html" else ()
        source = relative.removesuffix("index.html") + "index.md"
        copy_blocks = expected_public_website_copy_blocks(relative)
        if copy_blocks is None and source in copy_sources:
            copy_blocks = ("Fixture copy block",)
        write_fixture_file(
            site_dir / relative,
            fixture_page(
                expected_language(relative),
                copy_blocks,
                refinement=expected_refinement_copy_blocks(relative),
                downloads=downloads,
                copilot_public_website="/copilot-01-policy-agent/" in relative,
                dataverse_table=DATAVERSE_IMPORT_HTML_TABLES.get(relative),
            ),
        )
    return docs_dir, site_dir


def expect_rejected(
    label: str,
    operation: Callable[[], None],
    expected: str,
    *,
    patch_path: Path | None = None,
) -> None:
    try:
        if patch_path is None:
            operation()
        else:
            original = Path.is_symlink

            def simulated_symlink(candidate: Path) -> bool:
                return candidate == patch_path or original(candidate)

            with mock.patch.object(Path, "is_symlink", simulated_symlink):
                operation()
    except VerificationError as error:
        require(expected in str(error), f"{label}: rejected for the wrong reason: {error}")
    else:
        raise VerificationError(f"{label}: negative fixture was accepted")


def replace_in_file(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    require(old in text, f"self-test fixture text is missing: {old}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def dataverse_import_self_tests() -> None:
    target = "retail/copilot-02-knowledge-tools-skills/en/index.html"
    table = DATAVERSE_IMPORT_HTML_TABLES[target]

    def parse_page(relative: str, html: str) -> ParsedPage:
        parser = PageParser()
        parser.feed(html)
        parser.close()
        return ParsedPage(relative, parser)

    def complete_pages() -> dict[str, ParsedPage]:
        return {
            relative: parse_page(
                relative,
                fixture_page(
                    expected_language(relative),
                    dataverse_table=expected_table,
                ),
            )
            for relative, expected_table in DATAVERSE_IMPORT_HTML_TABLES.items()
        }

    pages = complete_pages()
    verify_dataverse_import_pages(pages)
    base_html = fixture_page("en", dataverse_table=table)
    summary = DATAVERSE_FALLBACK_SUMMARIES["en"]
    display_pre = (
        '<div class="language-text highlighter-rouge">'
        '<div class="highlight"><pre class="highlight">'
        f"<code>{escape(table)}\n</code></pre></div></div>"
    )

    def verify_html(html: str) -> None:
        mutated = complete_pages()
        mutated[target] = parse_page(target, html)
        verify_dataverse_import_pages(mutated)

    power_query_ordered_html = base_html.replace(
        "<p>Select Tables &gt; Import &gt; <strong>Import data</strong> &gt; <strong>Text/CSV</strong>, choose <strong>Load to new table</strong>, select <strong>Unique primary name column</strong>, and publish.</p>",
        "<ol><li><p>Select Tables &gt; Import &gt; <strong>Import data</strong> &gt; <strong>Text/CSV</strong>, choose <strong>Load to new table</strong>, select <strong>Unique primary name column</strong>, and publish.</p></li></ol>",
        1,
    )
    verify_html(power_query_ordered_html)
    unordered_row_count_html = base_html.replace(
        "<ol><li>Open the table and confirm exactly <strong>1,500 rows</strong>.</li></ol>",
        "<ul><li>Open the table and confirm exactly <strong>1,500 rows</strong>.</li></ul>",
        1,
    )
    verify_html(unordered_row_count_html)

    invalid_html_fixtures = (
        (
            "duplicate primary import list",
            base_html.replace(
                "  <details>\n",
                "  <ol><li>Select Create with Excel or .CSV file, then use Save and exit.</li></ol>\n  <details>\n",
                1,
            ),
            "expected exactly one primary Data workspace ordered list",
        ),
        (
            "open details",
            base_html.replace("  <details>\n", "  <details open>\n", 1),
            "must not contain an open attribute",
        ),
        (
            "open=false details",
            base_html.replace("  <details>\n", '  <details open="false">\n', 1),
            "must not contain an open attribute",
        ),
        (
            "indirect summary",
            base_html.replace(
                f"<summary>{escape(summary)}</summary>",
                f"<p><summary>{escape(summary)}</summary></p>",
                1,
            ),
            "single direct child",
        ),
        (
            "leaked markdown attribute",
            base_html.replace(
                "<div>\n      <p><strong>Direct external-data preview path</strong></p>",
                '<div markdown="1">\n      <p><strong>Direct external-data preview path</strong></p>',
                1,
            ),
            "leaked a markdown parsing attribute",
        ),
        (
            "raw Markdown in details",
            base_html.replace(
                "<p><strong>Power Query fallback</strong></p>",
                "<p><strong>Power Query fallback</strong></p><p>**raw Markdown**</p>",
                1,
            ),
            "raw Markdown leaked",
        ),
        (
            "misplaced display copy block",
            base_html.replace(display_pre, "<span>Wrong primary payload</span>", 1)
            .replace(
                "<p><strong>Direct external-data preview path</strong></p>",
                f"{display_pre}<p><strong>Direct external-data preview path</strong></p>",
                1,
            )
            .replace("</details>", f"</details>{display_pre}", 1),
            "exact table Display name copy block must belong to one primary ordered-list item",
        ),
        (
            "fallback action outside disclosure",
            base_html.replace(
                "  <details>\n",
                "  <p>Create with external data</p>\n  <details>\n",
                1,
            ),
            "fallback action leaked outside <details>",
        ),
        (
            "missing Solutions acceptance",
            base_html.replace("<strong>Solutions</strong>", "<strong>Review</strong>", 1),
            "post-import acceptance must follow </details> before the next Exercise: Solutions",
        ),
        (
            "missing row-count confirmation item",
            base_html.replace(
                "  <ol><li>Open the table and confirm exactly <strong>1,500 rows</strong>.</li></ol>\n",
                "",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a rendered list item",
        ),
        (
            "row-count confirmation is not bold",
            base_html.replace(
                "<strong>1,500 rows</strong>",
                "1,500 rows",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a rendered list item",
        ),
        (
            "API link marker returned",
            base_html.replace(
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                "  <p>Open <strong>API link to table data</strong> for an extra check.</p>\n"
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                1,
            ),
            "removed Dataverse API marker reappeared: API link to table data",
        ),
        (
            "count query marker returned",
            base_html.replace(
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                "  <p>Use <code>?$count=true&amp;$top=1</code>.</p>\n"
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                1,
            ),
            "removed Dataverse API marker reappeared: ?$count=true&$top=1",
        ),
        (
            "count query marker returned in href",
            base_html.replace(
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                '  <p><a href="https://example.test/?$count=true&amp;$top=1">Count URL</a></p>\n'
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                1,
            ),
            "removed Dataverse API marker reappeared: ?$count=true&$top=1",
        ),
        (
            "OData count marker returned in pre",
            base_html.replace(
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                "  <pre><code>@odata.count</code></pre>\n"
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                1,
            ),
            "removed Dataverse API marker reappeared: @odata.count",
        ),
        (
            "OData count marker returned",
            base_html.replace(
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                '  <p>Confirm <code>"@odata.count": 1500</code>.</p>\n'
                "  <p>If fewer than 1,500 rows appear, wait and refresh again.</p>",
                1,
            ),
            "removed Dataverse API marker reappeared: @odata.count",
        ),
        (
            "Power Query in unstructured div",
            base_html.replace(
                "<p>Select Tables &gt; Import &gt; <strong>Import data</strong> &gt; <strong>Text/CSV</strong>, choose <strong>Load to new table</strong>, select <strong>Unique primary name column</strong>, and publish.</p>",
                "<div>Select Tables &gt; Import &gt; <strong>Import data</strong> &gt; <strong>Text/CSV</strong>, choose <strong>Load to new table</strong>, select <strong>Unique primary name column</strong>, and publish.</div>",
                1,
            ),
            "Power Query actions must be one structured paragraph or ordered list",
        ),
        (
            "direct fallback without ordered list",
            base_html.replace(
                "<ol><li>Select Tables &gt; New table &gt; <strong>Create with external data</strong> &gt; <strong>File (Excel, .CSV)</strong>.</li></ol>",
                "<p>Select Tables &gt; New table &gt; <strong>Create with external data</strong> &gt; <strong>File (Excel, .CSV)</strong>.</p>",
                1,
            ),
            "Direct external-data fallback must be one structured ordered list",
        ),
    )
    for label, html, expected in invalid_html_fixtures:
        expect_rejected(label, lambda value=html: verify_html(value), expected)

    unclosed_html = base_html.replace("  </details>\n", "", 1)
    expect_rejected(
        "unclosed details",
        lambda: parse_page(target, unclosed_html),
        "unclosed <details> cannot be closed implicitly",
    )

    source_relative = "retail/copilot-02-knowledge-tools-skills/en/index.md"
    source = dataverse_import_source_fixture(source_relative, table)
    for label, fixture, expected in (
        (
            "source open attribute",
            source.replace("<details>", "<details open=\"false\">", 1),
            "un-attributed <details>",
        ),
        (
            "source duplicate primary list",
            source.replace(
                "<details>",
                "1. Select **Create with Excel or .CSV file**, then choose **Save and exit**.\n\n<details>",
                1,
            ),
            "exactly one primary Data workspace ordered-list entry",
        ),
        (
            "source fallback outside",
            source.replace("<details>", "Create with external data\n\n<details>", 1),
            "fallback action leaked into the primary path",
        ),
        (
            "source missing row-count list item",
            source.replace("1. Confirm exactly **1,500 rows**.\n", "", 1),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source row-count confirmation is not bold",
            source.replace("**1,500 rows**", "1,500 rows", 1),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source row-count confirmation is commented out",
            source.replace(
                "1. Confirm exactly **1,500 rows**.",
                "<!-- 1. Confirm exactly **1,500 rows**. -->",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source row-count confirmation is fenced code",
            source.replace(
                "1. Confirm exactly **1,500 rows**.",
                "```markdown\n1. Confirm exactly **1,500 rows**.\n```",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source row-count confirmation is indented code",
            source.replace(
                "1. Confirm exactly **1,500 rows**.",
                "    1. Confirm exactly **1,500 rows**.",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source row-count confirmation is inline code",
            source.replace(
                "1. Confirm exactly **1,500 rows**.",
                "1. Confirm exactly `**1,500 rows**`.",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source row-count confirmation follows inline-code prefix",
            source.replace(
                "1. Confirm exactly **1,500 rows**.",
                "`Row count` - The table contains exactly **1,500 rows**.",
                1,
            ),
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            "source API link marker returned",
            source.replace(
                "If fewer than 1,500 rows appear, wait and refresh again.",
                "Open **API link to table data** for an extra check.\n\n"
                "If fewer than 1,500 rows appear, wait and refresh again.",
                1,
            ),
            "removed Dataverse API marker reappeared: API link to table data",
        ),
        (
            "source count query marker returned",
            source.replace(
                "If fewer than 1,500 rows appear, wait and refresh again.",
                "Use `?$count=true&$top=1` for an extra check.\n\n"
                "If fewer than 1,500 rows appear, wait and refresh again.",
                1,
            ),
            "removed Dataverse API marker reappeared: ?$count=true&$top=1",
        ),
        (
            "source count query marker returned in encoded link",
            source.replace(
                "If fewer than 1,500 rows appear, wait and refresh again.",
                "Use [the count URL](https://example.test/?$count=true&amp;$top=1).\n\n"
                "If fewer than 1,500 rows appear, wait and refresh again.",
                1,
            ),
            "removed Dataverse API marker reappeared: ?$count=true&$top=1",
        ),
        (
            "source OData count marker returned",
            source.replace(
                "If fewer than 1,500 rows appear, wait and refresh again.",
                'Confirm `"@odata.count": 1500`.\n\n'
                "If fewer than 1,500 rows appear, wait and refresh again.",
                1,
            ),
            "removed Dataverse API marker reappeared: @odata.count",
        ),
    ):
        expect_rejected(
            label,
            lambda value=fixture: verify_dataverse_import_source(
                source_relative,
                value,
                table,
            ),
            expected,
        )


def public_website_order_self_tests() -> None:
    copilot_relative = "retail/copilot-01-policy-agent/en/index.html"
    standard_relative = "retail/standard-01-create-agents/en/index.html"
    expected = expected_public_website_copy_blocks(copilot_relative)
    require(expected is not None, "public website order fixture target is missing")

    def copy_pre(payload: str) -> str:
        return (
            '<div class="language-text highlighter-rouge">'
            f'<pre class="highlight"><code>{escape(payload)}\n</code></pre>'
            "</div>"
        )

    def list_html(
        *,
        opening: str = (
            "Open <strong>Add knowledge</strong> &gt; "
            "<strong>Public websites</strong>."
        ),
        disable: str = (
            "Turn off <code>Search all websites</code> first. "
            "New agents enable this setting by default. "
            "Select <code>×</code> on the <strong>Search all websites</strong> chip."
        ),
        url_lead: str = "Enter:",
        url_pre: str | None = None,
        between: str = "",
        after_url: str = "",
    ) -> str:
        payload_pre = url_pre if url_pre is not None else copy_pre(expected[0])
        return (
            "<ol>"
            f"<li>{opening}</li>"
            f"<li>{disable}</li>"
            f"{between}"
            f"<li>{url_lead}{payload_pre}</li>"
            f"{after_url}"
            f"<li>{copy_pre(expected[1])}</li>"
            f"<li>{copy_pre(expected[2])}</li>"
            "</ol>"
        )

    def verify_html(relative: str, html: str) -> None:
        parser = PageParser()
        parser.feed(html)
        verify_public_website_copy_blocks(
            {relative: ParsedPage(relative, parser)}
        )

    verify_html(copilot_relative, list_html())
    verify_html(
        copilot_relative,
        list_html(disable="If Search all websites is on, turn it off."),
    )
    verify_html(
        copilot_relative,
        list_html(
            opening=(
                "To add Public websites, select "
                "<strong>Add knowledge</strong> &gt; "
                "<strong>Public websites</strong>."
            ),
            disable="Turn off Search all websites first.",
        ),
    )
    verify_html(
        copilot_relative,
        list_html(
            disable=(
                "Turn off \n"
                "<code>Search all websites</code> first; "
                "keep the explanation clear."
            ),
        ),
    )
    verify_html(
        copilot_relative,
        list_html(
            disable=(
                "<p hidden>Private example"
                "<div>Turn off Search all websites.</div>"
            ),
        ),
    )
    verify_html(
        copilot_relative,
        "<ol><li>Turn on Search all websites before setup.</li>"
        + list_html()[len("<ol>"):],
    )
    verify_html(
        copilot_relative,
        list_html().replace(
            "<ol>",
            "<ol><li hidden>Private example",
            1,
        ),
    )
    verify_html(
        copilot_relative,
        "<div hidden><p>Private example</div>" + list_html(),
    )
    verify_html(
        copilot_relative,
        list_html(
            disable=(
                "<p hidden>Private example"
                "<p>Turn off Search all websites."
            ),
        ),
    )
    refinement_separator_parser = PageParser()
    refinement_separator_parser.feed(
        "<ol><li>Refine.<ul><li>Lead</li></ul>"
        '<div class="language-text"><pre><code>Instruction\n'
        "</code></pre></div></li></ol>"
    )
    require(
        len(refinement_separator_parser.copyable_pre_blocks) == 1,
        "refinement separator fixture is missing its copy block",
    )
    require(
        refinement_separator_parser.copyable_pre_blocks[
            0
        ].ordered_list_item_text_before == "Refine.Lead",
        "public-order boundaries leaked into refinement item prose",
    )
    optional_end_parser = PageParser()
    optional_end_parser.feed("<ol><li>Done</ol>")
    standard_expected = expected_public_website_copy_blocks(standard_relative)
    require(standard_expected is not None, "Standard public website fixture is missing")
    standard_html = list_html(
        disable="",
    ).replace("<li></li>", "").replace(
        escape(expected[0]),
        escape(standard_expected[0]),
        1,
    ).replace(
        escape(expected[1]),
        escape(standard_expected[1]),
        1,
    ).replace(
        escape(expected[2]),
        escape(standard_expected[2]),
        1,
    )
    verify_html(standard_relative, standard_html)

    invalid_fixtures = (
        (
            list_html(disable=""),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(disable="Keep Search all websites off."),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(disable="Do not turn off Search all websites."),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable=(
                    "Do not, under any circumstances, "
                    "turn off Search all websites."
                ),
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="Do not do the following: Turn off Search all websites.",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="Do not do the following: Disable Search all websites.",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="不要這樣做：關閉 Search all websites。",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(disable="Leave Search all websites off."),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable=(
                    "<pre><code>Turn off Search all websites."
                    "</code></pre>"
                ),
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable=(
                    "<script type=\"text/plain\">"
                    "Turn off Search all websites."
                    "</script>"
                ),
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="If Search all websites is not on, turn it off.",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="如果 Search all websites 已开启，关闭 Teams 通知。",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="如果 Search all websites 已开启，关闭此开关旁边的 Teams 通知。",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="",
                after_url="<li>Turn off Search all websites.</li>",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="",
                url_lead="Turn off Search all websites, then enter:",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                disable="Review:<ul><li>Turn off Search all websites.</li></ul>",
            ),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(disable='<span hidden>Turn off Search all websites.</span>'),
            "must be disabled in a separate visible direct item",
        ),
        (
            list_html(
                opening=(
                    "Open the HR upload through Add knowledge."
                    "<ol><li>Open Public websites.</li></ol>"
                ),
            ),
            "visible Public website/Add knowledge list",
        ),
        (
            list_html(
                opening="Open Add knowledge.",
                disable=(
                    "Open Public websites. "
                    "Turn off Search all websites first."
                ),
            ),
            "must be in one visible direct setup item",
        ),
        (
            list_html(
                disable=(
                    "Turn off Search all websites; "
                    "Clear or disable Search all websites."
                ),
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            list_html(
                disable=(
                    "Turn off Search all websites first; "
                    "Search all websites 取消勾选。"
                ),
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            list_html(
                disable=(
                    "Turn off Search all websites first; "
                    "将 Search all websites 取消勾选。"
                ),
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            list_html(
                disable=(
                    "Turn off Search all websites first; "
                    "keep Search all websites unchecked."
                ),
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            list_html(url_lead="Turn on Search all websites, then enter:"),
            "must not be enabled",
        ),
        (
            list_html(url_lead="Turn on Search all websites again, then enter:"),
            "must not be enabled",
        ),
        (
            list_html(
                between=(
                    "<li>Review:<ul><li>Turn on Search all websites.</li></ul></li>"
                )
            ),
            "must not be enabled",
        ),
        (
            list_html(
                url_lead=(
                    "Review<ol><li>Turn on Search all websites."
                    "</li></ol>Enter:"
                ),
            ),
            "must not be enabled",
        ),
        (
            list_html(
                between="<li>Turn on Search all websites</li>",
            ),
            "must not be enabled",
        ),
        (
            list_html(
                url_lead=(
                    "Review<ul><li>Turn on Search all websites</li></ul>"
                    "Enter:"
                ),
            ),
            "must not be enabled",
        ),
        (
            list_html(
                url_lead=(
                    "Review<ul><li>Turn on Search all websites"
                    "</ul>Enter:"
                ),
            ),
            "must not be enabled",
        ),
        (
            list_html(
                url_pre=(
                    '<div hidden class="language-text highlighter-rouge">'
                    f'<pre class="highlight"><code>{escape(expected[0])}\n'
                    "</code></pre></div>"
                ),
            ),
            "<pre> and its sole <code> must be visible",
        ),
        (
            list_html(
                url_pre=(
                    '<div class="language-text highlighter-rouge">'
                    '<pre class="highlight"><code hidden>wrong\n</code>'
                    f"<code>{escape(expected[0])}\n</code></pre></div>"
                ),
            ),
            "must contain exactly one visible <code>",
        ),
        (
            list_html(
                url_pre=(
                    '<div class="language-text highlighter-rouge">'
                    f'<pre class="highlight"><code>{escape(expected[0])}\n'
                    "</code><code hidden>Decoy"
                    "</pre></div>"
                ),
            ),
            "must contain exactly one visible <code>",
        ),
        (
            "<ul><li>Outer setup" + list_html() + "</li></ul>",
            "must be inside a top-level ordered list",
        ),
        (
            (
                "<ol><li>Open Add knowledge &gt; Public websites.</li>"
                "<li>Turn off Search all websites.</li></ol>"
                "<ol>"
                f"<li>{copy_pre(expected[0])}</li>"
                f"<li>{copy_pre(expected[1])}</li>"
                f"<li>{copy_pre(expected[2])}</li></ol>"
            ),
            "visible Public website/Add knowledge list",
        ),
    )
    for html, error in invalid_fixtures:
        expect_rejected(
            "public website order fixture",
            lambda fixture=html: verify_html(copilot_relative, fixture),
            error,
        )

    nested_standard_marker = standard_html.replace(
        "Open <strong>Add knowledge</strong> &gt; "
        "<strong>Public websites</strong>.",
        "Upload the HR file.<ol><li>Open <strong>Add knowledge</strong> "
        "&gt; <strong>Public websites</strong>.</li></ol>",
    )
    expect_rejected(
        "Standard marker only in a nested list",
        lambda: verify_html(standard_relative, nested_standard_marker),
        "visible Public website/Add knowledge list",
    )

    for obsolete in (
        "Uncheck Search all websites.",
        "Clear Search all websites.",
        "不勾選 Search all websites。",
        "取消勾選 Search all websites。",
        "清除 Search all websites。",
        "不勾选 Search all websites。",
        "取消勾选 Search all websites。",
    ):
        expect_rejected(
            "obsolete public website wording fixture",
            lambda wording=obsolete: verify_html(
                copilot_relative,
                list_html(
                    disable=(
                        "Turn off Search all websites first; "
                        f"{wording}"
                    ),
                ),
            ),
            "obsolete checkbox or clear wording",
        )

    hidden_item = list_html(
        disable="Review:",
    ).replace(
        "<li>Review:</li>",
        "<li hidden>Turn off Search all websites.</li>",
    )
    expect_rejected(
        "hidden disable item",
        lambda: verify_html(copilot_relative, hidden_item),
        "must be disabled in a separate visible direct item",
    )


def self_test() -> None:
    require(
        ordered_list_restarts(
            "1. First\n\n#### Copy blocks\n\n```text\nTitle\n```\n\n2. Second\n"
        ) == (2,),
        "ordered-list restart fixture was not detected after a column-zero heading/fence",
    )
    require(
        not ordered_list_restarts(
            "1. First\n\n   ```text\n   Title\n   ```\n\n2. Second\n"
        ),
        "ordered-list continuation fixture was incorrectly rejected",
    )
    require(
        ordered_list_restarts("1. First\n\n<!-- c -->\n2. Second\n") == (2,),
        "single-line HTML comment did not preserve following list analysis",
    )
    require(
        stranded_text_fences("Heading\n\n   ```text\n   Title\n   ```\n") == (3,),
        "stranded indented text fence fixture was not detected",
    )
    require(
        not stranded_text_fences("1. First\n\n   ```text\n   Title\n   ```\n"),
        "valid list-owned indented text fence was incorrectly rejected",
    )
    require(
        markdown_text_fence_payloads(
            "   ```text\n   Title\n   ```\n"
            "<!--\n```text\nHidden\n```\n-->\n"
        ) == ("Title\n",),
        "Markdown text-fence parser did not de-indent or ignore comments",
    )
    public_website_order_self_tests()
    dataverse_import_self_tests()
    with tempfile.TemporaryDirectory(prefix="pl7008-pages-") as temporary:
        root = Path(temporary)
        docs_dir, site_dir = create_clean_fixture(root)
        for relative in TRAINER_DOCS:
            write_fixture_file(
                docs_dir / relative,
                f"# Trainer-only canary for {relative}\n\nDO NOT PUBLISH\n",
            )
        verify_source(docs_dir)
        verify_site(docs_dir, site_dir)
        pdf_download = min(
            relative
            for relative in DOWNLOADABLE_STATIC_FILES
            if relative.endswith(".pdf")
        )
        replace_in_file(
            site_dir / "index.html",
            f'href="{BASE_URL}/{pdf_download}"',
            f'href="{BASE_URL}/{pdf_download}?v=1#page=2"',
        )
        verify_site(docs_dir, site_dir)
        stage_dir = root / ".pages-source"
        stage_source(docs_dir, stage_dir)
        stage_inventory = tree_inventory(stage_dir)
        require(
            not (TRAINER_DOCS & stage_inventory.files),
            "staged source exposed a trainer document",
        )
        for relative in stage_inventory.files:
            if (stage_dir / relative).suffix.casefold() in {".html", ".md", ".yml"}:
                require(
                    "DO NOT PUBLISH" not in (stage_dir / relative).read_text(encoding="utf-8"),
                    f"trainer canary reached staged source: {relative}",
                )
    print("PASS: clean source + staged source + built _site fixture")

    cases = 0

    def fixture() -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="pl7008-pages-negative-")
        root = Path(temporary.name)
        docs_dir, site_dir = create_clean_fixture(root)
        return temporary, docs_dir, site_dir

    copy_source = "retail/copilot-04-evaluate-publish/en/index.md"
    copy_relative = "retail/copilot-04-evaluate-publish/en/index.html"

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / copy_relative,
        "<code>Fixture copy block\n</code>",
        "<code>Changed copy block\n</code>",
    )
    expect_rejected(
        "prompt copy payload mismatch",
        lambda: verify_site(docs_dir, site_dir),
        "rendered .language-text pre payloads differ",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / copy_source,
        "```text\nFixture copy block\n```",
        "```prompt\nFixture copy block\n```",
    )
    expect_rejected(
        "prompt source without text fence",
        lambda: verify_site(docs_dir, site_dir),
        "copy-block contract page has no Markdown text fences",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "assets/site.js",
        'querySelectorAll(".markdown-body pre")',
        'querySelectorAll(".missing-copy-selector")',
    )
    expect_rejected(
        "missing site script copy selector",
        lambda: verify_site(docs_dir, site_dir),
        "missing the .markdown-body pre Copy-button selector",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "assets/site.js",
        '.replace(/\\n$/, "")',
        '.replace(/\\n\\n$/, "")',
    )
    expect_rejected(
        "missing terminal newline trim",
        lambda: verify_source(docs_dir),
        "strip one terminal newline",
    )
    temporary.cleanup()
    cases += 1

    target_relative = "retail/copilot-01-policy-agent/en/index.html"
    target_blocks = expected_public_website_copy_blocks(target_relative)
    require(target_blocks is not None, "public website copy fixture target is missing")

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        'class="language-text highlighter-rouge"',
        'class="highlighter-rouge"',
    )
    expect_rejected(
        "missing copyable block class",
        lambda: verify_site(docs_dir, site_dir),
        "expected one rendered .language-text pre block",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        f"<code>{escape(target_blocks[0])}\n</code>",
        "<code>\n</code>",
    )
    expect_rejected(
        "missing public website copy block",
        lambda: verify_site(docs_dir, site_dir),
        "expected one rendered .language-text pre block for Public website URL",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        "<ol>\n",
        "<div>\n",
    )
    replace_in_file(
        site_dir / target_relative,
        "  </ol>",
        "  </div>",
    )
    expect_rejected(
        "misplaced public website copy blocks",
        lambda: verify_site(docs_dir, site_dir),
        "must be inside an ordered-list item",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        "      </li>\n      <li>\n        <div class=\"language-text highlighter-rouge\">",
        "      </li>\n  </ol>\n  <ol>\n      <li>\n        <div class=\"language-text highlighter-rouge\">",
    )
    expect_rejected(
        "copy blocks split across task lists",
        lambda: verify_site(docs_dir, site_dir),
        "must share one setup ordered list",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        "Open <strong>Add knowledge</strong> &gt; <strong>Public websites</strong>.",
        "Open the file upload step.",
    )
    expect_rejected(
        "copy blocks in a non-public-website list",
        lambda: verify_site(docs_dir, site_dir),
        "visible Public website/Add knowledge list",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        "Open <strong>Add knowledge</strong> &gt; <strong>Public websites</strong>.",
        "Upload the HR file.<ol><li>Open <strong>Add knowledge</strong> &gt; "
        "<strong>Public websites</strong>.</li></ol>",
    )
    expect_rejected(
        "outer list borrowing nested setup markers",
        lambda: verify_site(docs_dir, site_dir),
        "visible Public website/Add knowledge list",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / target_relative,
        "  <ol>\n",
        "  <template><ol>\n",
    )
    replace_in_file(
        site_dir / target_relative,
        "  </ol>",
        "  </ol></template>",
    )
    expect_rejected(
        "inert public website copy blocks",
        lambda: verify_site(docs_dir, site_dir),
        "expected one rendered .language-text pre block",
    )
    temporary.cleanup()
    cases += 1

    merged_parser = PageParser()
    merged_parser.feed(
        "<ol><li>Open <strong>Add knowledge</strong> &gt; "
        "<strong>Public websites</strong>.</li>"
        "<li><div class=\"language-text\"><pre><code>"
        f"{escape(target_blocks[0])}\n</code><code>"
        f"{escape(target_blocks[1])}\n</code></pre></div></li>"
        "<li><div class=\"language-text\"><pre><code>"
        f"{escape(target_blocks[2])}\n</code></pre></div></li></ol>"
    )
    expect_rejected(
        "merged public website code elements",
        lambda: verify_public_website_copy_blocks(
            {
                target_relative: ParsedPage(
                    target_relative,
                    merged_parser,
                ),
            }
        ),
        "must contain exactly one visible <code>",
    )
    cases += 1

    borrowed_item_parser = PageParser()
    borrowed_blocks = "".join(
        "<div class=\"language-text\"><pre><code>"
        f"{escape(payload)}\n</code></pre></div>"
        for payload in target_blocks
    )
    borrowed_item_parser.feed(
        "<ul><li>Upload the HR file.<ol>"
        "Open <strong>Add knowledge</strong> &gt; <strong>Public websites</strong>."
        f"{borrowed_blocks}</ol></li></ul>"
    )
    expect_rejected(
        "ordered list borrowing an unordered-list item",
        lambda: verify_public_website_copy_blocks(
            {
                target_relative: ParsedPage(
                    target_relative,
                    borrowed_item_parser,
                ),
            }
        ),
        "must be inside an ordered-list item",
    )
    cases += 1

    refinement_relative = (
        "automotive-manufacturing/copilot-01-policy-agent/en/index.html"
    )
    refinement_contract = expected_refinement_copy_blocks(refinement_relative)
    require(refinement_contract is not None, "Automotive refinement fixture is missing")

    def rendered_pre(*codes: str) -> str:
        rendered_codes = "".join(
            f"<code>{escape(code)}\n</code>" for code in codes
        )
        return (
            '<div class="language-text highlighter-rouge"><pre>'
            f"{rendered_codes}</pre></div>"
        )

    def automotive_refinement_html(
        *,
        instruction_codes: tuple[str, ...] | None = None,
        instruction_item: int = 3,
        retest_item: int = 4,
        retest_before_followups: bool = True,
        hq_yes_before_retest: bool = False,
        intro_item: int = 4,
        section: str | None = None,
    ) -> str:
        items = [
            "Observe.",
            "Record behavior.",
            f"Refine. {escape(refinement_contract.instruction_leadin)}",
            (
                escape(refinement_contract.retest_introduction)
                if intro_item == 4
                else "Repeat."
            ),
            "Regression.",
        ]
        fragments = {1: rendered_pre(refinement_contract.prompt)}
        instruction_markup = rendered_pre(
            *(instruction_codes or (refinement_contract.instruction,))
        )
        if instruction_item != 3:
            instruction_markup = (
                escape(refinement_contract.instruction_leadin) + instruction_markup
            )
        fragments[instruction_item] = instruction_markup
        if intro_item == 3:
            fragments[instruction_item] += escape(
                refinement_contract.retest_introduction
            )
        retest = rendered_pre(refinement_contract.prompt)
        markers = refinement_contract.followup_markers
        require(len(markers) == 3, "Automotive fixture requires all three follow-up branches")
        branch_before = (
            f"<ul><li>{escape(markers[1])};</li></ul>"
            if hq_yes_before_retest
            else ""
        )
        remaining = (
            tuple(marker for index, marker in enumerate(markers) if index != 1)
            if hq_yes_before_retest
            else markers
        )
        branch_after = (
            "<ul>"
            + "".join(f"<li>{escape(marker)};</li>" for marker in remaining)
            + "</ul>"
        )
        fragments[retest_item] = (
            f"{branch_before}"
            f"{escape(refinement_contract.retest_introduction) if hq_yes_before_retest else ''}"
            f"{retest}{branch_after}"
            if retest_before_followups
            else f"{branch_before}{branch_after}{retest}"
        )
        rendered_items = "".join(
            f"<li>{items[index - 1]}{fragments.get(index, '')}</li>"
            for index in range(1, 6)
        )
        return (
            f"<h2>{escape(section or refinement_contract.section)}</h2>"
            f"<ol>{rendered_items}</ol>"
        )

    def verify_refinement_html(html: str, relative: str = refinement_relative) -> None:
        parser = PageParser()
        parser.feed(html)
        verify_refinement_copy_blocks(
            {relative: ParsedPage(relative, parser)}
        )

    verify_refinement_html(automotive_refinement_html())

    expect_rejected(
        "multiple refinement code elements",
        lambda: verify_refinement_html(
            automotive_refinement_html(
                instruction_codes=(
                    refinement_contract.instruction,
                    "unexpected second code element",
                ),
            )
        ),
        "must contain exactly one visible <code>",
    )
    cases += 1

    expect_rejected(
        "multiline focused instruction",
        lambda: verify_refinement_html(
            automotive_refinement_html(
                instruction_codes=(
                    refinement_contract.instruction.replace(
                        ". ",
                        ".\n",
                        1,
                    ),
                ),
            )
        ),
        "expected one rendered copy block for the single-line focused instruction",
    )
    cases += 1

    expect_rejected(
        "prefixed focused instruction",
        lambda: verify_refinement_html(
            automotive_refinement_html(
                instruction_codes=(f"- {refinement_contract.instruction}",),
            )
        ),
        "expected one rendered copy block for the single-line focused instruction",
    )
    cases += 1

    expect_rejected(
        "misordered refinement blocks",
        lambda: verify_refinement_html(
            automotive_refinement_html(
                instruction_item=4,
                retest_item=3,
            )
        ),
        "must appear as observe prompt",
    )
    cases += 1

    expect_rejected(
        "misplaced focused instruction list item",
        lambda: verify_refinement_html(
            automotive_refinement_html(instruction_item=2)
        ),
        "wrong ordered-list items",
    )
    cases += 1

    expect_rejected(
        "refinement blocks outside exercise",
        lambda: verify_refinement_html(
            automotive_refinement_html(section="Exercise 99 - Other")
        ),
        "outside",
    )
    cases += 1

    expect_rejected(
        "re-test prompt after follow-up branches",
        lambda: verify_refinement_html(
            automotive_refinement_html(retest_before_followups=False)
        ),
        "must immediately follow",
    )
    cases += 1

    expect_rejected(
        "HQ Yes branch before re-test prompt",
        lambda: verify_refinement_html(
            automotive_refinement_html(hq_yes_before_retest=True)
        ),
        "must appear before follow-up branch",
    )
    cases += 1

    expect_rejected(
        "save directions in Automotive step 3",
        lambda: verify_refinement_html(
            automotive_refinement_html(intro_item=3)
        ),
        "must immediately follow",
    )
    cases += 1

    zh_tw_relative = (
        "electronics-manufacturing/copilot-01-policy-agent/zh-tw/index.html"
    )
    zh_tw_contract = expected_refinement_copy_blocks(zh_tw_relative)
    require(zh_tw_contract is not None, "zh-TW refinement fixture is missing")
    wrong_language_html = (
        f"<h2>{escape(zh_tw_contract.section)}</h2>"
        f"<h3>{escape(zh_tw_contract.observe_subsection)}</h3>"
        f"{rendered_pre(zh_tw_contract.prompt)}"
        f"<h3>{escape(zh_tw_contract.refinement_subsection)}</h3>"
        f"<p>{escape(zh_tw_contract.instruction_leadin)}</p>"
        f"{rendered_pre(REFINEMENT_COPY_BLOCKS[('electronics-manufacturing', 'en')].instruction)}"
        f"<p>{escape(zh_tw_contract.retest_introduction)}</p>"
        f"{rendered_pre(zh_tw_contract.prompt)}"
    )
    expect_rejected(
        "wrong localized focused instruction",
        lambda: verify_refinement_html(wrong_language_html, zh_tw_relative),
        "expected one rendered copy block for the single-line focused instruction",
    )
    cases += 1

    retail_relative = "retail/copilot-01-policy-agent/en/index.html"
    retail_contract = expected_refinement_copy_blocks(retail_relative)
    require(retail_contract is not None, "Retail refinement fixture is missing")

    def retail_refinement_html(
        *,
        prompt_before_intro: bool = False,
        h1_before_retest: bool = False,
        wrong_block_before_instruction: bool = False,
    ) -> str:
        retest = rendered_pre(retail_contract.prompt)
        intro = f"<p>{escape(retail_contract.retest_introduction)}</p>"
        if prompt_before_intro:
            retest_section = f"{retest}{intro}"
        else:
            retest_section = f"{intro}{'<h1>Other</h1>' if h1_before_retest else ''}{retest}"
        return (
            f"<h2>{escape(retail_contract.section)}</h2>"
            f"<h3>{escape(retail_contract.observe_subsection)}</h3>"
            f"{rendered_pre(retail_contract.prompt)}"
            f"<h3>{escape(retail_contract.refinement_subsection)}</h3>"
            f"<p>{escape(retail_contract.instruction_leadin)}</p>"
            f"{rendered_pre('Wrong payload before instruction.') if wrong_block_before_instruction else ''}"
            f"{rendered_pre(retail_contract.instruction)}"
            f"{retest_section}"
        )

    verify_refinement_html(retail_refinement_html(), retail_relative)
    expect_rejected(
        "Retail re-test prompt before save directions",
        lambda: verify_refinement_html(
            retail_refinement_html(prompt_before_intro=True),
            retail_relative,
        ),
        "must immediately follow",
    )
    cases += 1
    expect_rejected(
        "Retail re-test prompt after new H1",
        lambda: verify_refinement_html(
            retail_refinement_html(h1_before_retest=True),
            retail_relative,
        ),
        "outside",
    )
    cases += 1
    expect_rejected(
        "wrong copy block after Retail paste directions",
        lambda: verify_refinement_html(
            retail_refinement_html(wrong_block_before_instruction=True),
            retail_relative,
        ),
        "must immediately follow the last-item/Enter/paste directions",
    )
    cases += 1

    br_parser = PageParser()
    br_payload = (
        refinement_contract.instruction[:35]
        + "<br>"
        + refinement_contract.instruction[35:]
    )
    expect_rejected(
        "line break markup in focused instruction",
        lambda: br_parser.feed(
            '<div class="language-text"><pre><code>'
            f"{br_payload}</code></pre></div>"
        ),
        "line-break markup inside copyable code",
    )
    cases += 1

    for label, attributes in (
        ("block span", ' style="display:block"'),
        ("hidden span", " hidden"),
    ):
        markup_parser = PageParser()
        expect_rejected(
            label + " inside focused instruction",
            lambda parser=markup_parser, attributes=attributes: parser.feed(
                '<div class="language-text"><pre><code>'
                f"before<span{attributes}>middle</span>after"
                "</code></pre></div>"
            ),
            "non-text markup inside copyable code",
        )
        cases += 1

    def reject_nested_copy_code() -> None:
        parser = PageParser()
        parser.feed(
            "<ol><li><div class=\"language-text\"><pre><code>"
            "Wrong prefix: <code>nested</code></code></pre></div></li></ol>"
        )

    expect_rejected(
        "nested copy code elements",
        reject_nested_copy_code,
        "nested <code> elements",
    )
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "assets/site.js",
        "function enhanceFileDownloadLinks(win, doc)",
        "function brokenFileDownloadLinks()",
    )
    expect_rejected(
        "missing enhancer source function",
        lambda: verify_source(docs_dir),
        "missing file-download enhancer function",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "assets/site.js",
        "csv|docx?|pdf|pptx?",
        "csv|docx?|pptx?",
    )
    expect_rejected(
        "missing PDF extension",
        lambda: verify_source(docs_dir),
        "DOWNLOAD_FILE_EXT_RE does not match .pdf",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / "index.html",
        f'  <script defer src="{BASE_URL}/assets/site.js?v=fixture"></script>\n',
        "",
    )
    expect_rejected(
        "missing rendered site script",
        lambda: verify_site(docs_dir, site_dir),
        "missing or duplicate /PL-7008/assets/site.js script",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    first_download = sorted(DOWNLOADABLE_STATIC_FILES)[0]
    link = (
        f'      <a href="{BASE_URL}/{first_download}">'
        f"Download {Path(first_download).name}</a>"
    )
    replace_in_file(
        site_dir / "index.html",
        link,
        f'    </div>\n{link}\n    <div class="markdown-body">',
    )
    expect_rejected(
        "download outside markdown body",
        lambda: verify_site(docs_dir, site_dir),
        "download target is outside .markdown-body",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    alias = docs_dir / "source-symlink.md"
    write_fixture_file(alias, "alias\n")
    expect_rejected(
        "source symlink",
        lambda: verify_source(docs_dir),
        "symlink file is not allowed",
        patch_path=alias,
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    alias = site_dir / "output-symlink.html"
    write_fixture_file(alias, "alias\n")
    expect_rejected(
        "output symlink",
        lambda: verify_site(docs_dir, site_dir),
        "symlink file is not allowed",
        patch_path=alias,
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    write_fixture_file(site_dir / "teaching-guide/index.html", "<html></html>\n")
    expect_rejected(
        "trainer output leak",
        lambda: verify_site(docs_dir, site_dir),
        "trainer-only output",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    write_fixture_file(site_dir / "unexpected.txt", "unexpected\n")
    expect_rejected(
        "unexpected output",
        lambda: verify_site(docs_dir, site_dir),
        "unexpected=unexpected.txt",
    )
    temporary.cleanup()
    cases += 1

    def html_case(old: str, new: str, expected: str, label: str) -> None:
        nonlocal cases
        temporary, docs_dir, site_dir = fixture()
        replace_in_file(site_dir / "index.html", old, new)
        expect_rejected(label, lambda: verify_site(docs_dir, site_dir), expected)
        temporary.cleanup()
        cases += 1

    html_case('href="/PL-7008/">Home</a>', 'href="/PL-7008/retail/index.md">Home</a>', "unreplaced Markdown link", "Markdown link")
    html_case('href="/PL-7008/">Home</a>', 'href="/retail/">Home</a>', "missing /PL-7008 baseurl", "relative baseurl")
    html_case(
        'href="/PL-7008/">Home</a>',
        'href="https://moneyyu.github.io/retail/">Home</a>',
        "missing /PL-7008 baseurl",
        "absolute baseurl",
    )
    html_case('href="/PL-7008/">Home</a>', 'href="/PL-7008/not-found/">Home</a>', "target does not exist", "broken route")
    html_case(
        'href="/PL-7008/">Home</a>',
        'href="/PL-7008/retail/assets/en/Missing%20File.pdf">Home</a>',
        "target does not exist",
        "broken encoded download",
    )
    html_case('href="/PL-7008/">Home</a>', 'href="/PL-7008/#missing">Home</a>', "missing fragment target", "fragment")
    html_case(
        '<link rel="canonical" href="https://moneyyu.github.io/PL-7008/">',
        '<link rel="canonical" href="https://moneyyu.github.io/retail/">',
        "missing /PL-7008 baseurl",
        "canonical baseurl",
    )
    html_case(
        "</head>",
        '<meta http-equiv="refresh" content="0; url=/PL-7008/teaching-guide/">\n</head>',
        "link to trainer document",
        "meta refresh",
    )
    html_case(
        'href="/PL-7008/">Home</a>',
        'href="https://moneyyu%2egithub%2eio/PL-7008/">Home</a>',
        "percent-encoded URL authority is ambiguous",
        "encoded hostname",
    )
    html_case(
        "</head>",
        '<meta http-equiv="refresh" content="0; url=/PL-7008/; url=/PL-7008/retail/">\n</head>',
        "ambiguous meta refresh content",
        "ambiguous meta refresh",
    )
    html_case(
        'href="/PL-7008/">Home</a>',
        'href="https://moneyyu。github。io/PL-7008/">Home</a>',
        "non-ASCII URL authority is ambiguous",
        "Unicode hostname dot",
    )

    temporary, docs_dir, site_dir = fixture()
    page = site_dir / "index.html"
    source = page.read_text(encoding="utf-8")
    source = source.replace("<body>", "<body>\n  <template/>", 1)
    page.write_text(source, encoding="utf-8")
    expect_rejected(
        "self-closing template",
        lambda: verify_site(docs_dir, site_dir),
        "self-closing inert <template> syntax is browser-ambiguous",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    page = site_dir / "index.html"
    replace_in_file(page, "<body>\n", "<body>\n  <template>\n")
    replace_in_file(page, "</body>", "  </template>\n</body>")
    expect_rejected(
        "inert layout shell",
        lambda: verify_site(docs_dir, site_dir),
        "missing active <header",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    page = site_dir / "index.html"
    source = page.read_text(encoding="utf-8")
    source = source.replace('id="fixture"', 'id="fixture&amp;amp;b"', 1)
    source = source.replace(
        'href="/PL-7008/">Home</a>',
        'href="/PL-7008/#fixture&amp;b">Home</a>',
        1,
    )
    page.write_text(source, encoding="utf-8")
    expect_rejected(
        "single entity decode",
        lambda: verify_site(docs_dir, site_dir),
        "missing fragment target",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    page = site_dir / "index.html"
    source = page.read_text(encoding="utf-8")
    source = source.replace('id="fixture"', 'id="fixture\\path"', 1)
    source = source.replace(
        'href="/PL-7008/">Home</a>',
        'href="/PL-7008/#fixture%5Cpath">Home</a>',
        1,
    )
    page.write_text(source, encoding="utf-8")
    verify_site(docs_dir, site_dir)
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    (site_dir / "retail/index.html").unlink()
    expect_rejected(
        "missing HTML",
        lambda: verify_site(docs_dir, site_dir),
        "missing=retail/index.html",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "_config.yml",
        "  - teaching-guide.md\n",
        "  - teaching-guide.md\xa0# still part of the scalar\n",
    )
    expect_rejected(
        "Unicode YAML whitespace",
        lambda: verify_source(docs_dir),
        "only ASCII space and CR/LF newlines are supported",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "_config.yml",
        "  - teaching-guide.md\n  - teaching-guide.zh-TW.md",
        "  - teaching-guide.md\f  - teaching-guide.zh-TW.md",
    )
    expect_rejected(
        "form-feed YAML separator",
        lambda: verify_source(docs_dir),
        "only ASCII space and CR/LF newlines are supported",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    config_path = docs_dir / "_config.yml"
    config_bytes = config_path.read_bytes()
    old = (
        b"  - teaching-guide.md\r\n  - teaching-guide.zh-TW.md"
        if b"\r\n" in config_bytes
        else b"  - teaching-guide.md\n  - teaching-guide.zh-TW.md"
    )
    new = b"  - teaching-guide.md\r  - teaching-guide.zh-TW.md"
    require(old in config_bytes, "bare-CR fixture config prefix is missing")
    config_path.write_bytes(config_bytes.replace(old, new, 1))
    expect_rejected(
        "bare CR YAML separator",
        lambda: verify_source(docs_dir),
        "bare carriage returns are not supported",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    (site_dir / "feed.xml").unlink()
    expect_rejected(
        "missing generated feed",
        lambda: verify_site(docs_dir, site_dir),
        "missing=feed.xml",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    write_fixture_file(site_dir / "assets/site.css", "corrupt\n")
    expect_rejected(
        "static hash mismatch",
        lambda: verify_site(docs_dir, site_dir),
        "static SHA-256 mismatch: assets/site.css",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    write_fixture_file(site_dir / "assets/site.js", "corrupt\n")
    expect_rejected(
        "site script hash mismatch",
        lambda: verify_site(docs_dir, site_dir),
        "static SHA-256 mismatch: assets/site.js",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(site_dir / "index.html", 'class="site-header"', 'class="broken-header"')
    expect_rejected(
        "missing layout shell",
        lambda: verify_site(docs_dir, site_dir),
        "missing active <header",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / "index.html",
        '<link rel="icon" href="/PL-7008/assets/favicon.svg" type="image/svg+xml">',
        "",
    )
    expect_rejected(
        "missing favicon link",
        lambda: verify_site(docs_dir, site_dir),
        "missing icon link",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        site_dir / "index.html",
        '<link rel="stylesheet" href="/PL-7008/assets/site.css?v=20261210-1">',
        '<link rel="stylesheet" href="/PL-7008/assets/missing.css?v=20261210-1">',
    )
    expect_rejected(
        "missing site stylesheet",
        lambda: verify_site(docs_dir, site_dir),
        "missing /PL-7008/assets/site.css?v=20261210-1",
    )
    temporary.cleanup()
    cases += 1

    html_case(
        '<script defer src="/PL-7008/assets/site.js?v=fixture"></script>\n',
        "",
        "missing or duplicate /PL-7008/assets/site.js script",
        "missing site script",
    )
    html_case(
        '<script defer src="/PL-7008/assets/site.js?v=fixture">',
        '<script defer type="application/json" src="/PL-7008/assets/site.js?v=fixture">',
        "must be an executable deferred classic script",
        "JSON site script",
    )
    html_case(
        '<script defer src="/PL-7008/assets/site.js?v=fixture">',
        '<script defer nomodule src="/PL-7008/assets/site.js?v=fixture">',
        "must be an executable deferred classic script",
        "nomodule site script",
    )
    html_case(
        '<script defer src="/PL-7008/assets/site.js?v=fixture">',
        '<script src="/PL-7008/assets/site.js?v=fixture">',
        "must be an executable deferred classic script",
        "non-deferred site script",
    )
    html_case(
        '<script id="theme-init"></script>\n  <link rel="stylesheet" href="/PL-7008/assets/site.css?v=20261210-1">',
        '<link rel="stylesheet" href="/PL-7008/assets/site.css?v=20261210-1">\n  <script id="theme-init"></script>',
        "missing active <script id=\"theme-init\"> before assets/site.css",
        "late theme bootstrap",
    )
    html_case(
        '<script id="theme-init"></script>\n',
        "",
        "missing active <script id=\"theme-init\"> before assets/site.css",
        "missing theme bootstrap",
    )
    html_case(
        '<button id="theme-toggle" type="button">Auto</button>',
        "",
        "missing one enabled #theme-toggle inside the active site header",
        "missing theme toggle",
    )
    html_case(
        '<button id="theme-toggle" type="button">Auto</button>',
        '<button id="theme-toggle" type="button" disabled>Auto</button>',
        "missing one enabled #theme-toggle inside the active site header",
        "disabled theme toggle",
    )
    html_case(
        '  <header class="site-header"><a href="/PL-7008/">Home</a><button id="theme-toggle" type="button">Auto</button></header>',
        '  <header class="site-header"><a href="/PL-7008/">Home</a></header>\n  <button id="theme-toggle" type="button">Auto</button>',
        "missing one enabled #theme-toggle inside the active site header",
        "theme toggle outside header",
    )
    html_case(
        '<button id="theme-toggle" type="button">Auto</button>',
        '<template><button id="theme-toggle" type="button">Auto</button></template>',
        "missing one enabled #theme-toggle inside the active site header",
        "inert theme toggle",
    )

    temporary, docs_dir, site_dir = fixture()
    write_fixture_file(
        docs_dir / "_config.yml",
        (docs_dir / "_config.yml").read_text(encoding="utf-8").replace(
            "  - teaching-guide.md\n",
            "  - teaching-guide.md\n  - teaching-guide.md\n",
            1,
        ),
    )
    expect_rejected(
        "duplicate exclude config",
        lambda: verify_source(docs_dir),
        "duplicate exclude entry",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "_config.yml",
        "  - teaching-guide.md\n",
        "    - teaching-guide.md\n",
    )
    expect_rejected(
        "misindented exclude config",
        lambda: verify_source(docs_dir),
        "two-space indentation",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "_config.yml",
        "header_pages: []\n",
        "include:\n  - teaching-guide.md\nheader_pages: []\n",
    )
    expect_rejected(
        "unsupported include config",
        lambda: verify_source(docs_dir),
        "unsupported _config.yml key include",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    with (docs_dir / "_config.yml").open("a", encoding="utf-8") as stream:
        stream.write("---\n")
    expect_rejected(
        "multiple YAML documents",
        lambda: verify_source(docs_dir),
        "multiple YAML documents are not supported",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    replace_in_file(
        docs_dir / "_layouts/default.html",
        "<body>",
        '<body>{% include_relative "../teaching-guide.md" %}',
    )
    expect_rejected(
        "trainer include",
        lambda: verify_source(docs_dir),
        "publishable source references trainer document",
    )
    temporary.cleanup()
    cases += 1

    temporary, docs_dir, site_dir = fixture()
    with (docs_dir / "assets/site.js").open("a", encoding="utf-8") as stream:
        stream.write('window.location.assign("/PL-7008/teaching-guide/");\n')
    expect_rejected(
        "trainer route in site script",
        lambda: verify_source(docs_dir),
        "publishable source references trainer document",
    )
    temporary.cleanup()
    cases += 1

    print(f"PASS: {cases} fail-closed negative fixtures")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs-dir", type=Path, default=Path("docs"))
    parser.add_argument("--site-dir", type=Path, default=Path("_site"))
    parser.add_argument("--check-source-only", action="store_true")
    parser.add_argument(
        "--stage-dir",
        type=Path,
        help="copy only verified publishable inputs into a new Jekyll source directory",
    )
    parser.add_argument("--self-test", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        modes = sum((args.self_test, args.check_source_only, args.stage_dir is not None))
        if modes > 1:
            raise VerificationError(
                "--self-test, --check-source-only, and --stage-dir are mutually exclusive"
            )
        if args.self_test:
            self_test()
            return 0
        if args.check_source_only:
            verify_source(args.docs_dir)
            print(
                f"PASS: docs source - {len(EXPECTED_MARKDOWN_FILES)} publishable pages, "
                f"{len(TRAINER_DOCS)} excluded trainer docs, {len(EXPECTED_STATIC_FILES)} static files",
                flush=True,
            )
            return 0
        if args.stage_dir is not None:
            stage_source(args.docs_dir, args.stage_dir)
            print(
                f"PASS: staged Pages source - {len(PUBLISHABLE_SOURCE_FILES)} publishable files, "
                "trainer documents unavailable to Jekyll",
                flush=True,
            )
            return 0
        verify_site(args.docs_dir, args.site_dir)
        print(
            f"PASS: _site - {len(EXPECTED_HTML_FILES)} HTML pages, "
            f"{len(EXPECTED_STATIC_FILES)} verified static files, "
            f"{len(GENERATED_OUTPUT_FILES)} allowlisted generated theme/plugin files",
            flush=True,
        )
        return 0
    except (OSError, UnicodeError, VerificationError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
