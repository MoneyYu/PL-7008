"""Structured multilingual content for the Electronics fixture and ESD policy."""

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
FIXTURE_CONTROL_CLASSES = (
    ("AOI / inspection fixture", "AOI／檢測治具", "AOI／检测治具"),
    ("ESD grounding equipment", "ESD grounding 設備", "ESD grounding 设备"),
    ("ESD test equipment", "ESD 測試設備", "ESD 测试设备"),
    ("Fixture transport", "治具搬運設備", "治具搬运设备"),
    ("Power / inspection fixture", "電源／檢測治具", "电源／检测治具"),
    ("AOI / board nest", "AOI／board nest", "AOI／board nest"),
    ("Connector support fixture", "Connector 支撐治具", "Connector 支撑治具"),
    ("Board calibration fixture", "Board 校正治具", "Board 校准治具"),
    ("Ground impedance equipment", "Ground impedance 設備", "Ground impedance 设备"),
    ("ESD field monitoring", "ESD field 監測", "ESD field 监测"),
    ("Rework extraction fixture", "維修抽取治具", "返修抽取治具"),
    ("Thermal interface", "Thermal interface", "Thermal interface"),
)


def t(locale: str, en: str, zh_tw: str, zh_cn: str) -> str:
    return (en, zh_tw, zh_cn)[LOCALE_INDEX[locale]]


def policy_document(
    locale: str,
    fixture_models: Sequence[tuple[str, str, str]],
) -> HandbookDocument:
    if locale not in LOCALE_INDEX:
        raise ValueError(f"unknown Electronics policy locale: {locale}")
    if len(fixture_models) != len(FIXTURE_CONTROL_CLASSES):
        raise ValueError("Electronics policy requires exactly 12 fixture model classes")

    lang = LOCALE_INDEX[locale]
    title = t(locale, "Fixture and ESD Policy", "治具與 ESD 政策", "治具与 ESD 政策")
    author = "Tailwind Traders Electronics Manufacturing BU"
    document_id = "TT-ELM-EQP-001"
    owner = t(
        locale,
        "Electronics Manufacturing Quality & Plant Safety",
        "電子製造事業部品質與廠區安全",
        "电子制造事业部质量与工厂安全",
    )
    applies_to = t(
        locale,
        "Fixture and ESD equipment at approved test stations in TW-N1, TW-C2, TW-S3, and MY-P4",
        "TW-N1、TW-C2、TW-S3 與 MY-P4 核准測試站之治具及 ESD 設備",
        "TW-N1、TW-C2、TW-S3 与 MY-P4 获批测试站的治具及 ESD 设备",
    )
    catalogue_rows = tuple(
        (f"{index + 1:02d}", model[lang], FIXTURE_CONTROL_CLASSES[index][lang])
        for index, model in enumerate(fixture_models)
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
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and after a fixture, ESD, site, or approval change", "每年及治具、ESD、廠區或核准規則異動後", "每年及治具、ESD、工厂或审批规则变更后")),
                    ),
                    (0.34, 0.66),
                    7.4,
                ),
                Heading(t(locale, "Policy boundary", "政策界線", "政策边界"), 1),
                Paragraph(
                    t(
                        locale,
                        "This policy governs compatibility and conditions for approved fixture and ESD equipment. It does not provide a live quantity, reserve a tool, clear an ESD hold, or authorize production use.",
                        "本政策規範核准治具與 ESD 設備的相容性及條件，不提供即時數量、預留工具、解除 ESD hold 或授權生產使用。",
                        "本政策规范获批治具与 ESD 设备的兼容性及条件，不提供实时数量、预留工具、解除 ESD hold 或授权生产使用。",
                    )
                ),
                BulletList(
                    (
                        t(locale, "Require exact PlantCode and one approved 60-station fixture LineCode before inventory search.", "庫存查詢前須取得精確 PlantCode 及一個核准的 60 工站治具 LineCode。", "库存查询前须取得准确 PlantCode 和一个获批的 60 工位治具 LineCode。"),
                        t(locale, "Require UnitsAvailable > 0, released setup, product/board revision fit, and every live Quality/Safety condition.", "須 UnitsAvailable > 0、released setup、產品／board revision 相容及所有即時 Quality／Safety 條件。", "须 UnitsAvailable > 0、released setup、产品／board revision 兼容及所有实时 Quality／Safety 条件。"),
                        t(locale, "Cite EquipmentID from the live tool result and this policy; never treat the PDF as stock evidence.", "引用即時工具回傳 EquipmentID 與本政策；不得把 PDF 當庫存證據。", "引用实时工具返回 EquipmentID 与本政策；不得将 PDF 当作库存证据。"),
                    )
                ),
                Callout(
                    t(locale, "Live stock remains external", "即時庫存位於外部系統", "实时库存位于外部系统"),
                    (
                        t(
                            locale,
                            "Worked cases intentionally use FIX-XXXX and conditional outcomes. Only the current exact plant/station Dataverse result proves availability.",
                            "情境案例刻意使用 FIX-XXXX 及條件式結果；只有目前精確廠區／工站 Dataverse 結果可證明有貨。",
                            "场景案例刻意使用 FIX-XXXX 和条件式结果；只有当前准确工厂／工位 Dataverse 结果可证明有货。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Approved fixtures and ESD equipment", "1. 核准治具與 ESD 設備", "1. 获批治具与 ESD 设备"),
            blocks=(
                Heading(t(locale, "1. Approved equipment families", "1. 核准設備類別", "1. 获批设备类别"), 1),
                Table(
                    (
                        "#",
                        t(locale, "Approved model family", "核准型號類別", "获批型号类别"),
                        t(locale, "Control class", "控制分類", "控制分类"),
                    ),
                    catalogue_rows,
                    (0.09, 0.55, 0.36),
                    6.55,
                ),
                Callout(
                    t(locale, "EquipmentType controls use", "EquipmentType 控制用途", "EquipmentType 控制用途"),
                    (
                        t(
                            locale,
                            "A localized model label or suffix does not change EquipmentType, station compatibility, ESD controls, or the live approval flags.",
                            "本地化型號名稱或尾碼不會改變 EquipmentType、工站相容性、ESD 控制或即時核准旗標。",
                            "本地化型号名称或后缀不会改变 EquipmentType、工位兼容性、ESD 控制或实时审批标记。",
                        ),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2. Exact plant, station, and availability", "2. 精確廠區、工站與可用量", "2. 准确工厂、工位与可用量"),
            blocks=(
                Heading(t(locale, "2. Location and availability", "2. 地點與可用量", "2. 地点与可用量"), 1),
                NumberedList(
                    (
                        t(locale, "Require both an exact PlantCode and one exact fixture-test-station LineCode.", "須同時取得精確 PlantCode 與一個精確治具測試站 LineCode。", "须同时取得准确 PlantCode 和一个准确治具测试站 LineCode。"),
                        t(locale, "Accepted plants are TW-N1, TW-C2, TW-S3, and MY-P4; retain only one matching plant/station slice.", "PlantCode 只接受 TW-N1、TW-C2、TW-S3、MY-P4；只保留一個相符廠／工站切片。", "PlantCode 只接受 TW-N1、TW-C2、TW-S3、MY-P4；只保留一个匹配厂／工位切片。"),
                        t(locale, "Require UnitsAvailable > 0 and deterministic EquipmentID ordering.", "UnitsAvailable 必須 > 0，並依 EquipmentID 確定性排序。", "UnitsAvailable 必须 > 0，并按 EquipmentID 确定性排序。"),
                        t(locale, "If either exact identifier is missing or mixed with a catalog PlantLineCode, ask for the exact station and do not call inventory.", "任一精確識別碼缺少或誤用 catalog PlantLineCode 時，先詢問精確工站，不呼叫庫存。", "任一准确标识码缺失或误用 catalog PlantLineCode 时，先询问准确工位，不调用库存。"),
                    )
                ),
                Heading(t(locale, "Identifier contexts", "識別碼情境", "标识码场景"), 1),
                Table(
                    (
                        t(locale, "Context", "情境", "场景"),
                        t(locale, "Exact code", "精確代碼", "准确代码"),
                        t(locale, "Boundary", "界線", "边界"),
                    ),
                    (
                        (t(locale, "Catalog line", "目錄產線", "目录产线"), "TW-C2-L2-NET", t(locale, "20 PlantLineCode values; never a fixture LineCode.", "20 個 PlantLineCode；不得當治具 LineCode。", "20 个 PlantLineCode；不得作为治具 LineCode。")),
                        (t(locale, "Fixture test station", "治具測試站", "治具测试站"), "C2-AOI-01", t(locale, "One of 60 station codes within its exact PlantCode.", "精確 PlantCode 下 60 個工站碼之一。", "准确 PlantCode 下 60 个工位码之一。")),
                    ),
                    (0.27, 0.27, 0.46),
                    7.2,
                ),
                Callout(
                    t(locale, "No code conversion", "不得自行轉碼", "不得自行转码"),
                    (t(locale, "Do not convert L2-NET to C2-AOI-01 or infer a station from a catalog line. Request the actual test-station code.", "不得把 L2-NET 轉成 C2-AOI-01 或由目錄線推測工站；要求實際測試站碼。", "不得将 L2-NET 转为 C2-AOI-01 或从目录线推测工位；要求实际测试站码。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. Changeover and compatibility", "3. Changeover 與相容性", "3. Changeover 与兼容性"),
            blocks=(
                Heading(t(locale, "3. Compatibility gates", "3. 相容性閘門", "3. 兼容性门控"), 1),
                Table(
                    (
                        t(locale, "Evidence", "證據", "证据"),
                        t(locale, "Required match", "必要相符", "必要匹配"),
                        t(locale, "Stop / escalation", "停止／升級", "停止／升级"),
                    ),
                    (
                        (t(locale, "Board / assembly revision", "Board／assembly revision", "Board／assembly revision"), t(locale, "Matches the released setup sheet and product/board revision.", "符合已 release setup sheet 與產品／board revision。", "匹配已 release setup sheet 和产品／board revision。"), t(locale, "Stop on draft, expired, absent, or mismatched release; route to Engineering.", "Draft、過期、缺少或不相符 release 時停止並交 Engineering。", "Draft、过期、缺失或不匹配 release 时停止并交 Engineering。")),
                        (t(locale, "Fixture", "Fixture", "Fixture"), t(locale, "EquipmentType, plant/station, approved use, calibration, interlocks, and setup fit.", "EquipmentType、廠／站、核准用途、校正、interlock 與 setup 相容。", "EquipmentType、厂／位、获批用途、校准、interlock 与 setup 兼容。"), t(locale, "Stop for pending Quality/Safety approval, failed interlock, or unproven fit.", "Quality／Safety 待核准、interlock 失敗或相容未證實時停止。", "Quality／Safety 待审批、interlock 失败或兼容未证实时停止。")),
                        (t(locale, "ESD", "ESD", "ESD"), t(locale, "Grounding, wrist strap, field monitor, leads, and emergency access verified.", "grounding、wrist strap、field monitor、lead 與緊急通道已驗證。", "grounding、wrist strap、field monitor、lead 和紧急通道已验证。"), t(locale, "Stop for failed/bypassed grounding or monitor and route to Plant Safety.", "grounding／monitor 失效或被繞過時停止並交 Plant Safety。", "grounding／monitor 失效或被绕过时停止并交 Plant Safety。")),
                    ),
                    (0.25, 0.47, 0.28),
                    7.1,
                ),
                Heading(t(locale, "Compatibility process", "相容性流程", "兼容性流程"), 1),
                NumberedList(
                    (
                        t(locale, "Identify the exact product/board revision and current released setup sheet.", "確認精確產品／board revision 及目前 released setup sheet。", "确认准确产品／board revision 和当前 released setup sheet。"),
                        t(locale, "Match the live inventory row to the exact PlantCode + fixture LineCode + Location.", "將即時庫存列比對精確 PlantCode＋治具 LineCode＋Location。", "将实时库存行匹配准确 PlantCode＋治具 LineCode＋Location。"),
                        t(locale, "Apply QualityApprovalRequired and SafetyApprovalRequired independently.", "分別套用 QualityApprovalRequired 與 SafetyApprovalRequired。", "分别应用 QualityApprovalRequired 与 SafetyApprovalRequired。"),
                        t(locale, "If fit is unproven, stop and route to Engineering/Quality; do not improvise or substitute.", "相容性未證實時停止並交 Engineering／Quality，不得自行調整或替代。", "兼容性未证实时停止并交 Engineering／Quality，不得自行调整或替代。"),
                    )
                ),
                Callout(
                    t(locale, "Released evidence only", "僅用已 release 證據", "仅用已 release 证据"),
                    (t(locale, "A catalog description, similar fixture, or inventory presence cannot prove revision fit or production release.", "目錄描述、類似治具或庫存存在都不能證明版本相容或生產放行。", "目录描述、类似治具或库存存在都不能证明版本兼容或生产放行。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4-5. Quality, safety, ESD, and accessibility", "4-5. Quality、Safety、ESD 與無障礙", "4-5. Quality、Safety、ESD 与无障碍"),
            blocks=(
                Heading(t(locale, "4. Quality and safety approval", "4. Quality 與 Safety 核准", "4. Quality 与 Safety 审批"), 1),
                Table(
                    (
                        t(locale, "Flag / condition", "旗標／條件", "标记／条件"),
                        t(locale, "Meaning", "意義", "意义"),
                        t(locale, "Required treatment", "必要處理", "必要处理"),
                    ),
                    (
                        ("QualityApprovalRequired = true", t(locale, "Fixture/setup/calibration/revision evidence needs Quality confirmation.", "治具／setup／校正／版本證據需 Quality 確認。", "治具／setup／校准／版本证据需 Quality 确认。"), t(locale, "State Pending and route to Quality; no bypass.", "標示 Pending 並交 Quality；不得繞過。", "标示 Pending 并交 Quality；不得绕过。")),
                        ("SafetyApprovalRequired = true", t(locale, "ESD, handling, lift, or plant safety risk needs Safety confirmation.", "ESD、搬運、抬舉或廠安風險需 Safety 確認。", "ESD、搬运、起吊或工厂安全风险需 Safety 确认。"), t(locale, "State Pending and route to Plant Safety; no use authorization.", "標示 Pending 並交 Plant Safety；不得授權使用。", "标示 Pending 并交 Plant Safety；不得授权使用。")),
                        (t(locale, "Failed daily ESD test", "每日 ESD 測試失敗", "每日 ESD 测试失败"), t(locale, "Active unsafe or unverified condition.", "進行中的不安全或未驗證狀態。", "进行中的不安全或未验证状态。"), t(locale, "Stop setup/use and use the site ESD emergency/escalation route.", "停止 setup／使用並走廠區 ESD 緊急升級。", "停止 setup／使用并走工厂 ESD 紧急升级。")),
                    ),
                    (0.32, 0.40, 0.28),
                    6.95,
                ),
                Heading(t(locale, "5. ESD and accessibility controls", "5. ESD 與無障礙控制", "5. ESD 与无障碍控制"), 1),
                BulletList(
                    (
                        t(locale, "Record daily ground impedance and wrist-strap results; calibrate ESD field monitors before Peak Ramp.", "記錄每日 ground impedance 與 wrist-strap 結果；Peak Ramp 前校正 ESD field monitor。", "记录每日 ground impedance 和 wrist-strap 结果；Peak Ramp 前校准 ESD field monitor。"),
                        t(locale, "Protect cables and leads, keep emergency access clear, and never bypass a monitor/interlock.", "保護線材，保持緊急通道暢通，不得繞過 monitor／interlock。", "保护线缆，保持紧急通道畅通，不得绕过 monitor／interlock。"),
                        t(locale, "Honor seated reach, two-person loading, lift-assist, and handling notes; stop if unsafe or unconfirmed.", "遵守坐姿取用、雙人裝載、lift-assist 與搬運備註；不安全或未確認時停止。", "遵守坐姿触达、双人装载、lift-assist 和搬运备注；不安全或未确认时停止。"),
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
                        (t(locale, "Identifiers", "識別碼", "标识码"), t(locale, "Exact PlantCode + fixture test-station LineCode; never a catalog PlantLineCode.", "精確 PlantCode＋治具測試站 LineCode；不可用 catalog PlantLineCode。", "准确 PlantCode＋治具测试站 LineCode；不可用 catalog PlantLineCode。")),
                        (t(locale, "Policy", "政策", "政策"), t(locale, "EquipmentType, product/board revision, released setup, ESD, Quality, Safety, and accessibility conditions.", "EquipmentType、產品／board revision、released setup、ESD、Quality、Safety 與無障礙條件。", "EquipmentType、产品／board revision、released setup、ESD、Quality、Safety 和无障碍条件。")),
                        (t(locale, "Live inventory", "即時庫存", "实时库存"), t(locale, "EquipmentID and positive UnitsAvailable from the exact station slice only.", "僅來自精確工站切片的 EquipmentID 及正 UnitsAvailable。", "仅来自准确工位切片的 EquipmentID 和正 UnitsAvailable。")),
                        (t(locale, "Outcome", "結果", "结果"), t(locale, "Conditional recommendation, one missing-input question, or no eligible positive-stock match.", "條件式推薦、詢問一項缺少輸入，或沒有合格正庫存相符。", "条件式推荐、询问一项缺失输入，或没有合格正库存匹配。")),
                    ),
                    (0.34, 0.66),
                    7.15,
                ),
                Heading(t(locale, "No-call rules", "不查詢規則", "不查询规则"), 1),
                BulletList(
                    (
                        t(locale, "Do not call inventory when PlantCode or station LineCode is missing, invalid, or only a catalog PlantLineCode.", "PlantCode 或工站 LineCode 缺少、無效或僅為 catalog PlantLineCode 時不得呼叫庫存。", "PlantCode 或工位 LineCode 缺失、无效或仅为 catalog PlantLineCode 时不得调用库存。"),
                        t(locale, "Do not substitute another plant/station, a zero-stock row, or an incompatible revision.", "不得替代其他廠／站、零庫存列或不相容版本。", "不得替代其他厂／位、零库存行或不兼容版本。"),
                        t(locale, "Do not order, reserve, approve, install, release, or promise availability.", "不得下單、預留、核准、安裝、放行或承諾有貨。", "不得下单、预留、审批、安装、放行或承诺有货。"),
                    )
                ),
                Callout(
                    t(locale, "Current tool result only", "只引用目前工具結果", "只引用当前工具结果"),
                    (t(locale, "This PDF's examples use FIX-XXXX and do not prove stock. A recommendation requires the current exact station tool result.", "本 PDF 範例使用 FIX-XXXX，不證明庫存；推薦須有目前精確工站工具結果。", "本 PDF 示例使用 FIX-XXXX，不证明库存；推荐须有当前准确工位工具结果。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7. Worked scenarios and governance", "7. 情境演練與治理", "7. 场景演练与治理"),
            blocks=(
                Heading(t(locale, "7. Illustrative fixture cases", "7. 治具情境", "7. 治具场景"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Required response", "必要回應", "必要响应"),
                    ),
                    (
                        (t(locale, "Exact plant/station; live FIX-XXXX has positive stock and released fit", "精確廠／站；即時 FIX-XXXX 正庫存且已 release 相容", "准确厂／位；实时 FIX-XXXX 正库存且已 release 兼容"), t(locale, "Recommend conditionally and cite FIX-XXXX, station, revision, policy section, and every approval/accessibility note.", "附條件推薦並引用 FIX-XXXX、工站、版本、政策章節及所有核准／無障礙備註。", "有条件推荐并引用 FIX-XXXX、工位、版本、政策章节和所有审批／无障碍备注。")),
                        (t(locale, "Exact slice is zero stock or no matching row", "精確切片為零庫存或無相符列", "准确切片为零库存或无匹配行"), t(locale, "State no eligible positive-stock match and route to the named specialist; never use another station.", "說明沒有合格正庫存相符並交指定專責窗口；不得用其他工站。", "说明没有合格正库存匹配并交指定专责窗口；不得用其他工位。")),
                        (t(locale, "Quality or Safety flag is pending", "Quality 或 Safety 旗標待處理", "Quality 或 Safety 标记待处理"), t(locale, "Keep the flag as a condition and do not infer approval from inventory presence.", "旗標持續列為條件，不得從庫存存在推論核准。", "标记持续列为条件，不得从库存存在推断审批。")),
                        (t(locale, "User gives TW-C2-L2-NET as LineCode", "使用者以 TW-C2-L2-NET 作為 LineCode", "用户以 TW-C2-L2-NET 作为 LineCode"), t(locale, "Explain that it is a catalog PlantLineCode, request the actual fixture station, and make no inventory call.", "說明它是 catalog PlantLineCode，要求實際治具工站，不呼叫庫存。", "说明它是 catalog PlantLineCode，要求实际治具工位，不调用库存。")),
                    ),
                    (0.40, 0.60),
                    6.9,
                ),
                Heading(t(locale, "Governance and closure", "治理與結案", "治理与关闭"), 1),
                BulletList(
                    (
                        t(locale, "Review catalogue, station codes, approvals, ESD controls, and source precedence after a material change.", "重大異動後覆核目錄、工站碼、核准、ESD 控制及來源優先序。", "重大变更后复核目录、工位码、审批、ESD 控制和来源优先级。"),
                        t(locale, "Keep an exception open until its responsible owner records a verified outcome and follow-up control.", "例外須由負責 owner 記錄驗證結果與後續控制後才結案。", "异常须由负责 owner 记录验证结果和后续控制后才关闭。"),
                        t(locale, "A closed record identifies approver, effective time, source evidence, station, product revision, and next sample.", "已結紀錄須識別核准人、生效時間、來源證據、工站、產品版本及下一抽樣。", "已结记录须标识审批人、生效时间、来源证据、工位、产品版本和下一抽样。"),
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
                        (t(locale, "Can a PlantLineCode replace a fixture LineCode?", "PlantLineCode 可以取代治具 LineCode 嗎？", "PlantLineCode 可以替代治具 LineCode 吗？"), t(locale, "No. Ask for the exact PlantCode and fixture test-station LineCode.", "不可以。要求精確 PlantCode 與治具測試站 LineCode。", "不可以。要求准确 PlantCode 与治具测试站 LineCode。")),
                        (t(locale, "Does a positive row equal approval?", "正庫存列等於核准嗎？", "正库存行等于审批吗？"), t(locale, "No. Apply both live Quality and Safety flags independently.", "不等於。須分別套用即時 Quality 與 Safety 旗標。", "不等于。须分别应用实时 Quality 和 Safety 标记。")),
                        (t(locale, "Can this PDF prove availability?", "本 PDF 可證明有貨嗎？", "本 PDF 可证明有货吗？"), t(locale, "No. Use the current exact-station inventory tool result.", "不可以。只可使用目前精確工站庫存工具結果。", "不可以。仅可使用当前准确工位库存工具结果。")),
                        (t(locale, "Can an agent bypass a failed ESD result?", "agent 可繞過失敗 ESD 結果嗎？", "agent 可绕过失败 ESD 结果吗？"), t(locale, "No. Stop and route through Plant Safety.", "不可以。停止並交 Plant Safety。", "不可以。停止并交 Plant Safety。")),
                    ),
                    (0.45, 0.55),
                    7.0,
                ),
                Heading(t(locale, "Contacts and review", "聯絡與覆核", "联系与复核"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Route", "路徑", "路径"),
                    ),
                    (
                        (t(locale, "Fixture, AOI, revision, or quality evidence", "治具、AOI、版本或品質證據", "治具、AOI、版本或质量证据"), "quality-escalation@tailwindtraders.com / 7101"),
                        (t(locale, "ESD, unsafe reach, handling, or plant safety", "ESD、不安全取用、搬運或廠安", "ESD、不安全触达、搬运或工厂安全"), "plant-safety@tailwindtraders.com / 7119"),
                    ),
                    (0.46, 0.54),
                    7.15,
                ),
                Callout(
                    t(locale, "Review and source control", "覆核與來源控制", "复核与来源控制"),
                    (
                        t(
                            locale,
                            "Review after fixture catalogue, station, setup, ESD, product revision, approval, or site changes. Keep superseded copies read-only after the effective date is confirmed.",
                            "治具目錄、工站、setup、ESD、產品版本、核准或廠區異動後覆核；生效日確認後舊版維持唯讀。",
                            "治具目录、工位、setup、ESD、产品版本、审批或工厂变更后复核；生效日确认后旧版保持只读。",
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
        "LineCode",
        "UnitsAvailable > 0",
        "QualityApprovalRequired",
        "SafetyApprovalRequired",
        "TW-N1",
        "C2-AOI-01",
        "FIX-XXXX",
        "quality-escalation@tailwindtraders.com / 7101",
        "plant-safety@tailwindtraders.com / 7119",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Electronics Manufacturing BU | Approved fixture and ESD policy | Version 2.0",
            "Tailwind Traders 電子製造事業部｜核准治具與 ESD 政策｜2.0 版",
            "Tailwind Traders 电子制造事业部｜获批治具与 ESD 政策｜2.0 版",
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
            "Released setup, fixture inventory, calibration/ESD, quality, safety, and plant source systems.",
            "已 release setup、治具庫存、校正／ESD、品質、安全及廠區來源系統。",
            "已 release setup、治具库存、校准／ESD、质量、安全及工厂来源系统。",
        ),
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification=t(locale, "Internal fixture and ESD policy", "內部治具與 ESD 政策", "内部治具与 ESD 政策"),
        banner_color="#1E3342",
        accent_color="#C87A19",
        subheading_color="#75541A",
        table_header_color="#1E3342",
        cover_header_gap=18.0,
    )
