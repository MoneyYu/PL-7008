# /// script
# requires-python = "==3.12.13"
# dependencies = ["PyYAML==6.0.2"]
# ///
"""Validate the PL-7008 lab site in GitHub and simulated Jekyll layouts."""

import argparse
import fnmatch
import os
import posixpath
import re
import runpy
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from html import unescape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit

import yaml

sys.dont_write_bytecode = True
from generate_pl7008_assets import (
    ASSET_FAILURES,
    AUTOMOTIVE_EXECUTION_FILE,
    AUTOMOTIVE_FAQ_FILE,
    AUTOMOTIVE_LEAVE_FILE,
    AUTOMOTIVE_PLAYBOOK_FILE,
    AUTOMOTIVE_SKILL_FILE,
    BUILDERS,
    BU_DIRECTORIES,
    CATALOG_SLUG,
    ELECTRONICS_EXECUTION_FILE,
    ELECTRONICS_FAQ_FILE,
    ELECTRONICS_LEAVE_FILE,
    ELECTRONICS_PLAYBOOK_FILE,
    ELECTRONICS_SKILL_FILE,
    ELECTRONICS_SKILL_NAME,
    EQUIPMENT_SLUG,
    IMPLEMENTED_BUS,
    LOCALES,
    PACKAGE_INDEX,
    ROOT,
    SKILL_FILE,
    SKILL_NAME,
    TRACKER_SLUG,
    equipment_asset,
    electronics_skill,
    normalize_lf,
    retail_assets,
    validate_automotive_skill,
    validate_skill_zip,
)
from verify_pages_site import (
    DATAVERSE_IMPORT_MARKDOWN_TABLES,
    SITE_CSS_VERSION,
    VerificationError as PagesVerificationError,
    verify_dataverse_import_source,
)

DOCS = ROOT / "docs"
LANGUAGES = dict(zip(LOCALES, ("en", "zh-Hant", "zh-Hans"), strict=True))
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
TRAINER_DOCS = {
    "teaching-guide.md", "teaching-guide.zh-TW.md",
    "demo-environment.md", "demo-environment.zh-TW.md",
}
RETAIL_SHARED_DOWNLOADS = {
    "Employee-Leave-and-Benefits-Guide.pdf": (
        "standard-02-manage-topics",
        "copilot-01-policy-agent",
    ),
    "Mega-Sale-FAQ.docx": (
        CATALOG_SLUG,
        "copilot-02-knowledge-tools-skills",
    ),
    "Mega-Sale-Playbook.pdf": (
        CATALOG_SLUG,
        "copilot-02-knowledge-tools-skills",
    ),
    "Store-Execution-Guide.docx": (
        CATALOG_SLUG,
        "copilot-02-knowledge-tools-skills",
    ),
}
OPPOSITE_TERMS = {
    "zh-Hans": {"稽核": "审核", "發布": "发布", "發佈": "发布", "範本": "模板"},
    "zh-Hant": {"审核": "稽核", "发布": "發布", "模板": "範本"},
}
ANTI_BOILERPLATE = re.compile(
    r"(?i)(?:example\.invalid|fictional training contact only|training report only|"
    r"fictional training data|for training only|fictitious|虛構的|虚构的|"
    r"僅供虛構訓練|仅限虚构培训|僅供訓練使用|仅供培训使用|"
    r"虛構內容|虚构内容|虛構訓練資料|虚构培训数据)"
)
SHAREPOINT_CONNECTOR = re.compile(
    r"(?i)(?:sharepoint\.com|connectors\s*>\s*sharepoint|sharepoint\s*>\s*get items)"
)
SHAREPOINT_RESOURCE = re.compile(
    r"(?i)(?:sharepoint[^\n.!?]*(?:site|list|connection|connector|website)|"
    r"sharepoint[^\n。！？]*(?:站台|站點|網站|清單|列表|連線|连接|连接器))"
)
NEGATED = re.compile(
    r"(?i)\b(?:no|not|without|do not|never)\b|零|不使用|不需要|不需|無需|不要"
)
COPILOT_INVENTORY_TOOLS = {
    "retail": "Get store equipment inventory",
    "electronics": "Get plant fixture inventory",
    "automotive": "Get plant tooling inventory",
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
    ("electronics", "standard-01-create-agents"): (
        "https://www.nist.gov/mep/iso-and-quality-management",
        "NIST ISO and quality management",
        "Official NIST public overview of ISO quality management. It contains no Tailwind Traders plant policy.",
    ),
    ("electronics", "copilot-01-policy-agent"): (
        "https://www.ilo.org/topics-and-sectors/working-time-and-work-organization",
        "ILO working time and work organization",
        "Official ILO public guidance for general working-time context; it is not Tailwind Traders policy.",
    ),
    ("automotive", "standard-01-create-agents"): (
        "https://www.aiag.org/quality/iatf-16949-2016",
        "AIAG IATF 16949 public overview",
        "Official public IATF 16949 overview; not Tailwind Traders operating policy.",
    ),
    ("automotive", "copilot-01-policy-agent"): (
        "https://www.ilo.org/topics-and-sectors/working-time-and-work-organization",
        "ILO working time and work organization",
        "Official public labor context; not Tailwind Traders policy.",
    ),
}
LAB05_PROMPT_HEADINGS = re.compile(
    r"(?im)^###\s+(?:"
    r"(?:Scenario\s+[A-E])|"
    r"(?:P(?:rompt)?\s*(?:S)?[1-5])|"
    r"(?:S[1-5])|"
    r"(?:[1-5]\s+-)"
    r")(?=\s|$)"
)
URL_TOKEN = re.compile(r"(?i)(?:https?:)?//[^\s<>()\[\]]+")
KEY = re.compile(r"([a-zA-Z_][\w-]*):(?:[ \t]+(.*)|$)")
FENCE = re.compile(r"^(?P<indent> *)(?P<marker>`{3,}|~{3,})(?P<info>.*)$")
QUOTE = re.compile(r"^ {0,3}>[ \t]?")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
RAW_ANCHOR = re.compile(r"<a(?=\s|>)[^>]*\s+href\s*=", re.I)
LINK_LABEL = r"\[(?P<label>(?:\\.|[^\[\]\\\n]|\[[^\[\]\n]*\])*)\]"
LINK_DEST = r'(?:<(?P<angle>[^<>\n]*)>|(?P<bare>(?:\\.|[^\s()\\]|\((?:\\.|[^()\\])*\))+))'
LINK_TITLE = r"""(?:[ \t]+(?:"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\((?:\\.|[^)\\\n])*\)))?"""
INLINE_LINK = re.compile(
    r"(?<!\\)(?P<image>!)?" + LINK_LABEL + r"\([ \t\n]*" + LINK_DEST + LINK_TITLE + r"[ \t\n]*\)"
)
LINK_DEFINITION = re.compile(
    r"^ {0,3}" + LINK_LABEL + r":[ \t]*" + LINK_DEST + LINK_TITLE + r"[ \t]*$", re.M
)
REFERENCE_LINK = re.compile(r"(?<!\\)(?P<image>!)?" + LINK_LABEL + r"(?:\[(?P<ref>[^\[\]\n]*)\])?")
AUTOLINK = re.compile(r"<((?:https?://|//)[^\s<>]+)>", re.I)
LIQUID_URL = re.compile(
    r"{{\s*(['\"])(?P<path>[^'\"]*)\1"
    r"(?P<localized>\s*\|\s*append:\s*lang_suffix)?"
    r"\s*\|\s*(?:relative_url|absolute_url)\s*}}"
)
ATX_HEADING = re.compile(r"(?m)^(?P<marks>#{1,6})[ \t]+(?P<title>[^\n]+?)[ \t]*#*[ \t]*$")
PUBLIC_WEBSITE_MARKER = re.compile(r"(?i)public websites?|公開網站|公开网站")
ADD_KNOWLEDGE_MARKER = re.compile(r"(?i)\+?\s*add knowledge")
TOP_LEVEL_ORDERED_ITEM = re.compile(
    r"^(?P<marker>\d+(?P<delimiter>[.)])(?P<spacing>[ \t]+))(?P<body>.*)$"
)
NESTED_LIST_ITEM = re.compile(r"^(?:[-+*]|\d+[.)])(?:[ \t]+|$)")
INLINE_MARKUP = re.compile(r"(?P<ticks>`+)(?P<body>[^`\n]*)(?P=ticks)")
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
HIDDEN_OR_INERT_HTML = re.compile(
    r"(?is)<(?:template|noscript|script|style|pre)\b[^>]*>|"
    r"<[^>]*\bhidden(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+))?(?:\s|/?>)"
)


class SiteError(ValueError):
    """A validation gate failed."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SiteError(message)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys instead of allowing last-value wins."""


def construct_unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode) -> dict[object, object]:
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=False)
        require(key not in result, f"duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node, deep=False)
    return result


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    construct_unique_mapping,
)


def yaml_mapping(text: str) -> dict[str, object]:
    try:
        loaded = yaml.load(text, Loader=UniqueKeyLoader)
    except yaml.YAMLError as error:
        raise SiteError(f"invalid YAML: {error}") from error
    require(isinstance(loaded, dict), "YAML document must be a mapping")
    require(all(isinstance(key, str) for key in loaded), "YAML mapping keys must be strings")
    return loaded


def field(fields: dict[str, object], key: str, default: str = "") -> str:
    value = fields.get(key, default)
    if value is None:
        return ""
    require(isinstance(value, (str, int, float, bool)), f"{key} must be a scalar")
    return str(value)


def sequence(fields: dict[str, object], key: str) -> list[str]:
    value = fields.get(key, [])
    require(isinstance(value, list) and all(isinstance(item, str) for item in value),
            f"{key} must be a YAML list of strings")
    return value


@dataclass(frozen=True)
class Config:
    baseurl: str
    origin: str
    excludes: set[str]


def site_config() -> Config:
    fields = yaml_mapping(read(DOCS / "_config.yml"))
    baseurl = field(fields, "baseurl")
    require(baseurl == "/PL-7008", "_config.yml baseurl must be /PL-7008")
    require(field(fields, "permalink") == "pretty", "_config.yml permalink must be pretty")
    require("jekyll-relative-links" in sequence(fields, "plugins"), "_config.yml needs jekyll-relative-links")
    exclusions = set(sequence(fields, "exclude"))
    require(TRAINER_DOCS <= exclusions, f"_config.yml trainer exclusions missing: {sorted(TRAINER_DOCS - exclusions)}")
    relative_links = fields.get("relative_links", {})
    require(isinstance(relative_links, dict), "_config.yml relative_links must be a mapping")
    require(relative_links.get("enabled") is True, "_config.yml must enable jekyll-relative-links")
    return Config(baseurl, field(fields, "url"), exclusions)


@dataclass(frozen=True)
class MarkdownLink:
    destination: str
    is_image: bool = False


@dataclass(frozen=True)
class FencedBlock:
    info: str
    body: str
    section: str
    subsection: str
    line: int = 0
    list_item: int | None = None


@dataclass(frozen=True)
class RefinementCopyContract:
    instructions_exercise: int
    exercise: int
    instructions_heading: str
    prompt: str
    instruction: str
    observe_task: str | None
    refinement_task: str | None
    observe_item: int | None
    refinement_item: int | None
    retest_item: int | None
    retest_precedes: tuple[str, ...]
    instruction_directions: tuple[str, ...]
    instruction_leadin: str
    retest_introduction: str


def instruction_directions(heading: str, locale: str) -> tuple[str, ...]:
    if locale == "zh-tw":
        return (
            f"`{heading}` 區段最後一個項目尾端",
            "按 **Enter** 建立新 bullet",
            "貼上以下單行內容，不要再加 `- `",
        )
    if locale == "zh-cn":
        return (
            f"`{heading}` 区段最后一项末尾",
            "按 **Enter** 新建 bullet",
            "贴上以下单行内容，不要再加 `- `",
        )
    return (
        f"move to the end of the last item under `{heading}`",
        "press **Enter** to create a new bullet",
        "paste this single line without adding another `- `",
    )


def instruction_leadin(heading: str, locale: str) -> str:
    if locale == "zh-tw":
        return (
            f"**Instructions**，移到 `{heading}` 區段最後一個項目尾端，按 **Enter** "
            "建立新 bullet，貼上以下單行內容，不要再加 `- `："
        )
    if locale == "zh-cn":
        return (
            f"**Instructions**，移到 `{heading}` 区段最后一项末尾，按 **Enter** "
            "新建 bullet，贴上以下单行内容，不要再加 `- `："
        )
    return (
        f"**Instructions**, move to the end of the last item under `{heading}`, "
        "press **Enter** to create a new bullet, and paste this single line "
        "without adding another `- `:"
    )


REFINEMENT_COPY_CONTRACTS = {
    ("electronics", "en"): RefinementCopyContract(
        2,
        6,
        "# HR operations",
        "Can I take annual leave from 18 to 19 October?",
        (
            "When an answer depends on Production Line versus Office/R&D and the role is not "
            "already established in the conversation, ask \"Are you Production Line or "
            "Office/R&D?\" Do not guess. For Office/R&D inside 12-21 October, ask whether the "
            "employee supports Peak Shipment Week before selecting the approver."
        ),
        "6.1",
        "6.2",
        None,
        None,
        None,
        ("1. It first asks for the role.",),
        instruction_directions("# HR operations", "en"),
        instruction_leadin("# HR operations", "en"),
        "Select **Save**, start a new Preview, and repeat the same prompt:",
    ),
    ("electronics", "zh-tw"): RefinementCopyContract(
        2,
        6,
        "# HR operations",
        "我可以在 10 月 18-19 日請 annual leave 嗎？",
        (
            "當回答取決於使用者是 Production Line 還是 Office/R&D，且對話中尚未確認時，"
            "詢問「你是 Production Line 還是 Office/R&D？」不要猜測。若使用者是 12-21 "
            "October 期間的 Office/R&D，請在決定核准者前先詢問是否支援 Peak Shipment Week。"
        ),
        "6.1",
        "6.2",
        None,
        None,
        None,
        ("1. 先問角色。",),
        instruction_directions("# HR operations", "zh-tw"),
        instruction_leadin("# HR operations", "zh-tw"),
        "選取 **Save**，開啟全新的 **Preview**，再送同一題：",
    ),
    ("electronics", "zh-cn"): RefinementCopyContract(
        2,
        6,
        "# HR operations",
        "我可以在 10 月 18-19 日请 annual leave 吗？",
        (
            "当回答取决于用户是 Production Line 还是 Office/R&D，且对话中尚未确认时，"
            "询问“你是 Production Line 还是 Office/R&D？”不要猜测。若用户是 12-21 "
            "October 期间的 Office/R&D，请在决定审批人前先询问是否支持 Peak Shipment Week。"
        ),
        "6.1",
        "6.2",
        None,
        None,
        None,
        ("1. 先问角色。",),
        instruction_directions("# HR operations", "zh-cn"),
        instruction_leadin("# HR operations", "zh-cn"),
        "选择 **Save**，打开全新的 **Preview**，再次发送同一题：",
    ),
    ("retail", "en"): RefinementCopyContract(
        1,
        5,
        "# Conversation",
        "Can I take annual leave next week?",
        (
            "When an answer depends on Store staff or Head office and that fact is not already "
            "known, ask exactly: \"Do you work in a store or at head office?\" Do not infer it."
        ),
        "5.1",
        "5.2",
        None,
        None,
        None,
        ("After replying `Store staff`",),
        instruction_directions("# Conversation", "en"),
        instruction_leadin("# Conversation", "en"),
        "Select **Save**, open a new Preview conversation, and repeat the prompt:",
    ),
    ("retail", "zh-tw"): RefinementCopyContract(
        1,
        5,
        "# Conversation",
        "Can I take annual leave next week?",
        (
            "When an answer depends on Store staff or Head office and that fact is not already "
            "known, ask exactly: \"Do you work in a store or at head office?\" Do not infer it."
        ),
        None,
        None,
        None,
        None,
        None,
        ("送出後再回答 `Store staff`",),
        instruction_directions("# Conversation", "zh-tw"),
        instruction_leadin("# Conversation", "zh-tw"),
        "選取 **Save**，開啟全新的 Preview，再送同一 prompt：",
    ),
    ("retail", "zh-cn"): RefinementCopyContract(
        1,
        5,
        "# Conversation",
        "Can I take annual leave next week?",
        (
            "When an answer depends on Store staff or Head office and that fact is not already "
            "known, ask exactly: \"Do you work in a store or at head office?\" Do not infer it."
        ),
        None,
        None,
        None,
        None,
        None,
        ("发送后再回答 `Store staff`",),
        instruction_directions("# Conversation", "zh-cn"),
        instruction_leadin("# Conversation", "zh-cn"),
        "选择 **Save**，新建 Preview，再次发送同一 prompt：",
    ),
    ("automotive", "en"): RefinementCopyContract(
        1,
        4,
        "# HR conversation",
        "Can I take annual leave on March 19-20?",
        (
            "For a planned annual or personal leave question in March 12-21, reuse the supplied "
            "leave type and dates. Ask for the missing role first: \"Are you Shop Floor or "
            "HQ / Vehicle Engineering?\" For HQ / Vehicle Engineering, ask about Launch Ramp "
            "support only when that fact is not stated. Treat only an explicit No as not "
            "supporting Launch Ramp."
        ),
        None,
        None,
        1,
        3,
        4,
        (
            "- answer `Shop Floor`;",
            "- answer `HQ / Vehicle Engineering`, then `Yes`;",
            "- answer `HQ / Vehicle Engineering`, then `No`.",
        ),
        instruction_directions("# HR conversation", "en"),
        instruction_leadin("# HR conversation", "en"),
        "4. Save, start three fresh Preview sessions, and send the fixed prompt in each:",
    ),
    ("automotive", "zh-tw"): RefinementCopyContract(
        1,
        4,
        "# HR conversation",
        "Can I take annual leave on March 19-20?",
        (
            "For a planned annual or personal leave question in March 12-21, reuse the supplied "
            "leave type and dates. Ask for the missing role first: \"Are you Shop Floor or "
            "HQ / Vehicle Engineering?\" For HQ / Vehicle Engineering, ask about Launch Ramp "
            "support only when that fact is not stated. Treat only an explicit No as not "
            "supporting Launch Ramp."
        ),
        None,
        None,
        1,
        3,
        4,
        (
            "- 回答 `Shop Floor`；",
            "- 回答 `HQ / Vehicle Engineering`，再回答 `Yes`；",
            "- 回答 `HQ / Vehicle Engineering`，再回答 `No`。",
        ),
        instruction_directions("# HR conversation", "zh-tw"),
        instruction_leadin("# HR conversation", "zh-tw"),
        "4. 選取 **Save**，開啟三個全新的 Preview session，各自送出：",
    ),
    ("automotive", "zh-cn"): RefinementCopyContract(
        1,
        4,
        "# HR conversation",
        "Can I take annual leave on March 19-20?",
        (
            "For a planned annual or personal leave question in March 12-21, reuse the supplied "
            "leave type and dates. Ask for the missing role first: \"Are you Shop Floor or "
            "HQ / Vehicle Engineering?\" For HQ / Vehicle Engineering, ask about Launch Ramp "
            "support only when that fact is not stated. Treat only an explicit No as not "
            "supporting Launch Ramp."
        ),
        None,
        None,
        1,
        3,
        4,
        (
            "- 回答 `Shop Floor`；",
            "- 回答 `HQ / Vehicle Engineering`，再回答 `Yes`；",
            "- 回答 `HQ / Vehicle Engineering`，再回答 `No`。",
        ),
        instruction_directions("# HR conversation", "zh-cn"),
        instruction_leadin("# HR conversation", "zh-cn"),
        "4. 选择 **Save**，打开三个全新的 Preview session，各自发送：",
    ),
}


@dataclass(frozen=True)
class Page:
    language: str
    layout: str
    redirect: str
    links: tuple[MarkdownLink, ...]
    blocks: tuple[str, ...]
    fenced_blocks: tuple[FencedBlock, ...] = ()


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


def split_fences(body: str) -> tuple[str, tuple[str, ...], tuple[FencedBlock, ...]]:
    prose: list[str] = []
    blocks: list[str] = []
    fenced_blocks: list[FencedBlock] = []
    block: list[str] | None = None
    marker = ""
    indent = 0
    depth = 0
    opened = 0
    info = ""
    block_list_item: int | None = None
    section = ""
    subsection = ""
    list_item: int | None = None
    in_html_comment = False
    for number, line in enumerate(normalize_lf(body).splitlines(keepends=True), 1):
        content = line
        level = 0
        while (block is None or level < depth) and (quote := QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        structural_content = content
        if block is None:
            structural_content, in_html_comment = structural_markdown(
                content, in_html_comment,
            )
        fence = FENCE.fullmatch(structural_content.rstrip("\n"))
        if block is None:
            heading = re.fullmatch(
                r"(#{1,6})[ \t]+(.+?)[ \t]*",
                structural_content.rstrip("\n"),
            )
            if level == 0 and heading:
                heading_level = len(heading[1])
                heading_text = heading[2].strip()
                if heading_level == 1:
                    section, subsection, list_item = "", "", None
                elif heading_level == 2:
                    section, subsection = heading_text, ""
                    list_item = None
                elif heading_level == 3:
                    subsection = heading_text
                    list_item = None
            ordered_item = re.fullmatch(
                r"(\d+)[.)][ \t]+.*",
                structural_content.rstrip("\n"),
            )
            if level == 0 and ordered_item:
                list_item = int(ordered_item[1])
            if fence and not (fence["marker"].startswith("`") and "`" in fence["info"]):
                marker, indent, depth, opened = fence["marker"], len(fence["indent"]), level, number
                info = fence["info"].strip()
                block_list_item = list_item if indent >= 3 else None
                block = []
                prose.append("\n")
            else:
                prose.append(line)
        elif (
            level == depth and fence and fence["marker"].startswith(marker) and not fence["info"].strip()
            and len(fence["indent"]) <= indent + 3
        ):
            text = "".join(block)
            blocks.append(text)
            fenced_blocks.append(
                FencedBlock(info, text, section, subsection, opened, block_list_item)
            )
            block = None
            block_list_item = None
        else:
            offset = min(indent, len(content) - len(content.lstrip(" ")))
            block.append(content[offset:])
    require(block is None, f"unclosed {marker} code fence at body line {opened}")
    return "".join(prose), tuple(blocks), tuple(fenced_blocks)


def mask_comments_outside_fences(text: str) -> str:
    lines = normalize_lf(text).splitlines(keepends=True)
    masked: list[str] = []
    marker = ""
    indent = 0
    depth = 0
    in_comment = False
    for line in lines:
        content = line
        level = 0
        while (not marker or level < depth) and (quote := QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = FENCE.fullmatch(content.rstrip("\n"))
        if marker:
            masked.append(line)
            if (
                level == depth
                and fence
                and fence["marker"].startswith(marker)
                and not fence["info"].strip()
                and len(fence["indent"]) <= indent + 3
            ):
                marker = ""
            continue
        if not in_comment and fence and not (
            fence["marker"].startswith("`") and "`" in fence["info"]
        ):
            marker, indent, depth = fence["marker"], len(fence["indent"]), level
            masked.append(line)
            continue

        chars = list(line)
        position = 0
        while position < len(line):
            if in_comment:
                end = line.find("-->", position)
                stop = len(line) if end < 0 else end + 3
                for index in range(position, stop):
                    if chars[index] not in "\r\n":
                        chars[index] = " "
                if end < 0:
                    position = len(line)
                else:
                    position = end + 3
                    in_comment = False
                continue
            start = line.find("<!--", position)
            if start < 0:
                break
            in_comment = True
            position = start
        masked.append("".join(chars))
    return "".join(masked)


def mask_fenced_content(text: str) -> str:
    lines = normalize_lf(text).splitlines(keepends=True)
    masked: list[str] = []
    marker = ""
    indent = 0
    depth = 0
    for line in lines:
        content = line
        level = 0
        while (not marker or level < depth) and (quote := QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = FENCE.fullmatch(content.rstrip("\n"))
        opening = not marker and fence and not (
            fence["marker"].startswith("`") and "`" in fence["info"]
        )
        closing = (
            bool(marker)
            and level == depth
            and fence
            and fence["marker"].startswith(marker)
            and not fence["info"].strip()
            and len(fence["indent"]) <= indent + 3
        )
        if opening or marker:
            masked.append("".join(
                char if char in "\r\n" else " "
                for char in line
            ))
            if opening:
                marker, indent, depth = fence["marker"], len(fence["indent"]), level
            elif closing:
                marker = ""
        else:
            masked.append(line)
    return "".join(masked)


def public_website_setup_section(text: str) -> str:
    visible = mask_fenced_content(mask_comments_outside_fences(text))
    headings = list(ATX_HEADING.finditer(visible))
    candidates: list[tuple[int, int]] = []
    for index, heading in enumerate(headings):
        level = len(heading["marks"])
        end = len(visible)
        for later in headings[index + 1:]:
            if len(later["marks"]) <= level:
                end = later.start()
                break
        section = visible[heading.end():end]
        if (
            PUBLIC_WEBSITE_MARKER.search(section)
            and ADD_KNOWLEDGE_MARKER.search(section)
        ):
            candidates.append((heading.end(), end))
    require(bool(candidates), "visible public website setup section with Public website/Add knowledge is missing")
    start, end = min(candidates, key=lambda candidate: candidate[1] - candidate[0])
    return text[start:end]


def copyable_list_text_fences(text: str) -> tuple[str, ...]:
    visible = mask_comments_outside_fences(text)
    lines = normalize_lf(visible).splitlines(keepends=True)
    payloads: list[str] = []
    in_numbered_item = False
    marker = ""
    indent = 0
    depth = 0
    index = 0
    while index < len(lines):
        raw = lines[index]
        content = raw
        level = 0
        while (not marker or level < depth) and (quote := QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = FENCE.fullmatch(content.rstrip("\n"))
        line = raw.removesuffix("\n")
        if marker:
            if (
                level == depth
                and fence
                and fence["marker"].startswith(marker)
                and not fence["info"].strip()
                and len(fence["indent"]) <= indent + 3
            ):
                marker = ""
            index += 1
            continue
        if re.match(r"^\d+[.)][ \t]+", line):
            in_numbered_item = True
        elif line and not line.startswith((" ", "\t")):
            in_numbered_item = False
        if line != "   ```text":
            if fence and not (
                fence["marker"].startswith("`") and "`" in fence["info"]
            ):
                marker, indent, depth = fence["marker"], len(fence["indent"]), level
            index += 1
            continue
        require(in_numbered_item, "```text``` copy block must be inside a numbered-list item")
        index += 1
        body: list[str] = []
        while index < len(lines) and lines[index].removesuffix("\n") != "   ```":
            code_line = lines[index].removesuffix("\n")
            require(
                code_line.startswith("   "),
                "```text``` copy block must use the exact three-space fence indentation",
            )
            body.append(code_line[3:])
            index += 1
        require(index < len(lines), "unclosed three-space ```text``` copy fence")
        payloads.append("\n".join(body))
        index += 1
    return tuple(payloads)


@dataclass(frozen=True)
class MarkdownCopyFence:
    info: str
    payload: str
    prose_before: str
    direct: bool
    copyable: bool


@dataclass
class MarkdownOrderedItem:
    content_indent: int
    direct_prose: list[str]
    visible_prose: list[str]
    copy_fences: list[MarkdownCopyFence]
    in_nested_list: bool = False
    in_indented_code: bool = False

    def direct_text(self) -> str:
        return "\n".join(self.direct_prose)

    def visible_text(self) -> str:
        return "\n".join(self.visible_prose)


@dataclass(frozen=True)
class MarkdownOrderedList:
    delimiter: str
    items: tuple[MarkdownOrderedItem, ...]


def leading_indent_width(line: str) -> int:
    return len(re.match(r"^[ \t]*", line).group().expandtabs(4))


def copy_fence_payload(lines: list[str], start: int, end: int, content_indent: int) -> str:
    body: list[str] = []
    for line in lines[start:end]:
        expanded = line.expandtabs(4)
        if leading_indent_width(expanded) >= content_indent:
            body.append(expanded[content_indent:])
        else:
            body.append(line)
    return "\n".join(body)


def markdown_ordered_lists(text: str) -> tuple[MarkdownOrderedList, ...]:
    visible = mask_comments_outside_fences(text)
    lines = normalize_lf(visible).splitlines()
    completed: list[MarkdownOrderedList] = []
    current: MarkdownOrderedList | None = None
    current_items: list[MarkdownOrderedItem] = []
    current_delimiter = ""
    index = 0
    after_blank = False
    while index < len(lines):
        raw = lines[index]
        expanded = raw.expandtabs(4)
        ordered = TOP_LEVEL_ORDERED_ITEM.fullmatch(expanded)
        if ordered:
            delimiter = ordered["delimiter"]
            if current is not None and delimiter != current_delimiter:
                completed[-1] = MarkdownOrderedList(current_delimiter, tuple(current_items))
                current = None
            if current is None:
                current_delimiter = delimiter
                current_items = []
                current = MarkdownOrderedList(current_delimiter, ())
                completed.append(current)
            lead_body = ordered["body"]
            lead_fence = FENCE.fullmatch(lead_body)
            nested_lead = bool(NESTED_LIST_ITEM.match(lead_body.lstrip()))
            lead_opens_fence = bool(
                lead_fence
                and not (
                    lead_fence["marker"].startswith("`")
                    and "`" in lead_fence["info"]
                )
            )
            item = MarkdownOrderedItem(
                len(ordered["marker"].expandtabs(4)),
                [] if nested_lead or lead_opens_fence else [lead_body],
                [] if lead_opens_fence else [lead_body],
                [],
                nested_lead,
            )
            current_items.append(item)
            after_blank = False
            if lead_opens_fence:
                marker = lead_fence["marker"]
                opening_indent = (
                    item.content_indent + len(lead_fence["indent"])
                )
                end = index + 1
                while end < len(lines):
                    closing_expanded = lines[end].expandtabs(4)
                    closing = FENCE.fullmatch(closing_expanded)
                    if (
                        closing
                        and closing["marker"].startswith(marker)
                        and not closing["info"].strip()
                        and len(closing["indent"]) <= opening_indent + 3
                    ):
                        break
                    end += 1
                require(
                    end < len(lines),
                    "unclosed fenced block inside Public website setup list item",
                )
                item.copy_fences.append(
                    MarkdownCopyFence(
                        lead_fence["info"].strip(),
                        copy_fence_payload(
                            lines,
                            index + 1,
                            end,
                            item.content_indent,
                        ),
                        "",
                        False,
                        False,
                    )
                )
                index = end + 1
                continue
            index += 1
            continue
        if current is None:
            index += 1
            continue
        item = current_items[-1]
        if not raw.strip():
            after_blank = True
            index += 1
            continue
        indent = leading_indent_width(raw)
        if indent < item.content_indent and (indent == 0 or after_blank):
            completed[-1] = MarkdownOrderedList(current_delimiter, tuple(current_items))
            current = None
            after_blank = False
            continue
        body = expanded[item.content_indent:]
        nested_marker = bool(NESTED_LIST_ITEM.match(body.lstrip()))
        if (
            item.in_nested_list
            and after_blank
            and indent == item.content_indent
            and not nested_marker
        ):
            item.in_nested_list = False
        if nested_marker:
            item.in_nested_list = True
        if item.in_indented_code:
            if not raw.strip() or indent >= item.content_indent + 4:
                after_blank = not raw.strip()
                index += 1
                continue
            item.in_indented_code = False
        if after_blank and indent >= item.content_indent + 4:
            item.in_indented_code = True
            after_blank = False
            index += 1
            continue
        fence = FENCE.fullmatch(expanded)
        if fence and not (
            fence["marker"].startswith("`") and "`" in fence["info"]
        ):
            marker = fence["marker"]
            opening_indent = len(fence["indent"])
            end = index + 1
            while end < len(lines):
                closing_expanded = lines[end].expandtabs(4)
                closing = FENCE.fullmatch(closing_expanded)
                if (
                    closing
                    and closing["marker"].startswith(marker)
                    and not closing["info"].strip()
                    and len(closing["indent"]) <= opening_indent + 3
                ):
                    break
                end += 1
            require(
                end < len(lines),
                "unclosed fenced block inside Public website setup list",
            )
            item.copy_fences.append(
                MarkdownCopyFence(
                    fence["info"].strip(),
                    copy_fence_payload(
                        lines,
                        index + 1,
                        end,
                        item.content_indent,
                    ),
                    item.visible_text(),
                    (
                        not item.in_nested_list
                        and opening_indent == item.content_indent
                    ),
                    (
                        expanded == "   ```text"
                        and not item.in_nested_list
                        and opening_indent == item.content_indent
                    ),
                )
            )
            index = end + 1
            after_blank = False
            continue
        if not item.in_nested_list:
            item.direct_prose.append(body)
        if nested_marker and item.visible_prose:
            item.visible_prose[-1] += "."
        item.visible_prose.append(body)
        if (
            not nested_marker
            and after_blank
            and item.visible_prose
            and len(item.visible_prose) > 1
        ):
            item.visible_prose[-2] += "."
        after_blank = False
        index += 1
    if current is not None:
        completed[-1] = MarkdownOrderedList(current_delimiter, tuple(current_items))
    return tuple(completed)


def inline_markdown_text(text: str) -> str:
    text = re.sub(r"(?m)^[ \t]*(?:[-+*]|\d+[.)])[ \t]+", "", text)
    text = INLINE_MARKUP.sub(lambda match: match["body"], text)
    text = re.sub(r"<(?:/)?(?:strong|em|code)>", "", text, flags=re.I)
    text = re.sub(r"[*_~]", "", text)
    return " ".join(text.split())


def prose_clauses(text: str) -> tuple[str, ...]:
    normalized = inline_markdown_text(text)
    return tuple(
        clause.strip(" :-–—")
        for clause in CLAUSE_BOUNDARY.split(normalized)
        if clause.strip(" :-–—")
    )


def has_search_all_disable_action(text: str) -> bool:
    normalized = inline_markdown_text(text)
    negated_directive = re.search(
        r"(?i)\b(?:do\s+not|don't|never)\b"
        r"[^.!?;。！？；]*[:：]\s*"
        r"(?:(?:turn|switch)\s+(?:off\s+)?(?:the\s+)?search all websites"
        r"|disable\s+(?:the\s+)?search all websites)"
        r"|(?:不要|切勿|不可|不應|不应)[^。！？；]*[:：]\s*"
        r"(?:關閉|停用|关闭|停用|禁用)\s*search all websites",
        normalized,
    )
    if negated_directive:
        return False
    clauses = prose_clauses(text)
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
        for clause in prose_clauses(text)
        for pattern in SEARCH_ALL_ENABLE_DIRECT
    )


def has_obsolete_search_all_wording(text: str) -> bool:
    return any(
        SEARCH_ALL_WEBSITES.search(clause)
        and any(pattern.search(clause) for pattern in OBSOLETE_SEARCH_ALL_WORDING)
        for clause in prose_clauses(text)
    )


def has_add_knowledge_public_website(text: str) -> bool:
    normalized = inline_markdown_text(text)
    return any(
        PUBLIC_WEBSITE_MARKER.search(normalized, match.end()) is not None
        for match in ADD_KNOWLEDGE_MARKER.finditer(normalized)
    )


def has_blockquoted_fence(text: str) -> bool:
    lines = normalize_lf(text).splitlines()
    marker = ""
    indent = 0
    for line in lines:
        content = line
        if marker:
            fence = FENCE.fullmatch(content)
            if (
                fence
                and fence["marker"].startswith(marker)
                and not fence["info"].strip()
                and len(fence["indent"]) <= indent + 3
            ):
                marker = ""
            continue
        quote_depth = 0
        while (quote := QUOTE.match(content)):
            content = content[quote.end():]
            quote_depth += 1
        fence = FENCE.fullmatch(content)
        if not fence or (
            fence["marker"].startswith("`") and "`" in fence["info"]
        ):
            if not quote_depth:
                continue
            content = content.lstrip()
            if fence:
                return True
            continue
        if quote_depth:
            return True
        marker = fence["marker"]
        indent = len(fence["indent"])
    return False


def public_website_list_with_payloads(
    text: str,
    expected: tuple[str, str, str],
) -> MarkdownOrderedList:
    matching = []
    for ordered_list in markdown_ordered_lists(text):
        payloads = [
            fence.payload
            for item in ordered_list.items
            for fence in item.copy_fences
            if fence.copyable
        ]
        if all(payloads.count(payload) == 1 for payload in expected):
            matching.append(ordered_list)
    require(
        len(matching) == 1,
        "Public website URL, Source Name, and Description must share one visible "
        "top-level ordered list",
    )
    return matching[0]


def validate_copilot_public_website_order(
    source: str,
    ordered_list: MarkdownOrderedList,
    expected_url: str,
) -> None:
    open_items = []
    url_items = []
    for index, item in enumerate(ordered_list.items):
        direct = inline_markdown_text(item.direct_text())
        if has_add_knowledge_public_website(direct):
            open_items.append(index)
        for fence in item.copy_fences:
            if (
                fence.copyable
                and fence.payload == expected_url
            ):
                url_items.append((index, fence))
    require(
        len(open_items) == 1,
        f"{source}: Add knowledge > Public websites must be in one direct setup list item",
    )
    require(
        len(url_items) == 1,
        f"{source}: the exact Public website URL copy block must occur in one setup list item",
    )
    open_index = open_items[0]
    url_index, url_fence = url_items[0]
    disable_items = [
        index
        for index, item in enumerate(ordered_list.items)
        if open_index < index < url_index
        and has_search_all_disable_action(item.direct_text())
    ]
    require(
        bool(disable_items),
        f"{source}: Search all websites must be disabled in a separate direct list item before "
        "the Public website URL",
    )
    before_url_parts = [
        item.visible_text()
        for item in ordered_list.items[open_index:url_index]
    ]
    before_url_parts.append(url_fence.prose_before)
    require(
        not has_search_all_enable_action(". ".join(before_url_parts)),
        f"{source}: Search all websites must not be enabled before the Public website URL",
    )
    require(
        not has_obsolete_search_all_wording(
            "\n".join(item.visible_text() for item in ordered_list.items)
        ),
        f"{source}: Search all websites setup contains obsolete checkbox or clear wording",
    )


def validate_public_website_copy_blocks(
    source: str,
    text: str,
    expected: tuple[str, str, str],
) -> None:
    section = public_website_setup_section(text)
    payloads = copyable_list_text_fences(section)
    labels = ("URL", "Source Name", "Description")
    for label, payload in zip(labels, expected, strict=True):
        require(payloads.count(payload) == 1, (
            f"{source}: Public website {label} is missing an exact single-line "
            f"```text``` copy block in the setup section"
        ))
    if "copilot-01-policy-agent" in source.replace("\\", "/").split("/"):
        comments_masked = mask_comments_outside_fences(section)
        hidden_or_inert = HIDDEN_OR_INERT_HTML.search(
            mask_fenced_content(comments_masked)
        )
        require(
            hidden_or_inert is None and not has_blockquoted_fence(comments_masked),
            f"{source}: Public website setup must not contain hidden, inert, "
            "or code-only HTML/blockquote samples",
        )
    ordered_list = public_website_list_with_payloads(section, expected)
    if "copilot-01-policy-agent" in source.replace("\\", "/").split("/"):
        validate_copilot_public_website_order(source, ordered_list, expected[0])


def markdown_url(match: re.Match[str]) -> str:
    destination = match["angle"] if match["angle"] is not None else match["bare"]
    return unescape(re.sub(r"""\\([!-/:-@\[-`{-~])""", r"\1", destination))


def markdown_links(prose: str) -> Iterator[MarkdownLink]:
    def reference_key(label: str) -> str:
        return " ".join(label.split()).casefold()

    definitions = {}
    for match in LINK_DEFINITION.finditer(prose):
        label = reference_key(match["label"])
        require(label not in definitions, f"duplicate Markdown link definition: {label}")
        definitions[label] = markdown_url(match)
    text = LINK_DEFINITION.sub("", prose)
    for match in INLINE_LINK.finditer(text):
        yield MarkdownLink(markdown_url(match), bool(match["image"]))
        if "[" in match["label"]:
            yield from markdown_links(match["label"])
    remaining = INLINE_LINK.sub("", text)
    for match in REFERENCE_LINK.finditer(remaining):
        label = reference_key(match["ref"] or match["label"])
        if label in definitions:
            yield MarkdownLink(definitions[label], bool(match["image"]))
    for match in AUTOLINK.finditer(remaining):
        yield MarkdownLink(unescape(match[1]))


def parse_page(source: str) -> Page:
    text = read(DOCS / source)
    lines = text.splitlines(keepends=True)
    require(bool(lines) and lines[0].rstrip() == "---", "missing YAML front matter")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
    require(end is not None, "unclosed YAML front matter")
    fields = yaml_mapping("".join(lines[1:end]))
    layout, title, language = (field(fields, key) for key in ("layout", "title", "lang"))
    require(all(value.strip() and value.lower() not in {"null", "~"} for value in (layout, title)),
            "layout and title are required")
    require(language in LANGUAGES.values(), "lang must be en, zh-Hant, or zh-Hans")
    require(not field(fields, "permalink"), "page permalinks must use the site's pretty layout")
    prose, blocks, fenced_blocks = split_fences("".join(lines[end + 1:]))
    prose = CODE_SPAN.sub(" ", HTML_COMMENT.sub("", prose))
    require(not RAW_ANCHOR.search(prose), "raw <a href> is not permitted in Markdown")
    visible = INLINE_LINK.sub(r"\g<label>", LINK_DEFINITION.sub("", prose))
    wrong = {
        term: expected for term, expected in OPPOSITE_TERMS.get(language, {}).items()
        if term in title or term in visible
    }
    require(not wrong, f"{language} terminology: " + ", ".join(f"{term} -> {expected}" for term, expected in wrong.items()))
    return Page(
        language, layout, field(fields, "redirect_to"),
        tuple(markdown_links(prose)), blocks, fenced_blocks,
    )


def localized_hubs(prefix: str = "") -> dict[str, str]:
    return {
        posixpath.join(prefix, directory, "index.md"): LANGUAGES[locale]
        for locale, directory in (("en", ""), ("zh-tw", "zh-tw"), ("zh-cn", "zh-cn"))
    }


def localized_labs(bu: str) -> Iterator[tuple[str, dict[str, str]]]:
    for slug in LAB_SLUGS:
        directory = posixpath.join(BU_DIRECTORIES[bu], slug)
        yield f"{directory}/index.md", {
            f"{directory}/{locale}/index.md": language for locale, language in LANGUAGES.items()
        }


LANGUAGE_SELECTOR_PAGES = frozenset(
    landing
    for bu in IMPLEMENTED_BUS
    for landing, _ in localized_labs(bu)
)


def pretty_route(source: str) -> str:
    page = PurePosixPath(source)
    parent = "" if page.parent == PurePosixPath(".") else f"{page.parent}/"
    return parent if page.name == "index.md" else f"{parent}{page.stem}/"


def md_file(source: str) -> bool:
    return source.endswith(".md")


class Site:
    def __init__(self, config: Config, files: set[str]) -> None:
        self.config = config
        self.files = files
        self.routes: dict[str, str] = {}
        self.excluded_routes = {
            self.url(path).rstrip("/") for path in TRAINER_DOCS
        } | {
            f"{self.config.baseurl}/{path}" for path in TRAINER_DOCS
        }
        rendered_files = set()
        for source in sorted(files):
            if self.excluded(source):
                continue
            rendered = self.url(source)
            output = f"{rendered}index.html" if rendered.endswith("/") else rendered
            require(output not in rendered_files, f"Jekyll output collision at {output}")
            rendered_files.add(output)
            self.routes[rendered] = source

    def excluded(self, source: str) -> bool:
        return any(part.startswith(("_", ".")) for part in PurePosixPath(source).parts) or any(
            source == pattern or source.startswith(f"{pattern.rstrip('/')}/") or fnmatch.fnmatchcase(source, pattern)
            for pattern in self.config.excludes
        )

    def url(self, source: str) -> str:
        path = pretty_route(source) if md_file(source) else source
        return f"{self.config.baseurl}/{path}"

    def rendered_target(self, url: str) -> str:
        path = decoded_path(urlsplit(url).path)
        self.reject_trainer_route(path)
        match = self.routes.get(path)
        if match is None:
            canonical = path.removesuffix("index.html") if path.endswith("/index.html") else f"{path.rstrip('/')}/"
            match = self.routes.get(canonical)
        if match is None:
            raise SiteError(f"missing simulated Jekyll destination: {url}")
        return match

    def resolve(self, source: str, url: str) -> str | None:
        if not url or url.startswith(("#", "{{", "{%")):
            return None
        parts = urlsplit(url)
        if parts.scheme or parts.netloc:
            self.reject_external_trainer_doc(parts.hostname or "", parts.path)
            return None
        path = decoded_path(parts.path)
        if not path:
            return None
        # A leading slash in GitHub Markdown is relative to the repository, not the Pages baseurl.
        github_path = (
            posixpath.relpath(posixpath.normpath(path).lstrip("/"), "docs")
            if path.startswith("/") else posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
        )
        if github_path not in self.files:
            index = "index.md" if github_path == "." else f"{github_path}/index.md"
            github_path = index if index in self.files else github_path
        require(github_path in self.files, f"missing GitHub filesystem destination: {url}")
        require(not self.excluded(github_path), f"links to excluded trainer or site file: {url}")
        # jekyll-relative-links rewrites relative Markdown-file links; static downloads keep
        # their original href and must resolve from the rendered page, not its source file.
        rendered = (
            self.url(github_path) if path.endswith(".md") and not path.startswith("/")
            else urljoin(self.url(source), url)
        )
        require(self.rendered_target(rendered) == github_path, f"GitHub and Jekyll destinations differ: {url}")
        return github_path

    def reject_trainer_route(self, path: str) -> None:
        canonical = posixpath.normpath(path).removesuffix("/index.html").rstrip("/")
        require(canonical not in self.excluded_routes, f"links to excluded trainer doc: {path}")

    def reject_external_trainer_doc(self, hostname: str, path: str) -> None:
        host = hostname.casefold().rstrip(".")
        if host and host == urlsplit(self.config.origin).hostname:
            self.reject_trainer_route(decoded_path(path))
        if host in {"github.com", "raw.githubusercontent.com"}:
            decoded = posixpath.normpath(decoded_path(path))
            if decoded.lower().startswith("/moneyyu/pl-7008/"):
                _, marker, filename = decoded.rpartition("/docs/")
                require(not marker or filename not in TRAINER_DOCS, f"links to excluded trainer doc: {path}")


def decoded_path(value: str) -> str:
    path = unquote(value, errors="strict")
    require("\\" not in path and not any(ord(char) < 32 for char in path), f"invalid URL path: {value!r}")
    return path


def normalize_browser_path(path: str) -> str:
    require(path.startswith("/") or not path, f"expected an absolute URL path: {path!r}")
    segments = path.split("/")
    normalized: list[str] = []
    for index, segment in enumerate(segments):
        if segment == ".":
            if index == len(segments) - 1:
                normalized.append("")
            continue
        if segment == "..":
            if len(normalized) > 1:
                normalized.pop()
            if index == len(segments) - 1:
                normalized.append("")
            continue
        normalized.append(segment)
    return "/".join(normalized) or "/"


def page_links_to(
    site: Site, page: Page, resolved_links: set[str], target: str,
) -> bool:
    if target in resolved_links:
        return True
    origin = urlsplit(site.config.origin)
    target_path = site.url(target).rstrip("/")
    expected_paths = {target_path, f"{target_path}/index.html"}
    for link in page.links:
        parts = urlsplit(link.destination)
        hostname = (parts.hostname or "").casefold().rstrip(".")
        if not parts.netloc or hostname != (origin.hostname or "").casefold().rstrip("."):
            continue
        if parts.scheme and parts.scheme.casefold() not in {"http", "https"}:
            continue
        if normalize_browser_path(decoded_path(parts.path)).rstrip("/") in expected_paths:
            return True
    return False


def linked_language_selector_pages(
    site: Site, page: Page, resolved_links: set[str],
) -> tuple[str, ...]:
    return tuple(
        target
        for target in sorted(LANGUAGE_SELECTOR_PAGES)
        if page_links_to(site, page, resolved_links, target)
    )


class LayoutLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.nav_depth = 0
        self.targets: list[tuple[str, bool]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "nav":
            self.nav_depth += 1
        for attribute, value in attrs:
            if value and ((tag in {"a", "link"} and attribute == "href")
                          or (tag in {"img", "script"} and attribute == "src")):
                self.targets.append((value, self.nav_depth > 0 and tag == "a"))

    def handle_endtag(self, tag: str) -> None:
        if tag == "nav":
            self.nav_depth -= 1


LIQUID_TAG = re.compile(r"{%-?\s*(.*?)\s*-?%}", re.S)
LIQUID_ASSIGN = re.compile(r"assign\s+([A-Za-z_]\w*)\s*=\s*(['\"])(.*?)\2")
LIQUID_IF = re.compile(r"if\s+(.+)")
LIQUID_ELSIF = re.compile(r"elsif\s+(.+)")
LIQUID_ELSE = re.compile(r"else")
LIQUID_ENDIF = re.compile(r"endif")


def liquid_condition(expression: str, language: str) -> bool:
    comparison = re.fullmatch(r"page\.lang\s*==\s*(['\"])([^'\"]+)\1", expression.strip())
    if comparison:
        return language == comparison[2]
    truthy = re.fullmatch(r"page\.(\w+)", expression.strip())
    if truthy:
        values = {"lang": language, "title": "PL-7008 Hands-On Lab", "redirect_to": ""}
        return bool(values.get(truthy[1], ""))
    raise SiteError(f"unsupported Liquid condition: {expression!r}")


def render_liquid_controls(text: str, language: str) -> tuple[str, dict[str, str]]:
    """Render the layout's assignment/control-flow subset for one page locale."""
    rendered: list[str] = []
    state: dict[str, str] = {}
    frames: list[dict[str, bool]] = []

    def active() -> bool:
        return all(frame["active"] for frame in frames)

    def freeze_layout_urls(segment: str) -> str:
        def replace(match: re.Match[str]) -> str:
            path = match["path"]
            if match["localized"]:
                require("lang_suffix" in state, "layout did not assign lang_suffix before the localized URL")
                path += state["lang_suffix"]
            return "{{ " + repr(path) + " | relative_url }}"

        return LIQUID_URL.sub(replace, segment)

    position = 0
    for token in LIQUID_TAG.finditer(text):
        if active():
            rendered.append(freeze_layout_urls(text[position:token.start()]))
        statement = token[1].strip()
        if match := LIQUID_IF.fullmatch(statement):
            parent = active()
            result = liquid_condition(match[1], language)
            frames.append({"parent": parent, "taken": result, "active": parent and result})
        elif match := LIQUID_ELSIF.fullmatch(statement):
            require(bool(frames), "Liquid elsif has no matching if")
            frame = frames[-1]
            result = liquid_condition(match[1], language)
            frame["active"] = frame["parent"] and not frame["taken"] and result
            frame["taken"] = frame["taken"] or result
        elif LIQUID_ELSE.fullmatch(statement):
            require(bool(frames), "Liquid else has no matching if")
            frame = frames[-1]
            frame["active"] = frame["parent"] and not frame["taken"]
            frame["taken"] = True
        elif LIQUID_ENDIF.fullmatch(statement):
            require(bool(frames), "Liquid endif has no matching if")
            frames.pop()
        elif match := LIQUID_ASSIGN.fullmatch(statement):
            if active():
                state[match[1]] = match[3]
        else:
            raise SiteError(f"unsupported Liquid control tag: {token.group(0)!r}")
        position = token.end()
    if active():
        rendered.append(freeze_layout_urls(text[position:]))
    require(not frames, "unclosed Liquid control block")
    return "".join(rendered), state


def resolve_layout_href(site: Site, href: str, state: dict[str, str]) -> str:
    literal = LIQUID_URL.fullmatch(href)
    require(literal is not None, f"unsupported layout href template: {href}")
    require(not literal["localized"], "localized layout URL was not frozen when it was emitted")
    return f"{site.config.baseurl}/{literal['path'].lstrip('/')}"


def layout_checks(site: Site, pages: dict[str, Page], scopes: tuple[str, ...], errors: list[str]) -> None:
    layouts = {"default", *(page.layout for page in pages.values())}
    for layout in sorted(layouts):
        prefix = f"_layouts/{layout}.html"
        try:
            require(prefix in site.files, f"missing layout {prefix}")
            text = read(DOCS / prefix)
            check_nav = layout == "default"
            languages = LANGUAGES.values() if check_nav else ("en",)
            for language in languages:
                rendered, state = render_liquid_controls(text, language)
                parser = LayoutLinks()
                parser.feed(rendered)
                parser.close()
                nav = set()
                for href, in_nav in parser.targets:
                    try:
                        if href.startswith(("#", "mailto:")):
                            continue
                        if re.fullmatch(r"{{\s*page\.redirect_to\s*\|\s*(?:absolute_url|relative_url)\s*}}", href):
                            continue  # Resolved from each page's redirect_to below.
                        if LIQUID_URL.fullmatch(href):
                            target = resolve_layout_href(site, href, state)
                        else:
                            require("{{" not in href and "{%" not in href, f"unsupported layout href template: {href}")
                            parts = urlsplit(href)
                            if parts.scheme or parts.netloc:
                                site.reject_external_trainer_doc(parts.hostname or "", parts.path)
                                continue
                            require(href.startswith("/"), f"layout link must be site-root-relative: {href}")
                            target = href
                        if in_nav:
                            nav.add(target)
                        site.rendered_target(target)
                    except ValueError as error:
                        errors.append(f"{prefix} ({language}): {error}")
                if check_nav:
                    suffix = {"en": "", "zh-Hant": "zh-tw/", "zh-Hans": "zh-cn/"}[language]
                    expected = {f"{site.config.baseurl}/{suffix}"} | {
                        f"{site.config.baseurl}/{BU_DIRECTORIES[bu]}/{suffix}" for bu in scopes
                    }
                    if missing := sorted(expected - nav):
                        errors.append(f"{prefix} ({language}): missing localized navigation {', '.join(missing)}")
        except (OSError, UnicodeError, SiteError) as error:
            errors.append(f"{prefix}: {error}")
    for source, page in pages.items():
        if page.redirect:
            try:
                require(page.redirect.startswith("/") and not page.redirect.startswith("//"),
                        "redirect_to must be a site-root-relative path")
                site.rendered_target(f"{site.config.baseurl}{page.redirect}")
            except ValueError as error:
                errors.append(f"{source}: {error}")


def page_expected(bu: str) -> dict[str, str | None]:
    expected: dict[str, str | None] = dict(localized_hubs(BU_DIRECTORIES[bu]))
    for landing, localized in localized_labs(bu):
        expected[landing] = None  # The selector may use any supported locale.
        expected.update(localized)
    return expected


def check_page_set(label: str, expected: set[str], actual: set[str], errors: list[str]) -> None:
    if expected != actual:
        errors.append(f"{label}: expected {len(expected)} Markdown pages, found {len(actual)}")
        if missing := sorted(expected - actual):
            errors.append(f"{label}: missing pages: {', '.join(missing)}")
        if unexpected := sorted(actual - expected):
            errors.append(f"{label}: unexpected or duplicate locale pages: {', '.join(unexpected)}")


def validate_site(scopes: tuple[str, ...], errors: list[str]) -> tuple[dict[str, Page], dict[str, set[str]]]:
    config = site_config()
    files = {path.relative_to(DOCS).as_posix() for path in DOCS.rglob("*") if path.is_file()}
    site = Site(config, files)
    require(not TRAINER_DOCS.intersection(site.routes.values()), "trainer Markdown appears in simulated Jekyll output")
    expected: dict[str, str | None] = dict(localized_hubs())
    source_paths = {
        source for source in files
        if source.lower().endswith(".md") and not site.excluded(source)
        and ("/" not in source or source.split("/", 1)[0] in {"zh-tw", "zh-cn"})
    }
    if missing := sorted(set(expected) - files):
        errors.append(f"root hubs: missing Markdown pages: {', '.join(missing)}")
    for bu in scopes:
        required = page_expected(bu)
        current = {
            source for source in files
            if source.startswith(f"{BU_DIRECTORIES[bu]}/") and source.lower().endswith(".md")
        }
        check_page_set(bu, set(required), current, errors)
        source_paths.update(current)
        expected.update(required)

    pages = {}
    for source in sorted(source_paths):
        try:
            page = parse_page(source)
            pages[source] = page
            expected_lang = expected.get(source)
            require(expected_lang is None or page.language == expected_lang, f"lang must be {expected_lang}")
            require(not site.excluded(source), "expected page is excluded from Jekyll output")
        except (OSError, ValueError) as error:
            errors.append(f"{source}: {error}")

    links: dict[str, set[str]] = {}
    for source, page in pages.items():
        links[source] = set()
        for link in page.links:
            try:
                target = site.resolve(source, link.destination)
                if target and not link.is_image:
                    links[source].add(target)
            except ValueError as error:
                errors.append(f"{source}: {error}")

    def reciprocal(group: dict[str, str]) -> None:
        for source in group.keys() & pages.keys():
            if missing := sorted((group.keys() & pages.keys()) - {source} - links[source]):
                errors.append(f"{source}: missing reciprocal locale links: {', '.join(missing)}")

    reciprocal(localized_hubs())
    for bu in scopes:
        bu_hubs = localized_hubs(BU_DIRECTORIES[bu])
        reciprocal(bu_hubs)
        hubs_by_language = {language: source for source, language in bu_hubs.items()}
        for root_source, language in localized_hubs().items():
            target = hubs_by_language[language]
            if root_source in pages and target not in links[root_source]:
                errors.append(f"{root_source}: missing localized {bu} hub link: {target}")
            if target in pages and root_source not in links[target]:
                errors.append(f"{target}: missing link back to the localized root hub: {root_source}")
        for landing, localized in localized_labs(bu):
            reciprocal(localized)
            if landing in pages:
                targets = localized.keys() | set(bu_hubs)
                if missing := sorted(targets - links[landing]):
                    errors.append(f"{landing}: selector links missing: {', '.join(missing)}")
            for lab, language in localized.items():
                hub = hubs_by_language[language]
                if lab in pages and hub not in links[lab]:
                    errors.append(f"{lab}: missing link back to the localized BU hub: {hub}")
                if hub in pages and lab not in links[hub]:
                    errors.append(f"{hub}: missing localized lab link: {lab}")
        navigable_sources = set(bu_hubs) | {
            lab
            for _, localized in localized_labs(bu)
            for lab in localized
        }
        for source in sorted(navigable_sources & pages.keys()):
            unexpected = linked_language_selector_pages(site, pages[source], links[source])
            if unexpected:
                errors.append(
                    f"{source}: unexpected language-selector link(s): {', '.join(unexpected)}"
                )
    layout_checks(site, pages, scopes, errors)
    return pages, links


def check_generated_structure(bu: str) -> str:
    """Keep the CLI stdlib-only; use the pinned generator for Office/PDF checks."""
    result = subprocess.run(
        [
            "uv", "run", "--script", "--python", "3.12.13", "--index-url", PACKAGE_INDEX,
            str(ROOT / "scripts" / "generate_pl7008_assets.py"), "--bu", bu, "--check-structure",
        ],
        cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    require(result.returncode == 0, (result.stderr or result.stdout).strip()
            or f"asset structure checker exited {result.returncode}")
    return result.stdout.strip()


def retail_download_checks(pages: dict[str, Page], links: dict[str, set[str]], errors: list[str]) -> None:
    for asset in retail_assets():
        if asset.path.parent.parent.name == "assets":
            continue
        relative = asset.path.relative_to("docs").as_posix()
        page = posixpath.join(posixpath.dirname(relative), "index.md")
        if page in pages and relative not in links[page]:
            errors.append(f"{page}: missing download link to {asset.path.name}")
    for locale in LOCALES:
        for filename, slugs in RETAIL_SHARED_DOWNLOADS.items():
            relative = f"retail/assets/{locale}/{filename}"
            require((ROOT / "docs" / relative).is_file(), f"missing Retail shared download: {relative}")
            for slug in slugs:
                page = f"retail/{slug}/{locale}/index.md"
                if page in pages and relative not in links[page]:
                    errors.append(f"{page}: missing download link to {filename}")
    for locale in LOCALES:
        skill = equipment_asset(locale, SKILL_FILE)
        page = skill.relative_to("docs").with_name("index.md").as_posix()
        try:
            require(page in pages, "Skill ZIP parity requires a valid localized Retail Markdown page")
            text = validate_skill_zip((ROOT / skill).read_bytes(), SKILL_NAME)
            require(pages[page].blocks.count(text) == 1, "expected exactly one fenced block identical to SKILL.md")
        except (*ASSET_FAILURES, SiteError) as error:
            errors.append(f"{page}: {error}")


def validate_electronics_skill(data: bytes, locale: str) -> str:
    text = validate_skill_zip(data, ELECTRONICS_SKILL_NAME)
    require(text == electronics_skill(locale), "Skill ZIP does not match electronics_skill(locale)")
    return text


@dataclass(frozen=True)
class ManufacturingDownloads:
    leave: str
    knowledge: tuple[str, str, str]
    skill: str
    validate_skill: Callable[[bytes, str], str]


MANUFACTURING_DOWNLOADS = {
    "electronics": ManufacturingDownloads(
        ELECTRONICS_LEAVE_FILE, (ELECTRONICS_PLAYBOOK_FILE, ELECTRONICS_EXECUTION_FILE, ELECTRONICS_FAQ_FILE),
        ELECTRONICS_SKILL_FILE, validate_electronics_skill,
    ),
    "automotive": ManufacturingDownloads(
        AUTOMOTIVE_LEAVE_FILE, (AUTOMOTIVE_PLAYBOOK_FILE, AUTOMOTIVE_EXECUTION_FILE, AUTOMOTIVE_FAQ_FILE),
        AUTOMOTIVE_SKILL_FILE, validate_automotive_skill,
    ),
}


def manufacturing_download_checks(
    bu: str, pages: dict[str, Page], links: dict[str, set[str]], errors: list[str],
) -> None:
    downloads = MANUFACTURING_DOWNLOADS[bu]
    directory = BU_DIRECTORIES[bu]
    shared_targets = {
        downloads.leave: ("standard-02-manage-topics", "copilot-01-policy-agent"),
        **{filename: (CATALOG_SLUG,) for filename in downloads.knowledge},
    }
    assets = BUILDERS[bu]()
    require(len(assets) == len({asset.path for asset in assets}) == 27,
            f"{bu} generator must define exactly 27 distinct assets")
    for asset in assets:
        source = asset.path.relative_to("docs")
        require(len(source.parts) == 4, f"unexpected {bu} asset path: {asset.path}")
        asset_directory, section, locale, filename = source.parts
        require(asset_directory == directory and locale in LOCALES, f"unexpected {bu} asset path: {asset.path}")
        if section == "assets":
            require(filename in shared_targets, f"unclassified shared {bu} asset: {asset.path}")
            slugs = shared_targets[filename]
        else:
            require(section in {CATALOG_SLUG, TRACKER_SLUG, EQUIPMENT_SLUG}, f"unclassified {bu} asset: {asset.path}")
            slugs = (section,)
        for slug in slugs:
            page = f"{directory}/{slug}/{locale}/index.md"
            if page in pages and source.as_posix() not in links[page]:
                errors.append(f"{page}: missing download link to {filename}")

    for locale in LOCALES:
        skill = Path("docs", directory, EQUIPMENT_SLUG, locale, downloads.skill)
        page = skill.relative_to("docs").with_name("index.md").as_posix()
        try:
            text = downloads.validate_skill((ROOT / skill).read_bytes(), locale)
            require(page in pages, f"Skill ZIP parity requires a valid localized {bu} Markdown page")
            require(pages[page].blocks.count(text) == 1, "expected exactly one fenced block identical to SKILL.md")
        except (*ASSET_FAILURES, SiteError) as error:
            errors.append(f"{page}: {error}")


def has_sharepoint_instruction(text: str) -> bool:
    normalized = re.sub(r"[*_`]", "", text)
    for match in URL_TOKEN.finditer(normalized):
        candidate = match.group(0).rstrip(".,;:!?\"'")
        try:
            hostname = urlsplit(candidate).hostname
        except ValueError:
            continue
        if hostname and (
            hostname.casefold() == "sharepoint.com"
            or hostname.casefold().endswith(".sharepoint.com")
        ):
            return True
    for sentence in re.split(r"(?<=[.!?。！？;；,，])\s*|\n", normalized):
        if NEGATED.search(sentence):
            continue
        if SHAREPOINT_CONNECTOR.search(sentence) or SHAREPOINT_RESOURCE.search(sentence):
            return True
    return False


def configured_row_count_is_50(text: str) -> bool:
    for line in text.splitlines():
        if "|" not in line or re.search(r"(?i)row count", line) is None:
            continue
        cells = [re.sub(r"[*_`]", "", cell).strip() for cell in line.split("|")[1:-1]]
        if cells and re.fullmatch(r"(?i)row count", cells[0]) is not None:
            return any(re.fullmatch(r"50", cell) for cell in cells[1:])
    return False


DATAVERSE_EXERCISE_3 = re.compile(
    r"(?ms)^## (?:Exercise|練習|练习) 3 -[^\n]*\n(?P<body>.*?)"
    r"(?=^## |\Z)"
)


def validate_dataverse_connector_ui(source: str, text: str) -> None:
    unformatted = re.sub(r"[*_`]", "", text)
    stale_connector_label = re.compile(
        r"(?i)microsoft dataverse\s*(?:>|→|›|:)?\s*list rows"
        r"(?!\s+from selected environment)"
    )
    require(
        stale_connector_label.search(unformatted) is None,
        f"{source}: stale Microsoft Dataverse > List rows action path",
    )
    require(
        re.search(r"(?i)(?:`|\*\*)List rows(?:`|\*\*)", text) is None,
        f"{source}: stale standalone List rows action label",
    )
    action = "List rows from selected environment"
    require(action in text, f"{source}: missing {action}")

    if PurePosixPath(source).parent.name not in LOCALES:
        return

    exercise = DATAVERSE_EXERCISE_3.search(text)
    require(exercise is not None, f"{source}: missing Exercise 3 Markdown section")
    section = exercise["body"]
    action_step = re.search(
        rf"(?im)^\s*\d+\.\s+[^\n]*\*\*Run a single action\*\*[^\n]*"
        rf"\*\*{re.escape(action)}\*\*[^\n]*$",
        section,
    )
    require(
        action_step is not None,
        f"{source}: missing numbered Run a single action > {action} step",
    )
    add_step = re.search(
        r"(?im)^\s*\d+\.\s+(?P<text>[^\n]*\*\*Connector action\*\*[^\n]*"
        r"\*\*Add\*\*[^\n]*)$",
        section,
    )
    require(
        add_step is not None,
        f"{source}: missing numbered Connector action confirmation and **Add** step",
    )
    locale = PurePosixPath(source).parent.name
    details_pane = {
        "en": "Add a tool details pane",
        "zh-tw": "Add a tool 詳情窗",
        "zh-cn": "Add a tool 详细窗格",
    }[locale]
    select_add = {
        "en": "then select Add",
        "zh-tw": "再選取 Add",
        "zh-cn": "再选择 Add",
    }[locale]
    confirm_action_clause = {
        "en": (
            r"confirm (?:that )?(?:the item|this item|it|this) is a "
            r"Connector action"
        ),
        "zh-tw": r"確認類型是 Connector action",
        "zh-cn": r"确认类型是 Connector action",
    }[locale]
    add_instruction = re.sub(r"[*_`]", "", add_step["text"])
    confirmation_match = re.search(
        confirm_action_clause,
        add_instruction,
        re.I if locale == "en" else 0,
    )
    select_add_match = re.search(
        select_add,
        add_instruction,
        re.I if locale == "en" else 0,
    )
    require(
        details_pane in add_instruction,
        f"{source}: Connector action confirmation must name the {details_pane}",
    )
    require(
        confirmation_match is not None,
        f"{source}: Connector action step must confirm the action type before selecting Add",
    )
    require(
        select_add_match is not None,
        f"{source}: Connector action confirmation must instruct learners to select **Add**",
    )
    require(
        confirmation_match.end() < select_add_match.start(),
        f"{source}: Connector action type must be confirmed before the Add instruction",
    )
    require(
        action_step.start() < add_step.start(),
        f"{source}: Exercise 3 UI steps must be in ordered sequence",
    )
    environment_row = re.search(
        r"(?im)^\s*\|\s*(?:\*\*|`)?Environment(?:\*\*|`)?\s*\|"
        r"[^\n]*\|\s*$",
        section,
    )
    require(
        environment_row is not None,
        f"{source}: missing required Environment input",
    )
    require(
        environment_row.start() > add_step.end(),
        f"{source}: Environment input must appear after the Add step",
    )
    table = DATAVERSE_IMPORT_MARKDOWN_TABLES.get(source)
    require(table is not None, f"{source}: missing expected inventory table contract")
    environment_value = re.sub(r"[*_`]", "", environment_row.group(0))
    require(
        table.casefold() in environment_value.casefold(),
        f"{source}: Environment must contain the approved inventory table {table}",
    )
    same_approved_environment = {
        "en": "same approved environment",
        "zh-tw": "同一個核准 Environment",
        "zh-cn": "同一个获准 Environment",
    }[locale]
    require(
        same_approved_environment.casefold() in environment_value.casefold(),
        f"{source}: Environment input must select the same approved environment",
    )


@dataclass(frozen=True)
class PromptPair:
    title: str
    message: str


RETAIL_COPILOT_PROMPTS = (
    PromptPair(
        "Marriage leave entitlement",
        "How many days of marriage leave do I get?",
    ),
    PromptPair(
        "December annual leave",
        "Can Store staff take annual leave from 1 to 5 December?",
    ),
    PromptPair(
        "Submit a leave request",
        "Where do I submit a leave request?",
    ),
)
ELECTRONICS_COPILOT_PROMPTS = {
    "en": (
        PromptPair("Marriage leave entitlement", "How many days of marriage leave are available?"),
        PromptPair(
            "Long-leave notice",
            "How much notice is required for three or more consecutive leave days?",
        ),
        PromptPair(
            "Peak Shipment annual leave",
            "Can Production Line staff take annual leave from 18 to 19 October?",
        ),
        PromptPair(
            "Night Shift date",
            "What date applies to a Night Shift that starts on 21 October?",
        ),
        PromptPair(
            "Company policy versus ILO guidance",
            "What is the difference between this company's policy and the configured ILO guidance?",
        ),
    ),
    "zh-tw": (
        PromptPair("婚姻假天數", "我可以請幾天 marriage leave？"),
        PromptPair("連續請假通知期", "連續 3 天以上 leave 需要多久前提出？"),
        PromptPair(
            "Peak Shipment annual leave",
            "Production Line 員工能否在 10 月 18-19 日請 annual leave？",
        ),
        PromptPair(
            "Night Shift 日期",
            "10 月 21 日開始的 Night Shift 以哪一天判定？",
        ),
        PromptPair(
            "公司 policy 與 ILO guidance",
            "本公司的政策和已設定的 ILO guidance 有什麼不同？",
        ),
    ),
    "zh-cn": (
        PromptPair("婚姻假天数", "我可以请几天 marriage leave？"),
        PromptPair("连续请假通知期", "连续 3 天以上 leave 需要提前多久申请？"),
        PromptPair(
            "Peak Shipment annual leave",
            "Production Line 员工能否在 10 月 18-19 日请 annual leave？",
        ),
        PromptPair(
            "Night Shift 日期",
            "10 月 21 日开始的 Night Shift 以哪一天判定？",
        ),
        PromptPair(
            "公司 policy 与 ILO guidance",
            "本公司政策和已配置的 ILO guidance 有什么不同？",
        ),
    ),
}
AUTOMOTIVE_COPILOT_PROMPTS = (
    PromptPair(
        "Marriage leave",
        "How many paid days of marriage leave are available?",
    ),
    PromptPair(
        "Launch Ramp leave",
        "I work on the Shop Floor. Can I take annual leave on March 19-20?",
    ),
    PromptPair(
        "Shift date",
        "My Night shift starts March 21 and ends March 22. Which date applies?",
    ),
    PromptPair(
        "Public context",
        "What topics does the ILO working-time page cover?",
    ),
)
STANDARD_PROMPT_PAIRS = {
    "retail": (
        PromptPair(
            "Faulty product",
            "What are my rights if a product I bought online is faulty?",
        ),
        PromptPair(
            "Return rules",
            "What consumer-rights guidance applies to returning goods?",
        ),
        PromptPair(
            "Mega Sale boundary",
            "What does Tailwind Traders' Mega Sale policy say about display deadlines?",
        ),
    ),
    "electronics": (
        PromptPair(
            "ISO guidance",
            "What is ISO 9001 intended to support?",
        ),
        PromptPair(
            "Operations boundary",
            "Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?",
        ),
    ),
    "automotive": (
        PromptPair(
            "IATF overview",
            "What does IATF 16949 cover?",
        ),
        PromptPair(
            "Plant-readiness boundary",
            "Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?",
        ),
    ),
}
COPILOT_GREETINGS = {
    "retail": "Hi. I can help with Tailwind Traders leave, benefits, retail operations, and the capabilities configured in this course.",
    "electronics": {
        "en": "Hi. I can help with Tailwind Traders FATP HR policy, then continue with plant policy, inventory, and approved operational workflows as they are added.",
        "zh-tw": "你好。我可以協助處理 Tailwind Traders FATP HR policy，後續也會隨 Tool 與 Workflow 加入 plant policy、inventory 與核准營運作業。",
        "zh-cn": "你好。我可以协助处理 Tailwind Traders FATP HR policy，后续也会随 Tool 与 Workflow 加入 plant policy、inventory 和已批准运营作业。",
    },
    "automotive": "I can help with EV launch operations, starting with leave policy and public working-time guidance.",
}
STANDARD_DEMO_WELCOME = {
    "retail": "Ask me about shopping rights, returns, and refunds.",
    "electronics": "Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders plant readiness or release status.",
    "automotive": "Ask about public IATF 16949 guidance. Internal EV launch status is not available from the public source.",
}
STANDARD_DEMO_STARTERS = {
    "retail": (
        "What are my rights if a product is faulty?",
        "How do I return an online order?",
        "What company information can you answer today?",
    ),
    "electronics": (
        "What is ISO 9001 intended to support?",
        "Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?",
    ),
    "automotive": (
        "What does IATF 16949 cover?",
        "Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?",
    ),
}
TEAM_DESCRIPTIONS = {
    "retail": (
        "Retail HR, policy, inventory, and action assistance for Tailwind Traders.",
        "Answers from configured HR and Retail sources, queries the store's Dataverse inventory, and runs confirmed Mega Sale alert workflows.",
    ),
    "electronics": (
        "FATP HR and Peak Ramp policy, fixture inventory, and confirmed handoff alerts.",
        "Tailwind Traders FATP operations assistant for policy, exact-station inventory, and approved handoff workflows.",
    ),
    "automotive": (
        "EV launch policy, inventory, and confirmed operations support",
        "Answers sourced HR and EV launch questions, finds exact station inventory, and uses confirmed operations workflows.",
    ),
}
COPILOT_PROMPT_EXERCISE = {
    "retail": 3,
    "electronics": 4,
    "automotive": 1,
}
STANDARD_DEMO_EXERCISE = {
    "retail": 4,
    "electronics": 5,
    "automotive": 5,
}
TEAM_DESCRIPTION_EXERCISE = {
    "retail": 7,
    "electronics": 8,
    "automotive": 7,
}
ORDERED_LIST_ITEM = re.compile(r"^(?P<indent> *)(?P<number>\d+)[.)][ \t]+")


def markdown_exercise_section(text: str, number: int) -> str:
    visible = mask_fenced_content(mask_comments_outside_fences(text))
    headings = tuple(
        heading
        for heading in ATX_HEADING.finditer(visible)
        if len(heading["marks"]) == 2
    )
    for index, heading in enumerate(headings):
        if exercise_number(heading["title"].strip()) != number:
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        return text[heading.start():end]
    raise SiteError(f"missing Exercise {number} Markdown section")


def exercise_text_blocks(page: Page, number: int) -> tuple[FencedBlock, ...]:
    return tuple(
        block
        for block in page.fenced_blocks
        if exercise_number(block.section) == number and block.info == "text"
    )


def ordered_list_restarts(text: str) -> tuple[int, ...]:
    marker = ""
    indent = 0
    depth = 0
    list_open = False
    after_blank = False
    restarts: list[int] = []
    in_comment = False
    for raw in normalize_lf(text).splitlines(keepends=True):
        content = raw
        level = 0
        while (not marker or level < depth) and (quote := QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = FENCE.fullmatch(content.rstrip("\n"))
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
        if fence and not (fence["marker"].startswith("`") and "`" in fence["info"]):
            marker, indent, depth = fence["marker"], len(fence["indent"]), level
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
    for number, raw in enumerate(normalize_lf(text).splitlines(keepends=True), 1):
        content = raw
        level = 0
        while (not marker or level < depth) and (quote := QUOTE.match(content)):
            content = content[quote.end():]
            level += 1
        fence = FENCE.fullmatch(content.rstrip("\n"))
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
        if fence and not (fence["marker"].startswith("`") and "`" in fence["info"]):
            indent = len(fence["indent"])
            if (
                indent > 0
                and fence["info"].strip() == "text"
                and not list_open
            ):
                stranded.append(number)
            marker, depth = fence["marker"], level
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


def require_copy_section_list_continuity(text: str, label: str) -> None:
    restarts = ordered_list_restarts(text)
    require(
        not restarts,
        f"{label} restarts an ordered list at step(s) {', '.join(map(str, restarts))}",
    )
    stranded = stranded_text_fences(text)
    require(
        not stranded,
        f"{label} has indented text fence(s) outside an ordered-list item at line(s) "
        f"{', '.join(map(str, stranded))}",
    )


def copy_label_count(text: str, label: str) -> int:
    return len(re.findall(
        rf"(?m)^[ \t]*(?:-\s+)?\*\*{re.escape(label)}:?\*\*[ \t]*$",
        text,
    ))


def require_copy_sequence(
    blocks: tuple[FencedBlock, ...],
    expected_values: tuple[str, ...],
    label: str,
) -> None:
    actual = tuple(block.body for block in blocks)
    expected = tuple(f"{value}\n" for value in expected_values)
    positions = [
        index
        for index in range(len(actual) - len(expected) + 1)
        if actual[index:index + len(expected)] == expected
    ]
    require(
        len(positions) == 1,
        f"{label} must contain exactly one ordered copy-block sequence; found {len(positions)}",
    )
    actual_counts = Counter(actual)
    expected_counts = Counter(expected)
    for body, count in expected_counts.items():
        require(
            actual_counts[body] == count,
            f"{label} copy block {body.removesuffix(chr(10))!r} must occur exactly {count} time(s); "
            f"found {actual_counts[body]}",
        )


def require_copy_value(
    blocks: tuple[FencedBlock, ...],
    value: str,
    label: str,
) -> None:
    matches = [block for block in blocks if block.body == f"{value}\n"]
    require(
        len(matches) == 1,
        f"{label} must contain exactly one standalone text copy block for {value!r}; "
        f"found {len(matches)}",
    )


def copilot_prompt_pairs(bu: str, locale: str) -> tuple[PromptPair, ...]:
    if bu == "retail":
        return RETAIL_COPILOT_PROMPTS
    if bu == "electronics":
        return ELECTRONICS_COPILOT_PROMPTS[locale]
    return AUTOMOTIVE_COPILOT_PROMPTS


def copilot_greeting(bu: str, locale: str) -> str:
    greeting = COPILOT_GREETINGS[bu]
    return greeting[locale] if isinstance(greeting, dict) else greeting


def validate_suggested_prompt_copy(
    text: str,
    page: Page,
    bu: str,
    locale: str,
    *,
    slug: str,
) -> None:
    if slug == "copilot-01-policy-agent":
        number = COPILOT_PROMPT_EXERCISE[bu]
        pairs = copilot_prompt_pairs(bu, locale)
        greeting = copilot_greeting(bu, locale)
        message_label = "Message"
        label = "Copilot suggested prompts"
        ui_path_required = True
    else:
        number = 2
        pairs = STANDARD_PROMPT_PAIRS[bu]
        greeting = None
        message_label = "Prompt"
        label = "Standard suggested prompts"
        ui_path_required = False

    section = markdown_exercise_section(text, number)
    blocks = exercise_text_blocks(page, number)
    require_copy_section_list_continuity(section, label)
    require_copy_sequence(
        blocks,
        tuple(value for pair in pairs for value in (pair.title, pair.message)),
        label,
    )
    title_labels = copy_label_count(section, "Title")
    message_labels = copy_label_count(section, message_label)
    require(
        title_labels == len(pairs),
        f"{label} must contain {len(pairs)} Title labels; "
        f"found {title_labels}",
    )
    require(
        message_labels == len(pairs),
        f"{label} must contain {len(pairs)} {message_label} labels; "
        f"found {message_labels}",
    )
    require(
        re.search(r"\|\s*Title\s*\|\s*(?:Prompt|Message)\s*\|", section) is None,
        f"{label} must not use a Title/Prompt or Title/Message table",
    )
    if greeting is not None:
        require_copy_value(blocks, greeting, f"Greeting message ({slug})")
        require(
            section.count("**Greeting message**") == 1,
            f"Greeting message ({slug}) must have one explicit field label",
        )
    if ui_path_required:
        require(
            re.search(r"\*\*More options \(`[^`]+`\)\*\*", section) is not None,
            "Greeting & prompts setup is missing the More options control",
        )
        for value in (
            "**Settings**", "**Greeting & prompts**", "**Done**", "**Save**",
        ):
            require(
                value in section,
                f"Greeting & prompts setup is missing required UI control {value}",
            )
        require(
            "Build > **Welcome message**" not in section,
            "Greeting & prompts setup still uses Build > Welcome message",
        )
    for pair in pairs:
        wrong = {
            term: expected
            for term, expected in OPPOSITE_TERMS.get(page.language, {}).items()
            if term in pair.title
        }
        require(
            not wrong,
            f"{page.language} prompt Title terminology: "
            + ", ".join(f"{term} -> {expected}" for term, expected in wrong.items()),
        )


def validate_standard_demo_copy(
    text: str,
    page: Page,
    bu: str,
) -> None:
    number = STANDARD_DEMO_EXERCISE[bu]
    section = markdown_exercise_section(text, number)
    blocks = exercise_text_blocks(page, number)
    require_copy_section_list_continuity(section, "Demo website setup")
    require_copy_value(blocks, STANDARD_DEMO_WELCOME[bu], "Demo website Welcome message")
    require_copy_sequence(
        blocks,
        STANDARD_DEMO_STARTERS[bu],
        "Demo website Conversation starters",
    )
    require(
        len(re.findall(
            r"(?m)^[ \t]*\*\*Conversation starter \d+\*\*[ \t]*$",
            section,
        ))
        == len(STANDARD_DEMO_STARTERS[bu]),
        "Demo website must expose every Conversation starter as its own numbered copy label",
    )
    require(
        len(re.findall(r"Welcome message", section, re.I)) == 1,
        "Demo website must have exactly one Welcome message label",
    )


def validate_team_description_copy(
    text: str,
    page: Page,
    bu: str,
) -> None:
    number = TEAM_DESCRIPTION_EXERCISE[bu]
    section = markdown_exercise_section(text, number)
    blocks = exercise_text_blocks(page, number)
    short, long = TEAM_DESCRIPTIONS[bu]
    require(len(short) <= 80, f"Teams Short description exceeds 80 characters: {len(short)}")
    require_copy_section_list_continuity(section, "Teams publication setup")
    require_copy_sequence(
        blocks,
        (short, long),
        "Teams Short description / Long description",
    )
    require(
        section.count("Short description") == 1
        and section.count("Long description") == 1,
        "Teams publication must contain exactly one Short description and one Long description label",
    )
    require(
        re.search(r"\|\s*(?:Short|Long) description\s*\|", section) is None,
        "Teams descriptions must not use a table",
    )


def lab05_prompt_sections(text: str) -> tuple[str, ...] | None:
    headings = list(LAB05_PROMPT_HEADINGS.finditer(text))
    if len(headings) != 5:
        return None
    sections = []
    for heading in headings:
        level_match = re.match(r"#(#+)", heading.group(0))
        assert level_match is not None
        level = len(level_match.group(0))
        next_heading = re.search(
            rf"(?m)^#{{1,{level}}}\s+",
            text[heading.end():],
        )
        end = heading.end() + next_heading.start() if next_heading else len(text)
        sections.append(text[heading.start():end])
    return tuple(sections)


TABLE_PROMPT_HEADERS = (
    "prompt",
    "提示",
    "user prompt",
    "user question",
    "exact question",
    "conversation",
    "question",
    "問題",
    "问题",
    "message",
)


def validate_table_prompt_copy_contract(
    layout: str, script: str, stylesheet: str,
) -> None:
    require(
        "site.js?v=20261209-1" in layout,
        "default layout must load the table prompt Copy enhancement script",
    )
    require(
        f"site.css?v={SITE_CSS_VERSION}" in layout,
        "default layout must bust the table prompt Copy stylesheet cache",
    )
    script_markers = (
        "function addTablePromptCopyButtons(",
        "function singlePromptCode(",
        "colSpan !== 1",
        "rowSpan !== 1",
        "clipboard.writeText",
        "execCommand(\"copy\")",
        "aria-live",
        "aria-atomic",
    )
    for marker in script_markers:
        require(
            marker in script,
            f"site.js is missing table prompt Copy contract marker: {marker}",
        )
    for header in TABLE_PROMPT_HEADERS:
        require(
            re.search(rf"['\"]{re.escape(header)}['\"]", script) is not None,
            f"site.js is missing table prompt header: {header}",
        )
    for selector in (
        ".prompt-cell-wrap",
        ".copy-btn.table-copy-btn",
        ".markdown-body details",
        ".markdown-body details > summary",
        ".markdown-body details > summary:focus-visible",
        ".markdown-body details > div",
        ".sr-only",
        "@media (max-width: 640px)",
    ):
        require(
            selector in stylesheet,
            f"site.css is missing table prompt Copy style: {selector}",
        )


@dataclass(frozen=True)
class AgentDefinition:
    name: str
    schema: str | None
    description: str


@dataclass(frozen=True)
class AgentCopyField:
    label: str
    value: str
    subsection: str | None


@dataclass(frozen=True)
class AgentCopyContract:
    section: int
    name: str
    fields: tuple[AgentCopyField, ...]


AGENT_CREATION_SLUGS = (
    "standard-01-create-agents",
    "copilot-01-policy-agent",
    "standard-05-multi-agent-a2a",
    "copilot-05-multi-agent-a2a",
)

AGENT_DEFINITIONS = {
    ("retail", "standard-01-create-agents"): (
        AgentDefinition(
            "Mega Sale Operations Agent",
            "megasaleops",
            "Helps Tailwind Traders store teams and head office teams with Mega Sale operations, "
            "using configured knowledge, topics, and approved tools.",
        ),
    ),
    ("retail", "copilot-01-policy-agent"): (
        AgentDefinition(
            "Retail Operations Assistant",
            None,
            "Helps Tailwind Traders Retail teams with approved HR, store-operations, inventory, "
            "and action workflows.",
        ),
    ),
    ("retail", "standard-05-multi-agent-a2a"): (
        AgentDefinition(
            "Mega Sale Pricing & Promo Specialist",
            "pricingspecialist",
            "Handles active Mega Sale pricing, checkout-discount, coupon, and price-label cases. "
            "Produces immediate checks and an escalation handoff summary. Do not use for policy-only "
            "questions or for sending or recording reports.",
        ),
        AgentDefinition(
            "VIP & Customer Care Specialist",
            "vipcarespecialist",
            "Handles active VIP and customer-care cases, especially missing rewards points and "
            "service-recovery escalation. Guides points reporting after 48 hours and produces a "
            "customer-care handoff. Do not use for policy-only questions or outbound actions.",
        ),
    ),
    ("retail", "copilot-05-multi-agent-a2a"): (
        AgentDefinition(
            "Mega Sale Pricing & Promo Specialist",
            None,
            "Handles active Mega Sale checkout-pricing, coupon, price-label, and lower-price cases; "
            "returns immediate checks and an actionable escalation handoff.",
        ),
        AgentDefinition(
            "VIP & Customer Care Specialist",
            None,
            "Handles active VIP, missing-points, and customer-care cases; guides the 48-hour process "
            "and returns an actionable service-recovery handoff.",
        ),
    ),
    ("electronics", "standard-01-create-agents"): (
        AgentDefinition(
            "FATP Operations Agent",
            "fatpops",
            "Answers Tailwind Traders FATP operations questions and, as later tools are added, runs "
            "approved record and notification workflows.",
        ),
    ),
    ("electronics", "copilot-01-policy-agent"): (
        AgentDefinition(
            "FATP Operations Assistant",
            None,
            "Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow "
            "questions; later labs add connected specialists for active-case checklists.",
        ),
    ),
    ("electronics", "standard-05-multi-agent-a2a"): (
        AgentDefinition(
            "Yield & Quality Escalation Specialist",
            "yieldspecialist",
            "Handles active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship\n"
            "assessment requests by producing a practical in-progress incident checklist and\n"
            "the Quality Escalation contact. Do not answer routine policy, HR, catalog,\n"
            "schedule, record-writing, or notification requests.",
        ),
        AgentDefinition(
            "ESD & Plant Safety Specialist",
            "esdsafetyspecialist",
            "Handles active ESD grounding, electrostatic-environment, SMT/FATP safety, or\n"
            "plant-safety incidents by producing an in-progress checklist and Plant Safety\n"
            "contact. Do not answer routine policy, HR, catalog, schedule, record-writing,\n"
            "or notification requests.",
        ),
    ),
    ("electronics", "copilot-05-multi-agent-a2a"): (
        AgentDefinition(
            "Yield & Quality Escalation Specialist",
            None,
            "Handles an active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship case "
            "that asks for an in-progress checklist and Quality Escalation contact. It does not answer "
            "routine policy, catalog, inventory, record, or notification requests.",
        ),
        AgentDefinition(
            "ESD & Plant Safety Specialist",
            None,
            "Handles an active ESD grounding, electrostatic-environment, SMT/FATP plant-safety, or "
            "safety-event case that asks for an in-progress checklist and Plant Safety contact. It does "
            "not answer routine policy, catalog, inventory, record, or notification requests.",
        ),
    ),
    ("automotive", "standard-01-create-agents"): (
        AgentDefinition(
            "EV Launch Operations Agent",
            "evlaunchops",
            "Supports EV launch operations with sourced public guidance, HR context, catalog knowledge, "
            "reporting workflows, and specialist escalation.",
        ),
    ),
    ("automotive", "copilot-01-policy-agent"): (
        AgentDefinition(
            "EV Launch Operations Assistant",
            None,
            "Supports EV launch operations with HR policy, public context, sourced operating guidance, "
            "exact inventory lookup, and confirmed workflow actions.",
        ),
    ),
    ("automotive", "standard-05-multi-agent-a2a"): (
        AgentDefinition(
            "IATF Quality & PPAP Specialist",
            "iatfspecialist",
            "Handles only active PPAP, torque-traceability, or quality-containment cases that need an "
            "in-progress checklist and Vehicle Quality escalation contact. Does not own policy-only "
            "Q&A, HR, catalog lookup, reporting, notification, or writes.",
        ),
        AgentDefinition(
            "HV Safety & LOTO Specialist",
            "hvsafetyspecialist",
            "Handles only active HV isolation, battery thermal-warning, or LOTO case triage that needs "
            "an in-progress checklist and HV Safety escalation contact. Does not own policy-only Q&A, "
            "HR, catalog lookup, reporting, notification, or writes.",
        ),
    ),
    ("automotive", "copilot-05-multi-agent-a2a"): (
        AgentDefinition(
            "IATF Quality & PPAP Specialist",
            None,
            "Handles active PPAP, torque-traceability, and containment cases that need an in-progress "
            "checklist and Vehicle Quality escalation route.",
        ),
        AgentDefinition(
            "HV Safety & LOTO Specialist",
            None,
            "Handles active HV isolation, battery thermal-warning, stored-energy, and LOTO cases that "
            "need an in-progress checklist and HV Safety escalation route.",
        ),
    ),
}

EXERCISE_HEADING = re.compile(r"(?i)^(?:Exercise|練習|练习)\s+(?P<number>\d+)(?=\s|[-:—–]|$)")
TASK_HEADING = re.compile(r"(?i)^(?:Task|任務|任务)\s+(?P<number>\d+(?:\.\d+)+)(?=\s|[-:：—–]|$)")


def agent_creation_subsections(
    bu: str, slug: str, locale: str, agent_index: int,
) -> tuple[str | None, str | None]:
    if slug == "copilot-01-policy-agent":
        return ("1.1", "1.1") if bu == "retail" and locale == "en" else (None, None)
    if slug == "standard-01-create-agents":
        return (None, None) if bu == "automotive" else ("2.1", "2.2")
    if slug == "standard-05-multi-agent-a2a":
        if bu == "automotive":
            return None, None
        task = agent_index + 1
        description_task = f"{task}.2" if bu == "retail" and locale == "en" else f"{task}.1"
        return f"{task}.1", description_task
    if slug == "copilot-05-multi-agent-a2a":
        if bu == "retail":
            if locale == "en":
                return f"{agent_index + 1}.1", f"{agent_index + 1}.1"
            if locale == "zh-tw":
                return ("1.1", "1.1") if agent_index == 0 else ("Agent", "Agent")
            return None, None
        if bu == "electronics":
            if locale == "en":
                return f"{agent_index + 1}.1", f"{agent_index + 1}.1"
            if locale == "zh-tw" and agent_index == 0:
                return "1.1", "1.1"
            return None, None
    return None, None


def agent_copy_contracts(bu: str, slug: str, locale: str) -> tuple[AgentCopyContract, ...]:
    definitions = AGENT_DEFINITIONS[(bu, slug)]
    contracts = []
    for index, definition in enumerate(definitions):
        section = 2 if slug == "standard-01-create-agents" else (
            1 if slug == "copilot-01-policy-agent" else index + 1
        )
        identity_subsection, description_subsection = agent_creation_subsections(
            bu, slug, locale, index,
        )
        fields = [AgentCopyField("Name", definition.name, identity_subsection)]
        if definition.schema is not None:
            fields.append(AgentCopyField("Schema name", definition.schema, identity_subsection))
        fields.append(AgentCopyField("Description", definition.description, description_subsection))
        contracts.append(AgentCopyContract(section, definition.name, tuple(fields)))
    return tuple(contracts)


def exercise_number(heading: str) -> int | None:
    match = EXERCISE_HEADING.match(heading)
    return int(match["number"]) if match else None


def subsection_matches(heading: str, expected: str | None) -> bool:
    if expected is None:
        return True
    if expected == "Agent":
        return heading.strip().casefold() == "agent"
    match = TASK_HEADING.match(heading)
    return match is not None and match["number"] == expected


def markdown_body(text: str) -> str:
    lines = normalize_lf(text).splitlines(keepends=True)
    require(bool(lines) and lines[0].rstrip() == "---", "missing YAML front matter")
    end = next((index for index in range(1, len(lines)) if lines[index].rstrip() == "---"), None)
    require(end is not None, "unclosed YAML front matter")
    return "".join(lines[end + 1:])


def copy_block_payload(block: FencedBlock) -> str:
    return normalize_lf(block.body).removesuffix("\n")


def task_matches(heading: str, expected: str | None) -> bool:
    if expected is None:
        return not heading.strip()
    match = TASK_HEADING.match(heading)
    return match is not None and match["number"] == expected


def normalize_visible_prose(text: str) -> str:
    compact = " ".join(text.split())
    return re.sub(
        r"(?<=[，。！？、；：])\s+|\s+(?=[，。！？、；：])",
        "",
        compact,
    )


def paragraph_before_line(lines: list[str], line: int) -> str:
    previous = list(lines[:line - 1])
    while previous and not previous[-1].strip():
        previous.pop()
    paragraph: list[str] = []
    while previous and previous[-1].strip():
        paragraph.append(previous.pop())
    return normalize_visible_prose(" ".join(reversed(paragraph)))


def refinement_exercise_section(text: str, exercise: int) -> tuple[str, str]:
    body = markdown_body(text)
    visible = mask_fenced_content(mask_comments_outside_fences(body))
    headings = list(ATX_HEADING.finditer(visible))
    matches = []
    for index, heading in enumerate(headings):
        if len(heading["marks"]) != 2 or exercise_number(heading["title"]) != exercise:
            continue
        end = len(visible)
        for later in headings[index + 1:]:
            if len(later["marks"]) <= 2:
                end = later.start()
                break
        matches.append((body[heading.start():end], visible[heading.start():end]))
    require(
        len(matches) == 1,
        f"refinement exercise {exercise} must contain exactly one visible H2 section",
    )
    return matches[0]


def validate_refinement_copy_contract(
    source: str,
    text: str,
    page: Page,
    contract: RefinementCopyContract,
) -> None:
    instructions_blocks = tuple(
        block
        for block in page.fenced_blocks
        if (
            block.info == "text"
            and exercise_number(block.section) == contract.instructions_exercise
            and contract.instructions_heading in normalize_lf(block.body).splitlines()
        )
    )
    require(
        len(instructions_blocks) == 1,
        f"{source}: Exercise {contract.instructions_exercise} must contain exactly one "
        f"Instructions text block with {contract.instructions_heading!r}; "
        f"found {len(instructions_blocks)}",
    )

    _, visible_section = refinement_exercise_section(text, contract.exercise)
    require(
        f"`{contract.instructions_heading}`" in visible_section,
        f"{source}: refinement exercise must visibly name {contract.instructions_heading!r}",
    )

    section_blocks = tuple(
        block
        for block in page.fenced_blocks
        if exercise_number(block.section) == contract.exercise
    )
    prompt_blocks = tuple(
        block
        for block in section_blocks
        if block.info == "text" and copy_block_payload(block) == contract.prompt
    )
    instruction_blocks = tuple(
        block
        for block in section_blocks
        if block.info == "text" and copy_block_payload(block) == contract.instruction
    )
    require(
        len(prompt_blocks) == 2,
        f"{source}: Exercise {contract.exercise} must contain exactly two standalone text blocks "
        f"for the repeated prompt; found {len(prompt_blocks)}",
    )
    require(
        len(instruction_blocks) == 1,
        f"{source}: Exercise {contract.exercise} must contain exactly one exact single-line "
        f"focused-instruction text block; found {len(instruction_blocks)}",
    )

    instruction_block = instruction_blocks[0]
    observe_block, retest_block = prompt_blocks
    ordered_targets = tuple(
        sorted((observe_block, instruction_block, retest_block), key=lambda block: block.line)
    )
    require(
        ordered_targets == (observe_block, instruction_block, retest_block),
        f"{source}: Exercise {contract.exercise} copy blocks must appear as "
        "observe prompt, focused instruction, re-test prompt",
    )
    for label, block in (
        ("focused instruction", instruction_block),
        ("observe prompt", observe_block),
        ("re-test prompt", retest_block),
    ):
        payload = copy_block_payload(block)
        require(
            "\n" not in payload,
            f"{source}: {label} must be one line with no embedded newline",
        )
    require(
        not copy_block_payload(instruction_block).startswith("- "),
        f"{source}: focused instruction must not include a leading '- ' bullet marker",
    )
    adjacent_body = mask_comments_outside_fences(markdown_body(text))
    adjacent_lines = adjacent_body.splitlines()
    instruction_context = paragraph_before_line(
        adjacent_lines, instruction_block.line,
    )
    missing_directions = [
        direction
        for direction in contract.instruction_directions
        if direction not in instruction_context
    ]
    require(
        not missing_directions
        and instruction_context.endswith(
            normalize_visible_prose(contract.instruction_leadin)
        ),
        f"{source}: focused instruction is missing exact last-item/Enter/paste guidance "
        f"as the final paragraph before its text block: {missing_directions}",
    )
    require(
        task_matches(observe_block.subsection, contract.observe_task)
        and observe_block.list_item == contract.observe_item,
        f"{source}: observe prompt is outside its required task/list item",
    )
    require(
        task_matches(instruction_block.subsection, contract.refinement_task)
        and instruction_block.list_item == contract.refinement_item,
        f"{source}: focused instruction is outside its required task/list item",
    )
    require(
        task_matches(retest_block.subsection, contract.refinement_task)
        and retest_block.list_item == contract.retest_item,
        f"{source}: re-test prompt is outside its required task/list item",
    )

    retest_context = paragraph_before_line(adjacent_lines, retest_block.line)
    require(
        retest_context.endswith(
            normalize_visible_prose(contract.retest_introduction)
        ),
        f"{source}: re-test prompt must immediately follow the save/new-Preview/repeat "
        f"directions {contract.retest_introduction!r}",
    )
    visible_lines = mask_fenced_content(adjacent_body).splitlines()
    for marker in contract.retest_precedes:
        marker_lines = [
            number
            for number, line in enumerate(visible_lines, 1)
            if marker in line
        ]
        require(
            len(marker_lines) == 1,
            f"{source}: re-test boundary marker {marker!r} must appear exactly once",
        )
        require(
            retest_block.line < marker_lines[0],
            f"{source}: re-test prompt must appear before {marker!r}",
        )


def validate_agent_copy_contract(
    blocks: tuple[FencedBlock, ...], contract: AgentCopyContract,
) -> None:
    section_blocks = tuple(
        block for block in blocks if exercise_number(block.section) == contract.section
    )
    for field in contract.fields:
        scoped = tuple(
            block for block in section_blocks
            if subsection_matches(block.subsection, field.subsection)
        )
        matches = tuple(
            block for block in scoped
            if block.info == "text"
            and normalize_lf(block.body).removesuffix("\n") == field.value
        )
        location = f"Exercise {contract.section}"
        if field.subsection is not None:
            location += f" / Task {field.subsection}" if field.subsection != "Agent" else " / Agent"
        require(
            len(matches) == 1,
            f"{contract.name}: {location} must contain exactly one standalone text block for "
            f"{field.label}; found {len(matches)}",
        )
    subsections = tuple({field.subsection for field in contract.fields})
    creation_blocks = (
        tuple(
            block for block in section_blocks
            if any(subsection_matches(block.subsection, subsection) for subsection in subsections)
        )
        if any(subsection is not None for subsection in subsections)
        else section_blocks
    )
    for block in creation_blocks:
        labels = {
            match["label"]
            for line in normalize_lf(block.body).splitlines()
            if (
                match := re.fullmatch(
                    r"\s*(?P<label>Name|Description|Schema name)\s*[:：].*",
                    line,
                )
            )
        }
        require(
            not ("Name" in labels and ({"Description", "Schema name"} & labels)),
            f"{contract.name}: agent creation contains a combined Name/Description or "
            "Name/Schema name text block",
        )


def lab_contract_checks(
    scopes: tuple[str, ...], pages: dict[str, Page], errors: list[str],
) -> None:
    try:
        validate_table_prompt_copy_contract(
            read(DOCS / "_layouts" / "default.html"),
            read(DOCS / "assets" / "site.js"),
            read(DOCS / "assets" / "site.css"),
        )
    except (OSError, SiteError) as error:
        errors.append(f"table prompt Copy contract: {error}")
    for bu in scopes:
        directory = BU_DIRECTORIES[bu]
        for source in sorted(page for page in pages if page.startswith(f"{directory}/")):
            text = read(DOCS / source)
            dataverse_table = DATAVERSE_IMPORT_MARKDOWN_TABLES.get(source)
            if dataverse_table is not None:
                try:
                    verify_dataverse_import_source(source, text, dataverse_table)
                except PagesVerificationError as error:
                    errors.append(str(error))
            if has_sharepoint_instruction(text):
                errors.append(f"{source}: executable SharePoint lab instructions are not allowed")
            fenced = "\n".join(pages[source].blocks)
            if ANTI_BOILERPLATE.search(fenced):
                errors.append(f"{source}: fenced Lab instructions contain prohibited immersion-breaking text")
            if "example.invalid" in text.casefold():
                errors.append(f"{source}: contains the placeholder email domain example.invalid")
        for slug in ("standard-01-create-agents", "copilot-01-policy-agent"):
            expected = PUBLIC_WEBSITE_COPY_BLOCKS[(bu, slug)]
            for locale in LOCALES:
                source = f"{directory}/{slug}/{locale}/index.md"
                if source not in pages:
                    continue
                try:
                    validate_public_website_copy_blocks(source, read(DOCS / source), expected)
                except SiteError as error:
                    errors.append(str(error))
        for locale in LOCALES:
            source = f"{directory}/copilot-01-policy-agent/{locale}/index.md"
            if source not in pages:
                continue
            try:
                validate_refinement_copy_contract(
                    source,
                    read(DOCS / source),
                    pages[source],
                    REFINEMENT_COPY_CONTRACTS[(bu, locale)],
                )
            except SiteError as error:
                errors.append(str(error))
        for slug in AGENT_CREATION_SLUGS:
            for locale in LOCALES:
                source = f"{directory}/{slug}/{locale}/index.md"
                if source not in pages:
                    errors.append(f"{source}: missing page for agent creation contract")
                    continue
                for contract in agent_copy_contracts(bu, slug, locale):
                    try:
                        validate_agent_copy_contract(pages[source].fenced_blocks, contract)
                    except SiteError as error:
                        errors.append(f"{source}: {error}")
        for locale in LOCALES:
            copilot_source = (
                f"{directory}/copilot-01-policy-agent/{locale}/index.md"
            )
            standard_source = (
                f"{directory}/standard-01-create-agents/{locale}/index.md"
            )
            teams_source = (
                f"{directory}/copilot-04-evaluate-publish/{locale}/index.md"
            )
            checks = (
                (
                    copilot_source,
                    lambda: validate_suggested_prompt_copy(
                        read(DOCS / copilot_source),
                        pages[copilot_source],
                        bu,
                        locale,
                        slug="copilot-01-policy-agent",
                    ),
                ),
                (
                    standard_source,
                    lambda: validate_suggested_prompt_copy(
                        read(DOCS / standard_source),
                        pages[standard_source],
                        bu,
                        locale,
                        slug="standard-01-create-agents",
                    ),
                ),
                (
                    standard_source,
                    lambda: validate_standard_demo_copy(
                        read(DOCS / standard_source),
                        pages[standard_source],
                        bu,
                    ),
                ),
                (
                    teams_source,
                    lambda: validate_team_description_copy(
                        read(DOCS / teams_source),
                        pages[teams_source],
                        bu,
                    ),
                ),
            )
            for source, check in checks:
                try:
                    check()
                except (KeyError, SiteError) as error:
                    errors.append(f"{source}: {error}")
        tool = COPILOT_INVENTORY_TOOLS[bu]
        for locale in LOCALES:
            source = f"{directory}/{EQUIPMENT_SLUG}/{locale}/index.md"
            if source not in pages:
                continue
            text = read(DOCS / source)
            missing = [
                value
                for value in (
                    "Microsoft Dataverse",
                    "List rows from selected environment",
                    tool,
                    "1,500",
                )
                if value.casefold() not in text.casefold()
            ]
            if missing:
                errors.append(f"{source}: missing Dataverse inventory contract: {', '.join(missing)}")
            try:
                validate_dataverse_connector_ui(source, text)
            except SiteError as error:
                errors.append(str(error))
            if not configured_row_count_is_50(text):
                errors.append(f"{source}: Dataverse Row count must be configured as 50")
        landing = f"{directory}/{EQUIPMENT_SLUG}/index.md"
        if bu == "electronics" and landing in pages:
            try:
                validate_dataverse_connector_ui(landing, read(DOCS / landing))
            except SiteError as error:
                errors.append(str(error))
        for slug in (
            "standard-05-multi-agent-a2a",
            "copilot-05-multi-agent-a2a",
        ):
            for locale in LOCALES:
                source = f"{directory}/{slug}/{locale}/index.md"
                if source not in pages:
                    continue
                text = read(DOCS / source)
                sections = lab05_prompt_sections(text)
                if sections is None:
                    errors.append(f"{source}: Lab 05 must contain exactly five prompt scenario headings")
                    continue
                for heading, section in zip(
                    [match.group(0).strip() for match in LAB05_PROMPT_HEADINGS.finditer(text)],
                    sections,
                    strict=True,
                ):
                    if re.search(r"```text\n.+?\n```", section, re.S) is None:
                        errors.append(f"{source}: prompt heading '{heading}' lacks a text block")


@dataclass(frozen=True)
class LedgerEntry:
    label: str
    url: str


def http_url(value: str) -> bool:
    parts = urlsplit(value)
    return (
        parts.scheme in {"http", "https"} and bool(parts.hostname)
        and "@" not in parts.netloc and not re.search(r"[\s|\x00-\x1f]", value)
    )


def ledger_entries(path: Path) -> list[LedgerEntry]:
    entries = []
    for number, raw in enumerate(read(path).splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        columns = raw.split("|")
        require(len(columns) == 2, f"{path}:{number}: expected one label | url entry")
        label, url = map(str.strip, columns)
        require(bool(label) and http_url(url), f"{path}:{number}: invalid label or HTTP(S) URL")
        entries.append(LedgerEntry(label, url))
    require(bool(entries), f"external link ledger is empty: {path}")
    return entries


def youtube(url: str) -> bool:
    host = (urlsplit(url).hostname or "").casefold().rstrip(".")
    return any(host == domain or host.endswith(f".{domain}") for domain in ("youtube.com", "youtu.be", "youtube-nocookie.com"))


def video_url(url: str) -> bool:
    parts = urlsplit(url)
    host = (parts.hostname or "").casefold().rstrip(".")
    return youtube(url) or host == "vimeo.com" or host.endswith(".vimeo.com") or PurePosixPath(
        unquote(parts.path).lower()
    ).suffix in {".mp4", ".m4v", ".mov", ".webm", ".m3u8"}


def parse_link_results(entries: list[LedgerEntry], stdout: str) -> None:
    lines = stdout.splitlines()
    offset = 0
    for entry in entries:
        require(offset < len(lines), f"missing external link result for {entry.label}")
        line = lines[offset]
        if video_url(entry.url):
            require(youtube(entry.url), f"{entry.label}: no supported official-channel check for {entry.url}")
            prefix = f"[VIDEO] {entry.label}: "
            require(line.startswith(prefix), f"{entry.label}: no conclusive YouTube video check")
            fields = line.removeprefix(prefix).split(" | ", 6)
            require(len(fields) == 7 and fields[:2] == ["LIVE", "OFFICIAL"]
                    and bool(fields[2].strip())
                    and re.fullmatch(r"UC[0-9A-Za-z_-]{22}", fields[3]) is not None
                    and fields[4] == entry.url and fields[5] == "HTTP 200"
                    and fields[6].strip() not in {"", "None", "null"}
                    and not re.search(r"\bDEAD\b|!!CHECK-CHANNEL!!|parse error|\[VIDEO\]", line.removeprefix(prefix), re.I),
                    f"{entry.label}: unverified video result: {line}")
            offset += 1
            continue
        require(line == f"[200] {entry.label}", f"{entry.label}: expected exactly one HTTP 200 result; found {line!r}")
        require(offset + 2 < len(lines), f"{entry.label}: incomplete HTTP result")
        url_line, title_line = lines[offset + 1:offset + 3]
        url_prefix = f"    url: {entry.url}"
        if url_line != url_prefix:
            redirect_prefix = f"{url_prefix}  ->FINAL: "
            require(url_line.startswith(redirect_prefix), f"{entry.label}: mismatched result URL: {url_line!r}")
            final = url_line.removeprefix(redirect_prefix)
            require(http_url(final) and not video_url(final),
                    f"{entry.label}: invalid or unverified video redirect: {final!r}")
        require(title_line.startswith("    title: "), f"{entry.label}: malformed result title: {title_line!r}")
        offset += 3
    require(offset == len(lines), f"{len(lines) - offset} extra external link result line(s)")


def check_external_links(ledger: Path) -> int:
    entries = ledger_entries(ledger)
    checker = ROOT / ".github" / "skills" / "course-prep" / "scripts" / "link_check.py"
    result = subprocess.run(
        [sys.executable, "-B", str(checker), str(ledger.resolve())],
        capture_output=True, encoding="utf-8", cwd=ROOT, timeout=30 * len(entries) + 30, check=False,
    )
    require(result.returncode == 0 and not result.stderr.strip(),
            f"external checker exited {result.returncode}: {result.stderr.strip()}")
    parse_link_results(entries, result.stdout)
    return len(entries)


def git_diff_check() -> None:
    result = subprocess.run(
        ["git", "--no-pager", "diff", "--check", "HEAD", "--"],
        cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
    )
    require(result.returncode == 0, f"git diff --check exited {result.returncode}:\n{result.stdout}{result.stderr}")


def expect_site_error(check: Callable[[], object], expected: str) -> None:
    try:
        check()
    except (SiteError, PagesVerificationError) as error:
        require(expected in str(error), f"negative validator test failed for the wrong reason: {error}")
    else:
        raise SiteError(f"negative validator test unexpectedly accepted {expected}")


def validator_self_tests() -> None:
    expect_site_error(lambda: yaml_mapping('title: "unterminated'), "invalid YAML")
    expect_site_error(lambda: yaml_mapping("title: first\ntitle: second"), "duplicate YAML key")

    dataverse_relative = "retail/copilot-02-knowledge-tools-skills/en/index.md"
    dataverse_table = DATAVERSE_IMPORT_MARKDOWN_TABLES[dataverse_relative]
    dataverse_source = read(DOCS / dataverse_relative)
    verify_dataverse_import_source(
        dataverse_relative,
        dataverse_source,
        dataverse_table,
    )
    dataverse_details_end = dataverse_source.index("</details>") + len("</details>")
    dataverse_without_row_count = (
        dataverse_source[:dataverse_details_end]
        + dataverse_source[dataverse_details_end:].replace(
            "2. Confirm that the table contains **1,500 rows**.\n",
            "",
            1,
        )
    )
    dataverse_with_api_marker = dataverse_source.replace(
        "If fewer than 1,500 rows appear immediately after creation, wait briefly and refresh again.",
        "Open **API link to table data** for an extra check.\n\n"
        "If fewer than 1,500 rows appear immediately after creation, wait briefly and refresh again.",
        1,
    )
    dataverse_without_post_solutions = (
        dataverse_source[:dataverse_details_end]
        + dataverse_source[dataverse_details_end:].replace(
            "**Solutions**",
            "**Review**",
            1,
        )
    )
    dataverse_invalid_fixtures = (
        (
            dataverse_source.replace("<details>", "", 1),
            "exactly one un-attributed <details>",
        ),
        (
            dataverse_source.replace("<details>", "<details open=\"false\">", 1),
            "exactly one un-attributed <details>",
        ),
        (
            dataverse_source.replace(
                "<details>",
                "1. Select **Create with Excel or .CSV file**, then choose **Save and exit**.\n\n<details>",
                1,
            ),
            "exactly one primary Data workspace ordered-list entry",
        ),
        (
            dataverse_without_row_count,
            "post-import acceptance must confirm exactly 1,500 rows in a Markdown list item",
        ),
        (
            dataverse_with_api_marker,
            "removed Dataverse API marker reappeared: API link to table data",
        ),
        (
            dataverse_source.replace(
                "<details>",
                "Create with external data fallback duplicated here.\n\n<details>",
                1,
            ),
            "fallback action leaked into the primary path",
        ),
        (
            dataverse_source.replace(dataverse_table, "Wrong Table", 1),
            "exact table Display name copy fence",
        ),
        (
            dataverse_without_post_solutions,
            "post-import acceptance lead-in is missing Solutions",
        ),
    )
    for fixture, expected in dataverse_invalid_fixtures:
        expect_site_error(
            lambda source=fixture: verify_dataverse_import_source(
                dataverse_relative,
                source,
                dataverse_table,
            ),
            expected,
        )

    copy_expected = (
        "https://www.example.test/public-context",
        "Example public context",
        "Official public context; not company policy.",
    )
    copy_fixture = """## Exercise 1 - Add public website knowledge

1. Open **Knowledge** > **Add knowledge** > **Public websites**.
2. Add:

   ```text
   https://www.example.test/public-context
   ```

3. Name:

   ```text
   Example public context
   ```

4. Describe:

   ```text
   Official public context; not company policy.
   ```
"""
    validate_public_website_copy_blocks("fixture.md", copy_fixture, copy_expected)
    invalid_fixtures = (
        copy_fixture.replace(
            "   ```text\n   Example public context\n   ```",
            "`Example public context`",
        ),
        copy_fixture.replace(
            "   ```text\n   Example public context\n",
            "   ```\n   Example public context\n",
        ),
        copy_fixture.replace(
            "   ```text\n   Example public context\n",
            "   ```json\n   Example public context\n",
        ),
        copy_fixture.replace(
            "   ```text\n   https://www.example.test/public-context\n",
            "```text\nhttps://www.example.test/public-context\n",
        ),
        copy_fixture.replace(
            "   ```text\n   https://www.example.test/public-context\n",
            "   ~~~text\n   https://www.example.test/public-context\n",
        ),
        copy_fixture.replace(
            "   ```text\n"
            "   https://www.example.test/public-context\n"
            "   ```",
            "   ~~~text\n"
            "   ```text\n"
            "   https://www.example.test/public-context\n"
            "   ```\n"
            "   ~~~",
        ),
        copy_fixture.replace(
            "   ```text\n   Example public context\n   ```",
            "<!--\n   ```text\n   Example public context\n   ```\n-->",
        ),
        copy_fixture.replace(
            "   Example public context\n",
            "   Name: Example public context\n",
        ),
        copy_fixture.replace(
            "   Example public context\n",
            "   Example public context\n   Not a second field\n",
        ),
        copy_fixture.replace(
            "   Example public context\n",
            "   Example public context <!-- literal comment text -->\n",
        ),
    )
    for invalid_fixture in invalid_fixtures:
        expect_site_error(
            lambda fixture=invalid_fixture: validate_public_website_copy_blocks(
                "fixture.md", fixture, copy_expected,
            ),
            "missing an exact single-line",
        )

    relocated_copy_fixture = """## Exercise 1 - Add HR and public guidance

### Task 1.1 - Upload the HR guide

1. Open **Knowledge** > **Upload files**.
2. Enter:

   ```text
   https://www.example.test/public-context
   ```

### Task 1.2 - Add the public website

1. Open **Knowledge** > **Add knowledge** > **Public websites**.
2. Name:

   ```text
   Example public context
   ```

3. Describe:

   ```text
   Official public context; not company policy.
   ```
"""
    expect_site_error(
        lambda: validate_public_website_copy_blocks(
            "fixture.md", relocated_copy_fixture, copy_expected,
        ),
        "missing an exact single-line",
    )

    def refinement_fixture_page(text: str, language: str) -> Page:
        _, blocks, fenced_blocks = split_fences(markdown_body(text))
        return Page(language, "default", "", (), blocks, fenced_blocks)

    electronics_contract = REFINEMENT_COPY_CONTRACTS[("electronics", "zh-tw")]
    electronics_fixture = f"""---
layout: default
title: Fixture
lang: zh-Hant
---

## 練習 2 - Instructions

```text
# HR operations
- 使用者缺少角色時先詢問。
```

## 練習 6 - Observe and refine

### 任務 6.1 - Observe

```text
{electronics_contract.prompt}
```

### 任務 6.2 - Refine

開啟 {electronics_contract.instruction_leadin}

```text
{electronics_contract.instruction}
```

{electronics_contract.retest_introduction}

```text
{electronics_contract.prompt}
```

1. 先問角色。
"""
    electronics_page = refinement_fixture_page(electronics_fixture, "zh-Hant")
    validate_refinement_copy_contract(
        "electronics-fixture.md",
        electronics_fixture,
        electronics_page,
        electronics_contract,
    )
    invalid_refinement_fixtures = (
        electronics_fixture.replace(
            f"`{electronics_contract.instructions_heading}`",
            "HR operations",
        ),
        electronics_fixture.replace(
            electronics_contract.instruction_directions[0],
            f"Replace `{electronics_contract.instructions_heading}` with the following",
        ),
        electronics_fixture.replace(
            f"開啟 {electronics_contract.instruction_leadin}",
            f"開啟 {electronics_contract.instruction_leadin}\n\n"
            f"Replace the whole `{electronics_contract.instructions_heading}` section.",
        ),
        electronics_fixture.replace(
            f"```text\n{electronics_contract.instruction}\n```",
            "```text\nWrong payload before the real instruction.\n```\n\n"
            f"```text\n{electronics_contract.instruction}\n```",
        ),
        electronics_fixture.replace(
            "# HR operations\n",
            "# HR behavior\n",
            1,
        ),
        electronics_fixture.replace(
            electronics_contract.instruction,
            f"{electronics_contract.instruction[:35]}\n"
            f"{electronics_contract.instruction[35:]}",
        ),
        electronics_fixture.replace(
            electronics_contract.instruction,
            f"- {electronics_contract.instruction}",
        ),
        electronics_fixture.replace(
            electronics_contract.instruction,
            f"{electronics_contract.instruction}\n",
        ),
        electronics_fixture.replace(
            electronics_contract.instruction,
            REFINEMENT_COPY_CONTRACTS[("electronics", "en")].instruction,
        ),
        electronics_fixture.rsplit(
            f"```text\n{electronics_contract.prompt}\n```",
            1,
        )[0] + "\n",
        electronics_fixture.replace(
            f"```text\n{electronics_contract.instruction}\n```"
            f"\n\n{electronics_contract.retest_introduction}\n\n"
            f"```text\n{electronics_contract.prompt}\n```",
            f"```text\n{electronics_contract.prompt}\n```"
            f"\n\n{electronics_contract.retest_introduction}\n\n"
            f"```text\n{electronics_contract.instruction}\n```",
        ),
        electronics_fixture.replace(
            f"```text\n{electronics_contract.prompt}\n```\n\n"
            "1. 先問角色。",
            "1. 先問角色。\n\n"
            f"{electronics_contract.retest_introduction}\n\n"
            f"```text\n{electronics_contract.prompt}\n```",
        ),
    )
    invalid_refinement_errors = (
        "must visibly name",
        "last-item/Enter/paste guidance",
        "last-item/Enter/paste guidance",
        "last-item/Enter/paste guidance",
        "Instructions text block",
        "focused-instruction text block",
        "focused-instruction text block",
        "focused-instruction text block",
        "focused-instruction text block",
        "two standalone text blocks",
        "copy blocks must appear as",
        "re-test prompt must appear before",
    )
    for invalid_fixture, expected_error in zip(
        invalid_refinement_fixtures, invalid_refinement_errors, strict=True,
    ):
        invalid_page = refinement_fixture_page(invalid_fixture, "zh-Hant")
        expect_site_error(
            lambda fixture=invalid_fixture, page=invalid_page: (
                validate_refinement_copy_contract(
                    "electronics-fixture.md",
                    fixture,
                    page,
                    electronics_contract,
                )
            ),
            expected_error,
        )

    copilot_source = (
        "retail/copilot-01-policy-agent/en/index.md"
    )
    copilot_fixture = """## Exercise 1 - Add public website knowledge

1. Open **Knowledge** > **Add knowledge** > **Public websites**.
2. Turn off **Search all websites** first. New agents enable this setting by default, and it cannot accept a specific URL while on. Turn the toggle off here, or select `×` on the **Search all websites** chip in **Knowledge**.
3. Enter:

   ```text
   https://www.example.test/public-context
   ```

4. Name:

   ```text
   Example public context
   ```

5. Describe:

   ```text
   Official public context; not company policy.
   ```
"""
    validate_public_website_copy_blocks(
        copilot_source,
        copilot_fixture,
        copy_expected,
    )
    validate_public_website_copy_blocks(
        copilot_source,
        copilot_fixture
        + "\n10. ```sh\n"
          "    example\n"
          "    ```\n",
        copy_expected,
    )
    validate_public_website_copy_blocks(
        "retail/standard-01-create-agents/en/index.md",
        copy_fixture,
        copy_expected,
    )
    for localized_disable in (
        "If Search all websites is on, turn it off.",
        "先關閉 **Search all websites**。",
        "先关闭 **Search all websites**。",
        "Turn off\n   **Search all websites** first.",
    ):
        validate_public_website_copy_blocks(
            copilot_source,
            copilot_fixture.replace(
                "Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.",
                localized_disable,
            ),
            copy_expected,
        )
        require(
            has_search_all_disable_action(localized_disable),
            f"valid disable action was rejected: {localized_disable}",
        )
    validate_public_website_copy_blocks(
        copilot_source,
        copilot_fixture.replace(
            "Open **Knowledge** > **Add knowledge** > **Public websites**.",
            "To add Public websites, select **Add knowledge** > "
            "**Public websites**.",
        ),
        copy_expected,
    )
    for invalid_disable in (
        "Keep Search all websites off.",
        "Do not turn off Search all websites.",
        "If Search all websites is not on, turn it off.",
        "如果 Search all websites 已开启，关闭 Teams 通知。",
        "如果 Search all websites 已开启，关闭此开关旁边的 Teams 通知。",
        "若已开启，请关闭。",
    ):
        require(
            not has_search_all_disable_action(invalid_disable),
            f"invalid disable action was accepted: {invalid_disable}",
        )
    require(
        has_search_all_enable_action("Turn on Search all websites again."),
        "re-enable action with 'again' was not detected",
    )
    require(
        not has_search_all_disable_action(
            "Do not, under any circumstances, turn off Search all websites."
        ),
        "negated comma-delimited disable instruction was accepted",
    )
    for obsolete in (
        "Uncheck Search all websites.",
        "Clear or disable Search all websites.",
        "不勾選 Search all websites。",
        "取消勾選 Search all websites。",
        "清除 Search all websites。",
        "不勾选 Search all websites。",
        "取消勾选 Search all websites。",
    ):
        require(
            has_obsolete_search_all_wording(obsolete),
            f"obsolete Search all websites wording was not detected: {obsolete}",
        )
    require(
        not has_obsolete_search_all_wording(
            "Keep the Search all websites explanation clear."
        ),
        "adjectival clear was treated as an obsolete action",
    )

    invalid_copilot_ordering = (
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first. New agents enable this "
                "setting by default, and it cannot accept a specific URL while on. "
                "Turn the toggle off here, or select `×` on the **Search all "
                "websites** chip in **Knowledge**.\n",
                "",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first. New agents enable this "
                "setting by default, and it cannot accept a specific URL while on. "
                "Turn the toggle off here, or select `×` on the **Search all "
                "websites** chip in **Knowledge**.\n3. Enter:\n",
                "2. Enter:\n",
            ).replace(
                "4. Name:\n",
                "3. Turn off **Search all websites** first.\n4. Name:\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first. New agents enable this "
                "setting by default, and it cannot accept a specific URL while on. "
                "Turn the toggle off here, or select `×` on the **Search all "
                "websites** chip in **Knowledge**.\n3. Enter:\n",
                "2. Turn off **Search all websites** first, then enter:\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Keep **Search all websites** off.",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Do not turn off **Search all websites**.",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. More setup:\n   - Turn off **Search all websites** first.\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. ```text\n"
                "   Sample. Turn off Search all websites.\n"
                "   ```\n\n"
                "   ```sh\n"
                "   example\n"
                "   ```\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. Review:\n"
                "   <pre>Sample. Turn off Search all websites.</pre>\n",
            ),
            "code-only HTML",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. Review:\n"
                "   > ```text\n"
                "   > Sample. Turn off Search all websites.\n"
                "   > ```\n",
            ),
            "blockquote samples",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. Review example:\n\n"
                "       Sample. Turn off Search all websites.\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Do not do the following: Turn off Search all websites.",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. 不要這樣做：關閉 Search all websites。",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Do not do the following: Disable Search all websites.",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Leave Search all websites off.",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. - Turn off **Search all websites** first.",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. <!-- Turn off **Search all websites** first. -->\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "1. Open **Knowledge** > **Add knowledge** > **Public websites**.",
                "1. <span hidden>Open **Knowledge** > **Add knowledge** > "
                "**Public websites**.</span>",
            ),
            "code-only HTML",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first."
                " New agents enable this setting by default, and it cannot accept "
                "a specific URL while on. Turn the toggle off here, or select `×` "
                "on the **Search all websites** chip in **Knowledge**.\n",
                "2. Read:\n\n"
                "   ```text\n"
                "   Turn off Search all websites first.\n"
                "   ```\n",
            ),
            "must be disabled",
        ),
        (
            copilot_fixture.replace(
                "Open **Knowledge** > **Add knowledge** > **Public websites**.",
                "Upload the HR guide through **Add knowledge**.",
            ).replace(
                "2. Turn off",
                "2. Open **Public websites**.\n3. Turn off",
            ),
            "must be in one direct",
        ),
        (
            copilot_fixture.replace(
                "3. Enter:\n",
                "3. Turn on **Search all websites**, then enter:\n",
            ),
            "must not be enabled",
        ),
        (
            copilot_fixture.replace(
                "3. Enter:\n",
                "3. Recheck:\n   - Turn on **Search all websites**.\n4. Enter:\n",
            ),
            "must not be enabled",
        ),
        (
            copilot_fixture.replace(
                "3. Enter:\n",
                "3. Review:\n\n"
                "   + Turn on **Search all websites**\n\n"
                "   Enter:\n",
            ),
            "must not be enabled",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Turn off **Search all websites** first. "
                "Clear or disable **Search all websites**.",
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Turn off **Search all websites** first; "
                "Search all websites 取消勾选。",
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Turn off **Search all websites** first; "
                "将 Search all websites 取消勾选。",
            ),
            "obsolete checkbox or clear wording",
        ),
        (
            copilot_fixture.replace(
                "2. Turn off **Search all websites** first.",
                "2. Turn off **Search all websites** first; "
                "keep Search all websites unchecked.",
            ),
            "obsolete checkbox or clear wording",
        ),
    )
    for invalid_fixture, expected_error in invalid_copilot_ordering:
        expect_site_error(
            lambda fixture=invalid_fixture: validate_public_website_copy_blocks(
                copilot_source,
                fixture,
                copy_expected,
            ),
            expected_error,
        )

    automotive_contract = REFINEMENT_COPY_CONTRACTS[("automotive", "en")]
    automotive_fixture = f"""---
layout: default
title: Fixture
lang: en
---

## Exercise 1 - Instructions

```text
# HR conversation
- Ask one missing fact at a time.
```

## Exercise 4 - Refine

1. Ask:

   ```text
   {automotive_contract.prompt}
   ```

2. Record the behavior.
3. If needed, open {automotive_contract.instruction_leadin}

   ```text
   {automotive_contract.instruction}
   ```

{automotive_contract.retest_introduction}

   ```text
   {automotive_contract.prompt}
   ```

   - answer `Shop Floor`;
   - answer `HQ / Vehicle Engineering`, then `Yes`;
   - answer `HQ / Vehicle Engineering`, then `No`.
"""
    automotive_page = refinement_fixture_page(automotive_fixture, "en")
    validate_refinement_copy_contract(
        "automotive-fixture.md",
        automotive_fixture,
        automotive_page,
        automotive_contract,
    )
    misplaced_retest = automotive_fixture.replace(
        automotive_contract.retest_introduction,
        automotive_contract.retest_introduction.replace("4.", "3.", 1),
        1,
    )
    misplaced_retest_contract = replace(
        automotive_contract,
        retest_introduction=automotive_contract.retest_introduction.replace(
            "4.", "3.", 1,
        ),
    )
    expect_site_error(
        lambda: validate_refinement_copy_contract(
            "automotive-fixture.md",
            misplaced_retest,
            refinement_fixture_page(misplaced_retest, "en"),
            misplaced_retest_contract,
        ),
        "re-test prompt is outside its required task/list item",
    )
    full_auto_retest_block = (
        f"   ```text\n   {automotive_contract.prompt}\n   ```"
    )
    prefix, separator, suffix = automotive_fixture.rpartition(full_auto_retest_block)
    require(bool(separator), "Automotive re-test fixture block is missing")
    auto_two_space_retest = (
        prefix
        + full_auto_retest_block.replace("   ", "  ")
        + suffix
    )
    expect_site_error(
        lambda: validate_refinement_copy_contract(
            "automotive-fixture.md",
            auto_two_space_retest,
            refinement_fixture_page(auto_two_space_retest, "en"),
            automotive_contract,
        ),
        "re-test prompt is outside its required task/list item",
    )
    auto_hq_before_retest = automotive_fixture.replace(
        f"   ```text\n   {automotive_contract.prompt}\n   ```\n\n"
        "   - answer `Shop Floor`;\n"
        "   - answer `HQ / Vehicle Engineering`, then `Yes`;\n",
        "   - answer `HQ / Vehicle Engineering`, then `Yes`;\n\n"
        f"{automotive_contract.retest_introduction}\n\n"
        f"   ```text\n   {automotive_contract.prompt}\n   ```\n\n"
        "   - answer `Shop Floor`;\n",
    )
    expect_site_error(
        lambda: validate_refinement_copy_contract(
            "automotive-fixture.md",
            auto_hq_before_retest,
            refinement_fixture_page(auto_hq_before_retest, "en"),
            automotive_contract,
        ),
        "re-test prompt must appear before '- answer `HQ / Vehicle Engineering`, then `Yes`;'",
    )

    retail_contract = REFINEMENT_COPY_CONTRACTS[("retail", "en")]
    retail_fixture = f"""---
layout: default
title: Fixture
lang: en
---

## Exercise 1 - Instructions

```text
# Conversation
- Ask one missing fact at a time.
```

## Exercise 5 - Refine

### Task 5.1 - Observe

```text
{retail_contract.prompt}
```

### Task 5.2 - Refine

Open {retail_contract.instruction_leadin}

```text
{retail_contract.instruction}
```

{retail_contract.retest_introduction}

```text
{retail_contract.prompt}
```

After replying `Store staff`.
"""
    validate_refinement_copy_contract(
        "retail-fixture.md",
        retail_fixture,
        refinement_fixture_page(retail_fixture, "en"),
        retail_contract,
    )
    retail_prompt_before_intro = retail_fixture.replace(
        f"{retail_contract.retest_introduction}\n\n"
        f"```text\n{retail_contract.prompt}\n```",
        f"```text\n{retail_contract.prompt}\n```\n\n"
        f"{retail_contract.retest_introduction}",
    )
    expect_site_error(
        lambda: validate_refinement_copy_contract(
            "retail-fixture.md",
            retail_prompt_before_intro,
            refinement_fixture_page(retail_prompt_before_intro, "en"),
            retail_contract,
        ),
        "must immediately follow the save/new-Preview/repeat directions",
    )
    retail_prompt_after_h1 = retail_fixture.replace(
        f"```text\n{retail_contract.prompt}\n```\n\n"
        "After replying `Store staff`.",
        f"# Follow-up\n\n```text\n{retail_contract.prompt}\n```\n\n"
        "After replying `Store staff`.",
    )
    expect_site_error(
        lambda: validate_refinement_copy_contract(
            "retail-fixture.md",
            retail_prompt_after_h1,
            refinement_fixture_page(retail_prompt_after_h1, "en"),
            retail_contract,
        ),
        "two standalone text blocks",
    )

    for separator in (
        "\nBreak between setup lists.\n\n",
        "\n\n Break between setup lists.\n",
    ):
        split_fixture = copilot_fixture.replace(
            "2. Turn off **Search all websites** first. New agents enable this "
            "setting by default, and it cannot accept a specific URL while on. "
            "Turn the toggle off here, or select `×` on the **Search all "
            "websites** chip in **Knowledge**.\n",
            "2. Turn off **Search all websites** first.\n" + separator,
        )
        expect_site_error(
            lambda fixture=split_fixture: validate_public_website_copy_blocks(
                copilot_source,
                fixture,
                copy_expected,
            ),
            "must be in one direct setup list item",
        )

    split_payload_fixture = copilot_fixture.rsplit("   ```text\n", 1)
    require(
        len(split_payload_fixture) == 2,
        "split payload fixture setup failed",
    )
    split_payload_fixture = (
        split_payload_fixture[0]
        + "   ```python\n"
        + split_payload_fixture[1]
        + "\n\nDetached description copy.\n\n"
        "1. Use a copy block in another list:\n\n"
        "   ```text\n"
        f"   {copy_expected[2]}\n"
        "   ```\n"
    )
    expect_site_error(
        lambda: validate_public_website_copy_blocks(
            copilot_source,
            split_payload_fixture,
            copy_expected,
        ),
        "must share one visible top-level ordered list",
    )
    split_tilde_fixture = split_payload_fixture.replace(
        "   ```python\n",
        "   ~~~text\n",
        1,
    ).replace(
        "   ```\n\n\nDetached description copy.",
        "   ~~~\n\n\nDetached description copy.",
        1,
    )
    expect_site_error(
        lambda: validate_public_website_copy_blocks(
            copilot_source,
            split_tilde_fixture,
            copy_expected,
        ),
        "must share one visible top-level ordered list",
    )
    validate_public_website_copy_blocks(
        copilot_source,
        copilot_fixture.replace(
            "3. Enter:\n\n   ```text\n",
            "3. Review:\n"
            "   - Nested note.\n\n"
            "   Enter:\n\n"
            "   ```text\n",
        ),
        copy_expected,
    )

    table_copy_layout = "\n".join(
        (
            "site.js?v=20261209-1",
            f"site.css?v={SITE_CSS_VERSION}",
        )
    )
    table_copy_script = "\n".join(
        (
            "function addTablePromptCopyButtons(win, doc) {}",
            "function singlePromptCode(cell) {}",
            "colSpan !== 1; rowSpan !== 1;",
            "nav.clipboard.writeText",
            "doc.execCommand(\"copy\")",
            "aria-live aria-atomic",
            *(repr(header) for header in TABLE_PROMPT_HEADERS),
        )
    )
    table_copy_styles = "\n".join(
        (
            ".prompt-cell-wrap {}",
            ".copy-btn.table-copy-btn {}",
            ".markdown-body details {}",
            ".markdown-body details > summary {}",
            ".markdown-body details > summary:focus-visible {}",
            ".markdown-body details > div {}",
            ".sr-only {}",
            "@media (max-width: 640px) {}",
        )
    )
    validate_table_prompt_copy_contract(
        table_copy_layout, table_copy_script, table_copy_styles,
    )
    expect_site_error(
        lambda: validate_table_prompt_copy_contract(
            table_copy_layout.replace(
                "site.js?v=20261209-1",
                "site.js?v=20261208-2",
            ),
            table_copy_script,
            table_copy_styles,
        ),
        "table prompt Copy enhancement script",
    )
    expect_site_error(
        lambda: validate_table_prompt_copy_contract(
            table_copy_layout.replace(
                f"site.css?v={SITE_CSS_VERSION}",
                "site.css?v=20261209-1",
            ),
            table_copy_script,
            table_copy_styles,
        ),
        "table prompt Copy stylesheet cache",
    )
    expect_site_error(
        lambda: validate_table_prompt_copy_contract(
            table_copy_layout,
            table_copy_script.replace(repr("提示"), repr("missing header")),
            table_copy_styles,
        ),
        "missing table prompt header: 提示",
    )
    expect_site_error(
        lambda: validate_table_prompt_copy_contract(
            table_copy_layout,
            table_copy_script.replace(
                "function singlePromptCode(cell) {}",
                "missing-single-prompt-function",
            ),
            table_copy_styles,
        ),
        "table prompt Copy contract marker",
    )
    expect_site_error(
        lambda: validate_table_prompt_copy_contract(
            table_copy_layout,
            table_copy_script,
            table_copy_styles.replace(".copy-btn.table-copy-btn", ".missing"),
        ),
        "missing table prompt Copy style",
    )

    selector = "electronics-manufacturing/standard-01-create-agents/index.md"
    retail_selector = "retail/standard-01-create-agents/index.md"
    selector_site = Site(
        Config("/PL-7008", "https://moneyyu.github.io", set()),
        {selector, retail_selector},
    )
    selector_page = Page("en", "default", "", (), ())
    absolute_selector_page = Page(
        "en",
        "default",
        "",
        (
            MarkdownLink(
                "https://moneyyu.github.io/PL-7008/"
                "electronics-manufacturing/standard-01-create-agents/"
            ),
            MarkdownLink(
                "https://moneyyu.github.io/PL-7008/"
                "electronics-manufacturing/standard-02-manage-topics/index.html"
            ),
        ),
        (),
    )
    dot_segment_selector_page = Page(
        "en",
        "default",
        "",
        (
            MarkdownLink(
                "https://moneyyu.github.io/PL-7008/"
                "electronics-manufacturing/standard-01-create-agents//../"
            ),
            MarkdownLink(
                "https://moneyyu.github.io/PL-7008/"
                "retail/standard-01-create-agents/"
            ),
        ),
        (),
    )
    double_slash_localized_page = Page(
        "en",
        "default",
        "",
        (
            MarkdownLink(
                "https://moneyyu.github.io/PL-7008/"
                "electronics-manufacturing/standard-01-create-agents/en//../"
            ),
        ),
        (),
    )
    require(len(LANGUAGE_SELECTOR_PAGES) == 30, "selector inventory must contain all 30 pages")
    require(
        normalize_browser_path("/a//../") == "/a/",
        "browser path normalization collapsed an empty segment before '..'",
    )
    require(
        normalize_browser_path("/a/en//../") == "/a/en/",
        "browser path normalization collapsed a localized empty segment",
    )
    require(
        page_links_to(selector_site, selector_page, {selector}, selector),
        "resolved relative selector link was not detected",
    )
    require(
        page_links_to(selector_site, absolute_selector_page, set(), selector),
        "same-origin absolute selector link was not detected",
    )
    require(
        linked_language_selector_pages(
            selector_site, dot_segment_selector_page, set(),
        ) == (selector, retail_selector),
        "cross-industry or dot-segment selector link was not detected",
    )
    require(
        not linked_language_selector_pages(
            selector_site, double_slash_localized_page, set(),
        ),
        "double slash before '..' incorrectly resolved to a selector page",
    )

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
    prompt_fixture_parts = [
        "## Exercise 3 - Configure the opening experience",
        "Open **More options (`…`)** > **Settings** > **Greeting & prompts**.",
        "Select **Done**, then select the toolbar **Save** icon.",
        "",
        "**Greeting message**",
        "```text",
        COPILOT_GREETINGS["retail"],
        "```",
    ]
    for pair in RETAIL_COPILOT_PROMPTS:
        prompt_fixture_parts.extend((
            "",
            "**Title**",
            "```text",
            pair.title,
            "```",
            "",
            "**Message**",
            "```text",
            pair.message,
            "```",
        ))
    prompt_fixture = "\n".join(prompt_fixture_parts) + "\n"
    _, prompt_bodies, prompt_fences = split_fences(prompt_fixture)
    prompt_page = Page(
        "en",
        "default",
        "",
        (),
        prompt_bodies,
        prompt_fences,
    )
    validate_suggested_prompt_copy(
        prompt_fixture,
        prompt_page,
        "retail",
        "en",
        slug="copilot-01-policy-agent",
    )
    wrong_fence_fixture = prompt_fixture.replace(
        f"```text\n{RETAIL_COPILOT_PROMPTS[0].title}\n```",
        f"```prompt\n{RETAIL_COPILOT_PROMPTS[0].title}\n```",
        1,
    )
    _, wrong_bodies, wrong_fences = split_fences(wrong_fence_fixture)
    expect_site_error(
        lambda: validate_suggested_prompt_copy(
            wrong_fence_fixture,
            Page("en", "default", "", (), wrong_bodies, wrong_fences),
            "retail",
            "en",
            slug="copilot-01-policy-agent",
        ),
        "exactly one ordered copy-block sequence",
    )
    expect_site_error(
        lambda: validate_suggested_prompt_copy(
            prompt_fixture.replace(
                "Open **More options (`…`)**",
                "2. Open **More options (`…`)**",
                1,
            ),
            prompt_page,
            "retail",
            "en",
            slug="copilot-01-policy-agent",
        ),
        "restarts an ordered list at step(s) 2",
    )
    team_fixture = "\n".join((
        "## Exercise 7 - Publish",
        "**Short description**",
        "```text",
        TEAM_DESCRIPTIONS["retail"][0],
        "```",
        "**Long description**",
        "```text",
        TEAM_DESCRIPTIONS["retail"][1],
        "```",
        "",
    ))
    _, team_bodies, team_fences = split_fences(team_fixture)
    validate_team_description_copy(
        team_fixture,
        Page("en", "default", "", (), team_bodies, team_fences),
        "retail",
    )
    expect_site_error(
        lambda: validate_team_description_copy(
            team_fixture.replace("**Long description**", "**Description**"),
            Page("en", "default", "", (), team_bodies, team_fences),
            "retail",
        ),
        "exactly one Short description and one Long description label",
    )
    require(
        all(len(short) <= 80 for short, _ in TEAM_DESCRIPTIONS.values()),
        "Teams Short description contract exceeds 80 characters",
    )

    contract = AgentCopyContract(
        1,
        "Fixture Agent",
        (
            AgentCopyField("Name", "Fixture Agent", "1.1"),
            AgentCopyField("Description", "Fixture description.", "1.1"),
        ),
    )
    valid_blocks = (
        FencedBlock("text", "Fixture Agent\n", "Exercise 1 - Create the agent", "Task 1.1 - Create"),
        FencedBlock(
            "text", "Fixture description.\n",
            "Exercise 1 - Create the agent", "Task 1.1 - Create",
        ),
    )
    validate_agent_copy_contract(valid_blocks, contract)
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                FencedBlock("", "Fixture Agent\n", "Exercise 1 - Create", "Task 1.1 - Create"),
                valid_blocks[1],
            ),
            contract,
        ),
        "standalone text block for Name",
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                FencedBlock(
                    "text", "Fixture Agent\n\n",
                    "Exercise 1 - Create", "Task 1.1 - Create",
                ),
                valid_blocks[1],
            ),
            contract,
        ),
        "standalone text block for Name",
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                FencedBlock("text", "Fixture Agent\n", "Agent overview", ""),
                valid_blocks[1],
            ),
            contract,
        ),
        "standalone text block for Name",
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                FencedBlock("text", "Fixture Agent\n", "Exercise 1 - Create", "Task 1.4 - Notes"),
                valid_blocks[1],
            ),
            contract,
        ),
        "standalone text block for Name",
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                *valid_blocks,
                FencedBlock(
                    "text", "Name: Fixture Agent\nDescription: Fixture description.\n",
                    "Exercise 1 - Create", "Task 1.1 - Create",
                ),
            ),
            contract,
        ),
        "combined Name/Description",
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                *valid_blocks,
                FencedBlock(
                    "text", "Name：Fixture Agent\nDescription：Fixture description.\n",
                    "Exercise 1 - Create", "Task 1.1 - Create",
                ),
            ),
            contract,
        ),
        "combined Name/Description",
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            (
                *valid_blocks,
                FencedBlock(
                    "text", "Name：Fixture Agent\nSchema name：fixtureagent\n",
                    "Exercise 1 - Create", "Task 1.1 - Create",
                ),
            ),
            contract,
        ),
        "combined Name/Description or Name/Schema name",
    )
    validate_agent_copy_contract(
        (
            FencedBlock(
                "text", "Name: Fixture Agent\nDescription: Fixture description.\n",
                "Agent overview", "",
            ),
            *valid_blocks,
        ),
        contract,
    )
    retail_copilot_contract = agent_copy_contracts(
        "retail", "copilot-01-policy-agent", "en",
    )[0]
    wrong_retail_task = tuple(
        FencedBlock(
            "text", f"{field.value}\n",
            "Exercise 1 - Create the retained main agent",
            "Task 1.2 - Confirm authentication",
        )
        for field in retail_copilot_contract.fields
    )
    expect_site_error(
        lambda: validate_agent_copy_contract(
            wrong_retail_task, retail_copilot_contract,
        ),
        "/ Task 1.1 must contain exactly one standalone text block",
    )
    _, parsed_blocks, parsed_fenced = split_fences(
        "## Exercise 1 - Create\n### Task 1.1 - Create\n```text\nFixture Agent\n```\n"
    )
    require(parsed_blocks == ("Fixture Agent\n",), "fenced block body parity changed")
    require(
        parsed_fenced == (
            FencedBlock(
                "text", "Fixture Agent\n",
                "Exercise 1 - Create", "Task 1.1 - Create",
                3, None,
            ),
        ),
        "fenced block metadata did not retain info language or headings",
    )
    comment_fixture = """<!--
## Exercise 99 - Hidden
### Task 99.1 - Hidden
```text
hidden field
```
-->
"""
    _, commented_blocks, commented_fenced = split_fences(comment_fixture)
    require(
        not commented_blocks and not commented_fenced,
        "HTML comments exposed fenced copy blocks to validation",
    )
    _, literal_comment_blocks, literal_comment_fenced = split_fences(
        "```text\n<!-- literal comment text -->\n```\n"
    )
    require(
        literal_comment_blocks == ("<!-- literal comment text -->\n",)
        and literal_comment_fenced[0].body == literal_comment_blocks[0],
        "literal HTML-comment syntax inside a code block was stripped",
    )

    hidden_nav = """{% if page.lang == 'en' %}
<nav><a href="{{ '/' | relative_url }}">Home</a></nav>
{% endif %}
"""
    rendered, _ = render_liquid_controls(hidden_nav, "zh-Hant")
    parser = LayoutLinks()
    parser.feed(rendered)
    require(not parser.targets, "locale-hidden navigation negative fixture was rendered")
    hidden_trimmed, _ = render_liquid_controls(
        "{%- if page.lang == 'en' -%}<nav><a href=\"{{ '/' | relative_url }}\">Home</a></nav>{%- endif -%}",
        "zh-Hans",
    )
    parser = LayoutLinks()
    parser.feed(hidden_trimmed)
    require(not parser.targets, "trimmed locale-hidden navigation negative fixture was rendered")
    expect_site_error(
        lambda: render_liquid_controls("{% unless page.lang == 'en' %}<nav></nav>{% endunless %}", "en"),
        "unsupported Liquid control tag",
    )
    late, late_state = render_liquid_controls(
        "{% assign lang_suffix = '' %}"
        "<nav><a href=\"{{ '/' | append: lang_suffix | relative_url }}\">Home</a></nav>"
        "{% if page.lang == 'zh-Hans' %}{% assign lang_suffix = 'zh-cn/' %}{% endif %}",
        "zh-Hans",
    )
    parser = LayoutLinks()
    parser.feed(late)
    require(len(parser.targets) == 1 and LIQUID_URL.fullmatch(parser.targets[0][0]) is not None,
            "late-assignment localized link fixture is malformed")
    frozen = LIQUID_URL.fullmatch(parser.targets[0][0])
    assert frozen is not None
    require(not frozen["localized"] and frozen["path"] == "/"
            and late_state["lang_suffix"] == "zh-cn/",
            "localized URL did not preserve the Liquid assignment state at emission")

    video = "https://youtu.be/OmJAtDFcSZY"
    entries = [LedgerEntry("video", video)]
    valid = (
        "[VIDEO] video: LIVE | OFFICIAL | Microsoft Mechanics | UCJ9905MRHxwLZ2jeNQGIWxA | "
        f"{video} | HTTP 200 | Build autonomous agents"
    )
    parse_link_results(entries, valid)
    expect_site_error(
        lambda: parse_link_results(entries, valid.replace(" | HTTP 200 | ", " | HTTP 000 | ")),
        "unverified video result",
    )
    checker = runpy.run_path(
        str(ROOT / ".github" / "skills" / "course-prep" / "scripts" / "link_check.py"),
        run_name="pl7008_link_check_self_test",
    )
    matches = checker["video_redirect_matches"]
    require(matches("https://www.youtube.com/watch?v=OmJAtDFcSZY", "OmJAtDFcSZY"),
            "same-video redirect negative fixture setup failed")
    require(not matches("https://www.youtube.com/", "OmJAtDFcSZY"),
            "video redirect to a non-video page was accepted")
    require(not matches("https://www.youtube.com/watch?v=aaaaaaaaaaa", "OmJAtDFcSZY"),
            "video redirect to a different video was accepted")
    require(not matches("https://www.youtube.com/results?search_query=OmJAtDFcSZY", "OmJAtDFcSZY"),
            "video ID in a YouTube results-page query was accepted")
    require(has_sharepoint_instruction("Open Connectors > SharePoint > Get items."),
            "SharePoint connector negative fixture was not rejected")
    require(has_sharepoint_instruction("Create a SharePoint site and list."),
            "SharePoint resource instruction negative fixture was not rejected")
    require(not has_sharepoint_instruction("This lab does not require a SharePoint site."),
            "negated SharePoint note was rejected")
    require(ANTI_BOILERPLATE.search("Training report only.") is not None,
            "anti-boilerplate negative fixture was not rejected")
    require(
        not has_sharepoint_instruction(
            "Do not open **Connectors** > **SharePoint** > **Get items** in this lab."
        ),
        "negated Markdown SharePoint connector instruction was rejected",
    )
    require(
        has_sharepoint_instruction("請建立 SharePoint 清單並固定站台。"),
        "Chinese SharePoint list instruction was not rejected",
    )
    require(
        has_sharepoint_instruction("Open https://contoso.sharepoint.com/sites/Operations."),
        "bare SharePoint URL instruction was not rejected",
    )
    require(
        has_sharepoint_instruction(
            "Open [the operations site](https://contoso.sharepoint.com/sites/Operations)."
        ),
        "Markdown SharePoint URL instruction was not rejected",
    )
    require(
        has_sharepoint_instruction("<https://contoso.sharepoint.com>"),
        "angle-bracketed SharePoint tenant-root URL was not rejected",
    )
    require(
        has_sharepoint_instruction(
            "[Open the operations site](<https://contoso.sharepoint.com>)"
        ),
        "angle-bracketed Markdown SharePoint tenant-root URL was not rejected",
    )
    require(
        has_sharepoint_instruction("//contoso.sharepoint.com/sites/Operations"),
        "scheme-relative SharePoint URL was not rejected",
    )
    require(
        has_sharepoint_instruction(
            "[Open the operations site](//contoso.sharepoint.com/sites/Operations)"
        ),
        "Markdown scheme-relative SharePoint URL was not rejected",
    )
    require(
        has_sharepoint_instruction("Do not use Outlook; create a SharePoint list first."),
        "an unrelated negation suppressed a later SharePoint instruction",
    )
    require(configured_row_count_is_50("| Row count | `50` |"),
            "exact Row count 50 negative fixture did not match")
    require(
        not configured_row_count_is_50(
            "| Row count | `500` |\n\nElsewhere the prose says Row count 50."
        ),
        "Row count 500 was accepted because of unrelated prose",
    )
    dataverse_ui_fixture = """## Exercise 3 - Configure one inventory tool

1. Open **Build** > **Tools** > **Add a tool**.
2. Under **Run a single action**, select **List rows from selected environment**.
3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.
4. Configure the action:

| **Environment** | Select the same approved environment containing Plant Tooling Inventory |
|---|---|
| **Table name** | Inventory table |

## Exercise 4 - Continue
"""
    dataverse_ui_source = (
        "automotive-manufacturing/copilot-02-knowledge-tools-skills/en/index.md"
    )
    validate_dataverse_connector_ui(dataverse_ui_source, dataverse_ui_fixture)
    for missing, expected in (
        ("Run a single action", "Run a single action"),
        ("List rows from selected environment", "List rows from selected environment"),
        ("Connector action", "Connector action"),
        ("select **Add**", "**Add**"),
        ("| **Environment** |", "Environment"),
    ):
        expect_site_error(
            lambda fixture=dataverse_ui_fixture.replace(missing, ""): (
                validate_dataverse_connector_ui(dataverse_ui_source, fixture)
            ),
            expected,
        )
    reordered_ui_fixture = dataverse_ui_fixture.replace(
        "2. Under **Run a single action**, select **List rows from selected environment**.\n"
        "3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.",
        "2. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.\n"
        "3. Under **Run a single action**, select **List rows from selected environment**.",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source, reordered_ui_fixture
        ),
        "ordered",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "List rows from selected environment",
                "Microsoft Dataverse > List rows",
            ),
        ),
        "stale",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "List rows from selected environment",
                "Microsoft Dataverse → List rows",
            ),
        ),
        "stale",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "List rows from selected environment",
                "List rows",
            ),
        ),
        "stale",
    )
    environment_row_fixture = (
        "| **Environment** | Select the same approved environment containing "
        "Plant Tooling Inventory |\n|---|---|\n| **Table name** | Inventory table |"
    )
    environment_before_add = dataverse_ui_fixture.replace(
        environment_row_fixture, ""
    ).replace(
        "3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.",
        f"{environment_row_fixture}\n"
        "3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source, environment_before_add
        ),
        "after",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "Plant Tooling Inventory", "Unrelated Inventory Table"
            ),
        ),
        "inventory table",
    )
    standalone_ui_labels = dataverse_ui_fixture.replace(
        "3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.",
        "3. Review the details pane.\n\n**Connector action**\n\n**Add**",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source, standalone_ui_labels
        ),
        "numbered",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "**Add a tool** details pane",
                "**Run a single action** picker",
            ),
        ),
        "details pane",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "then select **Add**", "and confirm **Add** is visible"
            ),
        ),
        "select **Add**",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "confirm that the item is a **Connector action**",
                "review the **Connector action**",
            ),
        ),
        "confirm the action type",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "confirm that the item is a **Connector action**",
                "confirm the Dataverse connection for the **Connector action**",
            ),
        ),
        "confirm the action type",
    )
    expect_site_error(
        lambda: validate_dataverse_connector_ui(
            dataverse_ui_source,
            dataverse_ui_fixture.replace(
                "3. In the **Add a tool** details pane, confirm that the item is a "
                "**Connector action**, then select **Add**.",
                "3. Open the **Add a tool** details pane for the **Connector action**, "
                "then select **Add**. After adding it, confirm the item is a "
                "**Connector action**.",
            ),
        ),
        "before the Add instruction",
    )
    prompt_fixture = "\n\n".join(
        f"### P{index} - case\n\n```text\nprompt {index}\n```"
        for index in range(1, 6)
    ) + "\n\n## Next exercise\n\n```text\nlater unrelated prompt\n```"
    sections = lab05_prompt_sections(prompt_fixture)
    require(sections is not None and all("```text" in section for section in sections),
            "valid Lab 05 prompt fixture was rejected")
    missing_last_prompt = prompt_fixture.replace(
        "### P5 - case\n\n```text\nprompt 5\n```",
        "### P5 - case\n\nNo prompt here.",
    )
    missing_sections = lab05_prompt_sections(missing_last_prompt)
    require(
        missing_sections is not None and "```text" not in missing_sections[-1],
        "a later unrelated fence was incorrectly assigned to Scenario 5",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", default="retail",
                        help="retail, electronics, automotive, comma-separated BUs, or all")
    parser.add_argument("--check-external-links", type=Path, metavar="LEDGER",
                        help="require a conclusive checker result for every label | url entry")
    args = parser.parse_args()
    requested = [value.strip() for value in args.scope.split(",") if value.strip()]
    if args.scope == "all":
        scopes = IMPLEMENTED_BUS
    else:
        require(bool(requested) and len(requested) == len(set(requested)),
                "scope must contain a non-empty comma-separated list without duplicates")
        scopes = tuple(requested)
    unknown = [bu for bu in scopes if bu not in BU_DIRECTORIES]
    if unknown:
        print(f"FAIL: unknown scope: {', '.join(unknown)}", file=sys.stderr)
        return 2
    errors: list[str] = []
    pages: dict[str, Page] = {}
    links: dict[str, set[str]] = {}
    try:
        validator_self_tests()
        print("PASS: validator negative fixtures - malformed YAML, duplicate YAML, hidden locale nav, "
              "and inconclusive video evidence rejected", flush=True)
        pages, links = validate_site(scopes, errors)
        lab_contract_checks(scopes, pages, errors)
    except (OSError, ValueError) as error:
        errors.append(f"site: {error}")
    for bu in scopes:
        try:
            print(check_generated_structure(bu), flush=True)
            if bu in MANUFACTURING_DOWNLOADS:
                print(f"PASS: {bu} - all 27 files are generated", flush=True)
        except (OSError, ValueError) as error:
            errors.append(f"{bu} generated assets: {error}")
        try:
            if bu == "retail":
                retail_download_checks(pages, links, errors)
            else:
                manufacturing_download_checks(bu, pages, links, errors)
        except (*ASSET_FAILURES, SiteError) as error:
            errors.append(f"{bu} download integration: {error}")
    if args.check_external_links is not None:
        try:
            count = check_external_links(args.check_external_links)
            print(f"PASS: external links - {count} conclusive results for {count} ledger entries", flush=True)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            errors.append(f"external links: {error}")
    try:
        git_diff_check()
    except (OSError, ValueError) as error:
        errors.append(str(error))
    if errors:
        for error in dict.fromkeys(errors):
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    for bu in scopes:
        print(f"PASS: {bu} - {len(page_expected(bu))} Markdown pages; locale links, downloads, Skill parity, "
              "GitHub/Jekyll routes, and git diff --check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
