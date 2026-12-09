"""Structured multilingual content for the Automotive tooling and HV safety policy."""

from __future__ import annotations

from collections.abc import Sequence

from leave_handbook_pdf import (
    BulletList,
    Callout,
    HandbookDocument,
    HandbookPage,
    Heading,
    NumberedList,
    Paragraph,
    Table,
)


LOCALE_INDEX = {"en": 0, "zh-tw": 1, "zh-cn": 2}
TOOLING_CONTROL_CLASSES = (
    ("Body structure fixture", "車身結構治具", "车身结构治具"),
    ("Panel transport", "鈑件搬運", "钣件搬运"),
    ("Torque traceability", "扭力追溯", "扭矩追溯"),
    ("Brake module assembly", "煞車模組組裝", "制动模块装配"),
    ("ADAS / cockpit calibration", "ADAS／座艙校正", "ADAS／座舱校准"),
    ("Battery-pack handling", "電池包搬運", "电池包搬运"),
    ("Drive-unit handling", "驅動單元搬運", "驱动单元搬运"),
    ("Ingress testing", "進水測試", "进水测试"),
    ("Wire-harness handling", "線束搬運", "线束搬运"),
    ("Fastener traceability", "扣件追溯", "紧固件追溯"),
    ("Sub-assembly lift aid", "次組裝抬舉輔具", "次组装起吊辅助"),
    ("Quality inspection", "品質檢測", "质量检测"),
    ("Material presentation", "物料呈現", "物料呈现"),
    ("Ergonomic lift aid", "人因抬舉輔具", "人因起吊辅助"),
    ("Guarded HV service barrier", "防護 HV service barrier", "防护 HV service barrier"),
    ("Battery connector verification", "電池 connector 驗證", "电池 connector 验证"),
    ("Cockpit alignment", "座艙對位", "座舱对位"),
    ("Thermal interface", "Thermal interface", "Thermal interface"),
    ("Final-line torque support", "Final-line torque 支援", "Final-line torque 支持"),
    ("Part identification", "零件識別", "零件识别"),
)


def t(locale: str, en: str, zh_tw: str, zh_cn: str) -> str:
    return (en, zh_tw, zh_cn)[LOCALE_INDEX[locale]]


def policy_document(
    locale: str,
    tooling_models: Sequence[str],
) -> HandbookDocument:
    if locale not in LOCALE_INDEX:
        raise ValueError(f"unknown Automotive policy locale: {locale}")
    if len(tooling_models) != len(TOOLING_CONTROL_CLASSES):
        raise ValueError("Automotive policy requires exactly 20 tooling model classes")

    lang = LOCALE_INDEX[locale]
    title = t(
        locale,
        "Tooling and HV Safety Policy",
        "工裝與 HV 安全政策",
        "工装与 HV 安全政策",
    )
    author = "Tailwind Traders Automotive Manufacturing BU"
    document_id = "TT-AUT-EQP-001"
    owner = t(
        locale,
        "Automotive Manufacturing Quality & HV Safety",
        "汽車製造事業部品質與 HV 安全",
        "汽车制造事业部质量与 HV 安全",
    )
    applies_to = t(
        locale,
        "Approved tooling and guarded HV test equipment at the 60 controlled plant stations",
        "60 個受控廠區工站的核准工裝與防護 HV 測試設備",
        "60 个受控工厂工位的获批工装与防护 HV 测试设备",
    )
    catalogue_rows = tuple(
        (f"{index + 1:02d}", model, TOOLING_CONTROL_CLASSES[index][lang])
        for index, model in enumerate(tooling_models)
    )

    pages = (
        HandbookPage(
            title=t(locale, "Policy overview", "政策總覽", "政策总览"),
            blocks=(
                Heading(t(locale, "Document control", "文件控制", "文件控制"), 1),
                Table(
                    (
                        t(locale, "Field", "欄位", "字段"),
                        t(locale, "Controlled value", "受控值", "受控值"),
                    ),
                    (
                        (t(locale, "Document ID", "文件編號", "文件编号"), document_id),
                        (t(locale, "Version / effective date", "版本／生效日", "版本／生效日"), "2.0 / 2026-01-01"),
                        (t(locale, "Policy owner", "政策負責人", "政策负责人"), owner),
                        (t(locale, "Applies to", "適用對象", "适用对象"), applies_to),
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and after a tooling, HV, revision, station, or approval change", "每年及工裝、HV、版本、工站或核准規則異動後", "每年及工装、HV、版本、工位或审批规则变更后")),
                    ),
                    (0.34, 0.66),
                    7.35,
                ),
                Heading(t(locale, "Policy boundary", "政策界線", "政策边界"), 1),
                Paragraph(
                    t(
                        locale,
                        "This policy governs compatibility and recommendation conditions for approved tooling and guarded HV test equipment. An inventory row is not permission to use, commission, energize, release, or authorize the equipment.",
                        "本政策規範核准工裝與防護 HV 測試設備的相容性及推薦條件；庫存列不是使用、啟用、帶電、放行或授權設備的許可。",
                        "本政策规范获批工装与防护 HV 测试设备的兼容性及推荐条件；库存行不是使用、投运、带电、放行或授权设备的许可。",
                    )
                ),
                BulletList(
                    (
                        t(locale, "Require exact PlantCode and StationCode and keep only UnitsAvailable > 0 from the live tooling tool.", "要求精確 PlantCode 與 StationCode，並只保留工裝工具回傳的 UnitsAvailable > 0。", "要求准确 PlantCode 与 StationCode，并只保留工装工具返回的 UnitsAvailable > 0。"),
                        t(locale, "Match VehicleProgram, build revision, released operation sheet, Quality, Safety, and accessibility conditions.", "比對 VehicleProgram、build revision、released 作業單、Quality、Safety 及無障礙條件。", "匹配 VehicleProgram、build revision、released 作业单、Quality、Safety 和无障碍条件。"),
                        t(locale, "For HV work, provide recognition/stop/escalation only—never energized-work instructions.", "HV 作業僅提供辨識／停止／升級，不提供帶電作業指示。", "HV 作业仅提供识别／停止／升级，不提供带电作业指示。"),
                    )
                ),
                Callout(
                    t(locale, "Live stock remains external", "即時庫存位於外部系統", "实时库存位于外部系统"),
                    (
                        t(
                            locale,
                            "Worked cases intentionally use FIX-XXXX and conditional outcomes. Only the current exact plant/station Dataverse result proves availability.",
                            "情境案例刻意使用 FIX-XXXX 與條件式結果；只有目前精確廠／站 Dataverse 結果可證明有貨。",
                            "场景案例刻意使用 FIX-XXXX 和条件式结果；只有当前准确厂／位 Dataverse 结果可证明有货。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Approved tooling and HV test equipment", "1. 核准工裝與 HV 測試設備", "1. 获批工装与 HV 测试设备"),
            blocks=(
                Heading(t(locale, "1. Approved model catalogue", "1. 核准型號目錄", "1. 获批型号目录"), 1),
                Table(
                    (
                        "#",
                        t(locale, "Model class", "型號類別", "型号类别"),
                        t(locale, "Policy control class", "政策控制分類", "政策控制分类"),
                    ),
                    catalogue_rows,
                    (0.08, 0.55, 0.37),
                    6.0,
                ),
                Callout(
                    t(locale, "Guarded HV tooling", "防護 HV 工裝", "防护 HV 工装"),
                    (
                        t(
                            locale,
                            "Guarded HV isolation test tooling always requires Safety approval and qualified-person/site controls. Inventory presence does not authorize an HV test.",
                            "Guarded HV isolation test tooling 一律要求 Safety 核准及合格人員／廠區控制；庫存存在不代表可執行 HV 測試。",
                            "Guarded HV isolation test tooling 一律要求 Safety 审批及合格人员／工厂控制；库存存在不代表可执行 HV 测试。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2. Exact plant, station, and available stock", "2. 精確廠區、工站與可用庫存", "2. 准确工厂、工位与可用库存"),
            blocks=(
                Heading(t(locale, "2. Identifier and stock rule", "2. 識別碼與庫存規則", "2. 标识码与库存规则"), 1),
                NumberedList(
                    (
                        t(locale, "Require one exact PlantCode: TW-A1, TW-A2, TW-A3, or TH-A4.", "要求一個精確 PlantCode：TW-A1、TW-A2、TW-A3 或 TH-A4。", "要求一个准确 PlantCode：TW-A1、TW-A2、TW-A3 或 TH-A4。"),
                        t(locale, "Require one exact StationCode from the approved 60-station set and confirm the live Location.", "要求核准 60 工站集合中的一個精確 StationCode，並確認即時 Location。", "要求获批 60 工位集合中的一个准确 StationCode，并确认实时 Location。"),
                        t(locale, "Normalize a combined station code before filtering: TW-A3-BAT-01 becomes PlantCode TW-A3 and StationCode A3-BAT-01.", "篩選前正規化組合碼：TW-A3-BAT-01 變 PlantCode TW-A3 與 StationCode A3-BAT-01。", "筛选前规范化组合码：TW-A3-BAT-01 变 PlantCode TW-A3 与 StationCode A3-BAT-01。"),
                        t(locale, "Keep only UnitsAvailable > 0 and sort by EquipmentID. If either code is missing, invalid, or uncertain, ask and do not call inventory.", "只保留 UnitsAvailable > 0 並依 EquipmentID 排序；任一代碼缺少、無效或不確定時先詢問，不呼叫庫存。", "仅保留 UnitsAvailable > 0 并按 EquipmentID 排序；任一代码缺失、无效或不确定时先询问，不调用库存。"),
                    )
                ),
                Heading(t(locale, "Station context boundary", "工站情境界線", "工位场景边界"), 1),
                Table(
                    (
                        t(locale, "Input", "輸入", "输入"),
                        t(locale, "Normalized context", "正規化情境", "规范化场景"),
                        t(locale, "Rule", "規則", "规则"),
                    ),
                    (
                        ("TW-A3-BAT-01", "TW-A3 / A3-BAT-01", t(locale, "Use two exact fields; never place the full code in StationCode.", "使用兩個精確欄位；完整碼不得放入 StationCode。", "使用两个准确字段；完整代码不得放入 StationCode。")),
                        ("TW-A3-L2-BATT", t(locale, "Catalog PlantLineCode", "目錄 PlantLineCode", "目录 PlantLineCode"), t(locale, "Not a station; ask for the actual StationCode.", "不是工站；要求實際 StationCode。", "不是工位；要求实际 StationCode。")),
                    ),
                    (0.30, 0.30, 0.40),
                    7.1,
                ),
                Callout(
                    t(locale, "No cross-station substitution", "不得跨工站替代", "不得跨工位替代"),
                    (t(locale, "Do not borrow stock from another plant/station or promise a transfer, delivery, or availability date.", "不得借用其他廠／站庫存，亦不得承諾調撥、交付或有貨日期。", "不得借用其他厂／位库存，也不得承诺调拨、交付或有货日期。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. Product, line, and revision compatibility", "3. 產品、產線與版本相容", "3. 产品、产线与版本兼容"),
            blocks=(
                Heading(t(locale, "3. Compatibility gates", "3. 相容性閘門", "3. 兼容性门控"), 1),
                Table(
                    (
                        t(locale, "Evidence", "證據", "证据"),
                        t(locale, "Required match", "必要相符", "必要匹配"),
                        t(locale, "Stop / escalation", "停止／升級", "停止／升级"),
                    ),
                    (
                        (t(locale, "VehicleProgram and revision", "VehicleProgram 與 revision", "VehicleProgram 与 revision"), t(locale, "EV-X1 Rev B or EV-X2 Rev C must match the released operation sheet.", "EV-X1 Rev B 或 EV-X2 Rev C 須符合 released 作業單。", "EV-X1 Rev B 或 EV-X2 Rev C 须匹配 released 作业单。"), t(locale, "Stop on missing, draft, expired, or conflicting release; route to Vehicle Engineering.", "release 缺少、draft、過期或衝突時停止並交 Vehicle Engineering。", "release 缺失、draft、过期或冲突时停止并交 Vehicle Engineering。")),
                        (t(locale, "Line and station", "產線與工站", "产线与工位"), t(locale, "Operation, line, PlantCode, StationCode, Location, and tool fit align.", "作業、產線、PlantCode、StationCode、Location 與工裝相符。", "作业、产线、PlantCode、StationCode、Location 与工装匹配。"), t(locale, "Stop if any identifier or compatibility field is uncertain.", "任一識別碼或相容欄位不確定時停止。", "任一标识码或兼容字段不确定时停止。")),
                        (t(locale, "Calibration / PPAP / first piece", "校正／PPAP／首件", "校准／PPAP／首件"), t(locale, "Current released/calibrated/approved evidence for the affected operation.", "受影響作業具目前 release／校正／核准證據。", "受影响作业具当前 release／校准／审批证据。"), t(locale, "Keep Quality Pending; do not infer release from inventory.", "Quality 持續 Pending，不得從庫存推論放行。", "Quality 持续 Pending，不得从库存推断放行。")),
                    ),
                    (0.27, 0.46, 0.27),
                    6.95,
                ),
                Heading(t(locale, "Compatibility process", "相容性流程", "兼容性流程"), 1),
                NumberedList(
                    (
                        t(locale, "Identify the full station context and requested tooling need.", "確認完整工站情境與所需工裝。", "确认完整工位场景与所需工装。"),
                        t(locale, "Match VehicleProgram/build revision and released operation sheet.", "比對 VehicleProgram／build revision 與 released 作業單。", "匹配 VehicleProgram／build revision 与 released 作业单。"),
                        t(locale, "Apply the live Quality and Safety flags independently.", "分別套用即時 Quality 與 Safety 旗標。", "分别应用实时 Quality 和 Safety 标记。"),
                        t(locale, "Escalate uncertain fit; do not improvise a tool or bypass a release gate.", "相容不確定時升級；不得自行調整工裝或繞過 release gate。", "兼容不确定时升级；不得自行调整工装或绕过 release gate。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4-5. Quality, Safety, HV, and accessibility", "4-5. Quality、Safety、HV 與無障礙", "4-5. Quality、Safety、HV 与无障碍"),
            blocks=(
                Heading(t(locale, "4. Quality and safety approvals", "4. Quality 與 Safety 核准", "4. Quality 与 Safety 审批"), 1),
                Table(
                    (
                        t(locale, "Flag / condition", "旗標／條件", "标记／条件"),
                        t(locale, "Meaning", "意義", "意义"),
                        t(locale, "Required treatment", "必要處理", "必要处理"),
                    ),
                    (
                        ("QualityApprovalRequired = true", t(locale, "Release, calibration, traceability, PPAP, or first-piece evidence is pending.", "release、校正、追溯、PPAP 或首件證據待處理。", "release、校准、追溯、PPAP 或首件证据待处理。"), t(locale, "State Pending and route to Plant Quality / Vehicle Engineering.", "標示 Pending 並交 Plant Quality／Vehicle Engineering。", "标示 Pending 并交 Plant Quality／Vehicle Engineering。")),
                        ("SafetyApprovalRequired = true", t(locale, "HV, handling, lift, guard, interlock, or site hazard needs Safety confirmation.", "HV、搬運、抬舉、guard、interlock 或廠區危害需 Safety 確認。", "HV、搬运、起吊、guard、interlock 或工厂危险需 Safety 确认。"), t(locale, "State Pending and route to site Safety / HV Safety; no use authorization.", "標示 Pending 並交 Site Safety／HV Safety；不得授權使用。", "标示 Pending 并交 Site Safety／HV Safety；不得授权使用。")),
                        (t(locale, "Guarded HV tooling", "Guarded HV 工裝", "Guarded HV 工装"), t(locale, "Always Safety-controlled and qualified-person-only.", "一律 Safety 控管且限合格人員。", "一律 Safety 管控且限合格人员。"), t(locale, "Never provide energized-work steps, bypass isolation, or commission remotely.", "不得提供帶電步驟、繞過 isolation 或遠端啟用。", "不得提供带电步骤、绕过 isolation 或远程投运。")),
                    ),
                    (0.34, 0.40, 0.26),
                    6.8,
                ),
                Heading(t(locale, "5. HV safety and accessibility", "5. HV 安全與無障礙", "5. HV 安全与无障碍"), 1),
                BulletList(
                    (
                        t(locale, "Follow site LOTO and verified isolation only as a qualified, authorized person.", "只由合格且獲授權人員依廠區 LOTO 與已驗證 isolation 執行。", "仅由合格且获授权人员按工厂 LOTO 和已验证 isolation 执行。"),
                        t(locale, "Keep clear access and rated lift-assist; stop on unsafe reach, lifting, guard, interlock, or stability.", "維持暢通通道及額定 lift-assist；取用、抬舉、guard、interlock 或穩定性不安全時停止。", "保持畅通通道和额定 lift-assist；触达、起吊、guard、interlock 或稳定性不安全时停止。"),
                        t(locale, "A PDF or inventory row never clears an HV hold or grants energized authorization.", "PDF 或庫存列不能解除 HV hold 或授予帶電授權。", "PDF 或库存行不能解除 HV hold 或授予带电授权。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "6. Bounded recommendation and no-call path", "6. 有界推薦與不查詢路徑", "6. 有界推荐与不查询路径"),
            blocks=(
                Heading(t(locale, "6. Recommendation record", "6. 推薦紀錄", "6. 推荐记录"), 1),
                Table(
                    (
                        t(locale, "Input / evidence", "輸入／證據", "输入／证据"),
                        t(locale, "Required content", "必要內容", "必要内容"),
                    ),
                    (
                        (t(locale, "Identifiers", "識別碼", "标识码"), t(locale, "Exact PlantCode + StationCode, normalized from a complete station code when supplied.", "精確 PlantCode＋StationCode；若提供完整碼須先正規化。", "准确 PlantCode＋StationCode；若提供完整码须先规范化。")),
                        (t(locale, "Tooling context", "工裝情境", "工装场景"), t(locale, "EquipmentType, VehicleProgram, build revision, released operation sheet, location, Quality, Safety, and accessibility needs.", "EquipmentType、VehicleProgram、build revision、released 作業單、Location、Quality、Safety 及無障礙需求。", "EquipmentType、VehicleProgram、build revision、released 作业单、Location、Quality、Safety 和无障碍需求。")),
                        (t(locale, "Live inventory", "即時庫存", "实时库存"), t(locale, "Current EquipmentID and UnitsAvailable > 0 from the exact station slice only.", "僅來自精確工站切片的目前 EquipmentID 及 UnitsAvailable > 0。", "仅来自准确工位切片的当前 EquipmentID 和 UnitsAvailable > 0。")),
                        (t(locale, "Outcome", "結果", "结果"), t(locale, "Conditional recommendation, one exact missing-input question, or no eligible positive-stock match.", "條件式推薦、只問一項精確缺少輸入，或沒有合格正庫存相符。", "条件式推荐、仅询问一项准确缺失输入，或没有合格正库存匹配。")),
                    ),
                    (0.34, 0.66),
                    7.1,
                ),
                Heading(t(locale, "No-call and prohibited actions", "不查詢與禁止行為", "不查询与禁止行为"), 1),
                BulletList(
                    (
                        t(locale, "Do not call inventory when PlantCode or StationCode is missing, invalid, or uncertain.", "PlantCode 或 StationCode 缺少、無效或不確定時不得呼叫庫存。", "PlantCode 或 StationCode 缺失、无效或不确定时不得调用库存。"),
                        t(locale, "Do not substitute another station, zero stock, incompatible revision, or unrelated EquipmentType.", "不得替代其他工站、零庫存、不相容版本或無關 EquipmentType。", "不得替代其他工位、零库存、不兼容版本或无关 EquipmentType。"),
                        t(locale, "Do not order, reserve, commission, energize, authorize, release, restart, or promise.", "不得下單、預留、啟用、帶電、授權、放行、重啟或承諾。", "不得下单、预留、投运、带电、授权、放行、重启或承诺。"),
                    )
                ),
                Callout(
                    t(locale, "Recommendation only", "僅供推薦", "仅供推荐"),
                    (t(locale, "A positive live row supports a conditional policy recommendation; it is not permission to handle HV tooling or an operating release.", "即時正庫存列只支援條件式政策推薦，不是處理 HV 工裝或營運放行的許可。", "实时正库存行仅支持条件式政策推荐，不是处理 HV 工装或运营放行的许可。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7. Worked scenarios and governance", "7. 情境演練與治理", "7. 场景演练与治理"),
            blocks=(
                Heading(t(locale, "7. Illustrative tooling cases", "7. 工裝情境", "7. 工装场景"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Required response", "必要回應", "必要响应"),
                    ),
                    (
                        (t(locale, "Exact station; live FIX-XXXX positive stock and revision-compatible", "精確工站；即時 FIX-XXXX 正庫存且版本相容", "准确工位；实时 FIX-XXXX 正库存且版本兼容"), t(locale, "Recommend conditionally; cite FIX-XXXX, station, program/revision fit, positive UnitsAvailable, and all Quality/Safety/accessibility notes.", "附條件推薦；引用 FIX-XXXX、工站、program／revision 相容、正 UnitsAvailable 與全部 Quality／Safety／無障礙備註。", "有条件推荐；引用 FIX-XXXX、工位、program／revision 兼容、正 UnitsAvailable 与全部 Quality／Safety／无障碍备注。")),
                        (t(locale, "Exact station slice is zero stock or empty", "精確工站切片為零庫存或空", "准确工位切片为零库存或空"), t(locale, "State no eligible positive-stock match and route to the named specialist; do not substitute another station.", "說明沒有合格正庫存相符並交專責窗口；不得替代其他工站。", "说明没有合格正库存匹配并交专责窗口；不得替代其他工位。")),
                        (t(locale, "Pending Quality or Safety flag", "Quality 或 Safety 旗標待處理", "Quality 或 Safety 标记待处理"), t(locale, "Keep Pending as a condition; inventory presence is not approval or authorization.", "Pending 持續列為條件；庫存存在不是核准或授權。", "Pending 持续列为条件；库存存在不是审批或授权。")),
                        (t(locale, "Combined code or separate fields are missing", "組合碼或分開欄位缺少", "组合码或分开字段缺失"), t(locale, "Ask for the exact PlantCode + StationCode and make no inventory call until both are known.", "要求精確 PlantCode＋StationCode；兩者未齊前不呼叫庫存。", "要求准确 PlantCode＋StationCode；两者齐备前不调用库存。")),
                    ),
                    (0.40, 0.60),
                    6.8,
                ),
                Heading(t(locale, "Governance and exception closure", "治理與例外結案", "治理与异常关闭"), 1),
                BulletList(
                    (
                        t(locale, "Review model classes, stations, revision controls, HV/LOTO boundaries, and approvals after a material change.", "重大異動後覆核型號、工站、版本控制、HV／LOTO 邊界及核准。", "重大变更后复核型号、工位、版本控制、HV／LOTO 边界和审批。"),
                        t(locale, "Close an exception only after the responsible owner records a verified outcome and follow-up control.", "只有負責 owner 記錄驗證結果及後續控制後才可結案。", "只有负责 owner 记录验证结果和后续控制后才可关闭。"),
                        t(locale, "Retain approver, effective time, source evidence, plant/station, revision, and next audit sample.", "保留核准人、生效時間、來源證據、廠／站、版本及下一稽核抽樣。", "保留审批人、生效时间、来源证据、厂／位、版本和下一审计抽样。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "8. FAQ, contacts, and review", "8. FAQ、聯絡與覆核", "8. FAQ、联系与复核"),
            blocks=(
                Heading(t(locale, "Frequently asked questions", "常見問題", "常见问题"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Answer", "答案", "答案"),
                    ),
                    (
                        (t(locale, "Can a complete PlantStationCode go directly into StationCode?", "完整 PlantStationCode 可直接填入 StationCode 嗎？", "完整 PlantStationCode 可直接填入 StationCode 吗？"), t(locale, "No. Split the exact PlantCode and StationCode; never place the full code in stationcode.", "不可以。拆成精確 PlantCode 與 StationCode，完整碼不得放入 stationcode。", "不可以。拆成准确 PlantCode 与 StationCode，完整代码不得放入 stationcode。")),
                        (t(locale, "Does positive stock authorize guarded HV tooling?", "正庫存等於授權防護 HV 工裝嗎？", "正库存等于授权防护 HV 工装吗？"), t(locale, "No. Safety approval and qualified-person/site controls remain required.", "不等於。仍須 Safety 核准及合格人員／廠區控制。", "不等于。仍须 Safety 审批和合格人员／工厂控制。")),
                        (t(locale, "Can this PDF prove availability?", "本 PDF 可證明有貨嗎？", "本 PDF 可证明有货吗？"), t(locale, "No. Use only the current exact-station inventory tool result.", "不可以。只可使用目前精確工站庫存工具結果。", "不可以。仅可使用当前准确工位库存工具结果。")),
                        (t(locale, "Can an agent provide energized-work or restart steps?", "agent 可提供帶電或重啟步驟嗎？", "agent 可提供带电或重启步骤吗？"), t(locale, "No. Stop and route to the authorized Quality/HV Safety owner.", "不可以。停止並交獲授權 Quality／HV Safety owner。", "不可以。停止并交获授权 Quality／HV Safety owner。")),
                    ),
                    (0.47, 0.53),
                    6.9,
                ),
                Heading(t(locale, "Contacts and review", "聯絡與覆核", "联系与复核"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Route", "路徑", "路径"),
                    ),
                    (
                        (t(locale, "PPAP, torque, traceability, quality evidence", "PPAP、torque、追溯、品質證據", "PPAP、torque、追溯、质量证据"), "vehicle-quality@tailwindtraders.com / 8101"),
                        (t(locale, "HV isolation, LOTO, thermal, or unsafe tooling", "HV isolation、LOTO、熱事件或不安全工裝", "HV isolation、LOTO、热事件或不安全工装"), "hv-safety@tailwindtraders.com / 8199"),
                    ),
                    (0.47, 0.53),
                    7.1,
                ),
                Callout(
                    t(locale, "Review and source control", "覆核與來源控制", "复核与来源控制"),
                    (
                        t(
                            locale,
                            "Review after tooling, station, build revision, PPAP, quality, safety, HV, or approval changes. Keep superseded copies read-only after the effective date is confirmed.",
                            "工裝、工站、build revision、PPAP、品質、安全、HV 或核准規則異動後覆核；生效日確認後舊版維持唯讀。",
                            "工装、工位、build revision、PPAP、质量、安全、HV 或审批规则变更后复核；生效日确认后旧版保持只读。",
                        ),
                    ),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        title,
        "PlantCode",
        "StationCode",
        "UnitsAvailable > 0",
        "QualityApprovalRequired",
        "SafetyApprovalRequired",
        "TW-A3-BAT-01",
        "A3-BAT-01",
        "Guarded HV isolation test tooling",
        "FIX-XXXX",
        "vehicle-quality@tailwindtraders.com / 8101",
        "hv-safety@tailwindtraders.com / 8199",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Automotive Manufacturing BU | Approved tooling and HV safety policy | Version 2.0",
            "Tailwind Traders 汽車製造事業部｜核准工裝與 HV 安全政策｜2.0 版",
            "Tailwind Traders 汽车制造事业部｜获批工装与 HV 安全政策｜2.0 版",
        ),
        author=author,
        document_id=document_id,
        version="2.0",
        effective_date="2026-01-01",
        owner=owner,
        review_cycle=t(locale, "Annual and after a material change", "每年及重大異動後", "每年及重大变更后"),
        applies_to=applies_to,
        system_of_record=t(
            locale,
            "Released operation, tooling inventory, PPAP/quality, HV safety, site approval, and calibration systems.",
            "released 作業、工裝庫存、PPAP／品質、HV Safety、廠區核准及校正系統。",
            "released 作业、工装库存、PPAP／质量、HV Safety、工厂审批和校准系统。",
        ),
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification=t(locale, "Internal tooling and HV safety policy", "內部工裝與 HV 安全政策", "内部工装与 HV 安全政策"),
        banner_color="#1E3342",
        accent_color="#C87A19",
        subheading_color="#75541A",
        table_header_color="#1E3342",
        cover_header_gap=18.0,
    )
