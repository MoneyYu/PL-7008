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
"""Generate or verify the fictional PL-7008 lab downloads from pinned inputs."""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from collections.abc import Callable, Iterable, Sequence
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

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
SKILL_NAME = "store-equipment-recommendation"
CATALOG_SLUG = "standard-03-manage-knowledge"
TRACKER_SLUG = "standard-04-workflow-tools"
EQUIPMENT_SLUG = "copilot-02-knowledge-tools-skills"
CATALOG_FILE = "Mega-Sale-Product-Catalog.csv"
TRACKER_FILE = "Store-Issues-Tracker.xlsx"
POLICY_FILE = "Store-Equipment-Policy.pdf"
INVENTORY_FILE = "Store-Equipment-Inventory.csv"
SKILL_FILE = f"{SKILL_NAME}-skill.zip"
CATALOG_HEADERS = ("SKU", "ProductName", "Category", "UnitsInStock", "MegaSaleEligible")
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
    "PlantLineCode", "PlantCode", "Site", "LineCode", "ProductCategory",
    "ShiftModel", "PeakReadiness", "OwnerTeam",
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
    "PlantLineCode", "PlantCode", "Site", "LineCode", "ProgramCategory", "ShiftModel",
    "LaunchReadiness", "OwnerTeam",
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
AUTOMOTIVE_OWNER_EMAIL = "automotive-ops@example.invalid"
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
    "TW-A1": {"A1-STAMP-01", "A1-STAMP-02"},
    "TW-A2": {"A2-FINAL-01", "A2-ADAS-01"},
    "TW-A3": {"A3-BAT-01", "A3-BAT-02", "A3-DRIV-01"},
    "TH-A4": {"A4-BAT-01", "A4-SUB-01"},
}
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
EQUIPMENT = (
    ("EQ-001", ("Adjustable Display Stand", "可調式陳列架", "可调式陈列架"), DISPLAY, "S101", 3, False,
     ("Adjust the shelf to support seated reach.", "可調整層架高度，方便坐姿取用。", "可调节层架高度，方便坐姿取用。")),
    ("EQ-002", SCANNER, CHECKOUT, "S101", 0, False, SCAN_NOTE),
    ("EQ-003", ACCESSIBLE_STAND, CHECKOUT, "S101", 2, True, ACCESSIBLE_NOTE),
    ("EQ-004", SCANNER, CHECKOUT, "S102", 4, False, SCAN_NOTE),
    ("EQ-005", ("Countertop Display Stand", "桌上型陳列架", "台式陈列架"), DISPLAY, "S102", 6, False,
     ("Use only where the counter already supports seated reach.", "僅適用於已有坐姿取用空間的櫃檯。", "仅适用于已有坐姿取用空间的柜台。")),
    ("EQ-006", ACCESSIBLE_STAND, CHECKOUT, "S103", 0, True, ACCESSIBLE_NOTE),
    ("EQ-007", ("Portable Card Reader", "行動刷卡機", "便携式读卡器"), CHECKOUT, "S103", 2, True,
     ("Bring the reader within the shopper's reach.", "將刷卡機移到顧客可觸及的位置。", "将读卡器移至顾客可触及的位置。")),
    ("EQ-008", ("Lighted Display Stand", "附照明陳列架", "带照明陈列架"), DISPLAY, "S101", 1, True,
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
        "Tailwind Traders Retail | Mega Sale Week | Fictional training data",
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
        "Tailwind Traders 零售事業部｜Mega Sale Week｜虛構訓練資料",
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
        "Tailwind Traders 零售事业部｜Mega Sale Week｜虚构培训数据",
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
        "Recommend a portable barcode scanner or display stand using the store equipment policy and location inventory.",
        """# Store equipment recommendation

Required inputs: Store/Location, equipment need, work or display scenario, accessibility needs, and approval constraints. Ask only for missing information.

1. Consult the store equipment policy knowledge first. Identify the approved use, accessibility requirements, and manager approval constraints.
2. Then call `Get store equipment inventory`. Keep only rows matching the requested Location, with UnitsAvailable > 0, that meet the policy and approval constraints.
3. Recommend only a supported option. Cite the policy section and EquipmentID, explain the rationale, and state any required approval before use.
4. If there is no compatible option or the evidence conflicts, explain the limitation and escalate to the store manager when needed. Do not place orders, reserve equipment, or promise a transfer.
""",
    ),
    "zh-tw": (
        "依門市設備政策及指定地點庫存，推薦行動條碼掃描器或陳列架。",
        """# 門市設備推薦

必要輸入：門市／地點（Store/Location）、設備需求、作業或陳列情境、無障礙需求及核准限制。只詢問缺少的資訊。

1. 先查閱門市設備政策知識來源，確認核准用途、無障礙需求及門市主管的核准限制。
2. 再呼叫 `Get store equipment inventory`，只保留 Location 相符、UnitsAvailable > 0，且符合政策與核准限制的紀錄。
3. 只推薦有依據的選項。引用政策章節及 EquipmentID，說明推薦理由，並註明使用前須取得的核准。
4. 若無相容選項或來源資訊有衝突，說明限制，必要時通報門市主管。不得下單、預留設備或承諾調撥。
""",
    ),
    "zh-cn": (
        "根据门店设备政策和指定地点库存，推荐便携式条码扫描仪或陈列架。",
        """# 门店设备推荐

必需输入：门店／地点（Store/Location）、设备需求、工作或陈列场景、无障碍需求和审批限制。仅询问缺少的信息。

1. 先查阅门店设备政策知识源，确认获批用途、无障碍要求和门店经理的审批限制。
2. 再调用 `Get store equipment inventory`，仅保留 Location 匹配、UnitsAvailable > 0，并符合政策和审批限制的记录。
3. 仅推荐有依据的选项。引用政策章节和 EquipmentID，说明推荐理由，并注明使用前需要获得的审批。
4. 如果没有兼容选项或来源存在冲突，说明限制，必要时上报门店经理。不得下单、预留设备或承诺调拨。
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
        "Tailwind Traders Electronics Manufacturing BU | Fictional plant and shift policy",
        (
            ("1. Scope and source", (
                "Applies at TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D for Day and Night shifts.",
                "Use this guide only for fictional training; real employment decisions require HR.",
            )),
            ("2. Production Line vs Office/R&D", (
                "Production Line leave depends on staffing, line handoff, and trained relief coverage.",
                "Office/R&D uses business coverage rules and is not automatically line-restricted.",
                "A Night Shift is identified by its shift-start date; do not move an Oct 21 start to Oct 22.",
            )),
            ("3. Marriage leave", (
                "Section 3 grants 5 paid days of marriage leave, taken within 3 months of registration, after approval.",
                "Cite this section when checking a marriage-leave question in the training agent.",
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
                "Never place real employee, medical, payroll, or access-control data in training files.",
                "Safety or medical emergencies use the emergency path; never delay urgent care.",
            )),
        ),
    ),
    "zh-tw": (
        "員工休假與福利指南",
        "Tailwind Traders Electronics Manufacturing BU｜虛構廠區與班別政策",
        (
            ("1. 適用範圍與來源", (
                "適用於 TW-N1、TW-C2、TW-S3、MY-P4、HQ 與 R&D 的 Day/Night 班。",
                "本指南僅供虛構訓練使用；實際員工決策仍須由 HR 處理。",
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
        "Tailwind Traders Electronics Manufacturing BU｜虚构工厂与班次政策",
        (
            ("1. 适用范围与来源", (
                "适用于 TW-N1、TW-C2、TW-S3、MY-P4、HQ 与 R&D 的 Day/Night 班。",
                "本指南仅供虚构培训使用；实际员工决策仍须由 HR 处理。",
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
        "Tailwind Traders Electronics Manufacturing BU | Peak Shipment Week | Fictional training data",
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
        "Tailwind Traders Electronics Manufacturing BU｜Peak Shipment Week｜虛構訓練資料",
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
                "必須引用資料列或政策章節，不得虛構生產證據。",
            )),
        ),
    ),
    "zh-cn": (
        "Peak Ramp 作战手册",
        "Tailwind Traders Electronics Manufacturing BU｜Peak Shipment Week｜虚构培训数据",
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
                "必须引用数据行或政策章节，不得虚构生产证据。",
            )),
        ),
    ),
}

ELECTRONICS_POLICIES = {
    "en": (
        "Fixture and ESD Policy",
        "Tailwind Traders Electronics Manufacturing BU | Approved fixture use | Fictional training data",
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
        "Tailwind Traders Electronics Manufacturing BU｜核准治具使用｜虛構訓練資料",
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
        "Tailwind Traders Electronics Manufacturing BU｜获批治具使用｜虚构培训数据",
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
         "The fictional guide grants 5 days of marriage leave after an approved request; cite section 3."),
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
         "虛構指南在核准後提供 5 天婚假；回答時引用第 3 節。"),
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
         "虚构指南在审批后提供 5 天婚假；回答时引用第 3 节。"),
        ("何时事件为 Urgent？",
         "Safety/ESD event 或 Yield drop 为 Urgent；其他列出的事件为 Standard。"),
        ("agent 可以承诺库存或预留治具吗？",
         "不可以。仅推荐有政策依据且可用的库存，并注明必要审批，不得承诺。"),
    ),
}

# Equipment ID, localized name/type/location, plant, line, stock, approvals, and notes.
ELECTRONICS_FIXTURE_INVENTORY = (
    ("FIX-001", ("BGA AOI fixture kit", "BGA AOI 治具組", "BGA AOI 治具套件"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "TW-N1", "N1-FATP-01",
     ("AOI cage A", "AOI 區 A", "AOI 区 A"), 3, True, False,
     ("Trolley transfers; seated controls are available.", "使用推車搬運；可由坐姿操作控制台。", "使用推车搬运；可坐姿操作控制台。"),
     ("Verify pin alignment and AOI interlocks.", "驗證定位 pin 及 AOI interlock。", "验证定位 pin 和 AOI interlock。")),
    ("FIX-002", ("ESD grounding test station", "ESD grounding 測試站", "ESD grounding 测试站"),
     ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"), "TW-N1", "N1-SMT-01",
     ("SMT ESD cabinet", "SMT ESD 櫃", "SMT ESD 柜"), 5, False, True,
     ("Floor controls are within normal standing reach.", "地面控制器位於一般站立可及範圍。", "地面控制器位于一般站立可及范围。"),
     ("Record daily ground impedance and wrist-strap result.", "記錄每日 ground impedance 與 wrist-strap 測試。", "记录每日 ground impedance 和 wrist-strap 测试。")),
    ("FIX-003", ("ESD-safe fixture trolley", "防 ESD 治具推車", "防 ESD 治具推车"),
     ("Fixture transport", "治具搬運", "治具搬运"), "TW-N1", "N1-FATP-01",
     ("Line-side store", "線旁儲位", "线旁储位"), 0, True, True,
     ("Requires two-person loading when payload exceeds the marking.", "超過載重標示時須兩人裝載。", "超过载重标示时须两人装载。"),
     ("Keep the brake locked and aisle clear.", "必須鎖定煞車並保持走道暢通。", "必须锁定刹车并保持通道畅通。")),
    ("FIX-004", ("5G connector AOI fixture", "5G connector AOI 治具", "5G connector AOI 治具"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "TW-C2", "C2-AOI-01",
     ("AOI cage B", "AOI 區 B", "AOI 区 B"), 2, True, False,
     ("Adjustable stand supports seated inspection.", "可調整架台支援坐姿檢測。", "可调支架支持坐姿检测。"),
     ("Verify connector support pads before run.", "投產前驗證 connector support pads。", "投产前验证 connector support pads。")),
    ("FIX-005", ("ESD wrist-strap cart", "ESD wrist-strap 推車", "ESD wrist-strap 推车"),
     ("ESD control gear", "ESD 控制設備", "ESD 控制设备"), "TW-C2", "C2-SMT-01",
     ("SMT entrance", "SMT 入口", "SMT 入口"), 6, False, True,
     ("Cart height supports standing and seated checks.", "推車高度支援站姿及坐姿檢查。", "推车高度支持站姿和坐姿检查。"),
     ("Replace failed straps; do not bypass the monitor.", "更換失敗 strap；不得繞過 monitor。", "更换失效 strap；不得绕过 monitor。")),
    ("FIX-006", ("ESD field monitor", "ESD field monitor", "ESD field monitor"),
     ("ESD monitoring", "ESD 監測", "ESD 监测"), "TW-C2", "C2-AOI-01",
     ("AOI control point", "AOI 控制點", "AOI 控制点"), 1, False, True,
     ("Display faces the normal operator position.", "顯示器面向一般操作位置。", "显示器面向常规操作位置。"),
     ("Calibrate before the first Peak Ramp shift.", "Peak Ramp 首班前完成校正。", "Peak Ramp 首班前完成校准。")),
    ("FIX-007", ("Power-module inspection fixture", "電源模組檢測治具", "电源模块检测治具"),
     ("Inspection fixture", "檢測治具", "检测治具"), "TW-S3", "S3-PWR-01",
     ("Power test bay", "Power 測試區", "Power 测试区"), 4, True, True,
     ("Lift-assist is required above the marked weight.", "超過標示重量須使用 lift-assist。", "超过标示重量须使用 lift-assist。"),
     ("Confirm guarded contacts and rated isolation.", "確認防護接點與額定 isolation。", "确认防护触点和额定 isolation。")),
    ("FIX-008", ("Grounding verification kit", "Grounding 驗證套件", "Grounding 验证套件"),
     ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"), "TW-S3", "S3-FATP-01",
     ("FATP service cabinet", "FATP 服務櫃", "FATP 服务柜"), 0, False, True,
     ("Handles and leads are arranged at waist height.", "把手及 lead 置於腰高位置。", "把手和 lead 置于腰高位置。"),
     ("Use only with the calibrated meter and approved leads.", "僅可搭配校正 meter 及核准 leads。", "仅可搭配校准 meter 和获批 leads。")),
    ("FIX-009", ("Rework-zone wrist-strap tester", "維修區 wrist-strap tester", "返修区 wrist-strap tester"),
     ("ESD control gear", "ESD 控制設備", "ESD 控制设备"), "TW-S3", "S3-FATP-01",
     ("Rework bay", "維修區", "返修区"), 3, False, True,
     ("Tester remains reachable from a seated bench.", "坐於工作台即可觸及測試器。", "坐在工作台即可触达测试器。"),
     ("Reject the shift setup if the daily test fails.", "每日測試失敗時不得完成班別 setup。", "每日测试失败时不得完成班次 setup。")),
    ("FIX-010", ("IoT board AOI fixture", "IoT board AOI 治具", "IoT board AOI 治具"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "MY-P4", "P4-FATP-01",
     ("AOI cage C", "AOI 區 C", "AOI 区 C"), 5, True, False,
     ("Side access is available without stepping into the guarded zone.", "可從側邊取用，不必進入護欄區。", "可从侧面取用，无需进入防护区。"),
     ("Match the current IoT board revision.", "必須符合目前 IoT board revision。", "必须匹配当前 IoT board revision。")),
    ("FIX-011", ("Portable ESD grounding kit", "行動 ESD grounding 套件", "便携 ESD grounding 套件"),
     ("ESD grounding kit", "ESD grounding 套件", "ESD grounding 套件"), "MY-P4", "P4-SMT-01",
     ("SMT mobile cabinet", "SMT 行動櫃", "SMT 移动柜"), 2, True, True,
     ("Compact case can be carried at waist level with assistance.", "小型箱可在協助下以腰高搬運。", "小型箱可在协助下按腰高搬运。"),
     ("Inspect every lead and verify local earth point.", "檢查每條 lead 並驗證 local earth point。", "检查每条 lead 并验证 local earth point。")),
    ("FIX-012", ("AOI quick-change plate", "AOI quick-change plate", "AOI quick-change plate"),
     ("AOI fixture", "AOI 治具", "AOI 治具"), "MY-P4", "P4-FATP-01",
     ("AOI staging rack", "AOI 暫存架", "AOI 暂存架"), 8, True, False,
     ("Use the pull handle; do not lift from an extended reach.", "使用拉把；不得以伸展姿勢抬起。", "使用拉手；不得以伸展姿势抬起。"),
     ("Lock plate before movement and verify first-piece output.", "移動前鎖住 plate 並驗證 first-piece output。", "移动前锁住 plate 并验证 first-piece output。")),
)

ELECTRONICS_INCIDENTS = (
    ("MFG-1012-080000", "2026-10-12 08:00:00", "TW-N1-L1-SRV", "Safety/ESD event", "EL-001",
     "Urgent",
     ("Wrist-strap monitor failed at changeover; line stopped for verified replacement.",
      "Changeover 時 wrist-strap monitor 失效；已停線並等待驗證替換。",
      "Changeover 时 wrist-strap monitor 失效；已停线并等待验证替换。"),
     "In progress"),
    ("MFG-1012-101500", "2026-10-12 10:15:00", "TW-C2-L2-NET", "AOI false reject", "EL-009",
     "Standard",
     ("AOI false-reject rate increased after the recipe update; first-piece review is requested.",
      "Recipe 更新後 AOI false-reject 率上升；已要求 first-piece review。",
      "Recipe 更新后 AOI false-reject 率上升；已要求 first-piece review。"),
     "Open"),
    ("MFG-1013-063000", "2026-10-13 06:30:00", "TW-S3-L3-PWR", "Yield drop", "EL-013",
     "Urgent",
     ("First-pass yield crossed the stop threshold; contain work in process for analysis.",
      "First-pass yield 低於停線門檻；在製品已隔離待分析。",
      "First-pass yield 低于停线阈值；在制品已隔离待分析。"),
     "Open"),
    ("MFG-1013-190000", "2026-10-13 19:00:00", "MY-P4-L4-AUT", "Material shortage", "EL-021",
     "Standard",
     ("Connector quantity is below the next two shifts; do not promise the shipment date.",
      "Connector 數量不足支援下兩班；不得承諾出貨日期。",
      "Connector 数量不足以支持下两个班次；不得承诺出货日期。"),
     "In progress"),
    ("MFG-1014-041500", "2026-10-14 04:15:00", "TW-N1-L5-EDG", "Line stop", "EL-005",
     "Standard",
     ("AOI station paused for a verified calibration file before the next training release check.",
      "AOI station 在下一次 training release check 前已暫停，等待已驗證 calibration file。",
      "AOI station 在下一次 training release check 前已暂停，等待已验证 calibration file。"),
     "Resolved"),
    ("MFG-1014-150000", "2026-10-14 15:00:00", "MY-P4-L1-SRV", "Other", "EL-019",
     "Standard",
     ("Customer-specific lot label is missing from the training handoff; owner review is requested.",
      "Training handoff 缺少 customer-specific lot label；已要求 owner review。",
      "Training handoff 缺少 customer-specific lot label；已要求 owner review。"),
     "Open"),
)

ELECTRONICS_SKILL_CONTENT = {
    "en": (
        "Recommend an approved plant fixture or ESD option using the fixture policy and plant inventory.",
        """# Fixture recommendation

Required inputs: Plant/Line, fixture or ESD need, product/line scenario, safety requirements, and accessibility requirements. Ask only for missing information.

1. Read `Fixture-and-ESD-Policy.pdf` first. Identify the approved EquipmentType, compatibility, ESD, safety, and accessibility rules before considering inventory.
2. Call `Get plant fixture inventory`. Match the requested PlantCode and LineCode where one is provided, and keep only rows with UnitsAvailable > 0.
3. Apply QualityApprovalRequired and SafetyApprovalRequired. If an approval is pending, report it as a condition; never treat it as granted.
4. Recommend only an option supported by the policy and inventory. Cite the EquipmentID and the policy section, and explain the product/line fit.
5. If no compatible option exists or the evidence conflicts, explain the limitation and request only the missing fact. Do not order, reserve, substitute another plant, or promise availability.
""",
    ),
    "zh-tw": (
        "依照治具政策與廠區庫存，推薦已核准的治具或 ESD 選項。",
        """# 治具推薦

必要輸入：Plant/Line、治具或 ESD 需求、產品／產線情境、安全需求及無障礙需求。只詢問缺少的資訊。

1. 先閱讀 `Fixture-and-ESD-Policy.pdf`。在查看庫存前，確認核准的 EquipmentType、相容性、ESD、安全及無障礙規則。
2. 呼叫 `Get plant fixture inventory`。比對指定的 PlantCode 與提供的 LineCode，只保留 UnitsAvailable > 0 的資料列。
3. 套用 QualityApprovalRequired 與 SafetyApprovalRequired。若核准尚待完成，列為條件，不得視為已核准。
4. 只推薦有政策與庫存依據的選項。引用 EquipmentID 及政策章節，並說明產品／產線相符原因。
5. 若沒有相容選項或證據衝突，說明限制並只詢問缺少的事實。不得下單、預留、改用其他廠區或承諾有貨。
""",
    ),
    "zh-cn": (
        "依照治具政策与工厂库存，推荐获批的治具或 ESD 选项。",
        """# 治具推荐

必需输入：Plant/Line、治具或 ESD 需求、产品／产线场景、安全需求和无障碍需求。仅询问缺少的信息。

1. 先阅读 `Fixture-and-ESD-Policy.pdf`。在查看库存前，确认获批的 EquipmentType、兼容性、ESD、安全和无障碍规则。
2. 调用 `Get plant fixture inventory`。匹配指定的 PlantCode 与提供的 LineCode，仅保留 UnitsAvailable > 0 的数据行。
3. 应用 QualityApprovalRequired 与 SafetyApprovalRequired。若审批尚未完成，列为条件，不得视为已获批。
4. 仅推荐有政策与库存依据的选项。引用 EquipmentID 和政策章节，并说明产品／产线匹配原因。
5. 若没有兼容选项或证据冲突，说明限制并仅询问缺少的事实。不得下单、预留、改用其他工厂或承诺有货。
""",
    ),
}


AUTOMOTIVE_LEAVE_GUIDES = {
    "en": (
        "Employee Leave and Benefits Guide",
        f"{AUTOMOTIVE_BU_NAME} | Fictional training policy",
        (
            ("1. Scope", (
                "Applies to Shop Floor and HQ / Vehicle Engineering roles at all four plants and HQ.",
                "This guide is fictional; actual employee decisions remain with HR.",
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
                "A lab pre-check is not approval. Use fictional roles and dates only; do not record medical details.",
            )),
        ),
    ),
    "zh-tw": (
        "員工休假與福利指南",
        f"{AUTOMOTIVE_BU_NAME}｜虛構訓練政策",
        (
            ("1. 適用範圍", (
                "適用於四座廠區與總部的 Shop Floor 及 HQ / Vehicle Engineering 角色。",
                "本指南為虛構情境；實際員工決策仍由 HR 處理。",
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
                "Lab 預檢不等於核准。僅使用虛構角色與日期，不記錄醫療細節。",
            )),
        ),
    ),
    "zh-cn": (
        "员工休假与福利指南",
        f"{AUTOMOTIVE_BU_NAME}｜虚构培训政策",
        (
            ("1. 适用范围", (
                "适用于四家工厂与总部的 Shop Floor 及 HQ / Vehicle Engineering 角色。",
                "本指南为虚构场景；实际员工决策仍由 HR 处理。",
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
                "实验预检不等于审批。仅使用虚构角色和日期，不记录医疗细节。",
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
        f"{AUTOMOTIVE_BU_NAME} | Model Launch Ramp Week | Fictional training data",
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
                "Record PlantStationCode, VehicleProgram/build revision, affected lot or training vehicle ID,",
                "released operation sheet, torque tool/result records, ReportID, owner and hold status.",
                "Carry unresolved holds into Day/Night handoff. Cite verified records; do not invent evidence.",
            )),
        ),
    ),
    "zh-tw": (
        "Launch Ramp 作戰手冊",
        f"{AUTOMOTIVE_BU_NAME}｜Model Launch Ramp Week｜虛構訓練資料",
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
                "記錄 PlantStationCode、VehicleProgram/build revision、受影響批次或訓練車輛 ID、",
                "已 release 作業單、扭力工具與結果紀錄、ReportID、負責人及 hold 狀態。",
                "Day/Night 交接須保留未解除的 hold；引用已驗證紀錄，不得虛構證據。",
            )),
        ),
    ),
    "zh-cn": (
        "Launch Ramp 作战手册",
        f"{AUTOMOTIVE_BU_NAME}｜Model Launch Ramp Week｜虚构培训数据",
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
                "记录 PlantStationCode、VehicleProgram/build revision、受影响批次或培训车辆 ID、",
                "已 release 作业单、扭矩工具与结果记录、ReportID、负责人和 hold 状态。",
                "Day/Night 交接须保留未解除的 hold；引用已验证记录，不得虚构证据。",
            )),
        ),
    ),
}

AUTOMOTIVE_POLICIES = {
    "en": (
        "Tooling and HV Safety Policy",
        f"{AUTOMOTIVE_BU_NAME} | Approved tooling | Fictional training data",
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
        f"{AUTOMOTIVE_BU_NAME}｜核准工裝｜虛構訓練資料",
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
        f"{AUTOMOTIVE_BU_NAME}｜获批工装｜虚构培训数据",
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
         "Fictional Day/Night Shop Floor guide for TW-A1, TW-A2, TW-A3 and TH-A4, coordinated with HQ / Vehicle Engineering."),
        ("2. Pilot-line freeze and changeover",
         "Mar 12-14 is the pilot-line freeze and changeover; Model Launch Ramp Week is Mar 15-21. Use only approved changes and record the outgoing and incoming build revisions."),
        ("3. Pre-shift launch gates",
         "Before the first build, confirm the released operation sheet and tooling, PPAP status, first-piece signoff, material lots, and any safety or quality hold. Readiness is not release."),
        ("4. In-shift quality and torque traceability",
         "For each affected lot or training vehicle ID, link PlantStationCode, VehicleProgram, build revision, torque tool/calibration status and results to the released operation sheet. Stop and contain if traceability is missing."),
        ("5. Day/Night handoff",
         "Use the shift-start date. Record the last verified build, unresolved holds or ReportID values, physical containment status, owner, and next checkpoint. Never claim an approval based on an agent response."),
        ("6. Safety/quality stop and release boundary",
         "Stop on an HV, brake/steering, or other unsafe condition, a failed quality check, or an unapproved change. Use site Andon and lockout/tagout rules; only qualified, authorized personnel may act. Escalate to Plant Quality, Vehicle Engineering or site HV Safety; only authorized personnel clear their gates. Do not restart, release or ship on the basis of an agent recommendation."),
    ),
    "zh-tw": (
        ("1. 目的與範圍",
         "供 TW-A1、TW-A2、TW-A3 及 TH-A4 與 HQ / Vehicle Engineering 協作的虛構 Day/Night Shop Floor 指南。"),
        ("2. 試產線凍結與換線",
         "3 月 12–14 日為試產線凍結與換線；3 月 15–21 日為 Model Launch Ramp Week。只採用核准的變更，並記錄切換前後的 build revision。"),
        ("3. 開班前 Launch gate",
         "首批投產前，確認已 release 的作業單與工裝、PPAP 狀態、首件簽核、物料批次及安全或品質 hold。Readiness 不等於放行。"),
        ("4. 班內品質與扭力追溯",
         "針對每個受影響批次或訓練車輛 ID，將 PlantStationCode、VehicleProgram、build revision、扭力工具／校正狀態及結果連結至已 release 的作業單。缺少追溯資訊時須停線並隔離。"),
        ("5. Day/Night 交接",
         "以班次開始日認定。記錄最後一次已驗證的生產、未解除的 hold 或 ReportID、實體隔離狀態、負責人及下一個查核點。不得依 agent 回覆宣稱已核准。"),
        ("6. 安全／品質停線與放行界線",
         "遇到 HV、煞車／轉向或其他不安全狀況、品質檢查未通過或未核准的變更時停線。遵照廠區 Andon 與 lockout/tagout 規範，僅合格且獲授權者可執行。轉交 Plant Quality、Vehicle Engineering 或廠區 HV Safety，由各自獲授權人員解除關卡。不得憑 agent 推薦重啟、放行或出貨。"),
    ),
    "zh-cn": (
        ("1. 目的与范围",
         "供 TW-A1、TW-A2、TW-A3 及 TH-A4 与 HQ / Vehicle Engineering 协作的虚构 Day/Night Shop Floor 指南。"),
        ("2. 试产线冻结与换线",
         "3 月 12–14 日为试产线冻结与换线；3 月 15–21 日为 Model Launch Ramp Week。仅采用已审批的变更，并记录切换前后的 build revision。"),
        ("3. 班前 Launch gate",
         "首批投产前，核对已 release 的作业单和工装、PPAP 状态、首件签核、物料批次及安全或质量 hold。Readiness 不等于放行。"),
        ("4. 班内质量与扭矩追溯",
         "针对每个受影响的批次或培训车辆 ID，将 PlantStationCode、VehicleProgram、build revision、扭矩工具／校准状态及结果关联至已 release 的作业单。缺少追溯信息时须停线并隔离。"),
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
        "Recommend compatible assembly tooling or refer HV safety needs using the policy and exact-station inventory.",
        """# Tooling recommendation

Required inputs: PlantCode and StationCode, tooling or HV safety need, VehicleProgram and build revision, released setup/operation sheet, and safety and accessibility requirements. Ask only for missing information.

1. Read `Tooling-and-HV-Safety-Policy.pdf` first. Check that the tooling and product, line, and build revision are supported by the released setup/operation sheet.
2. Call `Get plant tooling inventory`. Match both PlantCode and StationCode exactly, confirm Location, and keep only rows with UnitsAvailable > 0. Do not substitute another plant or station.
3. Check QualityApprovalRequired and SafetyApprovalRequired, as well as SafetyNotes and AccessibilityNotes. State any pending approvals as conditions; never assume approval.
4. Recommend only an option supported by both sources. Cite the EquipmentID and policy section(s), explain compatibility, and state unmet conditions. If no safe match exists or evidence conflicts, explain why and refer to Plant Quality, Vehicle Engineering, or site HV Safety as appropriate.
5. Only qualified, authorized personnel follow site HV isolation and lockout/tagout procedures. Never instruct energized work or bypass safeguards. Do not order, reserve, commission, authorize use, or promise availability or release.
""",
    ),
    "zh-tw": (
        "依政策與指定工作站庫存推薦相容的組裝工裝，或轉介 HV 安全需求。",
        """# 工裝推薦

必要輸入：PlantCode 與 StationCode、工裝或 HV 安全需求、VehicleProgram 與 build revision、已 release 的 setup/operation sheet，以及安全與無障礙需求。只詢問缺少的資訊。

1. 先閱讀 `Tooling-and-HV-Safety-Policy.pdf`。確認已 release 的 setup/operation sheet 涵蓋工裝、產品、產線與 build revision。
2. 呼叫 `Get plant tooling inventory`。完全比對 PlantCode 與 StationCode、確認 Location，且只保留 UnitsAvailable > 0 的資料列。不得改用其他廠區或工作站。
3. 確認 QualityApprovalRequired 與 SafetyApprovalRequired，並檢查 SafetyNotes 及 AccessibilityNotes。待核准項目列為條件，不得假定已核准。
4. 只推薦同時有政策與庫存依據的選項。引用 EquipmentID 及政策章節，說明相容性與未滿足的條件。若沒有安全且相符的選項，或證據衝突，說明原因並依情況交由 Plant Quality、Vehicle Engineering 或廠區 HV Safety 處理。
5. 僅合格且獲授權人員可依廠區 HV 隔離及 lockout/tagout 規範作業。不得提供帶電作業指示或繞過防護。不得下單、預留、啟用、授權使用，亦不得承諾有貨或放行。
""",
    ),
    "zh-cn": (
        "按政策及指定工位的库存推荐兼容的装配工装，或转交 HV 安全需求。",
        """# 工装推荐

必需输入：PlantCode 和 StationCode、工装或 HV 安全需求、VehicleProgram 和 build revision、已 release 的 setup/operation sheet，以及安全和无障碍需求。仅询问缺少的信息。

1. 先阅读 `Tooling-and-HV-Safety-Policy.pdf`。确认已 release 的 setup/operation sheet 覆盖工装、产品、产线及 build revision。
2. 调用 `Get plant tooling inventory`。完全匹配 PlantCode 和 StationCode、确认 Location，并且仅保留 UnitsAvailable > 0 的数据行。不得改用其他工厂或工位。
3. 确认 QualityApprovalRequired 和 SafetyApprovalRequired，并检查 SafetyNotes 及 AccessibilityNotes。将待审批项列为条件，不得假定已获批。
4. 仅推荐同时有政策和库存依据的选项。引用 EquipmentID 和政策章节，说明兼容性及未满足的条件。如果没有安全且匹配的选项，或证据冲突，说明原因并按情况转给 Plant Quality、Vehicle Engineering 或工厂 HV Safety。
5. 仅合格且获授权的人员可按工厂 HV 隔离和 lockout/tagout 规定作业。不得提供带电作业指示或绕过防护。不得下单、预留、投运、授权使用，也不得承诺有货或放行。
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
    "Site HV Safety approval and qualified-person review; no energized work in this lab.",
    "須廠區 HV Safety 核准及合格人員查核；本 Lab 不進行帶電作業。",
    "须工厂 HV Safety 审批和合格人员核查；本实验不进行带电作业。",
)
AUTOMOTIVE_TOOLING = (
    ("FIX-001", "EV-X1 Rev B Body Datum Fixture", "Body-structure alignment fixture",
     "TW-A1", "A1-STAMP-01", ("Body fixture bay", "車身治具區", "车身治具区"), 3, True, False,
     LIFT_ASSIST, ("Confirm released fixture revision.", "確認已 release 的治具版本。", "确认已 release 的治具版本。")),
    ("FIX-002", "EV-X1 Rev B Body Pin Cart", "Body-structure handling aid",
     "TW-A1", "A1-STAMP-01", ("Pin cart dock", "定位銷推車停放區", "定位销推车停放区"), 4, False, False,
     ("Waist-height storage.", "採腰高儲位。", "采用腰高库位。"),
     ("Keep the marked aisle clear.", "保持標示通道暢通。", "保持标示通道畅通。")),
    ("FIX-003", "EV-X2 Rev C Panel Transport Rack", "Panel handling aid",
     "TW-A1", "A1-STAMP-02", ("Panel staging bay", "鈑件暫放區", "钣件暂存区"), 1, False, True,
     LIFT_ASSIST, ("Confirm rack rating with site Safety.", "由廠區 Safety 確認料架額定規格。", "由工厂 Safety 确认料架额定规格。")),
    ("FIX-004", "EV-X1 Rev B Torque Data Station", "Torque traceability tooling",
     "TW-A2", "A2-FINAL-01", ("Final torque bay", "總裝扭力區", "总装扭矩区"), 3, True, False,
     SEATED_ACCESS, ("Quality must verify calibration and trace records.", "須由 Quality 驗證校正與追溯紀錄。", "须由 Quality 验证校准与追溯记录。")),
    ("FIX-005", "EV-X2 Rev C Brake Module Positioner", "Brake module assembly fixture",
     "TW-A2", "A2-FINAL-01", ("Brake module rack", "煞車模組架", "制动模块架"), 0, True, True,
     LIFT_ASSIST, ("No substitute without engineering release.", "未經工程放行不得替代。", "未经工程放行不得替换。")),
    ("FIX-006", "EV-X1 Rev B Cockpit Calibration Stand", "ADAS & cockpit fixture",
     "TW-A2", "A2-ADAS-01", ("Cockpit calibration cart", "座艙校正推車", "座舱校准推车"), 2, True, False,
     SEATED_ACCESS, ("Confirm approved calibration evidence.", "確認核准的校正證據。", "确认已审批的校准证据。")),
    ("FIX-007", "EV-X1 Rev B Guarded HV Isolation Test Set", GUARDED_HV,
     "TW-A3", "A3-BAT-01", ("Guarded pack test bay", "電池包防護測試區", "电池包防护测试区"), 2, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-008", "EV-X1 Rev B Guarded HV Isolation Backup Kit", GUARDED_HV,
     "TW-A3", "A3-BAT-01", ("Pack test backup cabinet", "電池包測試備品櫃", "电池包测试备品柜"), 0, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-009", "EV-X1 Rev B Guarded HV Isolation Bench", GUARDED_HV,
     "TW-A3", "A3-BAT-02", ("Pilot pack test bay", "電池包試產測試區", "电池包试产测试区"), 1, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-010", "EV-X1 Rev B Guarded HV Isolation Cart", GUARDED_HV,
     "TH-A4", "A4-BAT-01", ("Rayong pack test bay", "Rayong 電池包測試區", "Rayong 电池包测试区"), 2, True, True,
     SEATED_ACCESS, HV_NOTE),
    ("FIX-011", "EV-X2 Rev C Pack Cradle", "Pack handling aid",
     "TH-A4", "A4-BAT-01", ("Pack cradle rack", "電池包托架區", "电池包托架区"), 1, True, True,
     LIFT_ASSIST, ("Confirm fixture release and rated handling.", "確認治具放行及搬運額定限制。", "确认治具放行及搬运额定限制。")),
    ("FIX-012", "EV-X2 Rev C Enclosure Leak-Test Fixture", "Ingress test fixture",
     "TH-A4", "A4-SUB-01", ("Sub-assembly quality bay", "子組件品質區", "子组件质量区"), 2, True, False,
     SEATED_ACCESS, ("Refer failed checks to Plant Quality.", "檢查未通過時交由 Plant Quality。", "检查未通过时转给 Plant Quality。")),
    ("FIX-013", "EV-X1 Rev B Drive Unit Stand", "E-drive handling aid",
     "TW-A3", "A3-DRIV-01", ("E-drive staging bay", "電驅暫放區", "电驱暂存区"), 1, False, True,
     LIFT_ASSIST, ("Use only the site's released handling configuration.", "僅使用廠區已 release 的搬運配置。", "仅使用工厂已 release 的搬运配置。")),
)

AUTOMOTIVE_INCIDENTS = (
    ("2026-03-15 07:15:00", "TW-A3-BAT-01", "HV isolation fault", "EV-X1",
     ("Simulated isolation evidence failed the gate; work stopped and site HV Safety was notified.",
      "模擬隔離證據未通過關卡；已停工並通報廠區 HV Safety。",
      "模拟隔离证据未通过关卡；已停工并上报工厂 HV Safety。"),
     "In progress"),
    ("2026-03-15 09:20:00", "TH-A4-BAT-01", "Battery thermal event", "EV-X2",
     ("A simulated pack thermal alarm activated. Site emergency escalation was initiated.",
      "模擬電池包熱警報已啟動，已走廠區緊急通報流程。",
      "模拟电池包热报警已启动，已走工厂紧急上报流程。"),
     "Open"),
    ("2026-03-16 08:40:00", "TW-A2-FINAL-01", "Brake/steering safety issue", "EV-X1",
     ("Brake gate signoff is missing; the training unit is held and Andon was notified.",
      "缺少煞車關卡簽核；訓練品已暫停放行並通報 Andon。",
      "缺少制动关卡签核；培训产品已暂停放行并上报 Andon。"),
     "Open"),
    ("2026-03-16 15:10:00", "TW-A2-FINAL-01", "Torque/traceability gap", "EV-X1",
     ("Torque record cannot be linked to the training vehicle ID; affected units are on hold.",
      "扭力紀錄無法連結訓練車輛 ID；受影響品項暫停放行。",
      "扭矩记录无法关联培训车辆 ID；受影响产品暂停放行。"),
     "In progress"),
    ("2026-03-17 10:25:00", "TH-A4-SUB-01", "Water leak / ingress", "EV-X2",
     ("Ingress check failed on the practice enclosure lot; Plant Quality is reviewing containment.",
      "練習用外殼批次未通過進水檢查；Plant Quality 正檢視隔離狀態。",
      "练习用外壳批次未通过进水检查；Plant Quality 正在核查隔离状态。"),
     "In progress"),
    ("2026-03-18 07:55:00", "TW-A1-STAMP-01", "Cosmetic / trim defect", "EV-X1",
     ("A cosmetic mark was logged on a practice body panel; the training record was closed.",
      "練習用車身面板的外觀痕跡已記錄；訓練紀錄已結案。",
      "练习用车身面板的外观痕迹已记录；培训记录已关闭。"),
     "Resolved"),
    ("2026-03-19 19:35:00", "TW-A3-DRIV-01", "Other", "EV-X1",
     ("A routine training handoff note is missing; the shift owner was asked to supply it.",
      "缺少例行訓練交接備註；已請班別負責人補齊。",
      "缺少例行培训交接备注；已请班次负责人补齐。"),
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
    writer.writerow(headers)
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def csv_rows(data: bytes, headers: tuple[str, ...]) -> list[list[str]]:
    text = utf8(data)
    require(text.endswith("\n") and "\r" not in text, "CSV must use LF line endings")
    rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    require(bool(rows) and tuple(rows[0]) == headers, f"CSV headers must be {', '.join(headers)}")
    body = rows[1:]
    require(
        all(len(row) == len(headers) and all(field.strip() for field in row) for row in body),
        "CSV has a blank field or inconsistent row width",
    )
    return body


def build_catalog(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    return csv_bytes(CATALOG_HEADERS, (
        (f"MS-{number:03d}", name[lang], CATEGORIES[category][lang], stock, str(eligible).lower())
        for number, (name, category, stock, eligible) in enumerate(PRODUCTS, 1)
    ))


def validate_catalog(data: bytes) -> None:
    rows = csv_rows(data, CATALOG_HEADERS)
    require(len(rows) >= 18, "product catalog needs at least 18 products")
    require(len({row[0] for row in rows}) == len(rows), "product SKUs must be unique")
    require(len({row[1].casefold() for row in rows}) == len(rows), "product names must be distinct")
    require(
        all(re.fullmatch(r"MS-\d{3}", sku) and re.fullmatch(r"\d+", stock) and flag in {"true", "false"}
            for sku, _, _, stock, flag in rows),
        "invalid catalog SKU, stock quantity, or sale-eligibility flag",
    )
    require(
        {flag for _, _, _, stock, flag in rows if int(stock) < 20} == {"true", "false"}
        and any(int(stock) == 20 and flag == "true" for _, _, _, stock, flag in rows),
        "catalog needs eligible and excluded low-stock items, plus the 20-unit boundary",
    )


def build_inventory(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    return csv_bytes(INVENTORY_HEADERS, (
        (item_id, name[lang], kind[lang], location, units, str(approval).lower(), notes[lang])
        for item_id, name, kind, location, units, approval, notes in EQUIPMENT
    ))


def validate_inventory(data: bytes) -> None:
    rows = csv_rows(data, INVENTORY_HEADERS)
    require(len({row[0] for row in rows}) == len(rows), "equipment IDs must be unique")
    require(
        all(re.fullmatch(r"EQ-\d{3}", item_id) and re.fullmatch(r"S\d{3}", location)
            and re.fullmatch(r"\d+", units) and approval in {"true", "false"}
            for item_id, _, _, location, units, approval, _ in rows),
        "invalid equipment ID, location, quantity, or approval flag",
    )
    available = [row for row in rows if int(row[4]) > 0]
    require(
        len({row[3] for row in rows}) >= 3 and len(available) < len(rows)
        and {row[5] for row in available} == {"true", "false"},
        "equipment inventory needs multiple locations, out-of-stock items, and both approval cases",
    )


def build_electronics_catalog(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    return csv_bytes(ELECTRONICS_CATALOG_HEADERS, (
        (
            f"{plant}-{line}", plant, ELECTRONICS_SITES[plant][lang], line,
            ELECTRONICS_CATEGORIES[category][0],
            ELECTRONICS_SHIFT_MODELS[shift][lang], str(readiness).lower(),
            ELECTRONICS_OWNER_TEAMS[owner][lang],
        )
        for plant, line, category, shift, readiness, owner in ELECTRONICS_LINE_CATALOG
    ))


def validate_electronics_catalog(data: bytes) -> None:
    rows = csv_rows(data, ELECTRONICS_CATALOG_HEADERS)
    require(len(rows) == 20, "FATP line catalog needs exactly 20 rows (4 plants x 5 lines)")
    require(len({row[0] for row in rows}) == len(rows), "PlantLineCode values must be unique")
    require({row[1] for row in rows} == set(ELECTRONICS_PLANTS), "line catalog must cover all four FATP plants")
    require(
        all(
            plant_line == f"{plant}-{line}"
            and re.fullmatch(r"(TW|MY)-[A-Z]\d", plant)
            and re.fullmatch(r"L[1-5]-(SRV|NET|PWR|AUT|EDG)", line)
            and readiness in {"true", "false"}
            for plant_line, plant, site, line, category, shift, readiness, owner in rows
        ),
        "invalid PlantLineCode, plant, line, or readiness value",
    )
    locale_matches = [
        locale
        for locale in range(len(LOCALES))
        if all(
            site == ELECTRONICS_SITES[plant][locale]
            and category == ELECTRONICS_CATEGORIES[ELECTRONICS_LINE_CATEGORIES[line]][0]
            and shift in {values[locale] for values in ELECTRONICS_SHIFT_MODELS}
            and owner in {values[locale] for values in ELECTRONICS_OWNER_TEAMS}
            for _, plant, site, line, category, shift, _, owner in rows
        )
    ]
    require(len(locale_matches) == 1,
            "catalog site, line/category, shift model, or owner team localization drifted")
    require(
        all(len({line for candidate, _, _, line, *_ in rows if candidate.startswith(f"{plant}-")}) == 5
            for plant in ELECTRONICS_PLANTS),
        "each plant must have five unique line codes",
    )
    require(
        {row[6] for row in rows} == {"true", "false"},
        "catalog needs both ready and not-ready PeakReadiness cases",
    )


def build_electronics_inventory(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    return csv_bytes(ELECTRONICS_INVENTORY_HEADERS, (
        (
            item_id, name[lang], kind[lang], plant, line, location[lang], units,
            str(quality_approval).lower(), str(safety_approval).lower(),
            accessibility[lang], safety[lang],
        )
        for (
            item_id, name, kind, plant, line, location, units, quality_approval,
            safety_approval, accessibility, safety,
        ) in ELECTRONICS_FIXTURE_INVENTORY
    ))


def validate_electronics_inventory(data: bytes) -> None:
    rows = csv_rows(data, ELECTRONICS_INVENTORY_HEADERS)
    require(len(rows) >= 10, "plant fixture inventory needs at least 10 equipment rows")
    require(len({row[0] for row in rows}) == len(rows), "fixture equipment IDs must be unique")
    require({row[3] for row in rows} == set(ELECTRONICS_PLANTS), "fixture inventory must cover all four plants")
    require(
        all(
            re.fullmatch(r"FIX-\d{3}", item_id)
            and re.fullmatch(r"[A-Z0-9]+-[A-Z]+-\d{2}", line)
            and re.fullmatch(r"\d+", units)
            and quality in {"true", "false"}
            and safety in {"true", "false"}
            for item_id, _, _, _, line, _, units, quality, safety, _, _ in rows
        ),
        "invalid fixture ID, line code, quantity, or approval flag",
    )
    available = [row for row in rows if int(row[6]) > 0]
    require(
        len(available) < len(rows)
        and {row[7] for row in available} == {"true", "false"}
        and {row[8] for row in available} == {"true", "false"},
        "fixture inventory needs out-of-stock, approval, and pre-approved availability cases",
    )


def build_automotive_catalog(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    rows = []
    for plant, site in AUTOMOTIVE_SITES.items():
        for line, category in AUTOMOTIVE_LINES.items():
            ready = line in AUTOMOTIVE_READY_LINES[plant]
            rows.append((
                f"{plant}-{line}", plant, site, line, category,
                AUTOMOTIVE_SHIFT_MODELS[ready][lang], str(ready).lower(),
                f"{category} {AUTOMOTIVE_TEAM_LABELS[lang]}",
            ))
    return csv_bytes(AUTOMOTIVE_CATALOG_HEADERS, rows)


def validate_automotive_catalog(data: bytes, locale: str) -> None:
    rows = csv_rows(data, AUTOMOTIVE_CATALOG_HEADERS)
    expected = {(plant, line) for plant in AUTOMOTIVE_SITES for line in AUTOMOTIVE_LINES}
    require(len(rows) == 20 and {(row[1], row[3]) for row in rows} == expected,
            "EV program catalog needs each of the 20 plant/line combinations exactly once")
    lang = LOCALES.index(locale)
    require(
        all(
            plant_line == f"{plant}-{line}"
            and site == AUTOMOTIVE_SITES[plant]
            and category == AUTOMOTIVE_LINES[line]
            and shift in {values[lang] for values in AUTOMOTIVE_SHIFT_MODELS}
            and readiness in {"true", "false"}
            and owner == f"{category} {AUTOMOTIVE_TEAM_LABELS[lang]}"
            for plant_line, plant, site, line, category, shift, readiness, owner in rows
        ),
        "invalid PlantLineCode, exact plant/site or line/category mapping, or catalog option",
    )
    require({row[6] for row in rows} == {"true", "false"}, "catalog needs both LaunchReadiness values")


def build_automotive_inventory(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    return csv_bytes(AUTOMOTIVE_INVENTORY_HEADERS, (
        (
            item_id, name, kind, plant, station, f"{station} | {location[lang]}", units,
            str(quality).lower(), str(safety).lower(), accessibility[lang], safety_notes[lang],
        )
        for item_id, name, kind, plant, station, location, units, quality, safety, accessibility, safety_notes
        in AUTOMOTIVE_TOOLING
    ))


def validate_automotive_inventory(data: bytes) -> None:
    rows = csv_rows(data, AUTOMOTIVE_INVENTORY_HEADERS)
    require(len(rows) >= 12, "plant tooling inventory needs at least 12 equipment rows")
    require(len({row[0] for row in rows}) == len(rows), "tooling EquipmentID values must be unique")
    require({row[3] for row in rows} == set(AUTOMOTIVE_SITES), "tooling inventory must cover all four plants")
    require(
        all(
            re.fullmatch(r"FIX-[0-9]{3}", item_id)
            and any(name.startswith(f"{program} {revision} ") for program, revision in AUTOMOTIVE_BUILDS.items())
            and station in AUTOMOTIVE_STATIONS[plant] and location.startswith(f"{station} | ")
            and re.fullmatch(r"[0-9]+", units)
            and quality in {"true", "false"} and safety in {"true", "false"}
            and (kind != GUARDED_HV or safety == "true")
            for item_id, name, kind, plant, station, location, units, quality, safety, _, _ in rows
        ),
        "invalid tooling ID, build compatibility, plant/station, location, stock, or approvals",
    )
    available = [row for row in rows if int(row[6]) > 0]
    require(
        len(available) < len(rows) and {row[3] for row in available} == set(AUTOMOTIVE_SITES)
        and {row[7] for row in available} == {"true", "false"}
        and {row[8] for row in available} == {"true", "false"},
        "tooling inventory needs zero stock, positive stock at each plant, and both approval flag values",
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


def build_tracker(locale: str) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo

    lang = LOCALES.index(locale)
    book = Workbook(iso_dates=True)
    book.properties.creator = "Tailwind Traders Retail"
    book.properties.created = book.properties.modified = FIXED_TIME
    sheet = book.active
    sheet.title = "StoreIssues"
    sheet.freeze_panes = "A2"
    sheet.append(TRACKER_HEADERS)
    for report, timestamp, store, kind, product, priority, details, status in ISSUES:
        sheet.append((
            report, datetime.fromisoformat(timestamp), store, kind, PRODUCTS[product][0][lang],
            priority, details[lang], "retail-ops@example.invalid", status,
        ))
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


def validate_tracker(data: bytes) -> None:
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
        require(list(sheet.tables) == ["StoreIssuesTable"], "StoreIssuesTable must be a real Excel table")
        table = sheet.tables["StoreIssuesTable"]
        rows = list(sheet.values)
        require(
            len(rows) >= 4 and table.ref == sheet.dimensions
            and rows[0] == TRACKER_HEADERS and tuple(table.column_names) == TRACKER_HEADERS,
            "StoreIssuesTable reference, headers, or row count do not match the worksheet",
        )
        require(
            all(cell.data_type not in {"f", "e"} for row in sheet for cell in row),
            "tracker must not contain formulas or error cells",
        )
        require(
            all(isinstance(created, datetime) and all(isinstance(field, str) and field.strip()
                for field in (report, store, kind, product, priority, details, owner, status))
                and re.fullmatch(r"MS-\d{4}-\d{6}", report)
                and re.fullmatch(r"S\d{3}", store) and re.fullmatch(r"[\w.-]+@example\.invalid", owner)
                and kind in ISSUE_TYPES and priority in ISSUE_PRIORITIES and status in ISSUE_STATUSES
                for report, created, store, kind, product, priority, details, owner, status in rows[1:]),
            "invalid report row, workflow option value, store code, or non-fictional owner email",
        )
        require(
            all(
                priority == ("Urgent" if kind in {
                    "Price label error", "Discount not applied at checkout",
                } else "Standard")
                for _, _, _, kind, _, priority, _, _, _ in rows[1:]
            ),
            "price and checkout-discount issues must be Urgent; other issues must be Standard",
        )
        require(len({row[0] for row in rows[1:]}) == len(rows) - 1, "report IDs must be unique")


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
    rows = (
        (
            report, datetime.fromisoformat(timestamp), plant_line, kind, sku, priority,
            details[lang], "electronics-ops@example.invalid", status,
        )
        for report, timestamp, plant_line, kind, sku, priority, details, status in ELECTRONICS_INCIDENTS
    )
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
        require(list(sheet.tables) == ["LineIncidentsTable"], "LineIncidentsTable must be a real Excel table")
        table = sheet.tables["LineIncidentsTable"]
        rows = list(sheet.values)
        require(
            len(rows) >= 6 and table.ref == sheet.dimensions
            and rows[0] == ELECTRONICS_TRACKER_HEADERS
            and tuple(table.column_names) == ELECTRONICS_TRACKER_HEADERS,
            "LineIncidentsTable reference, headers, or row count do not match the worksheet",
        )
        require(
            all(cell.data_type not in {"f", "e"} for row in sheet for cell in row),
            "tracker must not contain formulas or error cells",
        )
        require(
            all(
                isinstance(created, datetime)
                and all(isinstance(field, str) and field.strip() for field in (
                    report, plant_line, kind, sku, priority, details, owner, status,
                ))
                and re.fullmatch(r"MFG-\d{4}-\d{6}", report)
                and re.fullmatch(r"(TW-[NCS]\d|MY-P\d)-L[1-5]-(SRV|NET|PWR|AUT|EDG)", plant_line)
                and kind in ELECTRONICS_INCIDENT_TYPES
                and re.fullmatch(r"EL-\d{3}", sku)
                and priority in ISSUE_PRIORITIES
                and re.fullmatch(r"[\w.-]+@example\.invalid", owner)
                and status in ELECTRONICS_INCIDENT_STATUSES
                for (
                    report, created, plant_line, kind, sku, priority, details, owner, status,
                ) in rows[1:]
            ),
            "invalid line incident row, workflow option, code, or non-fictional owner email",
        )
        urgent_types = {"Safety/ESD event", "Yield drop"}
        require(
            all(
                priority == ("Urgent" if kind in urgent_types else "Standard")
                for _, _, _, kind, _, priority, _, _, _ in rows[1:]
            ),
            "Priority must be Urgent iff IncidentType is Safety/ESD event or Yield drop",
        )
        require(len({row[0] for row in rows[1:]}) == len(rows) - 1, "report IDs must be unique")


def build_automotive_tracker(locale: str) -> bytes:
    lang = LOCALES.index(locale)
    rows = (
        (
            f"AUTO-{created:%m%d-%H%M%S}", created, station, defect, program,
            AUTOMOTIVE_DEFECT_PRIORITIES[defect], details[lang], AUTOMOTIVE_OWNER_EMAIL, status,
        )
        for timestamp, station, defect, program, details, status in AUTOMOTIVE_INCIDENTS
        for created in (datetime.fromisoformat(timestamp),)
    )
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
    stations = {
        f"{plant}-{station.split('-', 1)[1]}"
        for plant, codes in AUTOMOTIVE_STATIONS.items() for station in codes
    }
    with closing(book):
        require(book.sheetnames == ["PlantQualityIssues"], "workbook must have only the PlantQualityIssues worksheet")
        require(book.properties.created == book.properties.modified == FIXED_TIME, "workbook dates are not fixed")
        require(book.properties.creator == AUTOMOTIVE_BU_NAME, "workbook creator does not match the Automotive BU")
        sheet = book["PlantQualityIssues"]
        require(list(sheet.tables) == ["PlantQualityIssuesTable"], "PlantQualityIssuesTable must be a real Excel table")
        table = sheet.tables["PlantQualityIssuesTable"]
        rows = list(sheet.values)
        require(
            len(rows) > 1 and table.ref == sheet.dimensions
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
            "invalid quality issue row, report/station code, vehicle program, status, or fictional owner",
        )
        require(len({row[0] for row in body}) == len(body), "report IDs must be unique")
        require({row[3] for row in body} == set(AUTOMOTIVE_DEFECT_PRIORITIES),
                "quality tracker must cover exactly the allowed DefectType values")
        require(
            all(row[5] == AUTOMOTIVE_DEFECT_PRIORITIES[row[3]] for row in body),
            "quality issue Priority does not match DefectType",
        )


def policy_lines(locale: str) -> tuple[str, ...]:
    title, subtitle, sections = POLICIES[locale]
    return (title, subtitle, *(line for heading, body in sections for line in (heading, *body)))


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
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.pdfmetrics import getFont, stringWidth
    from reportlab.pdfgen.canvas import Canvas

    width, height = A4
    margin = 52
    out = io.BytesIO()
    # ReportLab honors SOURCE_DATE_EPOCH even in invariant mode.
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    os.environ["SOURCE_DATE_EPOCH"] = str(int(FIXED_TIME.replace(tzinfo=UTC).timestamp()))
    try:
        pdf = Canvas(out, pagesize=A4, invariant=1, pageCompression=1)
    finally:
        if epoch is None:
            del os.environ["SOURCE_DATE_EPOCH"]
        else:
            os.environ["SOURCE_DATE_EPOCH"] = epoch
    title, subtitle, sections = POLICIES[locale]
    regular, bold = pdf_fonts(locale)
    pdf.setTitle(title)
    pdf.setAuthor("Tailwind Traders Retail")
    y = height - 64

    def line(text: str, font: str, size: int, leading: int, color: str) -> None:
        nonlocal y
        face = getFont(font).face
        if locale != "en":
            require(all(ord(char) in face.charToGlyph for char in text), f"missing CJK glyph in {text!r}")
        require(stringWidth(text, font, size) <= width - 2 * margin, f"PDF line is too wide: {text!r}")
        require(y >= margin, f"PDF line is below the content area: {text!r}")
        pdf.setFillColor(HexColor(color))
        pdf.setFont(font, size)
        pdf.drawString(margin, y, text)
        y -= leading

    line(title, bold, 23, 25, "#143A53")
    line(subtitle, regular, 10, 34, "#435568")
    for heading, body in sections:
        line(heading, bold, 13, 22, "#143A53")
        for paragraph in body:
            line(paragraph, regular, 11, 17, "#182734")
        y -= 13
    pdf.showPage()
    pdf.save()
    return out.getvalue()


def electronics_pdf_document(document: str, locale: str) -> tuple[str, str, Sequence[tuple[str, Sequence[str]]]]:
    documents = {
        "leave": ELECTRONICS_LEAVE_GUIDES,
        "playbook": ELECTRONICS_PLAYBOOKS,
        "policy": ELECTRONICS_POLICIES,
    }
    try:
        return documents[document][locale]
    except KeyError as error:
        raise AssetError(f"unknown Electronics PDF document or locale: {document}/{locale}") from error


def electronics_pdf_lines(document: str, locale: str) -> tuple[str, ...]:
    title, subtitle, sections = electronics_pdf_document(document, locale)
    return (title, subtitle, *(line for heading, body in sections for line in (heading, *body)))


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
    regular, bold = pdf_fonts(locale)
    pdf.setTitle(title)
    pdf.setAuthor(author)
    y = height - 58

    def line(text: str, font: str, size: float, leading: float, color: str) -> None:
        nonlocal y
        face = getFont(font).face
        if locale != "en":
            require(all(ord(char) in face.charToGlyph for char in text), f"missing CJK glyph in {text!r}")
        require(stringWidth(text, font, size) <= width - 2 * margin, f"PDF line is too wide: {text!r}")
        require(y >= margin, f"PDF line is below the content area: {text!r}")
        pdf.setFillColor(HexColor(color))
        pdf.setFont(font, size)
        pdf.drawString(margin, y, text)
        y -= leading

    line(title, bold, 22, 24, "#143A53")
    line(subtitle, regular, 9.5, 27, "#435568")
    for heading, body in sections:
        line(heading, bold, 12.5, 18, "#143A53")
        for paragraph in body:
            line(paragraph, regular, 10.25, 15, "#182734")
        y -= 8
    pdf.showPage()
    pdf.save()
    return out.getvalue()


def build_electronics_pdf(document: str, locale: str) -> bytes:
    return build_sectioned_pdf(locale, *electronics_pdf_document(document, locale), author=ELECTRONICS_BU_NAME)


def validate_electronics_pdf(data: bytes, document: str, locale: str) -> None:
    title, _, _ = electronics_pdf_document(document, locale)
    validate_pdf(
        data,
        (electronics_pdf_lines(document, locale),),
        expected_title=title,
        expected_author=ELECTRONICS_BU_NAME,
    )


def automotive_pdf_document(document: str, locale: str) -> tuple[str, str, Sequence[tuple[str, Sequence[str]]]]:
    documents = {
        "leave": AUTOMOTIVE_LEAVE_GUIDES,
        "playbook": AUTOMOTIVE_PLAYBOOKS,
        "policy": AUTOMOTIVE_POLICIES,
    }
    return documents[document][locale]


def build_automotive_pdf(document: str, locale: str) -> bytes:
    return build_sectioned_pdf(locale, *automotive_pdf_document(document, locale), author=AUTOMOTIVE_BU_NAME)


def validate_automotive_pdf(data: bytes, document: str, locale: str) -> None:
    title, subtitle, sections = automotive_pdf_document(document, locale)
    lines = (title, subtitle, *(line for heading, body in sections for line in (heading, *body)))
    validate_pdf(data, (lines,), expected_title=title, expected_author=AUTOMOTIVE_BU_NAME)


def validate_pdf(
    data: bytes,
    expected_pages: Sequence[Sequence[str]],
    *,
    expected_title: str | None = None,
    expected_author: str | None = None,
) -> None:
    import pypdfium2 as pdfium
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError
    from reportlab.lib.pagesizes import A4

    try:
        with closing(pdfium.PdfDocument(data)) as doc:
            require(1 <= len(doc) <= 2, "policy PDF must have one or two pages")
            for index in range(len(doc)):
                with closing(doc[index]) as page, closing(page.render(scale=1.5, fill_color=(255, 255, 255, 255))) as bitmap:
                    with bitmap.to_pil() as image, image.convert("L") as gray:
                        coverage = sum(gray.histogram()[:245]) / (gray.width * gray.height)
                require(coverage >= 0.001, f"blank PDF page {index + 1} ({coverage:.3%} ink coverage)")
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
            require(found == required, f"PDF page {index} does not match the expected localized policy text")
    except (pdfium.PdfiumError, PdfReadError) as error:
        raise AssetError(f"invalid PDF: {error}") from error


def build_docx(
    sections: Sequence[tuple[str, str]],
    *,
    author: str = "Tailwind Traders",
) -> bytes:
    from docx import Document

    doc = Document()
    doc.core_properties.author = author
    doc.core_properties.created = doc.core_properties.modified = FIXED_TIME
    for heading, body in sections:
        doc.add_heading(heading, level=1)
        doc.add_paragraph(body)
    out = io.BytesIO()
    doc.save(out)
    return canonicalize_office(out.getvalue())


def validate_docx_sections(data: bytes, expected_headings: Sequence[str]) -> None:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    headings: list[str] = []
    populated: list[bool] = []
    validate_zip_timestamps(data)
    document = Document(io.BytesIO(data))
    office_time = FIXED_TIME.replace(tzinfo=UTC)
    require(
        document.core_properties.created == document.core_properties.modified == office_time,
        "DOCX dates are not fixed",
    )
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
    office_time = FIXED_TIME.replace(tzinfo=UTC)
    require(
        document.core_properties.created == document.core_properties.modified == office_time,
        "DOCX dates are not fixed",
    )
    require(
        document.core_properties.author == ELECTRONICS_BU_NAME,
        "DOCX author metadata does not match the Electronics BU",
    )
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
    office_time = FIXED_TIME.replace(tzinfo=UTC)
    require(
        document.core_properties.created == document.core_properties.modified == office_time,
        "DOCX dates are not fixed",
    )
    require(document.core_properties.author == AUTOMOTIVE_BU_NAME,
            "DOCX author metadata does not match the Automotive BU")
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
    return text


def validate_automotive_skill(data: bytes, locale: str) -> str:
    text = validate_skill_zip(data, AUTOMOTIVE_SKILL_NAME)
    expected = automotive_skill(locale)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.read("SKILL.md") == expected.encode("utf-8"), "Skill ZIP does not match automotive_skill(locale)")
    return text


def equipment_asset(locale: str, filename: str) -> Path:
    return Path("docs", "retail", EQUIPMENT_SLUG, locale, filename)


def retail_assets() -> list[Asset]:
    assets = []
    for locale in LOCALES:
        assets.extend((
            Asset(Path("docs", "retail", CATALOG_SLUG, locale, CATALOG_FILE),
                  lambda locale=locale: build_catalog(locale), validate_catalog),
            Asset(Path("docs", "retail", TRACKER_SLUG, locale, TRACKER_FILE),
                  lambda locale=locale: build_tracker(locale), validate_tracker),
            Asset(equipment_asset(locale, POLICY_FILE), lambda locale=locale: build_policy(locale),
                  lambda data, locale=locale: validate_pdf(data, (policy_lines(locale),))),
            Asset(equipment_asset(locale, INVENTORY_FILE),
                  lambda locale=locale: build_inventory(locale), validate_inventory),
            Asset(equipment_asset(locale, SKILL_FILE),
                  lambda locale=locale: zip_bytes((("SKILL.md", retail_skill(locale).encode("utf-8")),)),
                  lambda data: validate_skill_zip(data, SKILL_NAME)),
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
                    ELECTRONICS_LINE_GUIDES[locale], author=ELECTRONICS_BU_NAME,
                ),
                lambda data, locale=locale: validate_electronics_docx(
                    data, ELECTRONICS_LINE_GUIDES[locale],
                ),
            ),
            Asset(
                electronics_shared_asset(locale, ELECTRONICS_FAQ_FILE),
                lambda locale=locale: build_docx(
                    ELECTRONICS_FAQS[locale], author=ELECTRONICS_BU_NAME,
                ),
                lambda data, locale=locale: validate_electronics_docx(data, ELECTRONICS_FAQS[locale]),
            ),
            Asset(
                electronics_lab_asset(CATALOG_SLUG, locale, ELECTRONICS_CATALOG_FILE),
                lambda locale=locale: build_electronics_catalog(locale),
                validate_electronics_catalog,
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
                validate_electronics_inventory,
            ),
            Asset(
                electronics_equipment_asset(locale, ELECTRONICS_SKILL_FILE),
                lambda locale=locale: zip_bytes((
                    ("SKILL.md", electronics_skill(locale).encode("utf-8")),
                )),
                lambda data: validate_skill_zip(data, ELECTRONICS_SKILL_NAME),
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
            (AUTOMOTIVE_EXECUTION_FILE, AUTOMOTIVE_EXECUTION_GUIDES[locale]),
            (AUTOMOTIVE_FAQ_FILE, AUTOMOTIVE_FAQS[locale]),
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
    """Enumerate lab data, never walking Retail's authorized shared-asset tree."""
    directory = root / "docs" / BU_DIRECTORIES[bu]
    if not directory.is_dir():
        return set()
    require(directory.resolve() == directory, f"refusing redirected BU directory: {directory}")
    files = set()
    for entry in directory.iterdir():
        if bu == "retail" and entry.name.casefold() == "assets":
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


def self_test_automotive() -> None:
    assets = {asset.path.name: asset for asset in automotive_assets() if asset.path.parent.name == "en"}
    for asset in assets.values():
        if asset.path.suffix == ".pdf":
            invalid = with_blank_pdf_page(asset.build())
            expect_asset_error(lambda: asset.validate(invalid), "blank PDF page 2")
    for filename, sections in (
        (AUTOMOTIVE_EXECUTION_FILE, AUTOMOTIVE_EXECUTION_GUIDES["en"]),
        (AUTOMOTIVE_FAQ_FILE, AUTOMOTIVE_FAQS["en"]),
    ):
        validate = assets[filename].validate
        swapped = build_docx((sections[1], sections[0], *sections[2:]), author=AUTOMOTIVE_BU_NAME)
        empty = build_docx((*sections[:-1], (sections[-1][0], "")), author=AUTOMOTIVE_BU_NAME)
        expect_asset_error(lambda: validate(swapped), "DOCX ordered sections/body mismatch")
        expect_asset_error(lambda: validate(empty), "DOCX ordered sections/body mismatch")

    catalog = assets[AUTOMOTIVE_CATALOG_FILE]
    for column, wrong in ((2, AUTOMOTIVE_SITES["TW-A2"]), (4, AUTOMOTIVE_LINES["L2-BATT"])):
        rows = csv_rows(catalog.build(), AUTOMOTIVE_CATALOG_HEADERS)
        rows[0][column] = wrong
        invalid = csv_bytes(AUTOMOTIVE_CATALOG_HEADERS, rows)
        expect_asset_error(lambda: catalog.validate(invalid), "exact plant/site or line/category mapping")


def self_test(bu: str) -> None:
    if bu == "automotive":
        self_test_automotive()
        return
    pdf_cases = (
        (build_policy("en"), (policy_lines("en"),))
        if bu == "retail"
        else (
            build_electronics_pdf("leave", "en"),
            (electronics_pdf_lines("leave", "en"),),
        )
    )
    original, expected_pages = pdf_cases
    expect_asset_error(lambda: validate_pdf(with_blank_pdf_page(original), expected_pages), "blank PDF page 2")

    headings = ("Scope", "Escalation")
    first, second = ("Scope", "Fictional section body."), ("Escalation", "Contact the store manager.")
    validate_docx_sections(build_docx((first, second)), headings)
    expect_asset_error(lambda: validate_docx_sections(build_docx((second, first)), headings), "heading order")
    expect_asset_error(lambda: validate_docx_sections(build_docx((first, ("Escalation", ""))), headings),
                       "empty section(s): Escalation")
    if bu == "electronics":
        for expected_sections in (ELECTRONICS_LINE_GUIDES["en"], ELECTRONICS_FAQS["en"]):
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
