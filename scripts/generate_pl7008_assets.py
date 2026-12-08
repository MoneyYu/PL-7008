# /// script
# requires-python = "==3.12.13"
# dependencies = [
#     "openpyxl==3.1.5",
#     "Pillow==11.2.1",
#     "pypdf==7.1.1",
#     "pypdfium2==5.15.2",
#     "python-docx==1.2.0",
#     "reportlab==5.1.2",
# ]
# [tool.uv]
# # This generator draws text only; ReportLab's Pillow >=13 image dependency is not used.
# override-dependencies = ["Pillow==11.2.1"]
# ///
"""Generate or verify the PL-7008 lab downloads from pinned inputs."""

import argparse
import csv
import hashlib
import io
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from contextlib import closing
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from handbook_automotive import handbook_document as automotive_handbook_document
from handbook_electronics import handbook_document as electronics_handbook_document
from handbook_retail import handbook_document as retail_handbook_document
from leave_handbook_pdf import (
    BODY_INK_COVERAGE_MINIMUM,
    MAX_HANDBOOK_PAGES,
    MIN_HANDBOOK_PAGES,
    PAGE_MARGIN,
    Paragraph,
    build_handbook_pdf,
    handbook_expected_pages,
)

# Pin serializers before either Office or ReportLab modules are imported. OpenPyXL's
# optional lxml path and ReportLab's ASCIIHex encoding can emit different bytes for
# otherwise identical logical assets.
os.environ["OPENPYXL_LXML"] = "False"
os.environ["RL_useA85"] = "0"

ROOT = Path(__file__).resolve().parents[1]
PYTHON_VERSION = (3, 12, 13)
PACKAGE_INDEX = "https://packagefeedproxy.microsoft.io/pypi/simple/"
DEPENDENCIES = {
    "openpyxl": "3.1.5",
    "Pillow": "11.2.1",
    "pypdf": "7.1.1",
    "pypdfium2": "5.15.2",
    "python-docx": "1.2.0",
    "reportlab": "5.1.2",
}
BU_DIRECTORIES = {
    "retail": "retail",
    "electronics": "electronics-manufacturing",
    "automotive": "automotive-manufacturing",
}
IMPLEMENTED_BUS = ("retail", "electronics", "automotive")
LOCALES = ("en", "zh-tw", "zh-cn")
FONT_DIRECTORY = Path(r"C:\Windows\Fonts")
CJK_FONTS = {
    "zh-tw": (
        ("msjh.ttc", 21404172, "1fd5fc7046e0eea753988ee06d1a5a731df68475614e2174fbba9b4800f392ac"),
        ("msjhbd.ttc", 14441188, "7d55cd4801102131d991630cea74534dcf73a9fabf4a33e54fe05dfb4f5aa790"),
    ),
    "zh-cn": (
        ("msyh.ttc", 19704352, "d79c55e68b1131eea0cc1c47be4f572d964f28c682e143db2ad09c1e4cb07a3f"),
        ("msyhbd.ttc", 16883552, "4508821b3dffe01f0ef5e5326a3e60df705a44633858811f67b6982dce3f6ee6"),
    ),
}
FIXED_TIME = datetime(2000, 1, 1)
ZIP_TIME = (2000, 1, 1, 0, 0, 0)
DATA_ROW_COUNT = 1_500
ANTI_BOILERPLATE = re.compile(
    r"(?i)(?:example\.invalid|fictional training contact only|training report only|"
    r"fictional training data|for training only|fictitious|虛構的|虚构的|"
    r"僅供虛構訓練|仅限虚构培训|虛構訓練資料|虚构培训数据)"
)
SKILL_NAME = "store-equipment-recommendation"
CATALOG_SLUG = "standard-03-manage-knowledge"
TRACKER_SLUG = "standard-04-workflow-tools"
EQUIPMENT_SLUG = "copilot-02-knowledge-tools-skills"
CATALOG_FILE = "Mega-Sale-Product-Catalog.csv"
TRACKER_FILE = "Store-Issues-Tracker.xlsx"
POLICY_FILE = "Store-Equipment-Policy.pdf"
INVENTORY_FILE = "Store-Equipment-Inventory.csv"
SKILL_FILE = f"{SKILL_NAME}-skill.zip"
CATALOG_HEADERS = (
    "SKU", "ProductName", "Category", "UnitPrice", "PriceType", "DiscountPercent",
    "UnitsInStock", "MegaSaleEligible", "ExclusionReason",
)
INVENTORY_HEADERS = (
    "EquipmentID", "EquipmentName", "EquipmentType", "Location", "UnitsAvailable",
    "ManagerApprovalRequired", "AccessibilityNotes",
)
TRACKER_HEADERS = (
    "ReportID", "CreatedAt", "StoreCode", "IssueType", "ProductName", "Priority", "Details",
    "OwnerEmail", "Status",
)
ISSUE_TYPES = {
    "Out of stock", "Price label error", "Discount not applied at checkout", "Customer complaint", "Other",
}
ISSUE_PRIORITIES = {"Standard", "Urgent"}
ISSUE_STATUSES = {"Open", "In progress", "Resolved"}

ELECTRONICS_SKILL_NAME = "fixture-recommendation"
ELECTRONICS_LEAVE_FILE = "Employee-Leave-and-Benefits-Guide.pdf"
ELECTRONICS_PLAYBOOK_FILE = "Peak-Ramp-Playbook.pdf"
ELECTRONICS_EXECUTION_FILE = "Line-Execution-Guide.docx"
ELECTRONICS_FAQ_FILE = "Peak-Ramp-FAQ.docx"
ELECTRONICS_CATALOG_FILE = "FATP-Line-Catalog.csv"
ELECTRONICS_TRACKER_FILE = "Line-Incidents-Tracker.xlsx"
ELECTRONICS_POLICY_FILE = "Fixture-and-ESD-Policy.pdf"
ELECTRONICS_INVENTORY_FILE = "Plant-Fixture-Inventory.csv"
ELECTRONICS_SKILL_FILE = f"{ELECTRONICS_SKILL_NAME}-skill.zip"
ELECTRONICS_CATALOG_HEADERS = (
    "CatalogSKU", "ProductName", "PlantLineCode", "PlantCode", "Site", "LineCode",
    "ProductCategory", "ShiftModel", "PeakReadiness", "OwnerTeam",
)
ELECTRONICS_INVENTORY_HEADERS = (
    "EquipmentID", "EquipmentName", "EquipmentType", "PlantCode", "LineCode", "Location",
    "UnitsAvailable", "QualityApprovalRequired", "SafetyApprovalRequired",
    "AccessibilityNotes", "SafetyNotes",
)
ELECTRONICS_TRACKER_HEADERS = (
    "ReportID", "CreatedAt", "PlantLineCode", "IncidentType", "SKUNumber",
    "Priority", "IncidentDetails", "OwnerEmail", "Status",
)
ELECTRONICS_INCIDENT_TYPES = {
    "Safety/ESD event", "Yield drop", "Line stop", "AOI false reject", "Material shortage", "Other",
}
ELECTRONICS_INCIDENT_STATUSES = {"Open", "In progress", "Resolved"}
ELECTRONICS_PLANTS = ("TW-N1", "TW-C2", "TW-S3", "MY-P4")
ELECTRONICS_STATIONS = {
    "TW-N1": (
        *(f"N1-FATP-{number:02d}" for number in range(1, 9)),
        *(f"N1-SMT-{number:02d}" for number in range(1, 8)),
    ),
    "TW-C2": (
        *(f"C2-AOI-{number:02d}" for number in range(1, 9)),
        *(f"C2-SMT-{number:02d}" for number in range(1, 8)),
    ),
    "TW-S3": (
        *(f"S3-PWR-{number:02d}" for number in range(1, 9)),
        *(f"S3-FATP-{number:02d}" for number in range(1, 8)),
    ),
    "MY-P4": (
        *(f"P4-FATP-{number:02d}" for number in range(1, 9)),
        *(f"P4-SMT-{number:02d}" for number in range(1, 8)),
    ),
}
ELECTRONICS_STATION_ROWS = tuple(
    (plant, station) for plant in ELECTRONICS_PLANTS for station in ELECTRONICS_STATIONS[plant]
)
ELECTRONICS_BU_NAME = "Tailwind Traders Electronics Manufacturing BU"

AUTOMOTIVE_BU_NAME = "Tailwind Traders Automotive Manufacturing BU"
AUTOMOTIVE_LEAVE_FILE = "Employee-Leave-and-Benefits-Guide.pdf"
AUTOMOTIVE_PLAYBOOK_FILE = "Launch-Ramp-Playbook.pdf"
AUTOMOTIVE_EXECUTION_FILE = "Plant-Assembly-Execution-Guide.docx"
AUTOMOTIVE_FAQ_FILE = "Launch-Ramp-FAQ.docx"
AUTOMOTIVE_CATALOG_FILE = "EV-Program-Parts-Catalog.csv"
AUTOMOTIVE_TRACKER_FILE = "Plant-Quality-Issues-Tracker.xlsx"
AUTOMOTIVE_POLICY_FILE = "Tooling-and-HV-Safety-Policy.pdf"
AUTOMOTIVE_INVENTORY_FILE = "Plant-Tooling-Inventory.csv"
AUTOMOTIVE_SKILL_NAME = "tooling-recommendation"
AUTOMOTIVE_SKILL_FILE = f"{AUTOMOTIVE_SKILL_NAME}-skill.zip"
AUTOMOTIVE_CATALOG_HEADERS = (
    "PartCode", "PartName", "PlantLineCode", "PlantCode", "Site", "LineCode",
    "ProgramCategory", "VehicleProgram", "ShiftModel", "LaunchReadiness", "OwnerTeam",
)
AUTOMOTIVE_TRACKER_HEADERS = (
    "ReportID", "CreatedAt", "PlantStationCode", "DefectType", "VehicleProgram", "Priority",
    "IncidentDetails", "OwnerEmail", "Status",
)
AUTOMOTIVE_INVENTORY_HEADERS = (
    "EquipmentID", "EquipmentName", "EquipmentType", "PlantCode", "StationCode", "Location",
    "UnitsAvailable", "QualityApprovalRequired", "SafetyApprovalRequired", "AccessibilityNotes", "SafetyNotes",
)
AUTOMOTIVE_DEFECT_PRIORITIES = {
    "HV isolation fault": "Critical",
    "Battery thermal event": "Critical",
    "Brake/steering safety issue": "Critical",
    "Torque/traceability gap": "Urgent",
    "Water leak / ingress": "Urgent",
    "Cosmetic / trim defect": "Standard",
    "Other": "Standard",
}
AUTOMOTIVE_OWNER_EMAIL = "automotive-ops@tailwindtraders.com"
AUTOMOTIVE_SITES = {
    "TW-A1": "Taichung Body & Stamping",
    "TW-A2": "Changhua Final Assembly",
    "TW-A3": "Tainan Battery & Powertrain",
    "TH-A4": "Rayong EV Pack & Sub-assembly",
}
AUTOMOTIVE_LINES = {
    "L1-STAMP": "Body Structure",
    "L2-BATT": "EV Battery Pack",
    "L3-DRIV": "E-Drive Powertrain",
    "L4-ADAS": "ADAS & Cockpit Electronics",
    "L5-FINAL": "Final Assembly",
}
AUTOMOTIVE_READY_LINES = {
    "TW-A1": {"L1-STAMP"},
    "TW-A2": {"L4-ADAS", "L5-FINAL"},
    "TW-A3": {"L2-BATT", "L3-DRIV"},
    "TH-A4": {"L5-FINAL"},
}
AUTOMOTIVE_SHIFT_MODELS = (
    ("Day", "Day 班", "Day 班"),
    ("Day/Night", "Day/Night 輪班", "Day/Night 轮班"),
)
AUTOMOTIVE_TEAM_LABELS = ("Team", "團隊", "团队")
AUTOMOTIVE_STATIONS = {
    "TW-A1": tuple(f"A1-STAMP-{number:02d}" for number in range(1, 16)),
    "TW-A2": (
        *(f"A2-FINAL-{number:02d}" for number in range(1, 9)),
        *(f"A2-ADAS-{number:02d}" for number in range(1, 8)),
    ),
    "TW-A3": (
        *(f"A3-BAT-{number:02d}" for number in range(1, 9)),
        *(f"A3-DRIV-{number:02d}" for number in range(1, 8)),
    ),
    "TH-A4": (
        *(f"A4-BAT-{number:02d}" for number in range(1, 9)),
        *(f"A4-SUB-{number:02d}" for number in range(1, 8)),
    ),
}
AUTOMOTIVE_STATION_ROWS = tuple(
    (plant, station)
    for plant in ("TW-A1", "TW-A2", "TW-A3", "TH-A4")
    for station in AUTOMOTIVE_STATIONS[plant]
)
AUTOMOTIVE_BUILDS = {"EV-X1": "Rev B", "EV-X2": "Rev C"}

# The localized tuple order is English, Traditional Chinese, Simplified Chinese.
PRODUCTS = (
    (("Gentle Cleanser", "溫和潔顏乳", "温和洁面乳"), 0, 8, True),
    (("Daily Sunscreen", "日用防曬乳", "日用防晒乳"), 0, 19, True),
    (("Hydrating Serum", "保濕精華液", "保湿精华液"), 0, 20, True),
    (("Vitamin C Serum", "維他命 C 精華液", "维生素 C 精华液"), 0, 7, False),
    (("Overnight Mask", "晚安面膜", "睡眠面膜"), 0, 0, True),
    (("Aloe Face Gel", "蘆薈臉部凝膠", "芦荟面部凝胶"), 0, 48, True),
    (("Hand Cream", "護手霜", "护手霜"), 1, 12, True),
    (("Unscented Body Lotion", "無香身體乳", "无香身体乳"), 1, 28, True),
    (("Oat Body Wash", "燕麥沐浴乳", "燕麦沐浴露"), 1, 41, True),
    (("Travel Soap Set", "旅行香皂組", "旅行香皂套装"), 1, 5, False),
    (("Daily Shampoo", "日用洗髮精", "日用洗发水"), 2, 34, True),
    (("Gentle Conditioner", "溫和潤髮乳", "温和护发素"), 2, 16, True),
    (("Bamboo Hair Brush", "竹製梳子", "竹制梳子"), 2, 25, True),
    (("Scalp Tonic", "頭皮養護液", "头皮养护液"), 2, 14, False),
    (("Tinted Lip Balm", "潤色護唇膏", "润色护唇膏"), 3, 23, True),
    (("Pressed Powder", "定妝粉餅", "定妆粉饼"), 3, 9, True),
    (("Makeup Sponge", "彩妝海綿", "化妆海绵"), 3, 31, True),
    (("Brush Gift Set", "彩妝刷禮盒", "化妆刷礼盒"), 3, 40, False),
)
CATEGORIES = (
    ("Skin care", "肌膚保養", "皮肤护理"),
    ("Body care", "身體保養", "身体护理"),
    ("Hair care", "頭髮保養", "头发护理"),
    ("Makeup", "彩妝", "彩妆"),
    ("Fragrance", "香氛", "香氛"),
    ("Home and lifestyle", "居家生活", "家居生活"),
    ("Accessories", "配件與隨身用品", "配件与随身用品"),
    ("Wellness", "健康生活", "健康生活"),
    ("Prescription medicines", "處方藥品", "处方药品"),
    ("Infant formula", "嬰幼兒配方奶粉", "婴幼儿配方奶粉"),
    ("Gift cards", "禮品卡", "礼品卡"),
    ("Clearance items", "出清商品", "清仓商品"),
)
RETAIL_EXCLUDED_CATEGORIES = tuple(range(8, 12))
RETAIL_BUNDLE_NAMES = (
    "Skincare Starter Bundle",
    "肌膚保養入門組",
    "护肤入门套装",
)
RETAIL_EXCLUSION_REASONS = (
    (
        "Prescription medicines are excluded from Mega Sale promotions.",
        "處方藥品不適用 Mega Sale 促銷。",
        "处方药品不适用 Mega Sale 促销。",
    ),
    (
        "Infant formula is excluded from Mega Sale promotions.",
        "嬰幼兒配方奶粉不適用 Mega Sale 促銷。",
        "婴幼儿配方奶粉不适用 Mega Sale 促销。",
    ),
    (
        "Gift cards are excluded from Mega Sale promotions.",
        "禮品卡不適用 Mega Sale 促銷。",
        "礼品卡不适用 Mega Sale 促销。",
    ),
    (
        "Clearance items are excluded from Mega Sale promotions.",
        "出清商品不適用 Mega Sale 促銷。",
        "清仓商品不适用 Mega Sale 促销。",
    ),
)
RETAIL_PRODUCT_BASES = (
    (("Gentle Cleanser", "溫和潔顏乳", "温和洁面乳"), ("Hydrating Serum", "保濕精華液", "保湿精华液")),
    (("Body Lotion", "身體乳液", "身体乳液"), ("Bath Essentials Set", "沐浴必備組", "沐浴必备套装")),
    (("Daily Shampoo", "日用洗髮精", "日用洗发水"), ("Scalp Care Essence", "頭皮護理精華", "头皮护理精华")),
    (("Pressed Powder", "定妝粉餅", "定妆粉饼"), ("Makeup Brush Set", "彩妝刷組", "化妆刷套装")),
    (("Eau de Toilette", "淡香水", "淡香水"), ("Home Fragrance Mist", "居家香氛噴霧", "家居香氛喷雾")),
    (("Aroma Candle", "香氛蠟燭", "香薰蜡烛"), ("Linen Storage Box", "織品收納盒", "织物收纳盒")),
    (("Travel Organizer", "旅行收納包", "旅行收纳包"), ("Compact Mirror", "隨身鏡", "随身镜")),
    (("Yoga Towel", "瑜珈毛巾", "瑜伽毛巾"), ("Foam Roller", "筋膜滾筒", "泡沫轴")),
    (("Prescription Care Item", "處方照護用品", "处方护理用品"), ("Prescription Refill", "處方補充品", "处方补充品")),
    (("Infant Formula Stage 1", "嬰幼兒配方奶粉一段", "婴幼儿配方奶粉一段"), ("Infant Formula Stage 2", "嬰幼兒配方奶粉二段", "婴幼儿配方奶粉二段")),
    (("Digital Gift Card", "數位禮品卡", "数字礼品卡"), ("Store Gift Card", "門市禮品卡", "门店礼品卡")),
    (("Seasonal Clearance Beauty Set", "季節出清美妝組", "季节清仓美妆套装"), ("Last-Season Display Set", "上季陳列組", "上季陈列套装")),
)
DISPLAY = ("Display", "陳列", "陈列")
CHECKOUT = ("Checkout", "結帳", "结账")
SCANNER = ("Portable Barcode Scanner", "行動條碼掃描器", "便携式条码扫描仪")
SCAN_NOTE = (
    "Can scan items without lifting them from the counter.",
    "可掃描檯面商品，不必拿起商品。",
    "无需抬起柜台上的商品即可扫码。",
)
ACCESSIBLE_STAND = ("Accessible Checkout Stand", "無障礙結帳架", "无障碍结账架")
ACCESSIBLE_NOTE = ("Provides seated reach at a staffed checkout.", "供有人員的結帳櫃檯坐姿取用。", "在人工结账柜台提供坐姿触及范围。")
RETAIL_EQUIPMENT_TYPES = (
    ("Adjustable Display Stand", "可調式陳列架", "可调式陈列架", DISPLAY),
    ("Portable Barcode Scanner", "行動條碼掃描器", "便携式条码扫描仪", CHECKOUT),
    ("Accessible Checkout Stand", "無障礙結帳架", "无障碍结账架", CHECKOUT),
    ("Countertop Display Stand", "桌上型陳列架", "台式陈列架", DISPLAY),
    ("Portable Card Reader", "行動刷卡機", "便携式读卡器", CHECKOUT),
    ("Lighted Display Stand", "附照明陳列架", "带照明陈列架", DISPLAY),
    ("Queue Management Rail", "排隊動線護欄", "排队动线护栏", ("Customer flow", "顧客動線", "顾客动线")),
    ("Mobile Customer Service Cart", "行動客服推車", "移动客服推车", ("Customer service", "顧客服務", "顾客服务")),
    ("Assistive Listening Station", "輔聽服務站", "助听服务站", ("Accessibility", "無障礙服務", "无障碍服务")),
    ("Braille Price Labeler", "點字標價設備", "盲文标价设备", ("Accessibility", "無障礙服務", "无障碍服务")),
    ("Product Sampling Kiosk", "商品試用台", "商品试用台", ("Demonstration", "示範", "演示")),
    ("Rolling Merchandising Rack", "移動式商品陳列架", "移动式商品陈列架", DISPLAY),
    ("Shelf Replenishment Cart", "補貨推車", "补货推车", ("Stockroom", "後場", "后场")),
    ("Folding Queue Stanchion", "折疊式排隊柱", "折叠式排队柱", ("Customer flow", "顧客動線", "顾客动线")),
    ("Emergency Egress Sign Kit", "緊急疏散指示組", "紧急疏散指示套装", ("Safety", "安全", "安全")),
    ("Checkout Anti-fatigue Mat", "結帳防疲勞墊", "结账防疲劳垫", CHECKOUT),
    ("Temperature-Controlled Demo Case", "溫控示範櫃", "温控演示柜", ("Demonstration", "示範", "演示")),
    ("Packaging Workbench", "包裝工作台", "包装工作台", ("Fulfilment", "履約", "履约")),
    ("Parcel Pickup Locker Console", "包裹取件櫃操作台", "包裹取件柜操作台", ("Fulfilment", "履約", "履约")),
    ("Gift Card Balance Kiosk", "禮品卡餘額查詢機", "礼品卡余额查询机", CHECKOUT),
)
RETAIL_MANAGER_APPROVAL_TYPE_INDEXES = frozenset({2, 4, 5, 8, 9, 16, 19})
EQUIPMENT = (
    ("EQ-0001", ("Adjustable Display Stand", "可調式陳列架", "可调式陈列架"), 0, "S101", 3,
     ("Adjust the shelf to support seated reach.", "可調整層架高度，方便坐姿取用。", "可调节层架高度，方便坐姿取用。")),
    ("EQ-0002", SCANNER, 1, "S101", 0, SCAN_NOTE),
    ("EQ-0003", ACCESSIBLE_STAND, 2, "S101", 2, ACCESSIBLE_NOTE),
    ("EQ-0004", SCANNER, 1, "S102", 4, SCAN_NOTE),
    ("EQ-0005", ("Countertop Display Stand", "桌上型陳列架", "台式陈列架"), 3, "S102", 6,
     ("Use only where the counter already supports seated reach.", "僅適用於已有坐姿取用空間的櫃檯。", "仅适用于已有坐姿取用空间的柜台。")),
    ("EQ-0006", ACCESSIBLE_STAND, 2, "S103", 0, ACCESSIBLE_NOTE),
    ("EQ-0007", ("Portable Card Reader", "行動刷卡機", "便携式读卡器"), 4, "S103", 2,
     ("Bring the reader within the shopper's reach.", "將刷卡機移到顧客可觸及的位置。", "将读卡器移至顾客可触及的位置。")),
    ("EQ-0008", ("Lighted Display Stand", "附照明陳列架", "带照明陈列架"), 5, "S101", 1,
     ("Keep the power cable away from aisles.", "電源線不得穿越走道。", "电源线不得穿越通道。")),
)
# Issue type, priority, and status are option values used by the same workflow in every locale.
ISSUES = (
    ("MS-1201-090000", "2026-12-01 09:00:00", "S101", "Out of stock", 0, "Standard",
     ("The display shelf is empty; check the stockroom before refilling.", "陳列架已空，請先確認後場庫存再補貨。", "陈列架已空，请先确认库房库存再补货。"),
     "Open"),
    ("MS-1201-101500", "2026-12-01 10:15:00", "S102", "Discount not applied at checkout", 1, "Urgent",
     ("Checkout did not apply the Mega Sale discount shown on the shelf tag.", "結帳時未套用 Mega Sale 貨架標示的折扣。", "结账时未应用 Mega Sale 货架标示的折扣。"),
     "In progress"),
    ("MS-1202-083000", "2026-12-02 08:30:00", "S103", "Price label error", 2, "Urgent",
     ("The shelf label was replaced before opening.", "已在開店前更換貨架標籤。", "已在开店前更换货架标签。"),
     "Resolved"),
    ("MS-1202-110000", "2026-12-02 11:00:00", "S101", "Out of stock", 4, "Standard",
     ("No stock remains; hold the display restock request.", "庫存為零，暫緩陳列補貨需求。", "库存为零，暂缓陈列补货请求。"),
     "Open"),
)

POLICIES = {
    "en": (
        "Store Equipment Policy",
        "Tailwind Traders Retail | Mega Sale Week | Store operations policy",
        (
            ("1. Approved display and checkout equipment", (
                "Display: adjustable and countertop display stands; lighted stands with approval.",
                "Checkout: portable barcode scanners, accessible stands, and portable card readers.",
                "Use equipment only for its approved display or staffed checkout purpose.",
            )),
            ("2. Check inventory for the requested location", (
                "Match the store code in Location and require UnitsAvailable > 0.",
                "Do not substitute another store, assume availability, or reserve stock.",
            )),
            ("3. Manager approval", (
                "Accessible checkout stands, portable card readers, and powered displays",
                "require store manager approval. Also honor ManagerApprovalRequired in inventory.",
                "If approval is pending, report the condition; do not treat it as granted.",
            )),
            ("4. Accessibility and escalation", (
                "Check seated reach and keep aisles and exits clear. Do not route cords across aisles.",
                "If accessibility, safety, or compatibility cannot be confirmed, escalate to the store",
                "manager for an on-site check before making a recommendation.",
            )),
            ("5. Source-bounded decisions", (
                "Use this policy and the matching inventory rows only. Cite the section and EquipmentID.",
                "If evidence is missing or conflicts, say why and ask only for what is missing.",
                "Do not place orders or promise a purchase, transfer, or delivery.",
            )),
        ),
    ),
    "zh-tw": (
        "門市設備政策",
        "Tailwind Traders 零售事業部｜Mega Sale Week｜門市營運政策",
        (
            ("1. 核准的陳列及結帳設備", (
                "陳列：可調式及桌上型陳列架；附照明陳列架須經核准。",
                "結帳：行動條碼掃描器、無障礙結帳架及行動刷卡機。",
                "設備僅可用於核准的陳列用途或有人員服務的結帳櫃檯。",
            )),
            ("2. 確認指定地點庫存", (
                "Location 必須符合門市代碼，且 UnitsAvailable > 0。",
                "不得改用其他門市設備、假定有貨或預留庫存。",
            )),
            ("3. 門市主管核准", (
                "無障礙結帳架、行動刷卡機和用電陳列設備須經門市主管核准。",
                "也須遵循庫存資料的 ManagerApprovalRequired 欄位。",
                "若尚未核准，請說明條件，不得視為已核准。",
            )),
            ("4. 無障礙與通報", (
                "確認坐姿可及範圍，保持走道和出口暢通；電源線不得穿越走道。",
                "若無法確認無障礙、安全性或相容性，先請門市主管現場確認。",
            )),
            ("5. 僅依據可用來源判斷", (
                "只依本政策與符合條件的庫存資料；引用章節與 EquipmentID。",
                "若資料不足或互相矛盾，請說明原因，並只詢問缺少的資訊。",
                "不得下單，也不得承諾採購、調撥或交貨。",
            )),
        ),
    ),
    "zh-cn": (
        "门店设备政策",
        "Tailwind Traders 零售事业部｜Mega Sale Week｜门店运营政策",
        (
            ("1. 获批的陈列和结账设备", (
                "陈列：可调式和台式陈列架；带照明的陈列架须经审批。",
                "结账：便携式条码扫描仪、无障碍结账架和便携式读卡器。",
                "设备仅可用于获批的陈列用途或人工结账柜台。",
            )),
            ("2. 确认指定地点的库存", (
                "Location 必须匹配门店代码，且 UnitsAvailable > 0。",
                "不得改用其他门店的设备、假定有货或预留库存。",
            )),
            ("3. 门店经理审批", (
                "无障碍结账架、便携式读卡器和用电陈列设备须由门店经理审批。",
                "同时遵守库存数据中的 ManagerApprovalRequired 字段。",
                "若尚未审批，请说明条件，不得视为已获批。",
            )),
            ("4. 无障碍与上报", (
                "确认坐姿触及范围，保持通道和出口畅通；电源线不得穿越通道。",
                "若无法确认无障碍、安全性或兼容性，请先由门店经理现场核实。",
            )),
            ("5. 仅依据已知来源判断", (
                "仅使用本政策和匹配的库存记录；引用章节和 EquipmentID。",
                "若证据不足或冲突，请说明原因，并仅询问缺少的信息。",
                "不得下单，也不得承诺采购、调拨或交货。",
            )),
        ),
    ),
}
SKILL_CONTENT = {
    "en": (
        "Recommend approved store equipment from the exact S101-S150 inventory slice after applying policy and positive-stock rules.",
        """# Store equipment recommendation

Required inputs: Store/Location (`S101`-`S150`), equipment need, customer or display scenario, accessibility needs, and approval constraints. If Store/Location is missing or invalid, ask for it and do not call the inventory tool.

1. Read the store equipment policy knowledge first. Confirm the approved model class, accessibility needs, and ManagerApprovalRequired rule across the 20 equipment types.
2. Call `Get store equipment inventory` only for the requested store. Use OData with the copied `<prefix>_location` logical name (`<prefix>_location eq 'S101'` format), sort by `<prefix>_equipmentid asc`, and retain only `UnitsAvailable > 0`.
3. Recommend the best matching row. Cite the policy section and EquipmentID, explain the model fit, and state any manager approval as pending until granted.
4. Never recommend an absent, zero-stock, or wrong-store row. If no compatible positive-stock row exists, say no eligible option is present and route the case to the store manager.
5. Do not reserve, order, transfer, or promise equipment availability.
""",
    ),
    "zh-tw": (
        "依政策與正向庫存規則，從 S101-S150 精確門市切片推薦核准設備。",
        """# 門市設備推薦

必要輸入：Store/Location（`S101`-`S150`）、設備需求、顧客或陳列情境、無障礙需求及核准限制。門市代碼缺少或無效時先詢問，不得呼叫庫存工具。

1. 先查閱門市設備政策，確認 20 種設備類型的核准型號、無障礙需求及 ManagerApprovalRequired 規則。
2. 僅對指定門市呼叫 `Get store equipment inventory`。以複製的 `<prefix>_location` logical name 組成 OData（例如 `<prefix>_location eq 'S101'`）、依 `<prefix>_equipmentid asc` 排序，且只保留 `UnitsAvailable > 0`。
3. 推薦最相符資料列，引用政策章節與 EquipmentID，說明型號相容性；門市主管核准在真正完成前一律標示為待處理。
4. 不得推薦缺失、零庫存或其他門市資料。沒有正向庫存相容項目時，明確說明並交由門市主管處理。
5. 不得預留、下單、調撥或承諾設備可用性。
""",
    ),
    "zh-cn": (
        "根据政策与正库存规则，从 S101-S150 精确门店切片推荐获批设备。",
        """# 门店设备推荐

必需输入：Store/Location（`S101`-`S150`）、设备需求、顾客或陈列场景、无障碍需求和审批限制。门店代码缺失或无效时先询问，不得调用库存工具。

1. 先查阅门店设备政策，确认 20 类设备的获批型号、无障碍需求和 ManagerApprovalRequired 规则。
2. 仅对指定门店调用 `Get store equipment inventory`。使用复制的 `<prefix>_location` logical name 组成 OData（例如 `<prefix>_location eq 'S101'`）、按 `<prefix>_equipmentid asc` 排序，且仅保留 `UnitsAvailable > 0`。
3. 推荐最匹配的数据行，引用政策章节和 EquipmentID，说明型号兼容性；门店经理审批在真正完成前均标为待处理。
4. 不得推荐缺失、零库存或其他门店数据。没有正库存兼容项时，明确说明并交由门店经理处理。
5. 不得预留、下单、调拨或承诺设备可用性。
""",
    ),
}

ELECTRONICS_CATEGORIES = (
    ("AI Server Boards", "AI 伺服器板", "AI 服务器板"),
    ("5G & Networking", "5G 與網通", "5G 与网络"),
    ("Industrial Power", "工業電源", "工业电源"),
    ("Automotive Electronics", "車用電子", "汽车电子"),
    ("Edge & IoT Devices", "邊緣運算與 IoT 裝置", "边缘计算与 IoT 设备"),
)
# Plant, line, SKU, category index, available units, quality status, and ramp eligibility.
ELECTRONICS_SITES = {
    "TW-N1": ("Taoyuan FATP", "桃園 FATP 廠", "桃园 FATP 厂"),
    "TW-C2": ("Hsinchu FATP", "新竹 FATP 廠", "新竹 FATP 厂"),
    "TW-S3": ("Kaohsiung FATP", "高雄 FATP 廠", "高雄 FATP 厂"),
    "MY-P4": ("Penang FATP", "檳城 FATP 廠", "槟城 FATP 厂"),
}
ELECTRONICS_SHIFT_MODELS = (
    ("Day / Night", "Day / Night", "Day / Night"),
    ("Day", "Day", "Day"),
    ("Night", "Night", "Night"),
)
ELECTRONICS_OWNER_TEAMS = (
    ("AI Server NPI Team", "AI Server NPI Team", "AI Server NPI Team"),
    ("5G Production Team", "5G 生產團隊", "5G 生产团队"),
    ("Power Electronics Team", "電源電子團隊", "电源电子团队"),
    ("Automotive Quality Team", "車用電子品質團隊", "汽车电子质量团队"),
    ("Edge & IoT Ops Team", "Edge & IoT 營運團隊", "Edge & IoT 运营团队"),
)
# Plant, line key/code, category index, shift model index, readiness, and owner team index.
ELECTRONICS_LINE_CATALOG = (
    ("TW-N1", "L1-SRV", 0, 0, True, 0),
    ("TW-N1", "L2-NET", 1, 0, True, 1),
    ("TW-N1", "L3-PWR", 2, 1, False, 2),
    ("TW-N1", "L4-AUT", 3, 2, True, 3),
    ("TW-N1", "L5-EDG", 4, 0, True, 4),
    ("TW-C2", "L1-SRV", 0, 2, True, 0),
    ("TW-C2", "L2-NET", 1, 0, True, 1),
    ("TW-C2", "L3-PWR", 2, 0, False, 2),
    ("TW-C2", "L4-AUT", 3, 1, True, 3),
    ("TW-C2", "L5-EDG", 4, 0, True, 4),
    ("TW-S3", "L1-SRV", 0, 1, True, 0),
    ("TW-S3", "L2-NET", 1, 0, True, 1),
    ("TW-S3", "L3-PWR", 2, 0, True, 2),
    ("TW-S3", "L4-AUT", 3, 0, False, 3),
    ("TW-S3", "L5-EDG", 4, 2, True, 4),
    ("MY-P4", "L1-SRV", 0, 0, False, 0),
    ("MY-P4", "L2-NET", 1, 1, True, 1),
    ("MY-P4", "L3-PWR", 2, 2, True, 2),
    ("MY-P4", "L4-AUT", 3, 0, True, 3),
    ("MY-P4", "L5-EDG", 4, 0, True, 4),
)
ELECTRONICS_LINE_CATEGORIES = {
    "L1-SRV": 0,
    "L2-NET": 1,
    "L3-PWR": 2,
    "L4-AUT": 3,
    "L5-EDG": 4,
}

ELECTRONICS_LEAVE_GUIDES = {
    "en": (
        "Employee Leave and Benefits Guide",
        "Tailwind Traders Electronics Manufacturing BU | Employee and shift policy",
        (
            ("1. Scope and source", (
                "Applies at TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D for Day and Night shifts.",
                "Use this guide for leave pre-checks; the responsible HR owner retains approval authority.",
            )),
            ("2. Production Line vs Office/R&D", (
                "Production Line leave depends on staffing, line handoff, and trained relief coverage.",
                "Office/R&D uses business coverage rules and is not automatically line-restricted.",
                "A Night Shift is identified by its shift-start date; do not move an Oct 21 start to Oct 22.",
            )),
            ("3. Marriage leave", (
                "Section 3 grants 5 paid days of marriage leave, taken within 3 months of registration, after approval.",
                "Cite this section when checking a marriage-leave question and confirm the employee category.",
            )),
            ("4. Advance notice", (
                "Requests for 1 or 2 leave days require 3 Monday-Friday working days of notice.",
                "Requests for 3 or more consecutive leave days require 14 calendar days of notice.",
                "Sick and bereavement leave use the emergency path and do not require advance notice.",
            )),
            ("5. Peak Shipment restrictions", (
                "Peak Shipment Week is Oct 15-21; freeze and changeover run Oct 12-14.",
                "Planned annual/personal Production Line leave is restricted Oct 12-21.",
                "It requires both Plant Manager and HR approval.",
                "Office/R&D supporting Peak Shipment needs Department Head approval in the restriction.",
                "Office/R&D not supporting Peak Shipment follows standard manager approval.",
            )),
            ("6. Privacy and emergency use", (
                "Do not include medical, payroll, or access-control details in a policy question.",
                "Safety or medical emergencies use the emergency path; never delay urgent care.",
            )),
        ),
    ),
    "zh-tw": (
        "員工休假與福利指南",
        "Tailwind Traders Electronics Manufacturing BU｜員工與班別政策",
        (
            ("1. 適用範圍與來源", (
                "適用於 TW-N1、TW-C2、TW-S3、MY-P4、HQ 與 R&D 的 Day/Night 班。",
                "本指南供休假預檢使用；核准權限仍由負責 HR 主管保留。",
            )),
            ("2. Production Line 與 Office/R&D", (
                "Production Line 休假須確認人力、產線交接及合格代理人員。",
                "Office/R&D 採業務涵蓋規則，不會自動套用產線休假限制。",
                "Night Shift 以班次開始日期判定；10 月 21 日開始不得改算為 10 月 22 日。",
            )),
            ("3. 婚假", (
                "第 3 節提供核准後 5 天有薪婚假，須在登記後 3 個月內請畢。",
                "訓練 agent 查詢婚假時，必須引用本節內容。",
            )),
            ("4. 事前通知", (
                "1–2 天的休假申請至少須提前 3 個 Monday–Friday 工作日提出。",
                "連續 3 天以上的休假申請須至少提前 14 個日曆日提出。",
                "病假與喪假走緊急路徑，不要求事前通知。",
            )),
            ("5. Peak Shipment 限制", (
                "Peak Shipment Week 為 Oct 15-21；freeze 與 changeover 為 Oct 12-14。",
                "Oct 12-21 期間限制 Production Line 的年假／個人假，須 Plant Manager 與 HR 同時核准。",
                "支援 Peak Shipment 的 Office/R&D 在此期間請年假／個人假須 Department Head 核准。",
                "未支援 Peak Shipment 的 Office/R&D 採標準主管核准，並適用對應通知期規則。",
            )),
            ("6. 隱私與緊急狀況", (
                "不得在訓練檔案中放入真實員工、醫療、薪資或門禁資料。",
                "安全或醫療緊急事件走緊急流程，不得延誤緊急照護。",
            )),
        ),
    ),
    "zh-cn": (
        "员工休假与福利指南",
        "Tailwind Traders Electronics Manufacturing BU｜员工与班次政策",
        (
            ("1. 适用范围与来源", (
                "适用于 TW-N1、TW-C2、TW-S3、MY-P4、HQ 与 R&D 的 Day/Night 班。",
                "本指南供休假预检使用；审批权限仍由责任 HR 主管保留。",
            )),
            ("2. Production Line 与 Office/R&D", (
                "Production Line 休假须确认人员、产线交接和合格替代人员。",
                "Office/R&D 采用业务覆盖规则，不会自动套用产线休假限制。",
                "Night Shift 以班次开始日期判定；10 月 21 日开始不得改算为 10 月 22 日。",
            )),
            ("3. 婚假", (
                "第 3 节提供审批后的 5 天带薪婚假，须在登记后 3 个月内请完。",
                "培训 agent 查询婚假时，必须引用本节内容。",
            )),
            ("4. 事前通知", (
                "1–2 天的休假申请至少须提前 3 个 Monday–Friday 工作日提交。",
                "连续 3 天以上的休假申请须至少提前 14 个日历日提交。",
                "病假与丧假走紧急路径，不要求事前通知。",
            )),
            ("5. Peak Shipment 限制", (
                "Peak Shipment Week 为 Oct 15-21；freeze 与 changeover 为 Oct 12-14。",
                "Oct 12-21 期间限制 Production Line 的年假／事假，须 Plant Manager 与 HR 同时审批。",
                "支持 Peak Shipment 的 Office/R&D 在此期间请年假／事假须 Department Head 审批。",
                "未支持 Peak Shipment 的 Office/R&D 采用标准经理审批，并适用对应的通知期规则。",
            )),
            ("6. 隐私与紧急状况", (
                "不得在培训文件中放入真实员工、医疗、薪资或门禁数据。",
                "安全或医疗紧急事件走紧急流程，不得延误紧急照护。",
            )),
        ),
    ),
}

ELECTRONICS_PLAYBOOKS = {
    "en": (
        "Peak Ramp Playbook",
        "Tailwind Traders Electronics Manufacturing BU | Peak Shipment Week | Operations playbook",
        (
            ("1. Event window", (
                "Peak Shipment Week runs Oct 15-21 after the Oct 12-14 freeze and changeover.",
                "All four FATP plants coordinate with HQ and R&D through one daily control room.",
            )),
            ("2. Plant and shift coverage", (
                "Plants: TW-N1 Taoyuan, TW-C2 Hsinchu, TW-S3 Kaohsiung, and MY-P4 Penang.",
                "Each Production Line records Day/Night ownership, relief, and handoff status.",
            )),
            ("3. Changeover controls", (
                "Use released fixtures, verified ESD grounding, and the approved line recipe only.",
                "No fixture substitution is allowed while quality or safety approval is pending.",
            )),
            ("4. Ramp readiness", (
                "Check UnitsAvailable, Yield, quality release, material status, and line-down risks.",
                "Escalate low stock before promising a build quantity or shipment date.",
            )),
            ("5. Incident and evidence rules", (
                "Safety/ESD events and Yield drops are Urgent; all other incident types are Standard.",
                "Cite the source row or policy section and do not invent production evidence.",
            )),
        ),
    ),
    "zh-tw": (
        "Peak Ramp 作戰手冊",
        "Tailwind Traders Electronics Manufacturing BU｜Peak Shipment Week｜營運作戰手冊",
        (
            ("1. 活動期間", (
                "Peak Shipment Week 為 Oct 15-21；前置 freeze 與 changeover 為 Oct 12-14。",
                "四座 FATP 廠與 HQ、R&D 透過同一個每日 control room 協調。",
            )),
            ("2. 廠區與班別涵蓋", (
                "廠區：TW-N1 Taoyuan、TW-C2 Hsinchu、TW-S3 Kaohsiung、MY-P4 Penang。",
                "每條 Production Line 記錄 Day/Night 責任人、替補及交接狀態。",
            )),
            ("3. Changeover 控制", (
                "僅使用已 release 的治具、已驗證 ESD grounding 及核准 line recipe。",
                "quality 或 safety 核准未完成時，不得替換治具。",
            )),
            ("4. Ramp readiness", (
                "確認 UnitsAvailable、Yield、quality release、物料及 line-down 風險。",
                "庫存不足時先通報，不得承諾產量或出貨日期。",
            )),
            ("5. 事件與證據規則", (
                "Safety/ESD event 與 Yield drop 為 Urgent；其他事件為 Standard。",
                "必須引用資料列或政策章節，不得臆造生產證據。",
            )),
        ),
    ),
    "zh-cn": (
        "Peak Ramp 作战手册",
        "Tailwind Traders Electronics Manufacturing BU｜Peak Shipment Week｜运营作战手册",
        (
            ("1. 活动期间", (
                "Peak Shipment Week 为 Oct 15-21；前置 freeze 与 changeover 为 Oct 12-14。",
                "四座 FATP 厂与 HQ、R&D 通过同一个每日 control room 协调。",
            )),
            ("2. 工厂与班次覆盖", (
                "工厂：TW-N1 Taoyuan、TW-C2 Hsinchu、TW-S3 Kaohsiung、MY-P4 Penang。",
                "每条 Production Line 记录 Day/Night 负责人、替补和交接状态。",
            )),
            ("3. Changeover 控制", (
                "仅使用已 release 的治具、已验证 ESD grounding 和审批的 line recipe。",
                "quality 或 safety 审批未完成时，不得替换治具。",
            )),
            ("4. Ramp readiness", (
                "确认 UnitsAvailable、Yield、quality release、物料和 line-down 风险。",
                "库存不足时先上报，不得承诺产量或出货日期。",
            )),
            ("5. 事件与证据规则", (
                "Safety/ESD event 与 Yield drop 为 Urgent；其他事件为 Standard。",
                "必须引用数据行或政策章节，不得臆造生产证据。",
            )),
        ),
    ),
}

ELECTRONICS_POLICIES = {
    "en": (
        "Fixture and ESD Policy",
        "Tailwind Traders Electronics Manufacturing BU | Approved fixture and ESD policy",
        (
            ("1. Approved fixtures and ESD equipment", (
                "Approved items include AOI fixtures, ESD grounding kits, monitors, and wrist-strap gear.",
                "Use each item only for its listed EquipmentType, line scenario, and approved product.",
            )),
            ("2. Location and availability", (
                "Match PlantCode, LineCode, and Location before using an inventory row.",
                "Require UnitsAvailable > 0; never substitute another plant or assume stock.",
            )),
            ("3. Changeover and compatibility", (
                "AOI fixtures require the current board or assembly revision and a released setup sheet.",
                "If product compatibility cannot be proven, stop and escalate for an engineering check.",
            )),
            ("4. Quality and safety approval", (
                "Honor QualityApprovalRequired and SafetyApprovalRequired in the inventory.",
                "Quality approval covers fixture/setup evidence; safety approval covers ESD and handling risk.",
            )),
            ("5. ESD grounding and accessibility", (
                "Verify grounding, wrist-strap testing, cable protection, and clear emergency access.",
                "Honor the accessibility note and escalate unsafe reach, lifting, or handling needs.",
            )),
            ("6. Bounded recommendation", (
                "Cite the EquipmentID and this policy section in every recommendation.",
                "Do not order, reserve, promise availability, or bypass a pending approval.",
            )),
        ),
    ),
    "zh-tw": (
        "治具與 ESD 政策",
        "Tailwind Traders Electronics Manufacturing BU｜核准治具與 ESD 政策",
        (
            ("1. 核准治具與 ESD 設備", (
                "核准項目包含 AOI fixtures、ESD grounding kits、monitors 與 wrist-strap gear。",
                "僅能依設備列出的 EquipmentType、line scenario 與核准產品使用。",
            )),
            ("2. 地點與可用數量", (
                "使用庫存列前，須比對 PlantCode、LineCode 與 Location。",
                "UnitsAvailable 必須 > 0；不得改用其他廠區或假定有貨。",
            )),
            ("3. Changeover 與相容性", (
                "AOI fixtures 須符合目前 board 或 assembly revision，並附已 release setup sheet。",
                "若無法證明產品相容性，必須停止並通報工程確認。",
            )),
            ("4. Quality 與 safety 核准", (
                "遵守庫存中的 QualityApprovalRequired 與 SafetyApprovalRequired。",
                "quality 核准治具證據；safety 核准 ESD 與搬運風險。",
            )),
            ("5. ESD grounding 與無障礙", (
                "驗證 grounding、wrist-strap test、線材保護及緊急通道。",
                "遵守無障礙備註；不安全的伸取、搬運或操作需求須通報。",
            )),
            ("6. 有界限的推薦", (
                "每次推薦都要引用 EquipmentID 及本政策章節。",
                "不得下單、預留、承諾有貨，或略過尚未完成的核准。",
            )),
        ),
    ),
    "zh-cn": (
        "治具与 ESD 政策",
        "Tailwind Traders Electronics Manufacturing BU｜获批治具与 ESD 政策",
        (
            ("1. 获批治具与 ESD 设备", (
                "获批项目包括 AOI fixtures、ESD grounding kits、monitors 和 wrist-strap gear。",
                "只能按设备列出的 EquipmentType、line scenario 和获批产品使用。",
            )),
            ("2. 地点与可用数量", (
                "使用库存行前，须匹配 PlantCode、LineCode 和 Location。",
                "UnitsAvailable 必须 > 0；不得改用其他工厂或假定有货。",
            )),
            ("3. Changeover 与兼容性", (
                "AOI fixtures 须匹配当前 board 或 assembly revision，并附已 release setup sheet。",
                "若无法证明产品兼容性，必须停止并上报工程确认。",
            )),
            ("4. Quality 与 safety 审批", (
                "遵守库存中的 QualityApprovalRequired 与 SafetyApprovalRequired。",
                "quality 审批治具证据；safety 审批 ESD 与搬运风险。",
            )),
            ("5. ESD grounding 与无障碍", (
                "验证 grounding、wrist-strap test、电缆保护和紧急通道。",
                "遵守无障碍备注；不安全的触达、搬运或操作需求须上报。",
            )),
            ("6. 有界限的推荐", (
                "每次推荐都要引用 EquipmentID 及本政策章节。",
                "不得下单、预留、承诺有货或绕过尚未完成的审批。",
            )),
        ),
    ),
}

ELECTRONICS_LINE_GUIDES = {
    "en": (
        ("1. Purpose and scope",
         "Use this guide for Day/Night Production Line execution across the four FATP plants during Peak Ramp."),
        ("2. Peak timing and staffing",
         "Freeze and changeover are Oct 12-14; Peak Shipment Week is Oct 15-21. Record plant, line, owner, and relief."),
        ("3. Before-shift checks",
         "Confirm approved line recipe, released fixture, ESD grounding, material status, and safety/quality holds."),
        ("4. During-shift controls",
         "Track units, yield, line-down time, fixture changes, and any Safety/ESD event using only verified evidence."),
        ("5. Day/Night handoff",
         "Carry forward open incidents, current owner, approval state, evidence, and the next checkpoint in each handoff."),
        ("6. Stop and escalation",
         "Stop on unsafe conditions, failed ESD controls, unapproved fixtures, or an unresolved yield drop; escalate immediately."),
    ),
    "zh-tw": (
        ("1. 目的與範圍",
         "本指南供四座 FATP 廠 Day/Night Production Line 在 Peak Ramp 期間執行作業。"),
        ("2. Peak 時程與人力",
         "freeze 與 changeover 為 Oct 12-14；Peak Shipment Week 為 Oct 15-21。記錄廠、線、owner 及替補。"),
        ("3. 開班前檢查",
         "確認核准 line recipe、released fixture、ESD grounding、物料狀態，以及 safety/quality hold。"),
        ("4. 班內控制",
         "只用已驗證證據追蹤產量、yield、line-down、治具變更及 Safety/ESD event。"),
        ("5. Day/Night 交接",
         "每次交接保留未結事件、owner、核准狀態、證據與下一個 checkpoint。"),
        ("6. 停線與通報",
         "遇到不安全狀態、ESD 控制失敗、未核准治具或未解 yield drop，立即停線並通報。"),
    ),
    "zh-cn": (
        ("1. 目的与范围",
         "本指南供四座 FATP 厂 Day/Night Production Line 在 Peak Ramp 期间执行作业。"),
        ("2. Peak 时程与人员",
         "freeze 与 changeover 为 Oct 12-14；Peak Shipment Week 为 Oct 15-21。记录厂、线、owner 和替补。"),
        ("3. 开班前检查",
         "确认获批 line recipe、released fixture、ESD grounding、物料状态和 safety/quality hold。"),
        ("4. 班内控制",
         "只用已验证证据跟踪产量、yield、line-down、治具变更和 Safety/ESD event。"),
        ("5. Day/Night 交接",
         "每次交接保留未结事件、owner、审批状态、证据和下一个 checkpoint。"),
        ("6. 停线与上报",
         "遇到不安全状况、ESD 控制失败、未经审批治具或未解 yield drop，立即停线并上报。"),
    ),
}

ELECTRONICS_FAQS = {
    "en": (
        ("When is Peak Shipment Week?",
         "Peak Shipment Week is Oct 15-21. The controlled freeze and changeover period is Oct 12-14."),
        ("Which locations are covered?",
         "The playbook covers TW-N1, TW-C2, TW-S3, MY-P4, plus HQ and R&D coordination."),
        ("How does the leave guide treat Production Line roles?",
         "Planned annual/personal Production Line leave is restricted Oct 12-21 and requires both Plant Manager and HR approval."),
        ("How much notice is required for short planned leave?",
         "A 1-2 day request requires 3 Monday-Friday working days. A 3+ consecutive-day request requires 14 calendar days."),
        ("How is Office/R&D leave handled in the Peak restriction?",
         "If the employee supports Peak Shipment, planned annual/personal leave requires Department Head approval. If explicitly No, it uses standard manager approval."),
        ("How many days of marriage leave are shown?",
         "The leave guide grants 5 days of marriage leave after an approved request; cite section 3."),
        ("When is an incident Urgent?",
         "A Safety/ESD event or Yield drop is Urgent. Other listed incident types are Standard."),
        ("May an agent promise stock or reserve a fixture?",
         "No. Recommend only policy-supported available inventory and state every required approval without promising."),
    ),
    "zh-tw": (
        ("Peak Shipment Week 是何時？",
         "Peak Shipment Week 為 Oct 15-21；受控 freeze 與 changeover 為 Oct 12-14。"),
        ("涵蓋哪些地點？",
         "作戰手冊涵蓋 TW-N1、TW-C2、TW-S3、MY-P4，以及 HQ 與 R&D 協調。"),
        ("Production Line 角色如何套用休假指南？",
         "Oct 12-21 限制 Production Line 年假／個人假，須 Plant Manager 與 HR 同時核准。支援 Peak Shipment 的 Office/R&D 則須 Department Head 核准。"),
        ("短期預排休假需要多少通知期？",
         "1–2 天申請需要 3 個 Monday–Friday 工作日；連續 3 天以上需要 14 個日曆日。"),
        ("Peak 限制期間如何處理 Office/R&D 休假？",
         "若支援 Peak Shipment，預排年假／個人假須 Department Head 核准；明確為 No 時走標準主管核准。"),
        ("指南列出幾天婚假？",
         "休假指南在核准後提供 5 天婚假；回答時引用第 3 節。"),
        ("何時事件為 Urgent？",
         "Safety/ESD event 或 Yield drop 為 Urgent；其他列出的事件為 Standard。"),
        ("agent 可以承諾庫存或預留治具嗎？",
         "不可以。只推薦有政策依據且可用的庫存，並註明必要核准，不得承諾。"),
    ),
    "zh-cn": (
        ("Peak Shipment Week 是何时？",
         "Peak Shipment Week 为 Oct 15-21；受控 freeze 与 changeover 为 Oct 12-14。"),
        ("覆盖哪些地点？",
         "作战手册覆盖 TW-N1、TW-C2、TW-S3、MY-P4，以及 HQ 与 R&D 协调。"),
        ("Production Line 角色如何适用休假指南？",
         "Oct 12-21 限制 Production Line 年假／事假，须 Plant Manager 与 HR 同时审批。支持 Peak Shipment 的 Office/R&D 需 Department Head 审批。"),
        ("短期预排休假需要多少通知期？",
         "1–2 天申请需要 3 个 Monday–Friday 工作日；连续 3 天以上需要 14 个日历日。"),
        ("Peak 限制期间如何处理 Office/R&D 休假？",
         "若支持 Peak Shipment，预排年假／事假需 Department Head 审批；明确为 No 时走标准经理审批。"),
        ("指南列出几天婚假？",
         "休假指南在审批后提供 5 天婚假；回答时引用第 3 节。"),
        ("何时事件为 Urgent？",
         "Safety/ESD event 或 Yield drop 为 Urgent；其他列出的事件为 Standard。"),
        ("agent 可以承诺库存或预留治具吗？",
         "不可以。仅推荐有政策依据且可用的库存，并注明必要审批，不得承诺。"),
    ),
}

# Equipment ID, localized name/type/location, plant, line, stock, approvals, and notes.
ELECTRONICS_FIXTURE_INVENTORY = (
    ("FIX-0001", ("BGA AOI fixture kit", "BGA AOI 治具組", "BGA AOI 治具套件"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "TW-N1", "N1-FATP-01",
     ("AOI cage A", "AOI 區 A", "AOI 区 A"), 3, True, False,
     ("Trolley transfers; seated controls are available.", "使用推車搬運；可由坐姿操作控制台。", "使用推车搬运；可坐姿操作控制台。"),
     ("Verify pin alignment and AOI interlocks.", "驗證定位 pin 及 AOI interlock。", "验证定位 pin 和 AOI interlock。")),
    ("FIX-0002", ("ESD grounding test station", "ESD grounding 測試站", "ESD grounding 测试站"),
     ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"), "TW-N1", "N1-SMT-01",
     ("SMT ESD cabinet", "SMT ESD 櫃", "SMT ESD 柜"), 5, False, True,
     ("Floor controls are within normal standing reach.", "地面控制器位於一般站立可及範圍。", "地面控制器位于一般站立可及范围。"),
     ("Record daily ground impedance and wrist-strap result.", "記錄每日 ground impedance 與 wrist-strap 測試。", "记录每日 ground impedance 和 wrist-strap 测试。")),
    ("FIX-0003", ("ESD-safe fixture trolley", "防 ESD 治具推車", "防 ESD 治具推车"),
     ("Fixture transport", "治具搬運", "治具搬运"), "TW-N1", "N1-FATP-01",
     ("Line-side store", "線旁儲位", "线旁储位"), 0, True, True,
     ("Requires two-person loading when payload exceeds the marking.", "超過載重標示時須兩人裝載。", "超过载重标示时须两人装载。"),
     ("Keep the brake locked and aisle clear.", "必須鎖定煞車並保持走道暢通。", "必须锁定刹车并保持通道畅通。")),
    ("FIX-0004", ("5G connector AOI fixture", "5G connector AOI 治具", "5G connector AOI 治具"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "TW-C2", "C2-AOI-01",
     ("AOI cage B", "AOI 區 B", "AOI 区 B"), 2, True, False,
     ("Adjustable stand supports seated inspection.", "可調整架台支援坐姿檢測。", "可调支架支持坐姿检测。"),
     ("Verify connector support pads before run.", "投產前驗證 connector support pads。", "投产前验证 connector support pads。")),
    ("FIX-0005", ("ESD wrist-strap cart", "ESD wrist-strap 推車", "ESD wrist-strap 推车"),
     ("ESD control gear", "ESD 控制設備", "ESD 控制设备"), "TW-C2", "C2-SMT-01",
     ("SMT entrance", "SMT 入口", "SMT 入口"), 6, False, True,
     ("Cart height supports standing and seated checks.", "推車高度支援站姿及坐姿檢查。", "推车高度支持站姿和坐姿检查。"),
     ("Replace failed straps; do not bypass the monitor.", "更換失敗 strap；不得繞過 monitor。", "更换失效 strap；不得绕过 monitor。")),
    ("FIX-0006", ("ESD field monitor", "ESD field monitor", "ESD field monitor"),
     ("ESD monitoring", "ESD 監測", "ESD 监测"), "TW-C2", "C2-AOI-01",
     ("AOI control point", "AOI 控制點", "AOI 控制点"), 1, False, True,
     ("Display faces the normal operator position.", "顯示器面向一般操作位置。", "显示器面向常规操作位置。"),
     ("Calibrate before the first Peak Ramp shift.", "Peak Ramp 首班前完成校正。", "Peak Ramp 首班前完成校准。")),
    ("FIX-0007", ("Power-module inspection fixture", "電源模組檢測治具", "电源模块检测治具"),
     ("Inspection fixture", "檢測治具", "检测治具"), "TW-S3", "S3-PWR-01",
     ("Power test bay", "Power 測試區", "Power 测试区"), 4, True, True,
     ("Lift-assist is required above the marked weight.", "超過標示重量須使用 lift-assist。", "超过标示重量须使用 lift-assist。"),
     ("Confirm guarded contacts and rated isolation.", "確認防護接點與額定 isolation。", "确认防护触点和额定 isolation。")),
    ("FIX-0008", ("Grounding verification kit", "Grounding 验證套件", "Grounding 验证套件"),
     ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"), "TW-S3", "S3-FATP-01",
     ("FATP service cabinet", "FATP 服務櫃", "FATP 服务柜"), 0, False, True,
     ("Handles and leads are arranged at waist height.", "把手及 lead 置於腰高位置。", "把手和 lead 置于腰高位置。"),
     ("Use only with the calibrated meter and approved leads.", "僅可搭配校正 meter 及核准 leads。", "仅可搭配校准 meter 和获批 leads。")),
    ("FIX-0009", ("Rework-zone wrist-strap tester", "維修區 wrist-strap tester", "返修区 wrist-strap tester"),
     ("ESD control gear", "ESD 控制設備", "ESD 控制设备"), "TW-S3", "S3-FATP-01",
     ("Rework bay", "維修區", "返修区"), 3, False, True,
     ("Tester remains reachable from a seated bench.", "坐於工作台即可觸及測試器。", "坐在工作台即可触达测试器。"),
     ("Reject the shift setup if the daily test fails.", "每日測試失敗時不得完成班別 setup。", "每日测试失败时不得完成班次 setup。")),
    ("FIX-0010", ("IoT board AOI fixture", "IoT board AOI 治具", "IoT board AOI 治具"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "MY-P4", "P4-FATP-01",
     ("AOI cage C", "AOI 區 C", "AOI 区 C"), 5, True, False,
     ("Side access is available without stepping into the guarded zone.", "可從側邊取用，不必進入護欄區。", "可从侧面取用，无需进入防护区。"),
     ("Match the current IoT board revision.", "必須符合目前 IoT board revision。", "必须匹配当前 IoT board revision。")),
    ("FIX-0011", ("Portable ESD grounding kit", "行動 ESD grounding 套件", "便携 ESD grounding 套件"),
     ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"), "MY-P4", "P4-SMT-01",
     ("SMT mobile cabinet", "SMT 行動櫃", "SMT 移动柜"), 2, True, True,
     ("Compact case can be carried at waist level with assistance.", "小型箱可在協助下以腰高搬運。", "小型箱可在协助下按腰高搬运。"),
     ("Inspect every lead and verify local earth point.", "檢查每條 lead 並驗證 local earth point。", "检查每条 lead 并验证 local earth point。")),
    ("FIX-0012", ("AOI quick-change plate", "AOI quick-change plate", "AOI quick-change plate"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "MY-P4", "P4-FATP-01",
     ("AOI staging rack", "AOI 暫存架", "AOI 暂存架"), 8, True, False,
     ("Use the pull handle; do not lift from an extended reach.", "使用拉把；不得以伸展姿勢抬起。", "使用拉手；不得以伸展姿势抬起。"),
     ("Lock plate before movement and verify first-piece output.", "移動前鎖住 plate 並驗證 first-piece output。", "移动前锁住 plate 并验证 first-piece output。")),
)

ELECTRONICS_INCIDENTS = (
    ("MFG-1012-080000", "2026-10-12 08:00:00", "TW-N1-L1-SRV", "Safety/ESD event", "EL-0001",
     "Urgent",
     ("Wrist-strap monitor failed at changeover; line stopped for verified replacement.",
      "Changeover 時 wrist-strap monitor 失效；已停線並等待驗證替換。",
      "Changeover 时 wrist-strap monitor 失效；已停线并等待验证替换。"),
     "In progress"),
    ("MFG-1012-101500", "2026-10-12 10:15:00", "TW-C2-L2-NET", "AOI false reject", "EL-0009",
     "Standard",
     ("AOI false-reject rate increased after the recipe update; first-piece review is requested.",
      "Recipe 更新後 AOI false-reject 率上升；已要求 first-piece review。",
      "Recipe 更新后 AOI false-reject 率上升；已要求 first-piece review。"),
     "Open"),
    ("MFG-1013-063000", "2026-10-13 06:30:00", "TW-S3-L3-PWR", "Yield drop", "EL-0013",
     "Urgent",
     ("First-pass yield crossed the stop threshold; contain work in process for analysis.",
      "First-pass yield 低於停線門檻；在製品已隔離待分析。",
      "First-pass yield 低于停线阈值；在制品已隔离待分析。"),
     "Open"),
    ("MFG-1013-190000", "2026-10-13 19:00:00", "MY-P4-L4-AUT", "Material shortage", "EL-0021",
     "Standard",
     ("Connector quantity is below the next two shifts; do not promise the shipment date.",
      "Connector 數量不足支援下兩班；不得承諾出貨日期。",
      "Connector 数量不足以支持下两个班次；不得承诺出货日期。"),
     "In progress"),
    ("MFG-1014-041500", "2026-10-14 04:15:00", "TW-N1-L5-EDG", "Line stop", "EL-0005",
     "Standard",
     ("AOI station paused for a verified calibration file before the next release check.",
      "AOI station 在下一次 release check 前已暫停，等待已驗證 calibration file。",
      "AOI station 在下一次 release check 前已暂停，等待已验证 calibration file。"),
     "Resolved"),
    ("MFG-1014-150000", "2026-10-14 15:00:00", "MY-P4-L1-SRV", "Other", "EL-0019",
     "Standard",
     ("Customer-specific lot label is missing from the shift handoff; owner review is requested.",
      "班別 handoff 缺少 customer-specific lot label；已要求 owner review。",
      "班次 handoff 缺少 customer-specific lot label；已要求 owner review。"),
     "Open"),
)

ELECTRONICS_SKILL_CONTENT = {
    "en": (
        "Recommend approved fixture or ESD equipment from the exact plant fixture-test-station inventory slice.",
        """# Fixture recommendation

Required inputs: PlantCode, fixture test station LineCode, equipment need, product/board revision, safety, quality, and accessibility requirements. If PlantCode or fixture test station LineCode is missing, ask and do not call the inventory tool. Never treat a catalog PlantLineCode as a fixture test station code.

1. Read `Fixture-and-ESD-Policy.pdf` first. Confirm EquipmentType, released setup, product/board revision, ESD, safety, and accessibility requirements.
2. Call `Get plant fixture inventory` only after obtaining both exact identifiers. Filter by the copied `<prefix>_plantcode` and `<prefix>_linecode` logical names, sort by `<prefix>_equipmentid asc`, and retain only `UnitsAvailable > 0`.
3. Apply QualityApprovalRequired and SafetyApprovalRequired. A pending flag remains a condition; it is never treated as approval.
4. Recommend only a policy-supported positive-stock row. Cite EquipmentID and the policy section, and state the product, station, and approval fit.
5. Never substitute another plant/station or promise availability. If no eligible row exists, explain the result and route active quality or ESD conditions to the named specialist contact.
""",
    ),
    "zh-tw": (
        "從精確廠區治具測試站庫存切片推薦核准治具或 ESD 設備。",
        """# 治具推薦

必要輸入：PlantCode、治具測試站 LineCode、設備需求、產品／board revision、品質、安全與無障礙需求。PlantCode 或治具測試站 LineCode 缺少時先詢問，不得呼叫庫存工具；不得把目錄 PlantLineCode 當成治具測試站碼。

1. 先閱讀 `Fixture-and-ESD-Policy.pdf`，確認 EquipmentType、released setup、產品／board revision、ESD、安全及無障礙要求。
2. 取得兩個精確代碼後才呼叫 `Get plant fixture inventory`。以複製的 `<prefix>_plantcode` 與 `<prefix>_linecode` logical name 篩選、依 `<prefix>_equipmentid asc` 排序，只保留 `UnitsAvailable > 0`。
3. 套用 QualityApprovalRequired 與 SafetyApprovalRequired；待核准旗標一律列為條件，不得視為已核准。
4. 只推薦有政策依據的正向庫存資料列。引用 EquipmentID 與政策章節，說明產品、工站及核准相容性。
5. 不得改用其他廠區／工站或承諾有貨。沒有合格資料列時，說明結果並將進行中的品質或 ESD 狀態交由指定專責窗口。
""",
    ),
    "zh-cn": (
        "从精确工厂治具测试站库存切片推荐获批治具或 ESD 设备。",
        """# 治具推荐

必需输入：PlantCode、治具测试站 LineCode、设备需求、产品／board revision、质量、安全和无障碍需求。PlantCode 或治具测试站 LineCode 缺失时先询问，不得调用库存工具；不得将目录 PlantLineCode 当作治具测试站代码。

1. 先阅读 `Fixture-and-ESD-Policy.pdf`，确认 EquipmentType、released setup、产品／board revision、ESD、安全和无障碍要求。
2. 取得两个精确代码后才调用 `Get plant fixture inventory`。使用复制的 `<prefix>_plantcode` 和 `<prefix>_linecode` logical name 筛选、按 `<prefix>_equipmentid asc` 排序，仅保留 `UnitsAvailable > 0`。
3. 应用 QualityApprovalRequired 和 SafetyApprovalRequired；待审批标记一律列为条件，不得视为已获批。
4. 仅推荐有政策依据的正库存数据行。引用 EquipmentID 和政策章节，说明产品、工位和审批兼容性。
5. 不得改用其他工厂／工位或承诺有货。没有合格数据行时，说明结果并将进行中的质量或 ESD 状态交由指定专责窗口。
""",
    ),
}


AUTOMOTIVE_LEAVE_GUIDES = {
    "en": (
        "Employee Leave and Benefits Guide",
        f"{AUTOMOTIVE_BU_NAME} | Employee and launch-ramp policy",
        (
            ("1. Scope", (
                "Applies to Shop Floor and HQ / Vehicle Engineering roles at all four plants and HQ.",
                "This guide supports leave pre-checks; the responsible HR owner retains approval authority.",
            )),
            ("2. Day/Night shifts", (
                "Use the shift-start date for both Day and Night shifts, not the date the shift ends.",
                "A Night shift that starts Mar 21 and ends Mar 22 is a Mar 21 shift.",
            )),
            ("3. Marriage leave", (
                "Employees receive 5 paid days of marriage leave, taken within 3 months of registration.",
            )),
            ("4. Advance notice", (
                "Requests for 1-2 leave days require 3 Monday-Friday working days of advance notice.",
                "Requests for 3 or more leave days require 14 calendar days of advance notice.",
                "Sick and bereavement leave are exempt from these notice rules and the ramp restriction.",
                "Use the normal sick or bereavement reporting process; do not delay urgent care.",
            )),
            ("5. Launch Ramp leave restriction", (
                "Pilot-line freeze and changeover: Mar 12-14. Model Launch Ramp Week: Mar 15-21.",
                "If planned annual or personal leave overlaps Mar 12-21 (inclusive), apply these rules:",
                "Shop Floor: both Production Manager and HR must approve.",
                "HQ / Vehicle Engineering supporting Launch Ramp: Director approval is required.",
                "HQ / Vehicle Engineering not supporting Launch Ramp: use standard manager approval.",
                "Outside the restriction, use standard manager approval for annual and personal leave.",
            )),
            ("6. Privacy and approval boundary", (
                "A leave pre-check is not approval. Supply only the role, location, dates, and reason category; do not include medical details.",
            )),
        ),
    ),
    "zh-tw": (
        "員工休假與福利指南",
        f"{AUTOMOTIVE_BU_NAME}｜員工與 Launch Ramp 政策",
        (
            ("1. 適用範圍", (
                "適用於四座廠區與總部的 Shop Floor 及 HQ / Vehicle Engineering 角色。",
                "本指南供休假預檢；核准權限仍由負責 HR 主管保留。",
            )),
            ("2. Day/Night 班別", (
                "Day 與 Night 班都以班次開始日認定，不以結束日計算。",
                "3 月 21 日開始、3 月 22 日結束的 Night 班，仍算 3 月 21 日。",
            )),
            ("3. 婚假", (
                "員工有 5 天有薪婚假，須在結婚登記後 3 個月內休畢。",
            )),
            ("4. 事前通知", (
                "請假 1–2 天須提前 3 個工作日（週一至週五）提出。",
                "請假 3 天以上須提前 14 個日曆日提出。",
                "病假與喪假不受上述通知期與 Launch Ramp 休假限制。",
                "依平常病假／喪假流程通報；不得延誤緊急照護。",
            )),
            ("5. Launch Ramp 休假限制", (
                "試產線凍結與換線：3 月 12–14 日；Model Launch Ramp Week：3 月 15–21 日。",
                "預排年假或個人假與 3 月 12–21 日（含首尾）重疊時，適用下列規則：",
                "Shop Floor：Production Manager 與 HR 均須核准。",
                "支援 Launch Ramp 的 HQ / Vehicle Engineering：須 Director 核准。",
                "未支援 Launch Ramp 的 HQ / Vehicle Engineering：依標準主管核准流程。",
                "限制期間以外，年假及個人假依標準主管核准流程。",
            )),
            ("6. 隱私與核准界線", (
                "休假預檢不等於核准。只提供職務、地點、日期與假別類別，不記錄醫療細節。",
            )),
        ),
    ),
    "zh-cn": (
        "员工休假与福利指南",
        f"{AUTOMOTIVE_BU_NAME}｜员工与 Launch Ramp 政策",
        (
            ("1. 适用范围", (
                "适用于四家工厂与总部的 Shop Floor 及 HQ / Vehicle Engineering 角色。",
                "本指南供休假预检；审批权限仍由责任 HR 主管保留。",
            )),
            ("2. Day/Night 班次", (
                "Day 和 Night 班均按班次开始日期认定，不按结束日期计算。",
                "3 月 21 日开始、3 月 22 日结束的 Night 班，仍算 3 月 21 日。",
            )),
            ("3. 婚假", (
                "员工有 5 天带薪婚假，须在结婚登记后 3 个月内休完。",
            )),
            ("4. 提前通知", (
                "请假 1–2 天须提前 3 个工作日（周一至周五）提交。",
                "请假 3 天以上须提前 14 个日历日提交。",
                "病假和丧假不受上述通知期和 Launch Ramp 休假限制。",
                "按正常病假／丧假流程报告；不得延误紧急救护。",
            )),
            ("5. Launch Ramp 休假限制", (
                "试产线冻结与换线：3 月 12–14 日；Model Launch Ramp Week：3 月 15–21 日。",
                "预排年假或事假与 3 月 12–21 日（含首尾）重叠时，适用以下规则：",
                "Shop Floor：Production Manager 和 HR 均须审批。",
                "支持 Launch Ramp 的 HQ / Vehicle Engineering：须 Director 审批。",
                "不支持 Launch Ramp 的 HQ / Vehicle Engineering：按标准经理审批流程。",
                "限制期间之外，年假及事假按标准经理审批流程。",
            )),
            ("6. 隐私与审批边界", (
                "休假预检不等于审批。仅提供职位、地点、日期和假别类别，不记录医疗细节。",
            )),
        ),
    ),
}

AUTOMOTIVE_SITE_LINES = tuple(
    "; ".join(f"{plant} {AUTOMOTIVE_SITES[plant]}" for plant in plants) + "."
    for plants in (("TW-A1", "TW-A2"), ("TW-A3", "TH-A4"))
)
AUTOMOTIVE_PLAYBOOKS = {
    "en": (
        "Launch Ramp Playbook",
        f"{AUTOMOTIVE_BU_NAME} | Model Launch Ramp Week | Operations playbook",
        (
            ("1. Launch window", (
                "Pilot-line freeze and changeover: Mar 12-14. Model Launch Ramp Week: Mar 15-21.",
                "During freeze, use only approved changes and record the revision at each shift handoff.",
            )),
            ("2. Plants and coordination", (
                *AUTOMOTIVE_SITE_LINES,
                "HQ / Vehicle Engineering coordinates build revisions, PPAP evidence and gate decisions.",
            )),
            ("3. Launch gates and release", (
                "Under IATF 16949 controls, verify the released build revision and operation sheet.",
                "Check PPAP and first-piece evidence; hold affected units if anything is missing or fails.",
                "Only authorized Plant Quality and Vehicle Engineering may clear their release gates.",
                "A readiness flag, report, or agent summary cannot release a line, vehicle, lot, or shipment.",
            )),
            ("4. HV safety and line stops", (
                "Stop and escalate unsafe conditions, failed HV safeguards, and missing quality evidence.",
                "Site HV safety and lockout/tagout apply; only qualified, authorized personnel may act.",
                "No energized DIY work, bypass of guards or holds, or agent-led restart.",
            )),
            ("5. Andon event priorities", (
                "Critical: HV isolation fault; Battery thermal event; Brake/steering safety issue.",
                "Urgent: Torque/traceability gap; Water leak / ingress.",
                "Standard: Cosmetic / trim defect; Other.",
                "Critical: escalate immediately via site emergency / Andon channels; do not wait for a flow.",
                "Urgent: contain affected units and notify Plant Quality promptly. Standard: log and route.",
            )),
            ("6. Traceability and handoff", (
                "Record PlantStationCode, VehicleProgram/build revision, affected lot or vehicle ID,",
                "released operation sheet, torque tool/result records, ReportID, owner and hold status.",
                "Carry unresolved holds into Day/Night handoff. Cite verified records; do not invent evidence.",
            )),
        ),
    ),
    "zh-tw": (
        "Launch Ramp 作戰手冊",
        f"{AUTOMOTIVE_BU_NAME}｜Model Launch Ramp Week｜營運作戰手冊",
        (
            ("1. Launch 時程", (
                "試產線凍結與換線：3 月 12–14 日；Model Launch Ramp Week：3 月 15–21 日。",
                "凍結期間只採用已核准的變更，並在每次交接記錄版本。",
            )),
            ("2. 廠區與協調", (
                *AUTOMOTIVE_SITE_LINES,
                "HQ / Vehicle Engineering 協調 build revision、PPAP 證據與 gate 決策。",
            )),
            ("3. Launch gate 與放行", (
                "依 IATF 16949 管制確認已 release 的 build revision 與作業單。",
                "確認 PPAP 與首件證據；缺漏或未達標時，須暫停放行受影響品項。",
                "僅獲授權的 Plant Quality 與 Vehicle Engineering 可解除各自的放行關卡。",
                "Readiness 旗標、回報或 agent 摘要都不能放行產線、車輛、批次或出貨。",
            )),
            ("4. HV 安全與停線", (
                "遇到不安全狀況、HV 防護失效或缺少品質證據時，停止作業並通報。",
                "依廠區 HV 安全及 lockout/tagout 規範，僅合格且獲授權的人員可執行。",
                "不得自行帶電作業、繞過防護或管制，亦不得由 agent 重啟產線。",
            )),
            ("5. Andon 事件優先順序", (
                "Critical：HV isolation fault、Battery thermal event、Brake/steering safety issue。",
                "Urgent：Torque/traceability gap、Water leak / ingress。",
                "Standard：Cosmetic / trim defect、Other。",
                "Critical 立即走廠區緊急／Andon 通報，不等待 flow；Urgent 隔離並通知 Plant Quality。",
                "Standard 則記錄並交由負責人處理。",
            )),
            ("6. 追溯與交接", (
                "記錄 PlantStationCode、VehicleProgram/build revision、受影響批次或車輛 ID、",
                "已 release 作業單、扭力工具與結果紀錄、ReportID、負責人及 hold 狀態。",
                "Day/Night 交接須保留未解除的 hold；引用已驗證紀錄，不得臆造證據。",
            )),
        ),
    ),
    "zh-cn": (
        "Launch Ramp 作战手册",
        f"{AUTOMOTIVE_BU_NAME}｜Model Launch Ramp Week｜运营作战手册",
        (
            ("1. Launch 时间", (
                "试产线冻结与换线：3 月 12–14 日；Model Launch Ramp Week：3 月 15–21 日。",
                "冻结期间只采用已审批的变更，并在每次交接时记录版本。",
            )),
            ("2. 工厂与协调", (
                *AUTOMOTIVE_SITE_LINES,
                "HQ / Vehicle Engineering 协调 build revision、PPAP 证据和 gate 决策。",
            )),
            ("3. Launch gate 与放行", (
                "按 IATF 16949 控制要求确认已 release 的 build revision 和作业单。",
                "核对 PPAP 和首件证据；缺失或不合格时，暂停放行受影响的产品。",
                "仅获授权的 Plant Quality 和 Vehicle Engineering 可解除各自的放行关卡。",
                "Readiness 标记、报告或 agent 摘要均不能放行产线、车辆、批次或发货。",
            )),
            ("4. HV 安全与停线", (
                "遇到不安全状况、HV 防护失效或缺少质量证据时，停止作业并上报。",
                "遵守工厂 HV 安全和 lockout/tagout 规定，仅合格且获授权的人员可执行。",
                "不得自行带电作业、绕过防护或管控，也不得由 agent 重启产线。",
            )),
            ("5. Andon 事件优先级", (
                "Critical：HV isolation fault、Battery thermal event、Brake/steering safety issue。",
                "Urgent：Torque/traceability gap、Water leak / ingress。",
                "Standard：Cosmetic / trim defect、Other。",
                "Critical 立即走工厂紧急／Andon 上报，不等待 flow；Urgent 隔离并通知 Plant Quality。",
                "Standard 则记录并交由负责人处理。",
            )),
            ("6. 追溯与交接", (
                "记录 PlantStationCode、VehicleProgram/build revision、受影响批次或车辆 ID、",
                "已 release 作业单、扭矩工具与结果记录、ReportID、负责人和 hold 状态。",
                "Day/Night 交接须保留未解除的 hold；引用已验证记录，不得臆造证据。",
            )),
        ),
    ),
}

AUTOMOTIVE_POLICIES = {
    "en": (
        "Tooling and HV Safety Policy",
        f"{AUTOMOTIVE_BU_NAME} | Approved tooling and HV safety policy",
        (
            ("1. Approved tooling and HV testing", (
                "Use approved fixtures, torque traceability tools, handling aids, or guarded HV test tooling.",
                "An inventory entry is not permission to use equipment or run an HV test.",
            )),
            ("2. Exact station and available stock", (
                "Match both PlantCode and StationCode exactly; confirm the listed Location.",
                "Require UnitsAvailable > 0. No cross-plant/station substitutions or assumptions about stock.",
            )),
            ("3. Product, line and revision compatibility", (
                "Match VehicleProgram, production line, and build revision to the released operation sheet.",
                "A setup sheet is usable only if it is released for that operation, station, and revision.",
                "Refer any uncertain fit or unreleased instruction to Vehicle Engineering; do not improvise.",
            )),
            ("4. Quality and safety approvals", (
                "Honor QualityApprovalRequired and SafetyApprovalRequired; report any pending approvals.",
                "Quality checks release, calibration, and traceability. Safety checks hazards and handling.",
            )),
            ("5. HV safety and accessibility boundary", (
                "Only qualified, authorized personnel follow site lockout/tagout and verified isolation rules.",
                "Do not give energized-work instructions or bypass any guards, interlocks or safety holds.",
                "Check reach, clear access, and lifting needs. If unsafe or uncertain, refer to site HV Safety.",
            )),
            ("6. Recommendation only", (
                "Cite EquipmentID and the policy section(s); state compatibility and any unmet conditions.",
                "Do not order, reserve, commission, authorize use, or promise availability or release.",
            )),
        ),
    ),
    "zh-tw": (
        "工裝與 HV 安全政策",
        f"{AUTOMOTIVE_BU_NAME}｜核准工裝與 HV 安全政策",
        (
            ("1. 核准工裝與 HV 測試", (
                "使用核准的治具、扭力追溯工具、搬運輔具或有防護的 HV 測試工裝。",
                "列入庫存不代表已獲准使用設備或執行 HV 測試。",
            )),
            ("2. 工作站與可用庫存", (
                "須完全符合 PlantCode 與 StationCode，並確認所列的 Location。",
                "UnitsAvailable 必須 > 0；不得跨廠／跨站替代，亦不得臆測庫存。",
            )),
            ("3. 產品、產線與版本相容性", (
                "比對 VehicleProgram、產線與 build revision 是否符合已 release 的作業單。",
                "Setup sheet 須已對該作業、工作站及版本 release 才可使用。",
                "相容性不明或指示未 release 時，請交由 Vehicle Engineering 處理，不得自行變更。",
            )),
            ("4. Quality 與 Safety 核准", (
                "遵守 QualityApprovalRequired 及 SafetyApprovalRequired，註明所有待完成的核准。",
                "Quality 確認放行、校正與追溯；Safety 確認危害與搬運要求。",
            )),
            ("5. HV 安全與無障礙界線", (
                "只有合格且獲授權人員才可依廠區 lockout/tagout 與隔離驗證規範作業。",
                "不得提供帶電作業指示或繞過護欄、interlock 或安全 hold。",
                "確認可及範圍、通道與抬舉需求；不安全或未確認時交由廠區 HV Safety 處理。",
            )),
            ("6. 僅供推薦", (
                "引用 EquipmentID 及政策章節，說明相容性與未滿足的條件。",
                "不得下單、預留、啟用、授權使用，亦不得承諾有貨或放行。",
            )),
        ),
    ),
    "zh-cn": (
        "工装与 HV 安全政策",
        f"{AUTOMOTIVE_BU_NAME}｜获批工装与 HV 安全政策",
        (
            ("1. 获批工装与 HV 测试", (
                "使用获批的治具、扭矩追溯工具、搬运辅助设备或有防护的 HV 测试工装。",
                "列入库存不代表获准使用设备或执行 HV 测试。",
            )),
            ("2. 工位与可用库存", (
                "必须完全匹配 PlantCode 与 StationCode，并确认所列的 Location。",
                "UnitsAvailable 必须 > 0；不得跨工厂或跨工位替换，也不得假设库存。",
            )),
            ("3. 产品、产线与版本兼容性", (
                "核对 VehicleProgram、产线和 build revision 是否符合已 release 的作业单。",
                "Setup sheet 须已对该操作、工位和版本 release 才可使用。",
                "兼容性不明或指示未 release 时，交由 Vehicle Engineering 处理，不得自行更改。",
            )),
            ("4. Quality 与 Safety 审批", (
                "遵守 QualityApprovalRequired 和 SafetyApprovalRequired，注明所有待完成的审批。",
                "Quality 核对放行、校准和追溯；Safety 核对危险和搬运要求。",
            )),
            ("5. HV 安全与无障碍边界", (
                "仅合格且获授权的人员可按工厂 lockout/tagout 和隔离验证规定作业。",
                "不得提供带电作业指示或绕过护栏、interlock 或安全 hold。",
                "检查触达范围、通道和抬举需求；不安全或不确定时交由工厂 HV Safety 处理。",
            )),
            ("6. 仅供推荐", (
                "引用 EquipmentID 和政策章节，说明兼容性和未满足的条件。",
                "不得下单、预留、投运、授权使用，也不得承诺有货或放行。",
            )),
        ),
    ),
}

AUTOMOTIVE_EXECUTION_GUIDES = {
    "en": (
        ("1. Purpose and scope",
         "Day/Night Shop Floor execution guide for TW-A1, TW-A2, TW-A3 and TH-A4, coordinated with HQ / Vehicle Engineering."),
        ("2. Pilot-line freeze and changeover",
         "Mar 12-14 is the pilot-line freeze and changeover; Model Launch Ramp Week is Mar 15-21. Use only approved changes and record the outgoing and incoming build revisions."),
        ("3. Pre-shift launch gates",
         "Before the first build, confirm the released operation sheet and tooling, PPAP status, first-piece signoff, material lots, and any safety or quality hold. Readiness is not release."),
        ("4. In-shift quality and torque traceability",
         "For each affected lot or vehicle ID, link PlantStationCode, VehicleProgram, build revision, torque tool/calibration status and results to the released operation sheet. Stop and contain if traceability is missing."),
        ("5. Day/Night handoff",
         "Use the shift-start date. Record the last verified build, unresolved holds or ReportID values, physical containment status, owner, and next checkpoint. Never claim an approval based on an agent response."),
        ("6. Safety/quality stop and release boundary",
         "Stop on an HV, brake/steering, or other unsafe condition, a failed quality check, or an unapproved change. Use site Andon and lockout/tagout rules; only qualified, authorized personnel may act. Escalate to Plant Quality, Vehicle Engineering or site HV Safety; only authorized personnel clear their gates. Do not restart, release or ship on the basis of an agent recommendation."),
    ),
    "zh-tw": (
        ("1. 目的與範圍",
         "供 TW-A1、TW-A2、TW-A3 及 TH-A4 與 HQ / Vehicle Engineering 協作的 Day/Night Shop Floor 執行指南。"),
        ("2. 試產線凍結與換線",
         "3 月 12–14 日為試產線凍結與換線；3 月 15–21 日為 Model Launch Ramp Week。只採用核准的變更，並記錄切換前後的 build revision。"),
        ("3. 開班前 Launch gate",
         "首批投產前，確認已 release 的作業單與工裝、PPAP 狀態、首件簽核、物料批次及安全或品質 hold。Readiness 不等於放行。"),
        ("4. 班內品質與扭力追溯",
         "針對每個受影響批次或車輛 ID，將 PlantStationCode、VehicleProgram、build revision、扭力工具／校正狀態及結果連結至已 release 的作業單。缺少追溯資訊時須停線並隔離。"),
        ("5. Day/Night 交接",
         "以班次開始日認定。記錄最後一次已驗證的生產、未解除的 hold 或 ReportID、實體隔離狀態、負責人及下一個查核點。不得依 agent 回覆宣稱已核准。"),
        ("6. 安全／品質停線與放行界線",
         "遇到 HV、煞車／轉向或其他不安全狀況、品質檢查未通過或未核准的變更時停線。遵照廠區 Andon 與 lockout/tagout 規範，僅合格且獲授權者可執行。轉交 Plant Quality、Vehicle Engineering 或廠區 HV Safety，由各自獲授權人員解除關卡。不得憑 agent 推薦重啟、放行或出貨。"),
    ),
    "zh-cn": (
        ("1. 目的与范围",
         "供 TW-A1、TW-A2、TW-A3 及 TH-A4 与 HQ / Vehicle Engineering 协作的 Day/Night Shop Floor 执行指南。"),
        ("2. 试产线冻结与换线",
         "3 月 12–14 日为试产线冻结与换线；3 月 15–21 日为 Model Launch Ramp Week。仅采用已审批的变更，并记录切换前后的 build revision。"),
        ("3. 班前 Launch gate",
         "首批投产前，核对已 release 的作业单和工装、PPAP 状态、首件签核、物料批次及安全或质量 hold。Readiness 不等于放行。"),
        ("4. 班内质量与扭矩追溯",
         "针对每个受影响的批次或车辆 ID，将 PlantStationCode、VehicleProgram、build revision、扭矩工具／校准状态及结果关联至已 release 的作业单。缺少追溯信息时须停线并隔离。"),
        ("5. Day/Night 交接",
         "按班次开始日期认定。记录最后一次已验证的生产、未解除的 hold 或 ReportID、实体隔离状态、负责人和下一个检查点。不得凭 agent 回复宣称已审批。"),
        ("6. 安全／质量停线与放行边界",
         "遇到 HV、制动／转向或其他不安全状况、质量检查失败或未经审批的变更时停线。遵守工厂 Andon 和 lockout/tagout 规定，仅合格且获授权者可执行。转给 Plant Quality、Vehicle Engineering 或工厂 HV Safety，由各自获授权人员解除关卡。不得凭 agent 推荐重启、放行或发货。"),
    ),
}

AUTOMOTIVE_FAQS = {
    "en": (
        ("When does Model Launch Ramp Week start?",
         "Model Launch Ramp Week is Mar 15-21. The pilot-line freeze and changeover run Mar 12-14."),
        ("Which locations are covered?",
         "TW-A1, TW-A2, TW-A3, TH-A4, and HQ / Vehicle Engineering. See section 2 of the Launch Ramp Playbook."),
        ("How much marriage leave is available?",
         "Section 3 of the leave guide gives 5 paid days, taken within 3 months of registration."),
        ("What notice is needed for planned leave?",
         "1-2 days need 3 Monday-Friday working days in advance; 3 or more days need 14 calendar days. Sick and bereavement leave are exempt from these notice rules and the ramp restriction."),
        ("Who approves annual or personal leave during Mar 12-21?",
         "Shop Floor needs both Production Manager and HR. HQ / Vehicle Engineering supporting Launch Ramp needs Director approval; non-supporting staff use standard manager approval. Use the Day or Night shift's start date."),
        ("Which defect types are Critical, Urgent, and Standard?",
         "Critical: HV isolation fault, Battery thermal event, or Brake/steering safety issue. Urgent: Torque/traceability gap or Water leak / ingress. Standard: Cosmetic / trim defect or Other. Use site emergency / Andon channels for Critical cases without waiting for a workflow."),
        ("Can a readiness flag release a vehicle or end a containment hold?",
         "No. Only authorized owners may clear release gates after checking the released revision, required PPAP and first-piece evidence, traceability, and open holds."),
        ("Can an agent reserve, commission, or authorize HV tooling?",
         "No. It can only recommend policy-approved, build-compatible stock at the exact plant/station, cite the EquipmentID and policy section, and identify any required Quality and Safety approvals. Never provide energized-work steps, order, reserve, commission, or promise."),
    ),
    "zh-tw": (
        ("Model Launch Ramp Week 何時開始？",
         "Model Launch Ramp Week 為 3 月 15–21 日。試產線凍結與換線為 3 月 12–14 日。"),
        ("涵蓋哪些地點？",
         "TW-A1、TW-A2、TW-A3、TH-A4，以及 HQ / Vehicle Engineering。參閱 Launch Ramp 作戰手冊第 2 節。"),
        ("可以請幾天婚假？",
         "休假指南第 3 節提供 5 天有薪婚假，須在登記後 3 個月內休畢。"),
        ("預排休假適用的通知期為何？",
         "1–2 天須提前 3 個工作日（週一至週五）；3 天以上須提前 14 個日曆日。病假與喪假不受上述通知期與 Launch Ramp 休假限制。"),
        ("3 月 12–21 日的年假或個人假由誰核准？",
         "Shop Floor 須 Production Manager 與 HR 均核准。支援 Launch Ramp 的 HQ / Vehicle Engineering 須 Director 核准；未支援人員依標準主管核准流程。Day 與 Night 班都以開始日認定。"),
        ("哪些缺陷屬於 Critical、Urgent 或 Standard？",
         "Critical：HV isolation fault、Battery thermal event 或 Brake/steering safety issue。Urgent：Torque/traceability gap 或 Water leak / ingress。Standard：Cosmetic / trim defect 或 Other。Critical 事件立即走廠區緊急／Andon 通報，不等待 workflow。"),
        ("可依 readiness 旗標放行車輛或解除隔離 hold 嗎？",
         "不可以。僅獲授權負責人可在檢查已 release 版本、必要的 PPAP 與首件證據、追溯與未解除 hold 後，解除放行關卡。"),
        ("agent 可以預留、啟用或授權使用 HV 工裝嗎？",
         "不可以。只能推薦政策允許、版本相容且指定廠區／工作站有庫存的工裝，引用 EquipmentID 及政策章節，並列出必要的 Quality 與 Safety 核准。不得提供帶電作業步驟、下單、預留、啟用或承諾。"),
    ),
    "zh-cn": (
        ("Model Launch Ramp Week 何时开始？",
         "Model Launch Ramp Week 为 3 月 15–21 日。试产线冻结与换线为 3 月 12–14 日。"),
        ("覆盖哪些地点？",
         "TW-A1、TW-A2、TW-A3、TH-A4，以及 HQ / Vehicle Engineering。参见 Launch Ramp 作战手册第 2 节。"),
        ("可以请几天婚假？",
         "休假指南第 3 节提供 5 天带薪婚假，须在登记后 3 个月内休完。"),
        ("预排休假适用的通知期是什么？",
         "1–2 天须提前 3 个工作日（周一至周五）；3 天以上须提前 14 个日历日。病假和丧假不受上述通知期和 Launch Ramp 休假限制。"),
        ("3 月 12–21 日的年假或事假由谁审批？",
         "Shop Floor 须 Production Manager 和 HR 均审批。支持 Launch Ramp 的 HQ / Vehicle Engineering 须 Director 审批；不支持的人员按标准经理审批流程。Day 和 Night 班均按开始日期认定。"),
        ("哪些缺陷属于 Critical、Urgent 或 Standard？",
         "Critical：HV isolation fault、Battery thermal event 或 Brake/steering safety issue。Urgent：Torque/traceability gap 或 Water leak / ingress。Standard：Cosmetic / trim defect 或 Other。Critical 事件立即走工厂紧急／Andon 上报，不等待 workflow。"),
        ("可按 readiness 标记放行车辆或解除隔离 hold 吗？",
         "不可以。仅获授权负责人可在核对已 release 版本、所需的 PPAP 和首件证据、追溯与未解除 hold 后，解除放行关卡。"),
        ("agent 可以预留、投运或授权使用 HV 工装吗？",
         "不可以。只能推荐政策允许、版本兼容且指定工厂／工位有库存的工装，引用 EquipmentID 和政策章节，并列明必要的 Quality 和 Safety 审批。不得提供带电作业步骤、下单、预留、投运或承诺。"),
    ),
}

AUTOMOTIVE_SKILL_CONTENT = {
    "en": (
        "Recommend compatible positive-stock tooling from the exact 60-station inventory slice after policy checks.",
        """# Tooling recommendation

Required inputs: PlantCode, StationCode, full PlantStationCode when supplied, tooling need, VehicleProgram/build revision, released operation sheet, and safety/accessibility requirements. If the exact plant and station are missing, ask and do not call the inventory tool.

1. Read `Tooling-and-HV-Safety-Policy.pdf` first. Confirm the EquipmentType, VehicleProgram/build revision, released setup, Quality and Safety conditions.
2. Normalize a full `TW-A3-BAT-01` code to `<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'`. Never place the full code in `<prefix>_stationcode`.
3. Call `Get plant tooling inventory` only with the exact plant/station values. Sort by `<prefix>_equipmentid asc` and retain only `UnitsAvailable > 0`.
4. Recommend only a policy-supported positive-stock row. Cite EquipmentID and policy section(s), explain revision fit, and report QualityApprovalRequired, SafetyApprovalRequired, SafetyNotes, and AccessibilityNotes.
5. If no eligible row exists, say no positive-stock match is available. Refer active PPAP/quality or HV/LOTO cases to the specialist contact; never substitute another station, order, reserve, authorize use, or provide energized-work steps.
""",
    ),
    "zh-tw": (
        "依政策檢查後，從精確 60 工站庫存切片推薦相容且有正向庫存的工裝。",
        """# 工裝推薦

必要輸入：PlantCode、StationCode、若有則提供完整 PlantStationCode、工裝需求、VehicleProgram/build revision、released operation sheet，以及安全／無障礙需求。廠區與工站任一缺少時先詢問，不得呼叫庫存工具。

1. 先閱讀 `Tooling-and-HV-Safety-Policy.pdf`，確認 EquipmentType、VehicleProgram/build revision、released setup 及 Quality／Safety 條件。
2. 將完整 `TW-A3-BAT-01` 正規化為 `<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'`；不得把完整碼填入 `<prefix>_stationcode`。
3. 只以精確廠區／工站值呼叫 `Get plant tooling inventory`，依 `<prefix>_equipmentid asc` 排序，僅保留 `UnitsAvailable > 0`。
4. 只推薦有政策依據的正向庫存資料列。引用 EquipmentID 與政策章節，說明版本相容性及 QualityApprovalRequired、SafetyApprovalRequired、SafetyNotes、AccessibilityNotes。
5. 沒有合格資料列時明確說明。進行中的 PPAP／品質或 HV／LOTO 個案交由專責窗口；不得替換其他工站、下單、預留、授權使用或提供帶電作業步驟。
""",
    ),
    "zh-cn": (
        "按政策检查后，从精确 60 个工位库存切片推荐兼容且有正库存的工装。",
        """# 工装推荐

必需输入：PlantCode、StationCode、若有则提供完整 PlantStationCode、工装需求、VehicleProgram/build revision、released operation sheet，以及安全／无障碍需求。工厂和工位任一缺失时先询问，不得调用库存工具。

1. 先阅读 `Tooling-and-HV-Safety-Policy.pdf`，确认 EquipmentType、VehicleProgram/build revision、released setup 及 Quality／Safety 条件。
2. 将完整 `TW-A3-BAT-01` 规范化为 `<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'`；不得将完整代码填入 `<prefix>_stationcode`。
3. 仅以精确工厂／工位值调用 `Get plant tooling inventory`，按 `<prefix>_equipmentid asc` 排序，只保留 `UnitsAvailable > 0`。
4. 仅推荐有政策依据的正库存数据行。引用 EquipmentID 和政策章节，说明版本兼容性及 QualityApprovalRequired、SafetyApprovalRequired、SafetyNotes、AccessibilityNotes。
5. 没有合格数据行时明确说明。进行中的 PPAP／质量或 HV／LOTO 个案交由专责窗口；不得替换其他工位、下单、预留、授权使用或提供带电作业步骤。
""",
    ),
}

SEATED_ACCESS = (
    "Controls are accessible from a seated position; keep the approach clear.",
    "可從坐姿操作控制器；保持進出通道暢通。",
    "可在坐姿下操作控制器；保持进出通道畅通。",
)
LIFT_ASSIST = (
    "Use the site's approved lift-assist; confirm the approach is unobstructed.",
    "使用廠區核准的抬舉輔具，並確認通道無障礙物。",
    "使用工厂获批的起吊辅助设备，并确认通道无障碍物。",
)
GUARDED_HV = "Guarded HV isolation test tooling"
HV_NOTE = (
    "Site HV Safety approval and qualified-person review are required; do not perform energized work.",
    "須廠區 HV Safety 核准及合格人員查核；不得進行帶電作業。",
    "须工厂 HV Safety 审批和合格人员核查；不得进行带电作业。",
)
AUTOMOTIVE_TOOLING = (
    ("FIX-0001", "EV-X1 Rev B Body Datum Fixture", "Body-structure alignment fixture",
     "TW-A1", "A1-STAMP-01", ("Body fixture bay", "車身治具區", "车身治具区"), 3, True, False,
     LIFT_ASSIST, ("Confirm released fixture revision.", "確認已 release 的治具版本。", "确认已 release 的治具版本。")),
    ("FIX-0002", "EV-X1 Rev B Body Pin Cart", "Body-structure handling aid",
     "TW-A1", "A1-STAMP-01", ("Pin cart dock", "定位銷推車停放區", "定位销推车停放区"), 4, False, False,
     ("Waist-height storage.", "採腰高儲位。", "采用腰高库位。"),
     ("Keep the marked aisle clear.", "保持標示通道暢通。", "保持标示通道畅通。")),
    ("FIX-0003", "EV-X2 Rev C Panel Transport Rack", "Panel handling aid",
     "TW-A1", "A1-STAMP-02", ("Panel staging bay", "鈑件暫放區", "钣件暂存区"), 1, False, True,
     LIFT_ASSIST, ("Confirm rack rating with site Safety.", "由廠區 Safety 確認料架額定規格。", "由工厂 Safety 确认料架额定规格。")),
    ("FIX-0004", "EV-X1 Rev B Torque Data Station", "Torque traceability tooling",
     "TW-A2", "A2-FINAL-01", ("Final torque bay", "總裝扭力區", "总装扭矩区"), 3, True, False,
     SEATED_ACCESS, ("Quality must verify calibration and trace records.", "須由 Quality 驗證校正與追溯紀錄。", "须由 Quality 验证校准与追溯记录。")),
    ("FIX-0005", "EV-X2 Rev C Brake Module Positioner", "Brake module assembly fixture",
     "TW-A2", "A2-FINAL-01", ("Brake module rack", "煞車模組架", "制动模块架"), 0, True, True,
     LIFT_ASSIST, ("No substitute without engineering release.", "未經工程放行不得替代。", "未经工程放行不得替换。")),
    ("FIX-0006", "EV-X1 Rev B Cockpit Calibration Stand", "ADAS & cockpit fixture",
     "TW-A2", "A2-ADAS-01", ("Cockpit calibration cart", "座艙校正推車", "座舱校准推车"), 2, True, False,
     SEATED_ACCESS, ("Confirm approved calibration evidence.", "確認核准的校正證據。", "确认已审批的校准证据。")),
    ("FIX-0007", "EV-X1 Rev B Guarded HV Isolation Test Set", GUARDED_HV,
     "TW-A3", "A3-BAT-01", ("Guarded pack test bay", "電池包防護測試區", "电池包防护测试区"), 2, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-0008", "EV-X1 Rev B Guarded HV Isolation Backup Kit", GUARDED_HV,
     "TW-A3", "A3-BAT-01", ("Pack test backup cabinet", "電池包測試備品櫃", "电池包测试备品柜"), 0, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-0009", "EV-X1 Rev B Guarded HV Isolation Bench", GUARDED_HV,
     "TW-A3", "A3-BAT-02", ("Pilot pack test bay", "電池包試產測試區", "电池包试产测试区"), 1, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-0010", "EV-X1 Rev B Guarded HV Isolation Cart", GUARDED_HV,
     "TH-A4", "A4-BAT-01", ("Rayong pack test bay", "Rayong 電池包測試區", "Rayong 电池包测试区"), 2, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-0011", "EV-X2 Rev C Pack Cradle", "Pack handling aid",
     "TH-A4", "A4-BAT-01", ("Pack cradle rack", "電池包托架區", "电池包托架区"), 1, True, True,
     LIFT_ASSIST, ("Confirm fixture release and rated handling.", "確認治具放行及搬運額定限制。", "确认治具放行及搬运额定限制。")),
    ("FIX-0012", "EV-X2 Rev C Enclosure Leak-Test Fixture", "Ingress test fixture",
     "TH-A4", "A4-SUB-01", ("Sub-assembly quality bay", "子組件品質區", "子组件质量区"), 2, True, False,
     SEATED_ACCESS, ("Refer failed checks to Plant Quality.", "檢查未通過時交由 Plant Quality。", "检查未通过时转给 Plant Quality。")),
    ("FIX-0013", "EV-X1 Rev B Drive Unit Stand", "E-drive handling aid",
     "TW-A3", "A3-DRIV-01", ("E-drive staging bay", "電驅暫放區", "电驱暂存区"), 1, False, True,
     LIFT_ASSIST, ("Use only the site's released handling configuration.", "僅使用廠區已 release 的搬運配置。", "仅使用工厂已 release 的搬运配置。")),
)

AUTOMOTIVE_INCIDENTS = (
    ("2026-03-15 07:15:00", "TW-A3-BAT-01", "HV isolation fault", "EV-X1",
     ("Isolation evidence failed the gate; work stopped and site HV Safety was notified.",
      "隔離證據未通過關卡；已停工並通報廠區 HV Safety。",
      "隔离证据未通过关卡；已停工并上报工厂 HV Safety。"),
     "In progress"),
    ("2026-03-15 09:20:00", "TH-A4-BAT-01", "Battery thermal event", "EV-X2",
     ("A pack thermal alarm activated. Site emergency escalation was initiated.",
      "電池包熱警報已啟動，已走廠區緊急通報流程。",
      "电池包热报警已启动，已走工厂紧急上报流程。"),
     "Open"),
    ("2026-03-16 08:40:00", "TW-A2-FINAL-01", "Brake/steering safety issue", "EV-X1",
     ("Brake gate signoff is missing; the affected unit is held and Andon was notified.",
      "缺少煞車關卡簽核；受影響車輛已暫停放行並通報 Andon。",
      "缺少制动关卡签核；受影响车辆已暂停放行并上报 Andon。"),
     "Open"),
    ("2026-03-16 15:10:00", "TW-A2-FINAL-01", "Torque/traceability gap", "EV-X1",
     ("Torque record cannot be linked to the vehicle ID; affected units are on hold.",
      "扭力紀錄無法連結車輛 ID；受影響品項暫停放行。",
      "扭矩记录无法关联车辆 ID；受影响产品暂停放行。"),
     "In progress"),
    ("2026-03-17 10:25:00", "TH-A4-SUB-01", "Water leak / ingress", "EV-X2",
     ("Ingress check failed on the enclosure lot; Plant Quality is reviewing containment.",
      "外殼批次未通過進水檢查；Plant Quality 正檢視隔離狀態。",
      "外壳批次未通过进水检查；Plant Quality 正在核查隔离状态。"),
     "In progress"),
    ("2026-03-18 07:55:00", "TW-A1-STAMP-01", "Cosmetic / trim defect", "EV-X1",
     ("A cosmetic mark was logged on a body panel; the record was closed after disposition.",
      "車身面板的外觀痕跡已記錄；處置完成後紀錄已結案。",
      "车身面板的外观痕迹已记录；处置完成后记录已关闭。"),
     "Resolved"),
    ("2026-03-19 19:35:00", "TW-A3-DRIV-01", "Other", "EV-X1",
     ("A routine shift handoff note is missing; the shift owner was asked to supply it.",
      "缺少例行班別交接備註；已請班別負責人補齊。",
      "缺少例行班次交接备注；已请班次负责人补齐。"),
     "Open"),
)


class AssetError(ValueError):
    """A missing or invalid generation input or output."""


@dataclass(frozen=True)
class Asset:
    path: Path
    build: Callable[[], bytes]
    validate: Callable[[bytes], object]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssetError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_runtime() -> None:
    require(
        sys.implementation.name == "cpython" and sys.version_info[:3] == PYTHON_VERSION
        and sys.version_info.releaselevel == "final",
        f"CPython 3.12.13 required; found {sys.implementation.name} {sys.version.split()[0]}",
    )
    for package, expected in DEPENDENCIES.items():
        try:
            actual = version(package)
        except PackageNotFoundError as error:
            raise AssetError(f"{package} is missing; run this script with uv run --script") from error
        require(actual == expected, f"{package}=={expected} required; found {actual}")
    from openpyxl.xml import LXML
    import reportlab.rl_config as reportlab_config

    require(LXML is False, "OpenPyXL must use the pinned ElementTree backend (LXML=False)")
    require(int(reportlab_config.useA85) == 0, "ReportLab ASCII85 output must be disabled")


def normalize_lf(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def utf8(data: bytes) -> str:
    require(not data.startswith(b"\xef\xbb\xbf"), "UTF-8 BOM is not permitted")
    return data.decode("utf-8")


def csv_bytes(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> bytes:
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    for row_number, row in enumerate((headers,), 1):
        for field in row:
            if isinstance(field, str):
                require_clean_generated_text(field, f"CSV row {row_number}")
        writer.writerow(row)
    for row_number, row in enumerate(rows, 2):
        for field in row:
            if isinstance(field, str):
                require_clean_generated_text(field, f"CSV row {row_number}")
        writer.writerow(row)
    return out.getvalue().encode("utf-8")


def csv_rows(
    data: bytes,
    headers: tuple[str, ...],
    *,
    allow_blank_columns: Sequence[int] = (),
) -> list[list[str]]:
    text = utf8(data)
    require(text.endswith("\n") and "\r" not in text, "CSV must use LF line endings")
    rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    require(bool(rows) and tuple(rows[0]) == headers, f"CSV headers must be {', '.join(headers)}")
    body = rows[1:]
    blanks = set(allow_blank_columns)
    require(
        all(
            len(row) == len(headers)
            and all(field.strip() or index in blanks for index, field in enumerate(row))
            for row in body
        ),
        "CSV has a blank field or inconsistent row width",
    )
    for row_number, row in enumerate(body, 2):
        for field in row:
            require_clean_generated_text(field, f"CSV row {row_number}")
    return body


def require_clean_generated_text(text: str, context: str) -> None:
    match = ANTI_BOILERPLATE.search(text)
    require(
        match is None,
        f"{context} contains immersion-breaking boilerplate: {match.group(0)!r}" if match else "",
    )


def require_contiguous_ids(rows: Sequence[Sequence[str]], prefix: str) -> None:
    require(
        [row[0] for row in rows] == [f"{prefix}-{number:04d}" for number in range(1, DATA_ROW_COUNT + 1)],
        f"{prefix} IDs must be unique, ordered, and contiguous from 0001 to 1500",
    )


def localized_variant(base: tuple[str, str, str], variant: int, locale: str) -> str:
    lang = LOCALES.index(locale)
    if locale == "en":
        return f"{base[lang]} — Series {variant:02d}"
    if locale == "zh-tw":
        return f"{base[lang]}－款式 {variant:02d}"
    return f"{base[lang]}—款式 {variant:02d}"


def retail_catalog_records(locale: str) -> list[tuple[object, ...]]:
    lang = LOCALES.index(locale)
    rng = random.Random(70_008_001)
    rows: list[tuple[object, ...]] = []
    for number in range(1, DATA_ROW_COUNT + 1):
        if number <= len(PRODUCTS):
            name, category, stock, _old_eligible = PRODUCTS[number - 1]
            product_name = name[lang]
        elif number == len(PRODUCTS) + 1:
            category = 0
            stock = rng.randrange(15, 61)
            product_name = RETAIL_BUNDLE_NAMES[lang]
        else:
            category = (number - len(PRODUCTS) - 2) % len(CATEGORIES)
            base = RETAIL_PRODUCT_BASES[category][(number // len(CATEGORIES)) % 2]
            product_name = localized_variant(base, number, locale)
            stock = rng.randrange(0, 81)

        excluded = category in RETAIL_EXCLUDED_CATEGORIES
        fixed_bundle = product_name == RETAIL_BUNDLE_NAMES[lang]
        unit_price = f"{rng.randrange(79, 5_001) / 10:.2f}"
        if fixed_bundle:
            price_type = "FixedBundle"
            discount = 0
        elif excluded:
            price_type = "PercentOff"
            discount = 0
        else:
            price_type = "PercentOff"
            discount = rng.randrange(20, 51)
        exclusion_reason = (
            RETAIL_EXCLUSION_REASONS[category - RETAIL_EXCLUDED_CATEGORIES[0]][lang]
            if excluded else ""
        )
        rows.append((
            f"MS-{number:04d}", product_name, CATEGORIES[category][lang], unit_price,
            price_type, discount, stock, str(not excluded).lower(), exclusion_reason,
        ))
    return rows


def build_catalog(locale: str) -> bytes:
    return csv_bytes(CATALOG_HEADERS, retail_catalog_records(locale))


def validate_catalog(data: bytes, locale: str) -> None:
    rows = csv_rows(data, CATALOG_HEADERS, allow_blank_columns=(8,))
    require_clean_generated_text(utf8(data), "Retail catalog")
    require(len(rows) == DATA_ROW_COUNT, "Retail product catalog must contain exactly 1,500 data rows")
    require_contiguous_ids(rows, "MS")
    require(len({row[1].casefold() for row in rows}) == DATA_ROW_COUNT, "Retail product names must be unique")
    lang = LOCALES.index(locale)
    allowed_categories = {value[lang] for value in CATEGORIES}
    excluded_categories = {CATEGORIES[index][lang] for index in RETAIL_EXCLUDED_CATEGORIES}
    excluded_reasons = {
        CATEGORIES[index][lang]: RETAIL_EXCLUSION_REASONS[offset][lang]
        for offset, index in enumerate(RETAIL_EXCLUDED_CATEGORIES)
    }
    require({row[2] for row in rows} == allowed_categories, "Retail catalog must use all 12 business categories")
    for sku, name, category, price, price_type, discount, stock, eligible, reason in rows:
        excluded = category in excluded_categories
        require(
            re.fullmatch(r"\d+\.\d{2}", price) is not None and float(price) > 0
            and re.fullmatch(r"\d+", stock) is not None and int(stock) >= 0
            and eligible in {"true", "false"}
            and price_type in {"PercentOff", "FixedBundle"}
            and (eligible == "false") == excluded,
            f"invalid Retail price, stock, or Mega Sale eligibility at {sku}",
        )
        if excluded:
            require(
                price_type == "PercentOff" and discount == "0"
                and reason == excluded_reasons[category],
                f"excluded Retail row {sku} needs PercentOff, zero discount, and the matching exclusion reason",
            )
        elif price_type == "FixedBundle":
            require(
                name == RETAIL_BUNDLE_NAMES[lang] and discount == "0" and reason == "",
                f"fixed-bundle row {sku} does not match the authorized bundle contract",
            )
        else:
            require(
                price_type == "PercentOff" and re.fullmatch(r"\d+", discount)
                and 20 <= int(discount) <= 50 and reason == "",
                f"eligible Retail row {sku} needs a 20-50% discount",
            )
    require(
        sum(row[4] == "FixedBundle" for row in rows) == 1,
        "Skincare Starter Bundle must be the sole FixedBundle catalog row",
    )


def retail_equipment_model_keys(store: str) -> tuple[tuple[int, int], ...]:
    store_number = int(store[1:])
    rng = random.Random(70_008_100 + store_number)
    keys = [(kind, variant) for kind in range(len(RETAIL_EQUIPMENT_TYPES)) for variant in range(2)]
    fixed: tuple[tuple[int, int], ...]
    blocked_types: set[int] = set()
    if store == "S101":
        fixed = ((0, 0), (1, 0), (2, 0), (5, 0))
        blocked_types = {1, 2}
    elif store == "S102":
        fixed = ((1, 0), (3, 0))
    elif store == "S103":
        fixed = ((2, 0), (4, 0))
    else:
        fixed = ()
    candidates = [key for key in keys if key not in fixed and key[0] not in blocked_types]
    rng.shuffle(candidates)
    return (*fixed, *candidates[:30 - len(fixed)])


def retail_inventory_records(locale: str) -> list[tuple[object, ...]]:
    lang = LOCALES.index(locale)
    rng = random.Random(70_008_200)
    stores = tuple(f"S{number}" for number in range(101, 151))
    plans = {store: list(retail_equipment_model_keys(store)) for store in stores}
    anchor_rows = {index: row for index, row in enumerate(EQUIPMENT, 1)}
    rows: list[tuple[object, ...] | None] = [None] * DATA_ROW_COUNT
    used: dict[str, set[tuple[int, int]]] = {store: set() for store in stores}
    for number, anchor in sorted(anchor_rows.items()):
        item_id, name, type_index, location, units, notes = anchor
        model_type = RETAIL_EQUIPMENT_TYPES[type_index][:3]
        rows[number - 1] = (
            item_id, name[lang], model_type[lang], location, units,
            str(type_index in RETAIL_MANAGER_APPROVAL_TYPE_INDEXES).lower(),
            notes[lang],
        )
        key = (type_index, 0)
        plans[location].remove(key)
        used[location].add(key)

    schedule = ("S101", "S102", "S103") * 4
    for number, store in enumerate(schedule, 9):
        key = plans[store].pop(0)
        kind, variant = key
        base = RETAIL_EQUIPMENT_TYPES[kind]
        rows[number - 1] = (
            f"EQ-{number:04d}", localized_variant(base[:3], variant + 1, locale),
            base[:3][lang], store, rng.randrange(0, 9),
            str(kind in RETAIL_MANAGER_APPROVAL_TYPE_INDEXES).lower(),
            (
                "Use at the assigned location and keep the approach and exit route clear.",
                "僅在指定位置使用，並保持進出路線與出口暢通。",
                "仅在指定位置使用，并保持进出路线和出口畅通。",
            )[lang],
        )
        used[store].add(key)

    number = 21
    for store in stores:
        for kind, variant in plans[store]:
            require(number <= DATA_ROW_COUNT, "Retail inventory plan exceeds 1,500 rows")
            base = RETAIL_EQUIPMENT_TYPES[kind]
            units = 0 if (number + int(store[1:])) % 11 == 0 else rng.randrange(1, 13)
            rows[number - 1] = (
                f"EQ-{number:04d}", localized_variant(base[:3], variant + 1, locale),
                base[:3][lang], store, units,
                str(kind in RETAIL_MANAGER_APPROVAL_TYPE_INDEXES).lower(),
                (
                    "Keep aisles clear, inspect the unit before use, and follow the approval flag.",
                    "保持走道淨空、使用前檢查設備，並遵循核准旗標。",
                    "保持通道净空、使用前检查设备，并遵循审批标记。",
                )[lang],
            )
            number += 1
            used[store].add((kind, variant))
    require(number - 1 == DATA_ROW_COUNT, "Retail inventory plan did not produce exactly 1,500 rows")
    for store in stores:
        require(len(used[store]) == 30, f"{store} must contain 30 distinct equipment models")
    return [row for row in rows if row is not None]


def build_inventory(locale: str) -> bytes:
    return csv_bytes(INVENTORY_HEADERS, retail_inventory_records(locale))


def validate_inventory(data: bytes, locale: str) -> None:
    rows = csv_rows(data, INVENTORY_HEADERS)
    require_clean_generated_text(utf8(data), "Retail inventory")
    require(len(rows) == DATA_ROW_COUNT, "Retail equipment inventory must contain exactly 1,500 rows")
    require_contiguous_ids(rows, "EQ")
    expected_stores = tuple(f"S{number}" for number in range(101, 151))
    counts = Counter(row[3] for row in rows)
    require(
        tuple(counts[store] for store in expected_stores) == (30,) * 50 and len(counts) == 50,
        "Retail inventory must map S101-S150 to exactly 30 rows per store",
    )
    require(
        all(
            re.fullmatch(r"S(10[1-9]|1[1-4][0-9]|150)", location)
            and re.fullmatch(r"\d+", units) and approval in {"true", "false"}
            for _, _, _, location, units, approval, _ in rows
        ),
        "invalid Retail store code, stock quantity, or approval flag",
    )
    require(
        all(len({row[1] for row in rows if row[3] == store}) == 30 for store in expected_stores),
        "every Retail store must have 30 distinct equipment item models or variants",
    )
    lang = LOCALES.index(locale)
    expected_type_indexes = {
        RETAIL_EQUIPMENT_TYPES[index][lang]: index
        for index in range(len(RETAIL_EQUIPMENT_TYPES))
    }
    require(
        set(row[2] for row in rows) == set(expected_type_indexes),
        "Retail inventory must use exactly the 20 authorized EquipmentType values",
    )
    approval_by_model: dict[tuple[str, str], set[str]] = {}
    for _, model_name, equipment_type, _, _, approval, _ in rows:
        approval_by_model.setdefault((equipment_type, model_name), set()).add(approval)
    require(
        all(len(flags) == 1 for flags in approval_by_model.values()),
        "the same Retail EquipmentType and model/variant must always use one ManagerApprovalRequired value",
    )
    require(
        all(
            flags == {
                str(expected_type_indexes[equipment_type] in RETAIL_MANAGER_APPROVAL_TYPE_INDEXES).lower()
            }
            for (equipment_type, _), flags in approval_by_model.items()
        ),
        "Retail ManagerApprovalRequired must follow the shared model-class approval mapping",
    )
    by_id = {row[0]: row for row in rows}
    anchor_expectations = {
        item_id: (
            name[lang],
            RETAIL_EQUIPMENT_TYPES[type_index][:3][lang],
            location,
            str(units),
            str(type_index in RETAIL_MANAGER_APPROVAL_TYPE_INDEXES).lower(),
        )
        for item_id, name, type_index, location, units, _ in EQUIPMENT
    }
    for item_id, expected in anchor_expectations.items():
        row = by_id[item_id]
        require((row[1], row[2], row[3], row[4], row[5]) == expected,
                f"Retail anchor semantics or EquipmentType mapping changed for {item_id}")
    expected_demo_model = localized_variant(
        RETAIL_EQUIPMENT_TYPES[16][:3], 1, locale,
    )
    require(
        tuple(by_id["EQ-0019"][1:3]) == tuple(by_id["EQ-0030"][1:3])
        == (expected_demo_model, RETAIL_EQUIPMENT_TYPES[16][:3][lang])
        and by_id["EQ-0019"][5] == by_id["EQ-0030"][5],
        "EQ-0019 and EQ-0030 must share the Temperature-Controlled Demo Case Series 01 model and approval flag",
    )
    scanner = [row for row in rows if row[3] == "S101" and row[1] == EQUIPMENT[1][1][lang]]
    accessible = [row for row in rows if row[3] == "S101" and row[1] == EQUIPMENT[2][1][lang]]
    require([row[0] for row in scanner] == ["EQ-0002"] and int(scanner[0][4]) == 0,
            "S101 must have EQ-0002 as its sole Portable Barcode Scanner and it must have zero stock")
    require([row[0] for row in accessible] == ["EQ-0003"] and int(accessible[0][4]) > 0,
            "S101 must have EQ-0003 as its sole accessible checkout stand with positive stock")


def automotive_catalog_lines() -> tuple[tuple[str, str], ...]:
    plants = ("TW-A1", "TW-A2", "TW-A3", "TH-A4")
    lines = ("L1-STAMP", "L2-BATT", "L3-DRIV", "L4-ADAS", "L5-FINAL")
    return tuple((plant, line) for plant in plants for line in lines)


def automotive_part_stem(locale: str, category_index: int) -> str:
    stems = (
        ("Body datum bracket", "車身基準支架", "车身基准支架"),
        ("Battery pack busbar", "電池包匯流排", "电池包汇流排"),
        ("Drive unit housing", "驅動單元外殼", "驱动单元外壳"),
        ("ADAS sensor mount", "ADAS 感測器支架", "ADAS 传感器支架"),
        ("Final assembly trim fastener", "總裝飾件扣件", "总装饰件扣件"),
    )
    return stems[category_index][LOCALES.index(locale)]


def build_automotive_catalog(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    lines = automotive_catalog_lines()
    rows: list[tuple[object, ...]] = []
    number = 1
    for line_index, (plant, line) in enumerate(lines):
        category = AUTOMOTIVE_LINES[line]
        ready = line in AUTOMOTIVE_READY_LINES[plant]
        for slot in range(75):
            program = ("EV-X1", "EV-X2")[(line_index + slot) % 2]
            rows.append((
                f"EV-{number:04d}",
                f"{program} {automotive_part_stem(locale, line_index % 5)} {plant}-{line} {slot + 1:03d}",
                f"{plant}-{line}", plant, AUTOMOTIVE_SITES[plant], line, category,
                program, AUTOMOTIVE_SHIFT_MODELS[ready][lang], str(ready).lower(),
                f"{category} {AUTOMOTIVE_TEAM_LABELS[lang]}",
            ))
            number += 1
    first = [row for row_index, row in enumerate(rows) if row_index % 75 == 0]
    ordered = first + [row for row_index, row in enumerate(rows) if row_index % 75]
    for number, row in enumerate(ordered, 1):
        ordered[number - 1] = (f"EV-{number:04d}", *row[1:])
    return csv_bytes(AUTOMOTIVE_CATALOG_HEADERS, ordered)


def validate_automotive_catalog(data: bytes, locale: str) -> None:
    rows = csv_rows(data, AUTOMOTIVE_CATALOG_HEADERS)
    require_clean_generated_text(utf8(data), "Automotive catalog")
    require(len(rows) == DATA_ROW_COUNT, "Automotive catalog must contain exactly 1,500 rows")
    require_contiguous_ids(rows, "EV")
    require(len({row[1].casefold() for row in rows}) == DATA_ROW_COUNT,
            "Automotive PartName values must be unique")
    expected_lines = tuple(f"{plant}-{line}" for plant, line in automotive_catalog_lines())
    counts = Counter(row[2] for row in rows)
    require(tuple(counts[code] for code in expected_lines) == (75,) * 20 and len(counts) == 20,
            "Automotive catalog must assign 20 PlantLineCodes x 75 rows")
    require(tuple(row[2] for row in rows[:20]) == expected_lines,
            "Automotive catalog rows EV-0001..EV-0020 must anchor each line exactly once")
    lang = LOCALES.index(locale)
    metadata_by_line = {}
    for row in rows:
        _, name, plant_line, plant, site, line, category, program, shift, readiness, owner = row
        metadata = (site, category, shift, readiness, owner)
        metadata_by_line.setdefault(plant_line, metadata)
        require(metadata_by_line[plant_line] == metadata, f"Automotive line metadata drifted for {plant_line}")
        require(
            plant_line == f"{plant}-{line}" and site == AUTOMOTIVE_SITES[plant]
            and category == AUTOMOTIVE_LINES[line] and program in AUTOMOTIVE_BUILDS
            and shift == AUTOMOTIVE_SHIFT_MODELS[line in AUTOMOTIVE_READY_LINES[plant]][lang]
            and readiness == str(line in AUTOMOTIVE_READY_LINES[plant]).lower()
            and owner == f"{category} {AUTOMOTIVE_TEAM_LABELS[lang]}",
            f"invalid Automotive catalog mapping at {row[0]}",
        )
    require(rows[11][2] == "TW-A3-L2-BATT" and rows[11][9] == "true",
            "EV-0012 must be the ready TW-A3-L2-BATT Automotive anchor")
    require(rows[16][2] == "TH-A4-L2-BATT" and rows[16][9] == "false",
            "EV-0017 must be the not-ready TH-A4-L2-BATT Automotive anchor")


def electronics_product_name(locale: str, category_index: int, number: int) -> str:
    stems = (
        ("AI Server Mainboard", "AI 伺服器主板", "AI 服务器主板"),
        ("5G Network Module", "5G 網通模組", "5G 网络模块"),
        ("Industrial Power Controller", "工業電源控制器", "工业电源控制器"),
        ("Vehicle Domain Controller", "車用域控制器", "车载域控制器"),
        ("Edge Compute Module", "邊緣運算模組", "边缘计算模块"),
    )
    return f"{stems[category_index][LOCALES.index(locale)]} {number:04d}"


def build_electronics_catalog(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    rows: list[tuple[object, ...]] = []
    number = 1
    for line_index, (plant, line, category, shift, readiness, owner) in enumerate(ELECTRONICS_LINE_CATALOG):
        for slot in range(75):
            rows.append((
                f"EL-{number:04d}", electronics_product_name(locale, category, number),
                f"{plant}-{line}", plant, ELECTRONICS_SITES[plant][lang], line,
                ELECTRONICS_CATEGORIES[category][lang],
                ELECTRONICS_SHIFT_MODELS[shift][lang], str(readiness).lower(),
                ELECTRONICS_OWNER_TEAMS[owner][lang],
            ))
            number += 1
    first = [row for row_index, row in enumerate(rows) if row_index % 75 == 0]
    ordered = first + [row for row_index, row in enumerate(rows) if row_index % 75]
    for number, row in enumerate(ordered, 1):
        ordered[number - 1] = (f"EL-{number:04d}", *row[1:])
    return csv_bytes(ELECTRONICS_CATALOG_HEADERS, ordered)


def validate_electronics_catalog(data: bytes, locale: str) -> None:
    rows = csv_rows(data, ELECTRONICS_CATALOG_HEADERS)
    require_clean_generated_text(utf8(data), "Electronics catalog")
    require(len(rows) == DATA_ROW_COUNT, "Electronics catalog must contain exactly 1,500 rows")
    require_contiguous_ids(rows, "EL")
    require(len({row[1].casefold() for row in rows}) == DATA_ROW_COUNT,
            "Electronics ProductName values must be unique")
    expected_lines = tuple(f"{plant}-{line}" for plant, line, *_ in ELECTRONICS_LINE_CATALOG)
    counts = Counter(row[2] for row in rows)
    require(tuple(counts[code] for code in expected_lines) == (75,) * 20 and len(counts) == 20,
            "Electronics catalog must assign 20 PlantLineCodes x 75 rows")
    require(tuple(row[2] for row in rows[:20]) == expected_lines,
            "Electronics catalog rows EL-0001..EL-0020 must anchor each line exactly once")
    lang = LOCALES.index(locale)
    expected = {
        f"{plant}-{line}": (
            plant, ELECTRONICS_SITES[plant][lang], line, ELECTRONICS_CATEGORIES[category][lang],
            ELECTRONICS_SHIFT_MODELS[shift][lang], str(readiness).lower(),
            ELECTRONICS_OWNER_TEAMS[owner][lang],
        )
        for plant, line, category, shift, readiness, owner in ELECTRONICS_LINE_CATALOG
    }
    metadata_by_line = {}
    for row in rows:
        _, _, plant_line, *metadata = row
        current_metadata = tuple(metadata)
        metadata_by_line.setdefault(plant_line, current_metadata)
        require(
            metadata_by_line[plant_line] == current_metadata
            and current_metadata == expected[plant_line],
            f"invalid or inconsistent Electronics catalog mapping at {row[0]}",
        )


def electronics_catalog_membership(locale: str) -> dict[str, tuple[str, ...]]:
    rows = csv_rows(build_electronics_catalog(locale), ELECTRONICS_CATALOG_HEADERS)
    grouped: dict[str, list[str]] = {}
    for sku, _, plant_line, *_ in rows:
        grouped.setdefault(plant_line, []).append(sku)
    return {plant_line: tuple(skus) for plant_line, skus in sorted(grouped.items())}


def electronics_fixture_models() -> tuple[tuple[str, str, str], ...]:
    return (
        ("AOI verification plate", "AOI 驗證盤", "AOI 验证盘"),
        ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"),
        ("ESD wrist-strap tester", "ESD wrist-strap 測試器", "ESD wrist-strap 测试器"),
        ("Fixture transport cart", "治具搬運推車", "治具搬运推车"),
        ("Power-module inspection fixture", "電源模組檢測治具", "电源模块检测治具"),
        ("BGA nest kit", "BGA 巢座套件", "BGA 巢座套件"),
        ("Connector support plate", "連接器支撐盤", "连接器支撑盘"),
        ("Board calibration jig", "基板校正治具", "基板校准治具"),
        ("Ground impedance meter", "Ground impedance 測試器", "Ground impedance 测试器"),
        ("ESD field monitor", "ESD field monitor", "ESD field monitor"),
        ("Rework extraction fixture", "維修抽取治具", "返修抽取治具"),
        ("Thermal chamber interface", "溫控箱介面", "温控箱接口"),
    )


def build_electronics_inventory(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    rows = []
    counts: Counter[tuple[str, str]] = Counter()
    for (
        item_id, name, kind, plant, line, location, units, quality, safety, accessibility, notes
    ) in ELECTRONICS_FIXTURE_INVENTORY:
        rows.append((
            item_id, name[lang], kind[lang], plant, line, location[lang], units,
            str(quality).lower(), str(safety).lower(), accessibility[lang], notes[lang],
        ))
        counts[(plant, line)] += 1

    rng = random.Random(70_008_300)
    models = electronics_fixture_models()
    number = len(rows) + 1
    for station_index, (plant, line) in enumerate(ELECTRONICS_STATION_ROWS):
        while counts[(plant, line)] < 25:
            slot = counts[(plant, line)] + 1
            model_index = (station_index * 5 + slot * 3) % len(models)
            if (plant, line) == ("TW-N1", "N1-SMT-01") and model_index == 1:
                model_index = (model_index + 1) % len(models)
            if (plant, line) == ("TW-C2", "C2-AOI-01") and model_index == 0:
                model_index = (model_index + 1) % len(models)
            model = models[model_index]
            rows.append((
                f"FIX-{number:04d}", localized_variant(model, station_index * 25 + slot, locale),
                model[lang], plant, line,
                (
                    f"{line} service bay {slot:02d}",
                    f"{line} 服務區 {slot:02d}",
                    f"{line} 服务区 {slot:02d}",
                )[lang],
                0 if (station_index + slot) % 9 == 0 else rng.randrange(1, 10),
                str((station_index + slot) % 3 != 0).lower(),
                str(model_index in {1, 2, 4, 9}).lower(),
                (
                    "Controls support seated access; keep the marked approach clear.",
                    "控制器支援坐姿取用，並保持標示通道暢通。",
                    "控制器支持坐姿取用，并保持标示通道畅通。",
                )[lang],
                (
                    "Verify the released setup, calibrated condition, and station interlocks.",
                    "驗證已 release 的 setup、校正狀態與工站 interlock。",
                    "验证已 release 的 setup、校准状态和工位 interlock。",
                )[lang],
            ))
            number += 1
            counts[(plant, line)] += 1
    require(len(rows) == DATA_ROW_COUNT, "Electronics fixture inventory plan must produce 1,500 rows")
    return csv_bytes(ELECTRONICS_INVENTORY_HEADERS, rows)


def validate_electronics_inventory(data: bytes, locale: str) -> None:
    rows = csv_rows(data, ELECTRONICS_INVENTORY_HEADERS)
    require_clean_generated_text(utf8(data), "Electronics inventory")
    require(len(rows) == DATA_ROW_COUNT, "Electronics fixture inventory must contain exactly 1,500 rows")
    require_contiguous_ids(rows, "FIX")
    station_counts = Counter((row[3], row[4]) for row in rows)
    require(
        tuple(station_counts[station] for station in ELECTRONICS_STATION_ROWS) == (25,) * 60
        and len(station_counts) == 60,
        "Electronics inventory must map exactly 60 fixture stations x 25 rows",
    )
    for item_id, _, _, plant, line, _, units, quality, safety, _, _ in rows:
        require(
            re.fullmatch(r"FIX-\d{4}", item_id) and line in ELECTRONICS_STATIONS[plant]
            and re.fullmatch(r"\d+", units) and quality in {"true", "false"}
            and safety in {"true", "false"},
            f"invalid Electronics fixture ID, station, stock, or approval at {item_id}",
        )
    by_id = {row[0]: row for row in rows}
    lang = LOCALES.index(locale)
    esd_anchor = ELECTRONICS_FIXTURE_INVENTORY[1]
    connector_anchor = ELECTRONICS_FIXTURE_INVENTORY[3]
    require(
        tuple(by_id["FIX-0002"][1:5]) == (
            esd_anchor[1][lang], esd_anchor[2][lang], "TW-N1", "N1-SMT-01",
        )
        and tuple(by_id["FIX-0004"][1:5]) == (
            connector_anchor[1][lang], connector_anchor[2][lang], "TW-C2", "C2-AOI-01",
        ),
        "Electronics inventory anchor names, types, or exact stations changed",
    )
    esd = [row for row in rows if row[3:5] == ["TW-N1", "N1-SMT-01"] and row[2] == by_id["FIX-0002"][2] and int(row[6]) > 0]
    connector = [
        row for row in rows
        if row[3:5] == ["TW-C2", "C2-AOI-01"] and row[2] == by_id["FIX-0004"][2] and int(row[6]) > 0
    ]
    require(by_id["FIX-0002"][6] == "5" and [row[0] for row in esd] == ["FIX-0002"],
            "FIX-0002 must be the sole positive ESD grounding kit at TW-N1/N1-SMT-01")
    require(by_id["FIX-0004"][6] == "2" and [row[0] for row in connector] == ["FIX-0004"],
            "FIX-0004 must be the sole positive 5G connector AOI fixture at TW-C2/C2-AOI-01")


def automotive_tooling_models() -> tuple[str, ...]:
    return (
        "Body datum fixture",
        "Panel transport rack",
        "Torque traceability station",
        "Brake module positioner",
        "ADAS calibration stand",
        "Battery pack cradle",
        "Drive-unit handling stand",
        "Ingress test fixture",
        "Wire-harness reel cart",
        "Fastener traceability cart",
        "Sub-assembly lift aid",
        "Quality inspection bench",
        "Material presentation rack",
        "Ergonomic lift table",
        "Protected HV service barrier",
        "Battery connector verification jig",
        "Cockpit alignment fixture",
        "Thermal chamber interface",
        "Final-line torque cart",
        "Part identification scanner stand",
    )


def build_automotive_inventory(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    rows = []
    counts: Counter[tuple[str, str]] = Counter()
    for item_id, name, kind, plant, station, location, units, quality, safety, accessibility, notes in AUTOMOTIVE_TOOLING:
        rows.append((
            item_id, name, kind, plant, station, f"{station} | {location[lang]}", units,
            str(quality).lower(), str(safety).lower(), accessibility[lang], notes[lang],
        ))
        counts[(plant, station)] += 1

    rng = random.Random(70_008_400)
    models = automotive_tooling_models()
    builds = tuple(AUTOMOTIVE_BUILDS.items())
    number = len(rows) + 1
    for station_index, (plant, station) in enumerate(AUTOMOTIVE_STATION_ROWS):
        while counts[(plant, station)] < 25:
            slot = counts[(plant, station)] + 1
            program, revision = builds[(station_index + slot) % len(builds)]
            kind = models[(station_index * 3 + slot * 7) % len(models)]
            rows.append((
                f"FIX-{number:04d}", f"{program} {revision} {kind} {slot:02d}",
                kind, plant, station,
                (
                    f"{station} | Service bay {slot:02d}",
                    f"{station} | 服務區 {slot:02d}",
                    f"{station} | 服务区 {slot:02d}",
                )[lang],
                0 if (station_index + slot) % 10 == 0 else rng.randrange(1, 8),
                str((station_index + slot) % 4 != 0).lower(),
                str(kind in {"Protected HV service barrier", "Sub-assembly lift aid"}).lower(),
                (
                    "Use the marked approach and approved lift-assist where required.",
                    "依標示路徑進出，必要時使用核准的抬舉輔具。",
                    "按标示路线进出，必要时使用获批的起吊辅助设备。",
                )[lang],
                (
                    "Match the released operation sheet, revision, and site approval record.",
                    "比對已 release 作業單、版本及廠區核准紀錄。",
                    "核对已 release 作业单、版本和工厂审批记录。",
                )[lang],
            ))
            number += 1
            counts[(plant, station)] += 1
    require(len(rows) == DATA_ROW_COUNT, "Automotive tooling inventory plan must produce 1,500 rows")
    return csv_bytes(AUTOMOTIVE_INVENTORY_HEADERS, rows)


def validate_automotive_inventory(data: bytes) -> None:
    rows = csv_rows(data, AUTOMOTIVE_INVENTORY_HEADERS)
    require_clean_generated_text(utf8(data), "Automotive inventory")
    require(len(rows) == DATA_ROW_COUNT, "Automotive tooling inventory must contain exactly 1,500 rows")
    require_contiguous_ids(rows, "FIX")
    station_counts = Counter((row[3], row[4]) for row in rows)
    require(
        tuple(station_counts[station] for station in AUTOMOTIVE_STATION_ROWS) == (25,) * 60
        and len(station_counts) == 60,
        "Automotive inventory must map exactly 60 plant stations x 25 rows",
    )
    require(
        all(
            any(name.startswith(f"{program} {revision} ") for program, revision in AUTOMOTIVE_BUILDS.items())
            and station in AUTOMOTIVE_STATIONS[plant] and location.startswith(f"{station} | ")
            and re.fullmatch(r"\d+", units) and quality in {"true", "false"}
            and safety in {"true", "false"} and (kind != GUARDED_HV or safety == "true")
            for _, name, kind, plant, station, location, units, quality, safety, _, _ in rows
        ),
        "invalid Automotive tooling name, plant/station, stock, or approval",
    )
    by_id = {row[0]: row for row in rows}
    guarded = [
        row for row in rows
        if row[3:5] == ["TW-A3", "A3-BAT-01"] and row[2] == GUARDED_HV
    ]
    require(
        [row[0] for row in guarded] == ["FIX-0007", "FIX-0008"]
        and int(guarded[0][6]) > 0 and guarded[1][6] == "0",
        "TW-A3/A3-BAT-01 must contain only FIX-0007 positive and FIX-0008 zero-stock guarded HV tooling",
    )


def zip_bytes(entries: Iterable[tuple[str, bytes]], compression: int = zipfile.ZIP_DEFLATED) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=compression) as archive:
        for name, data in sorted(entries):
            entry = zipfile.ZipInfo(name, ZIP_TIME)
            entry.create_system = 0  # Canonical DOS metadata, regardless of the host.
            entry.external_attr = 0x20
            archive.writestr(entry, data, compress_type=compression, compresslevel=9)
    return out.getvalue()


def validate_zip_timestamps(data: bytes) -> None:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(
            bool(archive.infolist())
            and all(info.date_time == ZIP_TIME for info in archive.infolist()),
            "ZIP entry timestamps are not fixed at 2000-01-01 00:00:00",
        )


def canonicalize_office(raw: bytes) -> bytes:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    # openpyxl revises the modified timestamp on save even when the caller set it.
    core, changed = re.subn(
        rb"(<dcterms:modified\b[^>]*>)[^<]*(</dcterms:modified>)",
        lambda match: match[1] + FIXED_TIME.isoformat().encode("ascii") + b"Z" + match[2],
        entries["docProps/core.xml"],
    )
    require(changed == 1, "could not canonicalize the Office modified timestamp")
    entries["docProps/core.xml"] = core
    return zip_bytes(entries.items())


def require_clean_xlsx_text(sheet: object, context: str) -> None:
    for row in sheet:
        for cell in row:
            if isinstance(cell.value, str):
                require_clean_generated_text(
                    cell.value, f"{context} cell {cell.coordinate}",
                )


def build_tracker(locale: str) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo

    lang = LOCALES.index(locale)
    tracker_rows = retail_tracker_rows(locale)
    book = Workbook(iso_dates=True)
    book.properties.creator = "Tailwind Traders Retail"
    book.properties.created = book.properties.modified = FIXED_TIME
    sheet = book.active
    sheet.title = "StoreIssues"
    sheet.freeze_panes = "A2"
    sheet.append(TRACKER_HEADERS)
    for row in tracker_rows:
        sheet.append(row)
        sheet.cell(sheet.max_row, 2).number_format = "yyyy-mm-dd hh:mm:ss"
        sheet.cell(sheet.max_row, 4).alignment = Alignment(wrap_text=True, vertical="top")
        sheet.cell(sheet.max_row, 7).alignment = Alignment(wrap_text=True, vertical="top")
        sheet.row_dimensions[sheet.max_row].height = 30
    for index, width in enumerate((20, 23, 14, 26, 25, 13, 61, 31, 17), 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    table = Table(displayName="StoreIssuesTable", ref=sheet.dimensions)
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    sheet.add_table(table)
    out = io.BytesIO()
    book.save(out)
    return canonicalize_office(out.getvalue())


def distributed_codes(
    codes: Sequence[str],
    target: int,
    initial_rows: Sequence[Sequence[object]],
    index: int,
) -> tuple[str, ...]:
    counts = Counter(str(row[index]) for row in initial_rows)
    remaining = []
    while sum(counts.values()) < len(codes) * target:
        for code in codes:
            if counts[code] < target:
                remaining.append(code)
                counts[code] += 1
    return tuple(remaining)


def tracker_created_times(start: datetime, count: int) -> tuple[datetime, ...]:
    return tuple(
        start + timedelta(
            days=index // 9,
            hours=6 + index % 9,
            minutes=(index * 17) % 60,
            seconds=(index * 11) % 60,
        )
        for index in range(count)
    )


def retail_tracker_rows(locale: str) -> list[tuple[object, ...]]:
    lang = LOCALES.index(locale)
    products = retail_catalog_records(locale)
    rows = [
        (
            report, datetime.fromisoformat(timestamp), store, kind, products[product][1],
            priority, details[lang], "retail-ops@tailwindtraders.com", status,
        )
        for report, timestamp, store, kind, product, priority, details, status in ISSUES
    ]
    stores = tuple(f"S{number}" for number in range(101, 151))
    remaining = distributed_codes(stores, 30, rows, 2)
    kinds = tuple(sorted(ISSUE_TYPES))
    statuses = ("Open", "In progress", "Resolved")
    templates = {
        "en": {
            "Out of stock": "Store {store} confirmed the shelf count for {product}; replenishment and follow-up ownership are recorded.",
            "Price label error": "Store {store} corrected a shelf price mismatch for {product} and retained the approved label image.",
            "Discount not applied at checkout": "Store {store} reviewed checkout evidence for {product} and assigned the pricing correction.",
            "Customer complaint": "Store {store} logged the service concern for {product}, recorded the requested outcome, and assigned an owner.",
            "Other": "Store {store} recorded the operational exception for {product} and the next control-room checkpoint.",
        },
        "zh-tw": {
            "Out of stock": "{store} 已確認 {product} 貨架數量，並記錄補貨與後續負責人。",
            "Price label error": "{store} 已更正 {product} 貨架價格差異，並保留核准標籤影像。",
            "Discount not applied at checkout": "{store} 已覆核 {product} 結帳證據，並指派價格更正人員。",
            "Customer complaint": "{store} 已記錄 {product} 服務疑慮、顧客期望結果與負責人。",
            "Other": "{store} 已記錄 {product} 營運例外及下一個 control-room 查核點。",
        },
        "zh-cn": {
            "Out of stock": "{store} 已确认 {product} 货架数量，并记录补货与后续负责人。",
            "Price label error": "{store} 已更正 {product} 货架价格差异，并保留获批标签影像。",
            "Discount not applied at checkout": "{store} 已复核 {product} 结账证据，并指派价格更正人员。",
            "Customer complaint": "{store} 已记录 {product} 服务疑虑、顾客期望结果和负责人。",
            "Other": "{store} 已记录 {product} 运营异常及下一个 control-room 检查点。",
        },
    }
    for index, (created, store) in enumerate(
        zip(tracker_created_times(datetime(2026, 6, 1), len(remaining)), remaining, strict=True),
        1,
    ):
        kind = kinds[(index - 1) % len(kinds)]
        product = products[(index * 37) % len(products)][1]
        priority = "Urgent" if kind in {"Price label error", "Discount not applied at checkout"} else "Standard"
        rows.append((
            f"MS-{created:%m%d-%H%M%S}", created, store, kind, product, priority,
            templates[locale][kind].format(store=store, product=product),
            "retail-ops@tailwindtraders.com", statuses[index % len(statuses)],
        ))
    require(len(rows) == DATA_ROW_COUNT, "Retail tracker must produce exactly 1,500 history rows")
    return rows


def validate_tracker(data: bytes, locale: str) -> None:
    from openpyxl import load_workbook
    from openpyxl.utils.exceptions import InvalidFileException

    validate_zip_timestamps(data)
    try:
        book = load_workbook(io.BytesIO(data))
    except InvalidFileException as error:
        raise AssetError(f"invalid workbook: {error}") from error
    with closing(book):
        require(book.sheetnames == ["StoreIssues"], "workbook must have only the StoreIssues worksheet")
        require(book.properties.created == book.properties.modified == FIXED_TIME, "workbook dates are not fixed")
        sheet = book["StoreIssues"]
        require_clean_xlsx_text(sheet, "Retail tracker")
        require(list(sheet.tables) == ["StoreIssuesTable"], "StoreIssuesTable must be a real Excel table")
        table = sheet.tables["StoreIssuesTable"]
        rows = list(sheet.values)
        require(
            len(rows) == DATA_ROW_COUNT + 1 and table.ref == sheet.dimensions
            and rows[0] == TRACKER_HEADERS and tuple(table.column_names) == TRACKER_HEADERS,
            "StoreIssuesTable reference, headers, or row count do not match the worksheet",
        )
        require(
            all(cell.data_type not in {"f", "e"} for row in sheet for cell in row),
            "tracker must not contain formulas or error cells",
        )
        body = rows[1:]
        require(
            all(isinstance(created, datetime) and all(isinstance(field, str) and field.strip()
                for field in (report, store, kind, product, priority, details, owner, status))
                and re.fullmatch(r"MS-\d{4}-\d{6}", report)
                and report == f"MS-{created:%m%d-%H%M%S}"
                and re.fullmatch(r"S(10[1-9]|1[1-4][0-9]|150)", store)
                and owner == "retail-ops@tailwindtraders.com"
                and kind in ISSUE_TYPES and priority in ISSUE_PRIORITIES and status in ISSUE_STATUSES
                for report, created, store, kind, product, priority, details, owner, status in body),
            "invalid Retail tracker row, workflow option, store code, report ID, or owner email",
        )
        require_clean_generated_text("\n".join(row[6] for row in body), "Retail tracker")
        require(
            all(
                priority == ("Urgent" if kind in {
                    "Price label error", "Discount not applied at checkout",
                } else "Standard")
                for _, _, _, kind, _, priority, _, _, _ in body
            ),
            "price and checkout-discount issues must be Urgent; other issues must be Standard",
        )
        require(len({row[0] for row in body}) == DATA_ROW_COUNT, "Retail report IDs must be unique")
        stores = tuple(f"S{number}" for number in range(101, 151))
        counts = Counter(row[2] for row in body)
        require(tuple(counts[store] for store in stores) == (30,) * 50,
                "Retail tracker must contain exactly 30 history rows per store")
        catalog_products = {row[1] for row in retail_catalog_records(locale)}
        require(all(row[4] in catalog_products for row in body),
                "Retail tracker ProductName values must exist in the localized catalog")


def build_plant_tracker(
    rows: Iterable[Sequence[object]],
    *,
    author: str,
    title: str,
    headers: tuple[str, ...],
    widths: tuple[int, ...],
) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo

    book = Workbook(iso_dates=True)
    book.properties.creator = author
    book.properties.created = book.properties.modified = FIXED_TIME
    sheet = book.active
    sheet.title = title
    sheet.freeze_panes = "A2"
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
        sheet.cell(sheet.max_row, 2).number_format = "yyyy-mm-dd hh:mm:ss"
        sheet.cell(sheet.max_row, 4).alignment = Alignment(wrap_text=True, vertical="top")
        sheet.cell(sheet.max_row, 7).alignment = Alignment(wrap_text=True, vertical="top")
        sheet.row_dimensions[sheet.max_row].height = 33
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    table = Table(displayName=f"{title}Table", ref=sheet.dimensions)
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    sheet.add_table(table)
    out = io.BytesIO()
    book.save(out)
    return canonicalize_office(out.getvalue())


def build_electronics_tracker(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    lines = tuple(f"{plant}-{line}" for plant, line, *_ in ELECTRONICS_LINE_CATALOG)
    catalog_skus = electronics_catalog_membership(locale)
    rows = [
        (
            report, datetime.fromisoformat(timestamp), plant_line, kind,
            catalog_skus[plant_line][(int(sku.removeprefix("EL-")) - 1) % 75],
            priority,
            details[lang], "electronics-ops@tailwindtraders.com", status,
        )
        for report, timestamp, plant_line, kind, sku, priority, details, status in ELECTRONICS_INCIDENTS
    ]
    remaining = distributed_codes(lines, 75, rows, 2)
    kinds = tuple(sorted(ELECTRONICS_INCIDENT_TYPES))
    statuses = ("Open", "In progress", "Resolved")
    detail_templates = {
        "en": "Sequence {sequence:04d}: {kind} at {line} for {sku}; evidence, owner, and next checkpoint are recorded.",
        "zh-tw": "序號 {sequence:04d}：{line} 的 {sku} 發生 {kind}；已記錄證據、負責人及下一查核點。",
        "zh-cn": "序号 {sequence:04d}：{line} 的 {sku} 发生 {kind}；已记录证据、负责人和下一个检查点。",
    }
    for index, (created, line) in enumerate(
        zip(tracker_created_times(datetime(2026, 4, 1), len(remaining)), remaining, strict=True),
        1,
    ):
        kind = kinds[(index - 1) % len(kinds)]
        sku = catalog_skus[line][(index - 1) % 75]
        rows.append((
            f"MFG-{created:%m%d-%H%M%S}", created, line, kind, sku,
            "Urgent" if kind in {"Safety/ESD event", "Yield drop"} else "Standard",
            detail_templates[locale].format(sequence=index, kind=kind, line=line, sku=sku),
            "electronics-ops@tailwindtraders.com", statuses[index % len(statuses)],
        ))
    require(len(rows) == DATA_ROW_COUNT, "Electronics tracker must produce exactly 1,500 history rows")
    return build_plant_tracker(
        rows, author=ELECTRONICS_BU_NAME, title="LineIncidents", headers=ELECTRONICS_TRACKER_HEADERS,
        widths=(21, 23, 24, 23, 15, 13, 63, 33, 17),
    )


def validate_electronics_tracker(data: bytes) -> None:
    from openpyxl import load_workbook
    from openpyxl.utils.exceptions import InvalidFileException

    validate_zip_timestamps(data)
    try:
        book = load_workbook(io.BytesIO(data))
    except InvalidFileException as error:
        raise AssetError(f"invalid workbook: {error}") from error
    with closing(book):
        require(book.sheetnames == ["LineIncidents"], "workbook must have only the LineIncidents worksheet")
        require(book.properties.created == book.properties.modified == FIXED_TIME, "workbook dates are not fixed")
        require(book.properties.creator == ELECTRONICS_BU_NAME, "workbook creator does not match the Electronics BU")
        sheet = book["LineIncidents"]
        require_clean_xlsx_text(sheet, "Electronics tracker")
        require(list(sheet.tables) == ["LineIncidentsTable"], "LineIncidentsTable must be a real Excel table")
        table = sheet.tables["LineIncidentsTable"]
        rows = list(sheet.values)
        require(
            len(rows) == DATA_ROW_COUNT + 1 and table.ref == sheet.dimensions
            and rows[0] == ELECTRONICS_TRACKER_HEADERS
            and tuple(table.column_names) == ELECTRONICS_TRACKER_HEADERS,
            "LineIncidentsTable reference, headers, or row count do not match the worksheet",
        )
        require(
            all(cell.data_type not in {"f", "e"} for row in sheet for cell in row),
            "tracker must not contain formulas or error cells",
        )
        body = rows[1:]
        require(
            all(
                isinstance(created, datetime)
                and all(isinstance(field, str) and field.strip() for field in (
                    report, plant_line, kind, sku, priority, details, owner, status,
                ))
                and re.fullmatch(r"MFG-\d{4}-\d{6}", report)
                and report == f"MFG-{created:%m%d-%H%M%S}"
                and re.fullmatch(r"(TW-[NCS]\d|MY-P\d)-L[1-5]-(SRV|NET|PWR|AUT|EDG)", plant_line)
                and kind in ELECTRONICS_INCIDENT_TYPES
                and re.fullmatch(r"EL-\d{4}", sku)
                and priority in ISSUE_PRIORITIES
                and owner == "electronics-ops@tailwindtraders.com"
                and status in ELECTRONICS_INCIDENT_STATUSES
                for (
                    report, created, plant_line, kind, sku, priority, details, owner, status,
                ) in body
            ),
            "invalid Electronics tracker row, workflow option, code, report ID, or owner email",
        )
        require_clean_generated_text("\n".join(row[6] for row in body), "Electronics tracker")
        urgent_types = {"Safety/ESD event", "Yield drop"}
        require(
            all(
                priority == ("Urgent" if kind in urgent_types else "Standard")
                for _, _, _, kind, _, priority, _, _, _ in body
            ),
            "Priority must be Urgent iff IncidentType is Safety/ESD event or Yield drop",
        )
        require(len({row[0] for row in body}) == DATA_ROW_COUNT, "Electronics report IDs must be unique")
        lines = tuple(f"{plant}-{line}" for plant, line, *_ in ELECTRONICS_LINE_CATALOG)
        counts = Counter(row[2] for row in body)
        require(tuple(counts[line] for line in lines) == (75,) * 20,
                "Electronics tracker must contain exactly 75 history rows per PlantLineCode")
        catalog_membership = electronics_catalog_membership("en")
        require(
            all(
                sku in catalog_membership[plant_line]
                for _, _, plant_line, _, sku, *_ in body
            ),
            "Electronics tracker CatalogSKU must belong to its exact PlantLineCode",
        )


def build_automotive_tracker(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    rows = [
        (
            f"AUTO-{created:%m%d-%H%M%S}", created, station, defect, program,
            AUTOMOTIVE_DEFECT_PRIORITIES[defect], details[lang], AUTOMOTIVE_OWNER_EMAIL, status,
        )
        for timestamp, station, defect, program, details, status in AUTOMOTIVE_INCIDENTS
        for created in (datetime.fromisoformat(timestamp),)
    ]
    stations = tuple(
        f"{plant}-{station.split('-', 1)[1]}"
        for plant, station in AUTOMOTIVE_STATION_ROWS
    )
    remaining = distributed_codes(stations, 25, rows, 2)
    defect_types = tuple(sorted(AUTOMOTIVE_DEFECT_PRIORITIES))
    programs = tuple(AUTOMOTIVE_BUILDS)
    statuses = ("Open", "In progress", "Resolved")
    detail_templates = {
        "en": "Sequence {sequence:04d}: {defect} was recorded for {program} at {station}; containment, owner, and evidence checkpoints are current.",
        "zh-tw": "序號 {sequence:04d}：{station} 的 {program} 發生 {defect}；隔離狀態、負責人及證據查核點均已更新。",
        "zh-cn": "序号 {sequence:04d}：{station} 的 {program} 发生 {defect}；隔离状态、负责人和证据检查点均已更新。",
    }
    for index, (created, station) in enumerate(
        zip(tracker_created_times(datetime(2025, 9, 1), len(remaining)), remaining, strict=True),
        1,
    ):
        defect = defect_types[(index - 1) % len(defect_types)]
        program = programs[index % len(programs)]
        rows.append((
            f"AUTO-{created:%m%d-%H%M%S}", created, station, defect, program,
            AUTOMOTIVE_DEFECT_PRIORITIES[defect],
            detail_templates[locale].format(
                sequence=index, defect=defect, program=program, station=station,
            ),
            AUTOMOTIVE_OWNER_EMAIL, statuses[index % len(statuses)],
        ))
    require(len(rows) == DATA_ROW_COUNT, "Automotive tracker must produce exactly 1,500 history rows")
    return build_plant_tracker(
        rows, author=AUTOMOTIVE_BU_NAME, title="PlantQualityIssues", headers=AUTOMOTIVE_TRACKER_HEADERS,
        widths=(22, 23, 24, 25, 16, 13, 69, 37, 17),
    )


def validate_automotive_tracker(data: bytes) -> None:
    from openpyxl import load_workbook
    from openpyxl.utils.exceptions import InvalidFileException

    validate_zip_timestamps(data)
    try:
        book = load_workbook(io.BytesIO(data))
    except InvalidFileException as error:
        raise AssetError(f"invalid workbook: {error}") from error
    stations = tuple(
        f"{plant}-{station.split('-', 1)[1]}"
        for plant, station in AUTOMOTIVE_STATION_ROWS
    )
    with closing(book):
        require(book.sheetnames == ["PlantQualityIssues"], "workbook must have only the PlantQualityIssues worksheet")
        require(book.properties.created == book.properties.modified == FIXED_TIME, "workbook dates are not fixed")
        require(book.properties.creator == AUTOMOTIVE_BU_NAME, "workbook creator does not match the Automotive BU")
        sheet = book["PlantQualityIssues"]
        require_clean_xlsx_text(sheet, "Automotive tracker")
        require(list(sheet.tables) == ["PlantQualityIssuesTable"], "PlantQualityIssuesTable must be a real Excel table")
        table = sheet.tables["PlantQualityIssuesTable"]
        rows = list(sheet.values)
        require(
            len(rows) == DATA_ROW_COUNT + 1 and table.ref == sheet.dimensions
            and rows[0] == AUTOMOTIVE_TRACKER_HEADERS and tuple(table.column_names) == AUTOMOTIVE_TRACKER_HEADERS,
            "PlantQualityIssuesTable reference, headers, or row count do not match the worksheet",
        )
        require(
            all(cell.data_type not in {"f", "e"} for row in sheet for cell in row),
            "tracker must not contain formulas or error cells",
        )
        body = rows[1:]
        require(
            all(
                isinstance(created, datetime)
                and all(isinstance(value, str) and value.strip() for value in (
                    report, station, defect, program, priority, details, owner, status,
                ))
                and report == f"AUTO-{created:%m%d-%H%M%S}" and station in stations
                and program in AUTOMOTIVE_BUILDS and owner == AUTOMOTIVE_OWNER_EMAIL and status in ISSUE_STATUSES
                for report, created, station, defect, program, priority, details, owner, status in body
            ),
            "invalid Automotive tracker row, report/station code, vehicle program, status, or owner",
        )
        require_clean_generated_text("\n".join(row[6] for row in body), "Automotive tracker")
        require(len({row[0] for row in body}) == len(body), "report IDs must be unique")
        require({row[3] for row in body} == set(AUTOMOTIVE_DEFECT_PRIORITIES),
                "quality tracker must cover exactly the allowed DefectType values")
        require(
            all(row[5] == AUTOMOTIVE_DEFECT_PRIORITIES[row[3]] for row in body),
            "quality issue Priority does not match DefectType",
        )
        counts = Counter(row[2] for row in body)
        require(tuple(counts[station] for station in stations) == (25,) * 60,
                "Automotive tracker must contain exactly 25 history rows per plant station")


def business_pdf_sections(bu: str, locale: str) -> tuple[tuple[str, Sequence[str]], ...]:
    contacts = {
        "retail": (
            "store-operations@tailwindtraders.com",
            "accessibility@tailwindtraders.com",
        ),
        "electronics": (
            "quality-escalation@tailwindtraders.com",
            "plant-safety@tailwindtraders.com",
        ),
        "automotive": (
            "vehicle-quality@tailwindtraders.com",
            "hv-safety@tailwindtraders.com",
        ),
    }[bu]
    if locale == "en":
        return (
            ("Governance, evidence, and record retention", (
                "The responsible business function owns source approval, field definitions, and the current operating version.",
                "Record the source section, unique item or report ID, owner, decision time, and next review checkpoint.",
                "Retain operational evidence with the originating system of record; do not copy sensitive employee or customer data.",
                "Superseded copies are read-only references and must not be presented as the current policy.",
            )),
            ("Service levels and business handoff", (
                "Standard questions are acknowledged in the operating shift and routed before the next committed handoff.",
                "Urgent quality, safety, accessibility, or transaction issues are escalated without waiting for a scheduled report.",
                "Every handoff names an accountable owner and a measurable next checkpoint instead of promising an outcome.",
                "If evidence is incomplete, the owner records the missing fact and does not infer approval or availability.",
            )),
            ("Change control and source precedence", (
                "Use only the released policy, approved inventory row, and current business calendar for an operational answer.",
                "A newer published control takes precedence over an older local note after the effective date is confirmed.",
                "Material changes are reviewed with the relevant Quality, Operations, HR, Safety, or Customer Care owner.",
                "An agent recommendation remains advisory and cannot create stock, release work, or grant authorization.",
            )),
            ("Specialist and support contacts", (
                f"Business owner: {contacts[0]}; route active quality, policy interpretation, or evidence questions here.",
                f"Safety and escalation owner: {contacts[1]}; use the site or store emergency process for immediate hazards.",
                "Include the exact location code, item or report ID, affected business date, concise evidence, and requested decision.",
                "The recipient confirms the response window and next action; the sender must not invent a delivery commitment.",
            )),
            ("Operating measures and review cadence", (
                "Operations reviews inventory accuracy, unresolved approvals, aged exceptions, and open response owners at each handoff.",
                "The control owner samples source records by unique ID and compares the current field values with the published policy.",
                "Repeated mismatches are logged as a process issue with a named owner, due date, and verification action.",
                "Monthly trend review separates demand, quality, safety, accessibility, and execution causes before proposing a change.",
            )),
            ("Exception closure and after-action evidence", (
                "An exception remains open until the responsible owner records the verified outcome and any follow-up control.",
                "A closed record identifies the approver, effective time, source evidence, and affected location or production scope.",
                "If a proposed remedy is rejected, retain the reason and the approved alternative without overwriting the original request.",
                "After a severe event, document what changed, whether the policy or inventory source needs correction, and the next audit sample.",
            )),
        )
    if locale == "zh-tw":
        return (
            ("治理、證據與紀錄保存", (
                "由負責業務單位維護來源核准、欄位定義及目前作業版本。",
                "紀錄來源章節、唯一品項或報告 ID、負責人、決策時間與下一個查核點。",
                "營運證據保留於原始紀錄系統；不得複製敏感員工或顧客資料。",
                "已汰換版本僅作唯讀參考，不得當成現行政策。",
            )),
            ("服務層級與業務交接", (
                "一般問題於作業班次內確認，並在下一次既定交接前分派。",
                "緊急品質、安全、無障礙或交易問題不得等待排程報告才升級。",
                "每次交接指定可追責的負責人與可衡量的下一查核點，不承諾結果。",
                "證據不完整時，負責人記錄缺少的事實，不得推論核准或有貨。",
            )),
            ("變更控制與來源優先序", (
                "營運回答僅使用已 release 政策、核准庫存資料與目前業務行事曆。",
                "較新控制在生效日確認後，優先於較舊的地方備註。",
                "重大變更由相關 Quality、Operations、HR、Safety 或 Customer Care 負責人審核。",
                "Agent 建議僅供決策參考，不能新增庫存、放行作業或授權。",
            )),
            ("專責團隊與支援聯絡", (
                f"業務負責人：{contacts[0]}；品質、政策解釋或證據問題由此轉派。",
                f"安全及升級負責人：{contacts[1]}；立即危害仍依現場或門市緊急流程。",
                "內容須含精確地點代碼、品項或報告 ID、受影響日期、精簡證據與所需決策。",
                "收件者確認回覆時間與下一步；寄件者不得無據承諾交付。",
            )),
            ("營運衡量與覆核週期", (
                "Operations 於每次交接覆核庫存正確性、待核准事項、逾期例外及未結回覆負責人。",
                "控制負責人依唯一 ID 抽核原始紀錄，並比較目前欄位與已發布政策。",
                "重複不一致列為流程問題，指定負責人、到期日與驗證動作。",
                "月度趨勢覆核先區分需求、品質、安全、無障礙及執行原因，再建議變更。",
            )),
            ("例外結案與事後證據", (
                "例外須由負責人記錄已驗證結果及後續控制後，才可結案。",
                "已結紀錄須註明核准人、生效時間、來源證據及受影響地點或生產範圍。",
                "若建議處置遭退回，保留退回原因及核准替代方案，不得覆寫原申請。",
                "重大事件後記錄實際變更、政策或庫存來源是否需修正，以及下一次稽核抽樣。",
            )),
        )
    return (
        ("治理、证据与记录保留", (
            "由责任业务单位维护来源审批、字段定义和当前作业版本。",
            "记录来源章节、唯一物料或报告 ID、负责人、决策时间和下一个检查点。",
            "运营证据保留在原始记录系统；不得复制敏感员工或客户数据。",
            "已废止版本仅作只读参考，不得作为现行政策。",
        )),
        ("服务级别与业务交接", (
            "一般问题在作业班次内确认，并在下一次既定交接前分派。",
            "紧急质量、安全、无障碍或交易问题不得等待计划报告才升级。",
            "每次交接指定可追责的负责人和可衡量的下一个检查点，不承诺结果。",
            "证据不完整时，负责人记录缺失事实，不得推断审批或库存。",
        )),
        ("变更控制与来源优先级", (
            "运营回答仅使用已 release 政策、获批库存行和当前业务日历。",
            "较新控制在生效日期确认后，优先于较旧的本地备注。",
            "重大变更由相关 Quality、Operations、HR、Safety 或 Customer Care 负责人审核。",
            "Agent 建议仅供决策参考，不能创建库存、放行作业或授权。",
        )),
        ("专责团队与支持联系", (
            f"业务负责人：{contacts[0]}；质量、政策解释或证据问题由此转派。",
            f"安全及升级负责人：{contacts[1]}；即时危险仍按现场或门店紧急流程处理。",
            "内容必须包含准确地点代码、物料或报告 ID、受影响日期、简要证据和所需决策。",
            "收件人确认回复时间和下一步；发件人不得无据承诺交付。",
        )),
        ("运营衡量与复核周期", (
            "Operations 在每次交接复核库存准确性、待审批事项、逾期异常和未结回复负责人。",
            "控制负责人按唯一 ID 抽核原始记录，并比较当前字段与已发布政策。",
            "重复不一致列为流程问题，指定负责人、到期日和验证动作。",
            "月度趋势复核先区分需求、质量、安全、无障碍和执行原因，再建议变更。",
        )),
        ("异常关闭与事后证据", (
            "异常须由负责人记录已验证结果和后续控制后才可关闭。",
            "已关闭记录须注明审批人、生效时间、来源证据及受影响地点或生产范围。",
            "若建议处置被退回，保留退回原因和获批替代方案，不得覆盖原申请。",
            "重大事件后记录实际变更、政策或库存来源是否需要修正，以及下一次审计抽样。",
        )),
    )


def retail_policy_sections(locale: str) -> tuple[tuple[str, Sequence[str]], ...]:
    lang = LOCALES.index(locale)
    equipment_lines = tuple(
        ", ".join(item[lang] for item in RETAIL_EQUIPMENT_TYPES[start:start + 4])
        for start in range(0, len(RETAIL_EQUIPMENT_TYPES), 4)
    )
    heading = (
        "1A. Approved equipment model catalogue",
        "1A. 核准設備型號目錄",
        "1A. 获批设备型号目录",
    )[lang]
    note = (
        "Inventory names may add a model or series suffix; the EquipmentType and policy class still determine the approval rule.",
        "庫存名稱可加上型號或系列尾碼；EquipmentType 與政策分類仍決定核准規則。",
        "库存名称可添加型号或系列后缀；EquipmentType 和政策分类仍决定审批规则。",
    )[lang]
    return ((heading, (*equipment_lines, note)),)


def policy_document(locale: str) -> tuple[str, str, tuple[tuple[str, Sequence[str]], ...]]:
    title, subtitle, sections = POLICIES[locale]
    expanded = (*sections, *retail_policy_sections(locale), *business_pdf_sections("retail", locale))
    return title, subtitle, expanded


def policy_lines(locale: str) -> tuple[tuple[str, ...], ...]:
    return pdf_expected_pages(*policy_document(locale), locale=locale)


def pdf_fonts(locale: str) -> tuple[str, str]:
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    if locale == "en":
        return "Helvetica", "Helvetica-Bold"
    fonts = []
    for style, (name, size, digest) in zip(("regular", "bold"), CJK_FONTS[locale], strict=True):
        path = FONT_DIRECTORY / name
        font = path.read_bytes()
        require(len(font) == size and sha256(font) == digest, f"unexpected CJK font size/SHA-256: {path}")
        registered = f"pl7008-{locale}-{style}"
        pdfmetrics.registerFont(TTFont(registered, io.BytesIO(font), subfontIndex=0))
        fonts.append(registered)
    return tuple(fonts)


def build_policy(locale: str) -> bytes:
    return build_sectioned_pdf(
        locale, *policy_document(locale), author="Tailwind Traders Retail",
    )


def build_retail_handbook(locale: str) -> bytes:
    document = retail_handbook_document(locale)
    regular, bold = pdf_fonts(locale)
    return build_handbook_pdf(
        document,
        regular,
        bold,
        fixed_time=FIXED_TIME.replace(tzinfo=UTC),
        validate_text=require_clean_generated_text,
        require=require,
    )


def retail_handbook_lines(locale: str) -> tuple[tuple[str, ...], ...]:
    regular, bold = pdf_fonts(locale)
    return handbook_expected_pages(
        retail_handbook_document(locale),
        regular,
        bold,
        validate_text=require_clean_generated_text,
        require=require,
    )


def validate_retail_handbook(data: bytes, locale: str) -> None:
    document = retail_handbook_document(locale)
    validate_pdf(
        data,
        retail_handbook_lines(locale),
        expected_title=document.title,
        expected_author=document.author,
        min_pages=MIN_HANDBOOK_PAGES,
        max_pages=MAX_HANDBOOK_PAGES,
        body_coverage_minimum=BODY_INK_COVERAGE_MINIMUM,
    )


def electronics_pdf_document(document: str, locale: str) -> tuple[str, str, Sequence[tuple[str, Sequence[str]]]]:
    documents = {
        "playbook": ELECTRONICS_PLAYBOOKS,
        "policy": ELECTRONICS_POLICIES,
    }
    try:
        title, subtitle, sections = documents[document][locale]
        return title, subtitle, (*sections, *business_pdf_sections("electronics", locale))
    except KeyError as error:
        raise AssetError(f"unknown Electronics PDF document or locale: {document}/{locale}") from error


def electronics_pdf_lines(document: str, locale: str) -> tuple[tuple[str, ...], ...]:
    if document == "leave":
        regular, bold = pdf_fonts(locale)
        return handbook_expected_pages(
            electronics_handbook_document(locale),
            regular,
            bold,
            validate_text=require_clean_generated_text,
            require=require,
        )
    return pdf_expected_pages(*electronics_pdf_document(document, locale), locale=locale)


def wrap_pdf_text(text: str, font: str, size: float, width: float) -> tuple[str, ...]:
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
    require(all(stringWidth(line, font, size) <= width + 0.01 for line in lines),
            f"could not wrap PDF text safely: {text!r}")
    return tuple(lines)


def pdf_layout(
    locale: str,
    title: str,
    subtitle: str,
    sections: Sequence[tuple[str, Sequence[str]]],
) -> tuple[tuple[tuple[str, str, float, float, str], ...], ...]:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.pdfmetrics import getFont

    width, height = A4
    margin = 48
    regular, bold = pdf_fonts(locale)
    specs: list[tuple[str, str, float, float, str]] = []
    available = width - 2 * margin
    require_clean_generated_text(f"{title}\n{subtitle}", "PDF title and subtitle")
    for text, font, size, leading, color in (
        (title, bold, 22, 24, "#143A53"),
        (subtitle, regular, 9.5, 27, "#435568"),
    ):
        for wrapped in wrap_pdf_text(text, font, size, available):
            specs.append((wrapped, font, size, leading, color))
    for heading, body in sections:
        require_clean_generated_text(heading, f"PDF heading {heading!r}")
        for wrapped in wrap_pdf_text(heading, bold, 12.5, available):
            specs.append((wrapped, bold, 12.5, 18, "#143A53"))
        for paragraph in body:
            require_clean_generated_text(paragraph, f"PDF paragraph under {heading!r}")
            face = getFont(regular).face
            if locale != "en":
                require(all(ord(char) in face.charToGlyph for char in paragraph),
                        f"missing CJK glyph in {paragraph!r}")
            for wrapped in wrap_pdf_text(paragraph, regular, 10.25, available):
                specs.append((wrapped, regular, 10.25, 15, "#182734"))
        specs.append(("", regular, 10.25, 8, "#182734"))

    pages: list[list[tuple[str, str, float, float, str]]] = [[]]
    y = height - 58
    for spec in specs:
        if spec[0] == "":
            y -= spec[3]
            continue
        if y - spec[3] < margin:
            pages.append([])
            y = height - 58
        pages[-1].append(spec)
        y -= spec[3]
    return tuple(tuple(page) for page in pages)


def pdf_expected_pages(
    title: str,
    subtitle: str,
    sections: Sequence[tuple[str, Sequence[str]]],
    *,
    locale: str,
) -> tuple[tuple[str, ...], ...]:
    return tuple(tuple(spec[0] for spec in page) for page in pdf_layout(locale, title, subtitle, sections))


def build_sectioned_pdf(
    locale: str,
    title: str,
    subtitle: str,
    sections: Sequence[tuple[str, Sequence[str]]],
    *,
    author: str,
) -> bytes:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.pdfmetrics import getFont, stringWidth
    from reportlab.pdfgen.canvas import Canvas

    width, height = A4
    margin = 48
    out = io.BytesIO()
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    os.environ["SOURCE_DATE_EPOCH"] = str(int(FIXED_TIME.replace(tzinfo=UTC).timestamp()))
    try:
        pdf = Canvas(out, pagesize=A4, invariant=1, pageCompression=1)
    finally:
        if epoch is None:
            del os.environ["SOURCE_DATE_EPOCH"]
        else:
            os.environ["SOURCE_DATE_EPOCH"] = epoch
    pdf.setTitle(title)
    pdf.setAuthor(author)
    pages = pdf_layout(locale, title, subtitle, sections)
    require(2 <= len(pages) <= 4, f"self-generated PDF must naturally paginate to 2-4 pages; found {len(pages)}")
    for page_index, page in enumerate(pages):
        y = height - 58
        for text, font, _size, leading, color in page:
            pdf.setFillColor(HexColor(color))
            pdf.setFont(font, _size)
            pdf.drawString(margin, y, text)
            y -= leading
        if page_index + 1 < len(pages):
            pdf.showPage()
    pdf.save()
    return out.getvalue()


def build_electronics_pdf(document: str, locale: str) -> bytes:
    if document == "leave":
        regular, bold = pdf_fonts(locale)
        return build_handbook_pdf(
            electronics_handbook_document(locale),
            regular,
            bold,
            fixed_time=FIXED_TIME.replace(tzinfo=UTC),
            validate_text=require_clean_generated_text,
            require=require,
        )
    return build_sectioned_pdf(locale, *electronics_pdf_document(document, locale), author=ELECTRONICS_BU_NAME)


def validate_electronics_pdf(data: bytes, document: str, locale: str) -> None:
    if document == "leave":
        handbook = electronics_handbook_document(locale)
        validate_pdf(
            data,
            electronics_pdf_lines(document, locale),
            expected_title=handbook.title,
            expected_author=handbook.author,
            min_pages=MIN_HANDBOOK_PAGES,
            max_pages=MAX_HANDBOOK_PAGES,
            body_coverage_minimum=BODY_INK_COVERAGE_MINIMUM,
        )
        return
    title, _, _ = electronics_pdf_document(document, locale)
    validate_pdf(
        data,
        electronics_pdf_lines(document, locale),
        expected_title=title,
        expected_author=ELECTRONICS_BU_NAME,
    )


def automotive_pdf_document(document: str, locale: str) -> tuple[str, str, Sequence[tuple[str, Sequence[str]]]]:
    documents = {
        "playbook": AUTOMOTIVE_PLAYBOOKS,
        "policy": AUTOMOTIVE_POLICIES,
    }
    title, subtitle, sections = documents[document][locale]
    return title, subtitle, (*sections, *business_pdf_sections("automotive", locale))


def build_automotive_pdf(document: str, locale: str) -> bytes:
    if document == "leave":
        regular, bold = pdf_fonts(locale)
        return build_handbook_pdf(
            automotive_handbook_document(locale),
            regular,
            bold,
            fixed_time=FIXED_TIME.replace(tzinfo=UTC),
            validate_text=require_clean_generated_text,
            require=require,
        )
    return build_sectioned_pdf(locale, *automotive_pdf_document(document, locale), author=AUTOMOTIVE_BU_NAME)


def validate_automotive_pdf(data: bytes, document: str, locale: str) -> None:
    if document == "leave":
        regular, bold = pdf_fonts(locale)
        handbook = automotive_handbook_document(locale)
        validate_pdf(
            data,
            handbook_expected_pages(
                handbook,
                regular,
                bold,
                validate_text=require_clean_generated_text,
                require=require,
            ),
            expected_title=handbook.title,
            expected_author=handbook.author,
            min_pages=MIN_HANDBOOK_PAGES,
            max_pages=MAX_HANDBOOK_PAGES,
            body_coverage_minimum=BODY_INK_COVERAGE_MINIMUM,
        )
        return
    title, _, _ = automotive_pdf_document(document, locale)
    validate_pdf(
        data, pdf_expected_pages(*automotive_pdf_document(document, locale), locale=locale),
        expected_title=title, expected_author=AUTOMOTIVE_BU_NAME,
    )


def validate_pdf(
    data: bytes,
    expected_pages: Sequence[Sequence[str]],
    *,
    expected_title: str | None = None,
    expected_author: str | None = None,
    min_pages: int = 2,
    max_pages: int = 4,
    body_coverage_minimum: float = 0.0,
) -> None:
    import pypdfium2 as pdfium
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError
    from reportlab.lib.pagesizes import A4

    require(1 <= min_pages <= max_pages, "invalid PDF page bounds")
    require(min_pages <= len(expected_pages) <= max_pages,
            f"self-generated PDF expected {min_pages}-{max_pages} pages; found {len(expected_pages)}")
    try:
        with closing(pdfium.PdfDocument(data)) as doc:
            require(
                1 <= len(doc) <= max_pages + 2,
                f"PDF must have between one and {max_pages + 2} pages for raster validation",
            )
            for index in range(len(doc)):
                with closing(doc[index]) as page, closing(page.render(scale=1.5, fill_color=(255, 255, 255, 255))) as bitmap:
                    with bitmap.to_pil() as image, image.convert("L") as gray:
                        coverage = sum(gray.histogram()[:245]) / (gray.width * gray.height)
                        body_coverage = 0.0
                        if body_coverage_minimum and index > 0:
                            body_left = int(PAGE_MARGIN * 1.5)
                            body_top = int(62 * 1.5)
                            body_right = gray.width - body_left
                            body_bottom = gray.height - int(54 * 1.5)
                            body = gray.crop((body_left, body_top, body_right, body_bottom))
                            body_coverage = sum(body.histogram()[:245]) / (body.width * body.height)
                require(coverage >= 0.001, f"blank PDF page {index + 1} ({coverage:.3%} ink coverage)")
                if body_coverage_minimum and index > 0:
                    require(
                        body_coverage >= body_coverage_minimum,
                        f"PDF page {index + 1} has insufficient body ink coverage "
                        f"({body_coverage:.3%})",
                    )
        reader = PdfReader(io.BytesIO(data), strict=True)
        require(len(reader.pages) == len(expected_pages), "unexpected PDF page count")
        timestamp = FIXED_TIME.replace(tzinfo=UTC)
        require(
            reader.metadata is not None
            and reader.metadata.creation_date == reader.metadata.modification_date == timestamp,
            "PDF dates are not fixed",
        )
        require(
            expected_title is None or reader.metadata.title == expected_title,
            "PDF title metadata does not match the localized title",
        )
        require(
            expected_author is None or reader.metadata.author == expected_author,
            "PDF author metadata does not match the expected BU",
        )
        for index, (page, expected) in enumerate(zip(reader.pages, expected_pages, strict=True), 1):
            require(
                abs(float(page.mediabox.width) - A4[0]) < 0.01
                and abs(float(page.mediabox.height) - A4[1]) < 0.01,
                f"PDF page {index} is not A4",
            )
            found = " ".join(page.extract_text().split())
            required = " ".join(" ".join(expected).split())
            require_clean_generated_text(required, f"PDF page {index} expected text")
            require_clean_generated_text(found, f"PDF page {index}")
            require(found == required, f"PDF page {index} does not match the expected localized policy text")
    except (pdfium.PdfiumError, PdfReadError) as error:
        raise AssetError(f"invalid PDF: {error}") from error


def electronics_docx_sections(document: str, locale: str) -> tuple[tuple[str, str], ...]:
    additions = {
        "guide": {
            "en": (
                ("7. Control-room service levels",
                 "Post the shift owner, material or yield risk, release state, and next checkpoint in the plant control room. Urgent Safety/ESD and yield-drop cases bypass the routine reporting cadence and are routed immediately."),
                ("8. Support contacts and records",
                 "Route quality and false-reject evidence to quality-escalation@tailwindtraders.com and ESD or unsafe-condition questions to plant-safety@tailwindtraders.com. Include PlantCode, fixture test station LineCode, SKU, shift, ReportID, and evidence source."),
            ),
            "zh-tw": (
                ("7. Control-room 服務層級",
                 "在廠區 control room 記錄班別負責人、物料或良率風險、放行狀態與下一查核點。Safety/ESD 與 yield-drop 緊急事件不受例行回報週期限制，須立即轉派。"),
                ("8. 支援聯絡與紀錄",
                 "品質及 false-reject 證據交由 quality-escalation@tailwindtraders.com；ESD 或不安全狀態交由 plant-safety@tailwindtraders.com。必須附 PlantCode、治具測試站 LineCode、SKU、班別、ReportID 與證據來源。"),
            ),
            "zh-cn": (
                ("7. Control-room 服务级别",
                 "在工厂 control room 记录班次负责人、物料或良率风险、放行状态和下一个检查点。Safety/ESD 与 yield-drop 紧急事件不受例行报告周期限制，须立即转派。"),
                ("8. 支持联系与记录",
                 "质量及 false-reject 证据交由 quality-escalation@tailwindtraders.com；ESD 或不安全状态交由 plant-safety@tailwindtraders.com。必须附 PlantCode、治具测试站 LineCode、SKU、班次、ReportID 和证据来源。"),
            ),
        },
        "faq": {
            "en": (
                ("Which exact inventory fields are required for a fixture recommendation?",
                 "Use the exact PlantCode and fixture test station LineCode, then retain only rows with UnitsAvailable > 0. Report EquipmentID plus QualityApprovalRequired and SafetyApprovalRequired."),
                ("Where are active ESD or quality exceptions routed?",
                 "Route quality and AOI evidence to quality-escalation@tailwindtraders.com. Route active ESD and plant-safety conditions to plant-safety@tailwindtraders.com, following site emergency procedures when required."),
            ),
            "zh-tw": (
                ("治具推薦需要哪些精確庫存欄位？",
                 "使用精確 PlantCode 與治具測試站 LineCode，且只保留 UnitsAvailable > 0。回覆須列 EquipmentID、QualityApprovalRequired 與 SafetyApprovalRequired。"),
                ("進行中的 ESD 或品質例外由誰處理？",
                 "品質與 AOI 證據交由 quality-escalation@tailwindtraders.com；進行中的 ESD 或廠區安全狀態交由 plant-safety@tailwindtraders.com，必要時依廠區緊急流程處理。"),
            ),
            "zh-cn": (
                ("治具推荐需要哪些精确库存字段？",
                 "使用精确 PlantCode 与治具测试站 LineCode，且仅保留 UnitsAvailable > 0。回复须列 EquipmentID、QualityApprovalRequired 和 SafetyApprovalRequired。"),
                ("进行中的 ESD 或质量异常由谁处理？",
                 "质量和 AOI 证据交由 quality-escalation@tailwindtraders.com；进行中的 ESD 或工厂安全状态交由 plant-safety@tailwindtraders.com，必要时按工厂紧急流程处理。"),
            ),
        },
    }
    base = ELECTRONICS_LINE_GUIDES if document == "guide" else ELECTRONICS_FAQS
    return (*base[locale], *additions[document][locale])


def automotive_docx_sections(document: str, locale: str) -> tuple[tuple[str, str], ...]:
    additions = {
        "guide": {
            "en": (
                ("7. Control-room escalation and timing",
                 "Critical HV, thermal, brake, or steering conditions use the site emergency and Andon process immediately. Urgent traceability or ingress events are contained and assigned a Plant Quality owner before the next handoff."),
                ("8. Evidence package and support",
                 "The evidence package contains PlantStationCode, VehicleProgram, build revision, released operation sheet, torque or test record, owner, and ReportID. Route quality evidence to vehicle-quality@tailwindtraders.com and HV safety evidence to hv-safety@tailwindtraders.com."),
            ),
            "zh-tw": (
                ("7. Control-room 升級與時效",
                 "Critical HV、熱事件、煞車或轉向狀況立即走廠區緊急與 Andon 流程。Urgent 追溯或進水事件須在下一次交接前完成隔離並指派 Plant Quality 負責人。"),
                ("8. 證據包與支援窗口",
                 "證據包包含 PlantStationCode、VehicleProgram、build revision、released operation sheet、扭力或測試紀錄、負責人及 ReportID。品質證據交由 vehicle-quality@tailwindtraders.com；HV 安全證據交由 hv-safety@tailwindtraders.com。"),
            ),
            "zh-cn": (
                ("7. Control-room 升级与时效",
                 "Critical HV、热事件、制动或转向状况立即走工厂紧急与 Andon 流程。Urgent 追溯或进水事件须在下一次交接前完成隔离并指派 Plant Quality 负责人。"),
                ("8. 证据包与支持窗口",
                 "证据包包含 PlantStationCode、VehicleProgram、build revision、released operation sheet、扭矩或测试记录、负责人和 ReportID。质量证据交由 vehicle-quality@tailwindtraders.com；HV 安全证据交由 hv-safety@tailwindtraders.com。"),
            ),
        },
        "faq": {
            "en": (
                ("Which contacts own active quality and HV safety cases?",
                 "Use vehicle-quality@tailwindtraders.com for PPAP, torque, traceability, or containment review. Use hv-safety@tailwindtraders.com for active HV isolation, thermal, or LOTO concerns; immediate site emergency procedures take precedence."),
                ("Which tooling fields prove an available recommendation?",
                 "Match the exact PlantCode and StationCode, require UnitsAvailable > 0, and report EquipmentID, build compatibility, QualityApprovalRequired, and SafetyApprovalRequired. A policy-supported row does not itself authorize use."),
            ),
            "zh-tw": (
                ("進行中的品質與 HV 安全個案由哪些窗口負責？",
                 "PPAP、扭力、追溯或圍堵檢視交由 vehicle-quality@tailwindtraders.com。進行中的 HV 隔離、熱事件或 LOTO 疑慮交由 hv-safety@tailwindtraders.com；立即危害優先依廠區緊急流程。"),
                ("哪些工裝欄位可證明推薦有可用庫存？",
                 "須完全符合 PlantCode 與 StationCode、UnitsAvailable > 0，並列出 EquipmentID、build 相容性、QualityApprovalRequired 與 SafetyApprovalRequired。符合政策的資料列本身不代表已授權使用。"),
            ),
            "zh-cn": (
                ("进行中的质量与 HV 安全个案由哪些窗口负责？",
                 "PPAP、扭矩、追溯或围堵检查交由 vehicle-quality@tailwindtraders.com。进行中的 HV 隔离、热事件或 LOTO 疑虑交由 hv-safety@tailwindtraders.com；即时危险优先按工厂紧急流程。"),
                ("哪些工装字段可证明推荐有可用库存？",
                 "须完全匹配 PlantCode 与 StationCode、UnitsAvailable > 0，并列出 EquipmentID、build 兼容性、QualityApprovalRequired 和 SafetyApprovalRequired。符合政策的数据行本身不代表已授权使用。"),
            ),
        },
    }
    base = AUTOMOTIVE_EXECUTION_GUIDES if document == "guide" else AUTOMOTIVE_FAQS
    return (*base[locale], *additions[document][locale])


def build_docx(
    sections: Sequence[tuple[str, str]],
    *,
    author: str = "Tailwind Traders",
) -> bytes:
    from docx import Document

    for heading, body in sections:
        require_clean_generated_text(f"{heading}\n{body}", "DOCX")
    doc = Document()
    doc.core_properties.author = author
    doc.core_properties.created = doc.core_properties.modified = FIXED_TIME
    for heading, body in sections:
        doc.add_heading(heading, level=1)
        doc.add_paragraph(body)
    out = io.BytesIO()
    doc.save(out)
    return canonicalize_office(out.getvalue())


def require_clean_docx_text(document: object, context: str) -> None:
    for paragraph in document.paragraphs:
        require_clean_generated_text(paragraph.text, f"{context} paragraph")
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                require_clean_generated_text(cell.text, f"{context} table cell")


def docx_visible_text(document: object) -> str:
    parts: list[str] = []

    def add_container(container: object) -> None:
        parts.extend(paragraph.text for paragraph in container.paragraphs)
        parts.extend(
            cell.text
            for table in container.tables
            for row in table.rows
            for cell in row.cells
        )

    add_container(document)
    for section in document.sections:
        add_container(section.header)
        add_container(section.footer)
        add_container(section.first_page_header)
        add_container(section.first_page_footer)
        add_container(section.even_page_header)
        add_container(section.even_page_footer)
    return "\n".join(parts)


def validate_docx_sections(data: bytes, expected_headings: Sequence[str]) -> None:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    headings: list[str] = []
    populated: list[bool] = []
    validate_zip_timestamps(data)
    document = Document(io.BytesIO(data))
    require_clean_docx_text(document, "DOCX")
    office_time = FIXED_TIME.replace(tzinfo=UTC)
    require(
        document.core_properties.created == document.core_properties.modified == office_time,
        "DOCX dates are not fixed",
    )
    require_clean_generated_text(docx_visible_text(document), "DOCX visible text")
    for block in document.iter_inner_content():
        if isinstance(block, Paragraph) and re.fullmatch(r"Heading[1-9]", block.style.style_id):
            headings.append(block.text.strip())
            populated.append(False)
        elif populated:
            if isinstance(block, Paragraph):
                populated[-1] |= bool(block.text.strip())
            elif isinstance(block, Table):
                populated[-1] |= any(cell.text.strip() for row in block.rows for cell in row.cells)
    require(tuple(headings) == tuple(expected_headings), f"DOCX heading order mismatch: {headings}")
    empty = [heading for heading, has_body in zip(headings, populated, strict=True) if not has_body]
    require(not empty, f"DOCX empty section(s): {', '.join(empty)}")


def validate_electronics_docx(
    data: bytes,
    expected_sections: Sequence[tuple[str, str]],
) -> None:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    expected = tuple(expected_sections)
    validate_zip_timestamps(data)
    document = Document(io.BytesIO(data))
    require_clean_docx_text(document, "Electronics DOCX")
    office_time = FIXED_TIME.replace(tzinfo=UTC)
    require(
        document.core_properties.created == document.core_properties.modified == office_time,
        "DOCX dates are not fixed",
    )
    require(
        document.core_properties.author == ELECTRONICS_BU_NAME,
        "DOCX author metadata does not match the Electronics BU",
    )
    require_clean_generated_text(docx_visible_text(document), "Electronics DOCX visible text")
    sections: list[tuple[str, list[str]]] = []
    for block in document.iter_inner_content():
        if isinstance(block, Paragraph) and re.fullmatch(r"Heading[1-9]", block.style.style_id):
            sections.append((block.text.strip(), []))
        elif sections:
            if isinstance(block, Paragraph) and block.text.strip():
                sections[-1][1].append(block.text.strip())
            elif isinstance(block, Table):
                sections[-1][1].extend(
                    cell.text.strip() for row in block.rows for cell in row.cells if cell.text.strip()
                )
    found = tuple((heading, "\n".join(body)) for heading, body in sections)
    require(found == expected, f"DOCX ordered sections/body mismatch: {found!r}")


def validate_automotive_docx(data: bytes, expected_sections: Sequence[tuple[str, str]]) -> None:
    from docx import Document
    from docx.text.paragraph import Paragraph

    validate_zip_timestamps(data)
    document = Document(io.BytesIO(data))
    require_clean_docx_text(document, "Automotive DOCX")
    office_time = FIXED_TIME.replace(tzinfo=UTC)
    require(
        document.core_properties.created == document.core_properties.modified == office_time,
        "DOCX dates are not fixed",
    )
    require(document.core_properties.author == AUTOMOTIVE_BU_NAME,
            "DOCX author metadata does not match the Automotive BU")
    require_clean_generated_text(docx_visible_text(document), "Automotive DOCX visible text")
    expected = [
        block for heading, body in expected_sections
        for block in (("Heading1", heading), ("Normal", body))
    ]
    blocks = list(document.iter_inner_content())
    require(len(blocks) == len(expected), "DOCX ordered sections/body mismatch: unexpected block count")
    for index, (block, (style, text)) in enumerate(zip(blocks, expected, strict=True), 1):
        require(
            isinstance(block, Paragraph) and block.style is not None
            and block.style.style_id == style and block.text == text,
            f"DOCX ordered sections/body mismatch at paragraph {index}: expected {style} {text!r}",
        )


def retail_skill(locale: str) -> str:
    description, body = SKILL_CONTENT[locale]
    return f"---\nname: {SKILL_NAME}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n\n{body}"


def electronics_skill(locale: str) -> str:
    """Return the exact localized SKILL.md payload packaged for the Electronics lab."""
    description, body = ELECTRONICS_SKILL_CONTENT[locale]
    return (
        f"---\nname: {ELECTRONICS_SKILL_NAME}\n"
        f"description: {json.dumps(description, ensure_ascii=False)}\n---\n\n{body}"
    )


def automotive_skill(locale: str) -> str:
    """Return the exact localized SKILL.md payload for the ZIP and Markdown fallback."""
    description, body = AUTOMOTIVE_SKILL_CONTENT[locale]
    return (
        f"---\nname: {AUTOMOTIVE_SKILL_NAME}\n"
        f"description: {json.dumps(description, ensure_ascii=False)}\n---\n\n{body}"
    )


def validate_skill_zip(data: bytes, expected_name: str) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.namelist() == ["SKILL.md"], "skill ZIP must contain only SKILL.md at its root")
        require(archive.infolist()[0].date_time == ZIP_TIME, "Skill ZIP timestamp is not fixed")
        text = normalize_lf(utf8(archive.read("SKILL.md")))
    front, marker, body = text.removeprefix("---\n").partition("\n---\n")
    require(text.startswith("---\n") and bool(marker) and bool(body.strip()), "skill needs YAML and an instruction body")
    # Use a canonical YAML subset: a slug and a JSON-quoted YAML string.
    match = re.fullmatch(r'name: ([a-z][a-z0-9-]*)\ndescription: ("[^\n]+")', front)
    require(match is not None, "skill requires name and a single-line quoted YAML description")
    assert match is not None
    require(match[1] == expected_name, f"skill name must be {expected_name}")
    try:
        description = json.loads(match[2])
    except json.JSONDecodeError as error:
        raise AssetError("invalid skill YAML description") from error
    require(
        bool(description.strip()) and len(description.splitlines()) == 1
        and not any(ord(char) < 32 for char in description),
        "skill description must be non-empty and single-line",
    )
    require_clean_generated_text(text, "Skill ZIP")
    return text


def require_prefixed_odata_fields(text: str, fields: Sequence[str]) -> None:
    bare = [
        field for field in fields
        if re.search(rf"(?<!<prefix>_)\b{re.escape(field)}\b", text)
    ]
    require(
        not bare,
        f"Skill must not contain bare Dataverse OData field names: {', '.join(bare)}",
    )


def validate_retail_skill(data: bytes, locale: str) -> str:
    text = validate_skill_zip(data, SKILL_NAME)
    require_prefixed_odata_fields(text, ("location", "equipmentid"))
    expected = retail_skill(locale)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.read("SKILL.md") == expected.encode("utf-8"),
                "Skill ZIP does not match retail_skill(locale)")
    require(
        "`Get store equipment inventory`" in text
        and "<prefix>_location eq 'S101'" in text
        and "<prefix>_equipmentid asc" in text
        and "UnitsAvailable > 0" in text,
        "Retail Skill must use copied logical names for the inventory slice and sort, plus the positive-stock rule",
    )
    return text


def validate_electronics_skill(data: bytes, locale: str) -> str:
    text = validate_skill_zip(data, ELECTRONICS_SKILL_NAME)
    require_prefixed_odata_fields(text, ("plantcode", "linecode", "equipmentid"))
    expected = electronics_skill(locale)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.read("SKILL.md") == expected.encode("utf-8"),
                "Skill ZIP does not match electronics_skill(locale)")
    require(
        "`Get plant fixture inventory`" in text
        and "`<prefix>_plantcode`" in text
        and "`<prefix>_linecode`" in text
        and "<prefix>_equipmentid asc" in text
        and "UnitsAvailable > 0" in text,
        "Electronics Skill must use copied logical names for the exact plant/line slice, sort, and positive stock",
    )
    return text


def validate_automotive_skill(data: bytes, locale: str) -> str:
    text = validate_skill_zip(data, AUTOMOTIVE_SKILL_NAME)
    require_prefixed_odata_fields(text, ("plantcode", "stationcode", "equipmentid"))
    expected = automotive_skill(locale)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.read("SKILL.md") == expected.encode("utf-8"), "Skill ZIP does not match automotive_skill(locale)")
    require(
        "`Get plant tooling inventory`" in text
        and "<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'" in text
        and "<prefix>_equipmentid asc" in text
        and "UnitsAvailable > 0" in text,
        "Automotive Skill must use copied logical names for normalized station OData, sort, and positive stock",
    )
    return text


def equipment_asset(locale: str, filename: str) -> Path:
    return Path("docs", "retail", EQUIPMENT_SLUG, locale, filename)


def retail_assets() -> list[Asset]:
    assets = []
    for locale in LOCALES:
        assets.extend((
            Asset(
                Path("docs", "retail", "assets", locale, "Employee-Leave-and-Benefits-Guide.pdf"),
                lambda locale=locale: build_retail_handbook(locale),
                lambda data, locale=locale: validate_retail_handbook(data, locale),
            ),
            Asset(Path("docs", "retail", CATALOG_SLUG, locale, CATALOG_FILE),
                  lambda locale=locale: build_catalog(locale),
                  lambda data, locale=locale: validate_catalog(data, locale)),
            Asset(Path("docs", "retail", TRACKER_SLUG, locale, TRACKER_FILE),
                  lambda locale=locale: build_tracker(locale),
                  lambda data, locale=locale: validate_tracker(data, locale)),
            Asset(equipment_asset(locale, POLICY_FILE), lambda locale=locale: build_policy(locale),
                  lambda data, locale=locale: validate_pdf(
                      data, policy_lines(locale), expected_title=POLICIES[locale][0],
                      expected_author="Tailwind Traders Retail",
                  )),
            Asset(equipment_asset(locale, INVENTORY_FILE),
                  lambda locale=locale: build_inventory(locale),
                  lambda data, locale=locale: validate_inventory(data, locale)),
            Asset(equipment_asset(locale, SKILL_FILE),
                  lambda locale=locale: zip_bytes((("SKILL.md", retail_skill(locale).encode("utf-8")),)),
                  lambda data, locale=locale: validate_retail_skill(data, locale)),
        ))
    return assets


def electronics_shared_asset(locale: str, filename: str) -> Path:
    return Path("docs", BU_DIRECTORIES["electronics"], "assets", locale, filename)


def electronics_lab_asset(slug: str, locale: str, filename: str) -> Path:
    return Path("docs", BU_DIRECTORIES["electronics"], slug, locale, filename)


def electronics_equipment_asset(locale: str, filename: str) -> Path:
    return electronics_lab_asset(EQUIPMENT_SLUG, locale, filename)


def electronics_assets() -> list[Asset]:
    assets = []
    for locale in LOCALES:
        assets.extend((
            Asset(
                electronics_shared_asset(locale, ELECTRONICS_LEAVE_FILE),
                lambda locale=locale: build_electronics_pdf("leave", locale),
                lambda data, locale=locale: validate_electronics_pdf(data, "leave", locale),
            ),
            Asset(
                electronics_shared_asset(locale, ELECTRONICS_PLAYBOOK_FILE),
                lambda locale=locale: build_electronics_pdf("playbook", locale),
                lambda data, locale=locale: validate_electronics_pdf(data, "playbook", locale),
            ),
            Asset(
                electronics_shared_asset(locale, ELECTRONICS_EXECUTION_FILE),
                lambda locale=locale: build_docx(
                    electronics_docx_sections("guide", locale), author=ELECTRONICS_BU_NAME,
                ),
                lambda data, locale=locale: validate_electronics_docx(
                    data, electronics_docx_sections("guide", locale),
                ),
            ),
            Asset(
                electronics_shared_asset(locale, ELECTRONICS_FAQ_FILE),
                lambda locale=locale: build_docx(
                    electronics_docx_sections("faq", locale), author=ELECTRONICS_BU_NAME,
                ),
                lambda data, locale=locale: validate_electronics_docx(
                    data, electronics_docx_sections("faq", locale),
                ),
            ),
            Asset(
                electronics_lab_asset(CATALOG_SLUG, locale, ELECTRONICS_CATALOG_FILE),
                lambda locale=locale: build_electronics_catalog(locale),
                lambda data, locale=locale: validate_electronics_catalog(data, locale),
            ),
            Asset(
                electronics_lab_asset(TRACKER_SLUG, locale, ELECTRONICS_TRACKER_FILE),
                lambda locale=locale: build_electronics_tracker(locale),
                validate_electronics_tracker,
            ),
            Asset(
                electronics_equipment_asset(locale, ELECTRONICS_POLICY_FILE),
                lambda locale=locale: build_electronics_pdf("policy", locale),
                lambda data, locale=locale: validate_electronics_pdf(data, "policy", locale),
            ),
            Asset(
                electronics_equipment_asset(locale, ELECTRONICS_INVENTORY_FILE),
                lambda locale=locale: build_electronics_inventory(locale),
                lambda data, locale=locale: validate_electronics_inventory(data, locale),
            ),
            Asset(
                electronics_equipment_asset(locale, ELECTRONICS_SKILL_FILE),
                lambda locale=locale: zip_bytes((
                    ("SKILL.md", electronics_skill(locale).encode("utf-8")),
                )),
                lambda data, locale=locale: validate_electronics_skill(data, locale),
            ),
        ))
    return assets


def automotive_asset(slug: str, locale: str, filename: str) -> Path:
    return Path("docs", BU_DIRECTORIES["automotive"], slug, locale, filename)


def automotive_assets() -> list[Asset]:
    assets = []
    for locale in LOCALES:
        for document, slug, filename in (
            ("leave", "assets", AUTOMOTIVE_LEAVE_FILE),
            ("playbook", "assets", AUTOMOTIVE_PLAYBOOK_FILE),
            ("policy", EQUIPMENT_SLUG, AUTOMOTIVE_POLICY_FILE),
        ):
            assets.append(Asset(
                automotive_asset(slug, locale, filename),
                lambda document=document, locale=locale: build_automotive_pdf(document, locale),
                lambda data, document=document, locale=locale: validate_automotive_pdf(data, document, locale),
            ))
        for filename, sections in (
            (AUTOMOTIVE_EXECUTION_FILE, automotive_docx_sections("guide", locale)),
            (AUTOMOTIVE_FAQ_FILE, automotive_docx_sections("faq", locale)),
        ):
            assets.append(Asset(
                automotive_asset("assets", locale, filename),
                lambda sections=sections: build_docx(sections, author=AUTOMOTIVE_BU_NAME),
                lambda data, sections=sections: validate_automotive_docx(data, sections),
            ))
        assets.extend((
            Asset(
                automotive_asset(CATALOG_SLUG, locale, AUTOMOTIVE_CATALOG_FILE),
                lambda locale=locale: build_automotive_catalog(locale),
                lambda data, locale=locale: validate_automotive_catalog(data, locale),
            ),
            Asset(
                automotive_asset(TRACKER_SLUG, locale, AUTOMOTIVE_TRACKER_FILE),
                lambda locale=locale: build_automotive_tracker(locale),
                validate_automotive_tracker,
            ),
            Asset(
                automotive_asset(EQUIPMENT_SLUG, locale, AUTOMOTIVE_INVENTORY_FILE),
                lambda locale=locale: build_automotive_inventory(locale),
                validate_automotive_inventory,
            ),
            Asset(
                automotive_asset(EQUIPMENT_SLUG, locale, AUTOMOTIVE_SKILL_FILE),
                lambda locale=locale: zip_bytes((("SKILL.md", automotive_skill(locale).encode("utf-8")),)),
                lambda data, locale=locale: validate_automotive_skill(data, locale),
            ),
        ))
    return assets


BUILDERS: dict[str, Callable[[], list[Asset]]] = {
    "retail": retail_assets,
    "electronics": electronics_assets,
    "automotive": automotive_assets,
}
ASSET_SUFFIXES = {".csv", ".xlsx", ".pdf", ".docx", ".zip"}
ASSET_FAILURES = (AssetError, OSError, UnicodeError, csv.Error, zipfile.BadZipFile, KeyError)


def generated_files(root: Path, bu: str) -> set[str]:
    """Enumerate generated assets while ignoring Retail's static shared files."""
    directory = root / "docs" / BU_DIRECTORIES[bu]
    if not directory.is_dir():
        return set()
    require(directory.resolve() == directory, f"refusing redirected BU directory: {directory}")
    files = set()
    for entry in directory.iterdir():
        if bu == "retail" and entry.name.casefold() == "assets":
            handbook = "Employee-Leave-and-Benefits-Guide.pdf"
            for locale in LOCALES:
                path = entry / locale / handbook
                if path.is_file():
                    require(path.resolve() == path, f"refusing redirected Retail handbook: {path}")
                    files.add(path.relative_to(root).as_posix())
            continue
        require(entry.resolve() == entry, f"refusing redirected path: {entry}")
        for path in entry.rglob("*") if entry.is_dir() else (entry,):
            if path.suffix.casefold() in ASSET_SUFFIXES and path.is_file():
                files.add(path.relative_to(root).as_posix())
    return files


def validate_assets(root: Path, bu: str) -> dict[str, bytes]:
    assets = BUILDERS[bu]()
    expected = {asset.path.as_posix() for asset in assets}
    actual = generated_files(root, bu)
    problems = []
    if missing := sorted(expected - actual):
        problems.append(f"missing generated files: {', '.join(missing)}")
    if unexpected := sorted(actual - expected):
        problems.append(f"unexpected generated files: {', '.join(unexpected)}")
    result = {}
    for asset in assets:
        relative = asset.path.as_posix()
        if relative not in actual:
            continue
        path = root / asset.path
        try:
            require(path.resolve() == path, f"refusing redirected file: {path}")
            data = path.read_bytes()
            asset.validate(data)
            result[relative] = data
        except ASSET_FAILURES as error:
            problems.append(f"{asset.path}: {error}")
    require(not problems, "\n".join(problems))
    return result


def generate(root: Path, bu: str) -> int:
    outputs = {}
    for asset in BUILDERS[bu]():
        destination = root / asset.path
        try:
            require(destination.resolve() == destination, "refusing redirected file")
            require(not destination.exists() or destination.stat().st_nlink == 1, "refusing hard-linked file")
            data = asset.build()
            asset.validate(data)
        except ASSET_FAILURES as error:
            raise AssetError(f"{asset.path}: {error}") from error
        outputs[destination] = data
    for path, data in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return len(outputs)


def expect_asset_error(check: Callable[[], object], expected: str) -> None:
    try:
        check()
    except AssetError as error:
        require(expected in str(error), f"negative self-test failed for the wrong reason: {error}")
    else:
        raise AssetError(f"negative self-test unexpectedly accepted {expected}")


def with_blank_pdf_page(data: bytes) -> bytes:
    from pypdf import PdfReader, PdfWriter

    writer = PdfWriter()
    writer.append_pages_from_reader(PdfReader(io.BytesIO(data)))
    writer.add_blank_page()
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def with_removed_pdf_page(data: bytes) -> bytes:
    from pypdf import PdfReader, PdfWriter

    reader = PdfReader(io.BytesIO(data))
    writer = PdfWriter()
    writer.append_pages_from_reader(PdfReader(io.BytesIO(data)))
    writer.remove_page(len(reader.pages) - 1)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def with_duplicated_pdf_pages(data: bytes, count: int) -> bytes:
    from pypdf import PdfReader, PdfWriter

    reader = PdfReader(io.BytesIO(data))
    writer = PdfWriter()
    writer.append_pages_from_reader(reader)
    for _ in range(count):
        writer.add_page(reader.pages[0])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def with_mismatched_electronics_tracker_sku(data: bytes) -> bytes:
    from openpyxl import load_workbook

    book = load_workbook(io.BytesIO(data))
    sheet = book["LineIncidents"]
    sheet.cell(2, 5, "EL-1500")
    out = io.BytesIO()
    book.save(out)
    book.close()
    return canonicalize_office(out.getvalue())


def with_xlsx_string(data: bytes, title: str, coordinate: str, value: str) -> bytes:
    from openpyxl import load_workbook

    book = load_workbook(io.BytesIO(data))
    book[title][coordinate] = value
    out = io.BytesIO()
    book.save(out)
    book.close()
    return canonicalize_office(out.getvalue())


def pdf_page_count(data: bytes) -> int:
    from pypdf import PdfReader

    return len(PdfReader(io.BytesIO(data)).pages)


def with_docx_header(data: bytes, text: str) -> bytes:
    from docx import Document

    document = Document(io.BytesIO(data))
    document.sections[0].header.paragraphs[0].text = text
    document.core_properties.created = document.core_properties.modified = FIXED_TIME
    out = io.BytesIO()
    document.save(out)
    return canonicalize_office(out.getvalue())


def self_test_automotive() -> None:
    assets = {asset.path.name: asset for asset in automotive_assets() if asset.path.parent.name == "en"}
    for asset in assets.values():
        if asset.path.suffix == ".pdf" and asset.path.name != AUTOMOTIVE_LEAVE_FILE:
            invalid = with_blank_pdf_page(asset.build())
            expected_page = pdf_page_count(asset.build()) + 1
            expect_asset_error(lambda: asset.validate(invalid), f"blank PDF page {expected_page}")
    for filename, sections in (
        (AUTOMOTIVE_EXECUTION_FILE, automotive_docx_sections("guide", "en")),
        (AUTOMOTIVE_FAQ_FILE, automotive_docx_sections("faq", "en")),
    ):
        validate = assets[filename].validate
        swapped = build_docx((sections[1], sections[0], *sections[2:]), author=AUTOMOTIVE_BU_NAME)
        empty = build_docx((*sections[:-1], (sections[-1][0], "")), author=AUTOMOTIVE_BU_NAME)
        expect_asset_error(lambda: validate(swapped), "DOCX ordered sections/body mismatch")
        expect_asset_error(lambda: validate(empty), "DOCX ordered sections/body mismatch")
    expect_asset_error(
        lambda: validate_automotive_docx(
            with_docx_header(
                build_docx(
                    automotive_docx_sections("guide", "en"),
                    author=AUTOMOTIVE_BU_NAME,
                ),
                "For training only",
            ),
            automotive_docx_sections("guide", "en"),
        ),
        "immersion-breaking boilerplate",
    )

    catalog = assets[AUTOMOTIVE_CATALOG_FILE]
    rows = csv_rows(catalog.build(), AUTOMOTIVE_CATALOG_HEADERS)
    rows[0][4] = AUTOMOTIVE_SITES["TH-A4"]
    expect_asset_error(
        lambda: catalog.validate(csv_bytes(AUTOMOTIVE_CATALOG_HEADERS, rows)),
        "invalid Automotive catalog mapping",
    )
    short = csv_rows(catalog.build(), AUTOMOTIVE_CATALOG_HEADERS)[:-1]
    expect_asset_error(
        lambda: catalog.validate(csv_bytes(AUTOMOTIVE_CATALOG_HEADERS, short)),
        "exactly 1,500 rows",
    )
    inventory = assets[AUTOMOTIVE_INVENTORY_FILE]
    rows = csv_rows(inventory.build(), AUTOMOTIVE_INVENTORY_HEADERS)
    competitor = next(
        row for row in rows
        if row[3:5] == ["TW-A3", "A3-BAT-01"] and row[0] not in {"FIX-0007", "FIX-0008"}
    )
    competitor[2] = GUARDED_HV
    competitor[6] = "3"
    competitor[8] = "true"
    expect_asset_error(
        lambda: inventory.validate(csv_bytes(AUTOMOTIVE_INVENTORY_HEADERS, rows)),
        "only FIX-0007 positive and FIX-0008 zero-stock guarded HV tooling",
    )


def self_test_handbooks(bu: str) -> None:
    handbook = next(
        asset
        for asset in BUILDERS[bu]()
        if asset.path.name == "Employee-Leave-and-Benefits-Guide.pdf"
        and asset.path.parent.name == "en"
    )
    valid = handbook.build()
    pages = pdf_page_count(valid)
    require(MIN_HANDBOOK_PAGES <= pages <= MAX_HANDBOOK_PAGES, "handbook self-test fixture has invalid pages")
    expect_asset_error(
        lambda: handbook.validate(with_blank_pdf_page(valid)),
        f"blank PDF page {pages + 1}",
    )
    expect_asset_error(
        lambda: handbook.validate(with_removed_pdf_page(valid)),
        "unexpected PDF page count",
    )
    expect_asset_error(
        lambda: handbook.validate(
            with_duplicated_pdf_pages(
                valid,
                MAX_HANDBOOK_PAGES + 1 - pages,
            )
        ),
        "unexpected PDF page count",
    )
    if bu != "retail":
        return

    regular, bold = pdf_fonts("en")
    document = retail_handbook_document("en")
    tainted_page = replace(
        document.pages[0],
        blocks=(*document.pages[0].blocks, Paragraph("For training only.")),
    )
    tainted = replace(document, pages=(tainted_page, *document.pages[1:]))
    expect_asset_error(
        lambda: build_handbook_pdf(
            tainted,
            regular,
            bold,
            fixed_time=FIXED_TIME.replace(tzinfo=UTC),
            validate_text=require_clean_generated_text,
            require=require,
        ),
        "immersion-breaking boilerplate",
    )


def self_test(bu: str) -> None:
    self_test_handbooks(bu)
    if bu == "automotive":
        self_test_automotive()
        return
    pdf_cases = (
        (build_policy("en"), policy_lines("en"))
        if bu == "retail"
        else (
            build_electronics_pdf("playbook", "en"),
            electronics_pdf_lines("playbook", "en"),
        )
    )
    original, expected_pages = pdf_cases
    expect_asset_error(
        lambda: validate_pdf(with_blank_pdf_page(original), expected_pages),
        f"blank PDF page {len(expected_pages) + 1}",
    )

    headings = ("Scope", "Escalation")
    first, second = ("Scope", "Business rules and source ownership."), ("Escalation", "Contact the store manager.")
    validate_docx_sections(build_docx((first, second)), headings)
    expect_asset_error(
        lambda: validate_docx_sections(
            with_docx_header(build_docx((first, second)), "For training only"),
            headings,
        ),
        "immersion-breaking boilerplate",
    )
    expect_asset_error(lambda: validate_docx_sections(build_docx((second, first)), headings), "heading order")
    expect_asset_error(lambda: validate_docx_sections(build_docx((first, ("Escalation", ""))), headings),
                       "empty section(s): Escalation")
    if bu == "electronics":
        for expected_sections in (
            electronics_docx_sections("guide", "en"),
            electronics_docx_sections("faq", "en"),
        ):
            valid = build_docx(expected_sections, author=ELECTRONICS_BU_NAME)
            validate_electronics_docx(valid, expected_sections)
            expect_asset_error(
                lambda sections=expected_sections: validate_electronics_docx(
                    build_docx((sections[1], sections[0], *sections[2:]), author=ELECTRONICS_BU_NAME),
                    sections,
                ),
                "ordered sections/body mismatch",
            )
            emptied = list(expected_sections)
            final_heading, _ = emptied[-1]
            emptied[-1] = (final_heading, "")
            expect_asset_error(
                lambda sections=tuple(emptied), expected=expected_sections: validate_electronics_docx(
                    build_docx(sections, author=ELECTRONICS_BU_NAME),
                    expected,
                ),
                "ordered sections/body mismatch",
            )
        catalog = build_electronics_catalog("en")
        rows = csv_rows(catalog, ELECTRONICS_CATALOG_HEADERS)[:-1]
        expect_asset_error(
            lambda: validate_electronics_catalog(csv_bytes(ELECTRONICS_CATALOG_HEADERS, rows), "en"),
            "exactly 1,500 rows",
        )
        inventory = build_electronics_inventory("en")
        rows = csv_rows(inventory, ELECTRONICS_INVENTORY_HEADERS)
        competitor = next(
            row for row in rows
            if row[3:5] == ["TW-N1", "N1-SMT-01"] and row[0] != "FIX-0002"
        )
        competitor[2] = next(row[2] for row in rows if row[0] == "FIX-0002")
        competitor[6] = "2"
        expect_asset_error(
            lambda: validate_electronics_inventory(csv_bytes(ELECTRONICS_INVENTORY_HEADERS, rows), "en"),
            "sole positive ESD grounding kit",
        )
        expect_asset_error(
            lambda: validate_electronics_tracker(
                with_mismatched_electronics_tracker_sku(build_electronics_tracker("en")),
            ),
            "CatalogSKU must belong to its exact PlantLineCode",
        )
    elif bu == "retail":
        banned = "Training report only."
        expect_asset_error(
            lambda: csv_bytes(("Value",), ((banned,),)),
            "immersion-breaking boilerplate",
        )
        bad_skill = zip_bytes((
            ("SKILL.md", f"{retail_skill('en')}\n\n{banned}\n".encode("utf-8")),
        ))
        expect_asset_error(
            lambda: validate_skill_zip(bad_skill, SKILL_NAME),
            "immersion-breaking boilerplate",
        )
        expect_asset_error(
            lambda: build_docx((("Scope", banned),)),
            "immersion-breaking boilerplate",
        )
        expect_asset_error(
            lambda: validate_tracker(
                with_xlsx_string(build_tracker("en"), "StoreIssues", "G2", banned),
                "en",
            ),
            "immersion-breaking boilerplate",
        )
        expect_asset_error(
            lambda: build_sectioned_pdf(
                "en", "Operations guide", "Source-controlled policy",
                (("Scope", (banned,)),), author="Tailwind Traders",
            ),
            "immersion-breaking boilerplate",
        )
        tainted_expected = (
            (*expected_pages[0], banned),
            *expected_pages[1:],
        )
        expect_asset_error(
            lambda: validate_pdf(original, tainted_expected),
            "immersion-breaking boilerplate",
        )
        catalog = build_catalog("en")
        rows = csv_rows(catalog, CATALOG_HEADERS, allow_blank_columns=(8,))
        rows[0][7] = "false"
        expect_asset_error(
            lambda: validate_catalog(
                csv_bytes(CATALOG_HEADERS, rows), "en",
            ),
            "invalid Retail price, stock, or Mega Sale eligibility",
        )
        rows = csv_rows(catalog, CATALOG_HEADERS, allow_blank_columns=(8,))
        rows[0][5] = "10"
        expect_asset_error(
            lambda: validate_catalog(csv_bytes(CATALOG_HEADERS, rows), "en"),
            "eligible Retail row",
        )
        rows = csv_rows(catalog, CATALOG_HEADERS, allow_blank_columns=(8,))
        excluded_index = next(
            index for index, row in enumerate(rows) if row[7] == "false"
        )
        rows[excluded_index][4] = "Excluded"
        expect_asset_error(
            lambda: validate_catalog(csv_bytes(CATALOG_HEADERS, rows), "en"),
            "invalid Retail price, stock, or Mega Sale eligibility",
        )
        inventory = build_inventory("en")
        rows = csv_rows(inventory, INVENTORY_HEADERS)
        rows[1][4] = "1"
        expect_asset_error(
            lambda: validate_inventory(csv_bytes(INVENTORY_HEADERS, rows), "en"),
            "Retail anchor semantics or EquipmentType mapping changed",
        )
        rows = csv_rows(inventory, INVENTORY_HEADERS)
        rows[0][2] = RETAIL_EQUIPMENT_TYPES[1][0]
        expect_asset_error(
            lambda: validate_inventory(csv_bytes(INVENTORY_HEADERS, rows), "en"),
            "Retail anchor semantics or EquipmentType mapping changed",
        )
        rows = csv_rows(inventory, INVENTORY_HEADERS)
        demo_rows = [row for row in rows if row[0] in {"EQ-0019", "EQ-0030"}]
        require(
            len(demo_rows) == 2 and demo_rows[0][1:3] == demo_rows[1][1:3],
            "Retail self-test expects EQ-0019 and EQ-0030 to share one model variant",
        )
        demo_rows[1][5] = "false" if demo_rows[1][5] == "true" else "true"
        expect_asset_error(
            lambda: validate_inventory(csv_bytes(INVENTORY_HEADERS, rows), "en"),
            "same Retail EquipmentType and model/variant must always use one ManagerApprovalRequired value",
        )
        rows = csv_rows(inventory, INVENTORY_HEADERS)
        removed_type = RETAIL_EQUIPMENT_TYPES[-1][0]
        replacement_type = RETAIL_EQUIPMENT_TYPES[-2][0]
        for row in rows:
            if row[2] == removed_type:
                row[2] = replacement_type
        expect_asset_error(
            lambda: validate_inventory(csv_bytes(INVENTORY_HEADERS, rows), "en"),
            "exactly the 20 authorized EquipmentType values",
        )


def compare(reference: dict[str, bytes], other: dict[str, bytes], label: str) -> None:
    require(reference.keys() == other.keys(), f"{label}: generated file list differs")
    drift = [
        f"{path}: expected {sha256(reference[path])}, found {sha256(other[path])}"
        for path in sorted(reference) if reference[path] != other[path]
    ]
    require(not drift, f"{label}: generated byte drift\n" + "\n".join(drift))


def verify(bu: str) -> int:
    # Isolate reportlab's font cache and exercise different hash seeds on each run.
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".pl7008-verify-") as folder:
        scratch = Path(folder)
        results = []
        inherited = (("1", "False", "0"), ("2", "True", "1"))
        for seed, openpyxl_lxml, reportlab_a85 in inherited:
            target = scratch / seed
            worker = (
                "import sys; from pathlib import Path; "
                "from generate_pl7008_assets import check_runtime, generate; "
                "check_runtime(); generate(Path(sys.argv[1]), sys.argv[2])"
            )
            subprocess.run(
                [sys.executable, "-B", "-c", worker, str(target), bu],
                cwd=ROOT / "scripts",
                env={
                    **os.environ,
                    "PYTHONHASHSEED": seed,
                    "OPENPYXL_LXML": openpyxl_lxml,
                    "RL_useA85": reportlab_a85,
                },
                check=True,
            )
            results.append(validate_assets(target, bu))
        first, second = results
        compare(first, second, "independent generations")
        self_test(bu)
        compare(first, validate_assets(ROOT, bu), "repository assets")
    return len(first)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bu", choices=(*BU_DIRECTORIES, "all"), default="retail")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare two clean runs and the repository assets")
    mode.add_argument("--check-structure", action="store_true", help="validate existing generated assets without regenerating")
    args = parser.parse_args()
    scopes = IMPLEMENTED_BUS if args.bu == "all" else (args.bu,)
    try:
        missing = [bu for bu in scopes if bu not in BUILDERS]
        require(not missing, f"not implemented: {', '.join(missing)}")
        check_runtime()
        for bu in scopes:
            if args.verify:
                count = verify(bu)
                catalog_check = "; invalid catalog pairings rejected" if bu == "automotive" else ""
                print(f"PASS: {bu} - {count} assets byte-identical across two clean runs and repository; "
                      "OPENPYXL_LXML/RL_useA85 variations normalized; "
                      f"blank PDF and wrong-order/empty-section DOCX rejected{catalog_check}")
            elif args.check_structure:
                count = len(validate_assets(ROOT, bu))
                print(f"PASS: {bu} - {count} generated assets passed structure checks")
            else:
                count = generate(ROOT, bu)
                print(f"PASS: {bu} - generated and validated {count} assets")
    except (*ASSET_FAILURES, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
