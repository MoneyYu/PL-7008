"""Structured multilingual content for the Electronics Peak Ramp Playbook."""

from __future__ import annotations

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


def t(locale: str, en: str, zh_tw: str, zh_cn: str) -> str:
    return (en, zh_tw, zh_cn)[LOCALE_INDEX[locale]]


def playbook_document(locale: str) -> HandbookDocument:
    if locale not in LOCALE_INDEX:
        raise ValueError(f"unknown Electronics playbook locale: {locale}")

    title = t(locale, "Peak Ramp Playbook", "Peak Ramp 作戰手冊", "Peak Ramp 作战手册")
    author = "Tailwind Traders Electronics Manufacturing BU"
    document_id = "TT-ELM-OPS-001"
    owner = t(
        locale,
        "Electronics Manufacturing Operations",
        "電子製造事業部營運",
        "电子制造事业部运营",
    )
    applies_to = t(
        locale,
        "TW-N1, TW-C2, TW-S3, MY-P4, HQ, R&D, and the daily Peak Ramp control room",
        "TW-N1、TW-C2、TW-S3、MY-P4、HQ、R&D 及每日 Peak Ramp control room",
        "TW-N1、TW-C2、TW-S3、MY-P4、HQ、R&D 及每日 Peak Ramp control room",
    )

    pages = (
        HandbookPage(
            title=t(locale, "Playbook overview", "作戰手冊總覽", "作战手册总览"),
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
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and before each Peak Shipment calendar", "每年及每次 Peak Shipment 行事曆前", "每年及每次 Peak Shipment 日历前")),
                    ),
                    (0.34, 0.66),
                    7.45,
                ),
                Heading(t(locale, "Controlled purpose", "受控目的", "受控目的"), 2),
                Paragraph(
                    t(
                        locale,
                        "This Playbook coordinates plant, line, fixture, quality, safety, material, and owner evidence through the freeze, changeover, and Peak Shipment Week.",
                        "本手冊統籌 freeze、changeover 與 Peak Shipment Week 期間的廠區、產線、治具、品質、安全、物料及負責人證據。",
                        "本手册统筹 freeze、changeover 与 Peak Shipment Week 期间的工厂、产线、治具、质量、安全、物料和负责人证据。",
                    )
                ),
                BulletList(
                    (
                        t(locale, "Readiness is a planning signal, not release approval.", "Readiness 是規劃訊號，不等於放行核准。", "Readiness 是规划信号，不等于放行审批。"),
                        t(locale, "Use only released setup, verified ESD controls, and evidence from the current source system.", "僅可使用已 release setup、已驗證 ESD 控制及目前來源系統的證據。", "仅可使用已 release setup、已验证 ESD 控制和当前来源系统的证据。"),
                        t(locale, "An agent or control-room note cannot create stock, clear a quality hold, authorize a fixture, or promise shipment.", "agent 或 control-room 記錄不能建立庫存、解除品質 hold、授權治具或承諾出貨。", "agent 或 control-room 记录不能创建库存、解除质量 hold、授权治具或承诺出货。"),
                    )
                ),
                Callout(
                    t(locale, "Safety boundary", "安全界線", "安全边界"),
                    (
                        t(
                            locale,
                            "Use the site emergency, ESD, Andon, and line-stop process immediately when a hazardous condition or failed control is present. Do not wait for a scheduled report.",
                            "發生危險狀況或控制失效時，立即使用廠區緊急、ESD、Andon 與停線流程，不得等待排程報告。",
                            "发生危险状况或控制失效时，立即使用工厂紧急、ESD、Andon 与停线流程，不得等待计划报告。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Event window and control cadence", "1. 活動期間與控制節奏", "1. 活动期间与控制节奏"),
            blocks=(
                Heading(t(locale, "1. Event window", "1. 活動期間", "1. 活动期间"), 1),
                Table(
                    (
                        t(locale, "Period", "期間", "期间"),
                        t(locale, "Controlled dates", "受控日期", "受控日期"),
                        t(locale, "Required control", "必要控制", "必要控制"),
                    ),
                    (
                        (t(locale, "Freeze", "Freeze", "Freeze"), "October 12-14", t(locale, "No unapproved change; record the outgoing and incoming setup revision.", "禁止未核准變更；記錄切換前後 setup 版本。", "禁止未审批变更；记录切换前后 setup 版本。")),
                        (t(locale, "Changeover", "Changeover", "Changeover"), "October 12-14", t(locale, "Released fixture, ESD verification, material, safety, and quality evidence.", "released fixture、ESD 驗證、物料、安全與品質證據。", "released fixture、ESD 验证、物料、安全与质量证据。")),
                        (t(locale, "Peak Shipment Week", "Peak Shipment Week", "Peak Shipment Week"), "October 15-21", t(locale, "One daily control room across four FATP plants, HQ, and R&D.", "四座 FATP 廠、HQ 與 R&D 共用每日 control room。", "四座 FATP 厂、HQ 与 R&D 共用每日 control room。")),
                        (t(locale, "Daily handoff", "每日交接", "每日交接"), t(locale, "Before each Day/Night handoff", "每次 Day/Night 交接前", "每次 Day/Night 交接前"), t(locale, "Owner, release state, material risk, yield risk, open ReportID, and next checkpoint.", "owner、release 狀態、物料／yield 風險、未結 ReportID 與下一查核點。", "owner、release 状态、物料／yield 风险、未结 ReportID 与下一检查点。")),
                    ),
                    (0.25, 0.22, 0.53),
                    7.25,
                ),
                Heading(t(locale, "Control room rhythm", "Control room 節奏", "Control room 节奏"), 2),
                BulletList(
                    (
                        t(locale, "Start with plant/line identity, shift-start date, shift owner, and relief coverage.", "先確認廠／線識別、班次開始日、班別負責人與替補涵蓋。", "先确认厂／线识别、班次开始日、班次负责人和替补覆盖。"),
                        t(locale, "Review the released setup, fixture, ESD result, material status, yield, open incidents, and approval state.", "覆核 released setup、fixture、ESD 結果、物料、yield、未結事件及核准狀態。", "复核 released setup、fixture、ESD 结果、物料、yield、未结事件和审批状态。"),
                        t(locale, "Close with an accountable owner and a measurable next checkpoint—never an unsupported promise.", "以可追責 owner 與可衡量下一查核點結尾，不得使用無來源承諾。", "以可追责 owner 和可衡量下一检查点结束，不得使用无来源承诺。"),
                    )
                ),
                Callout(
                    t(locale, "No calendar drift", "不得移動日期", "不得移动日期"),
                    (t(locale, "A Night Shift uses its shift-start date. A shift that starts October 21 remains an October 21 shift after midnight.", "Night Shift 以班次開始日判定；10 月 21 日開始的班次過午夜後仍屬 10 月 21 日。", "Night Shift 按班次开始日判定；10 月 21 日开始的班次过午夜后仍属于 10 月 21 日。"),),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2. Plant, line, station, and shift coverage", "2. 廠區、產線、工站與班別涵蓋", "2. 工厂、产线、工位与班次覆盖"),
            blocks=(
                Heading(t(locale, "2. Plant scope", "2. 廠區範圍", "2. 工厂范围"), 1),
                Table(
                    (
                        t(locale, "PlantCode", "PlantCode", "PlantCode"),
                        t(locale, "Site", "廠區", "工厂"),
                        t(locale, "Peak focus", "Peak 重點", "Peak 重点"),
                    ),
                    (
                        ("TW-N1", t(locale, "Taoyuan FATP", "桃園 FATP 廠", "桃园 FATP 厂"), t(locale, "AI Server, Network, Power, Automotive Electronics, Edge & IoT", "AI Server、網通、電源、車用電子、Edge & IoT", "AI Server、网络、电源、汽车电子、Edge & IoT")),
                        ("TW-C2", t(locale, "Hsinchu FATP", "新竹 FATP 廠", "新竹 FATP 厂"), t(locale, "Five product families across Day / Night coverage", "五類產品的 Day/Night 涵蓋", "五类产品的 Day/Night 覆盖")),
                        ("TW-S3", t(locale, "Kaohsiung FATP", "高雄 FATP 廠", "高雄 FATP 厂"), t(locale, "Power, FATP, and quality-controlled readiness", "電源、FATP 與品質控制 readiness", "电源、FATP 与质量控制 readiness")),
                        ("MY-P4", t(locale, "Penang FATP", "檳城 FATP 廠", "槟城 FATP 厂"), t(locale, "Network, Power, Automotive Electronics, and IoT ramp", "網通、電源、車用電子與 IoT ramp", "网络、电源、汽车电子与 IoT ramp")),
                    ),
                    (0.18, 0.28, 0.54),
                    7.2,
                ),
                Heading(t(locale, "Identifier boundary", "識別碼界線", "标识码边界"), 1),
                Table(
                    (
                        t(locale, "Context", "情境", "场景"),
                        t(locale, "Identifier", "識別碼", "标识码"),
                        t(locale, "Use", "用途", "用途"),
                    ),
                    (
                        (t(locale, "Catalog / product knowledge", "目錄／產品 knowledge", "目录／产品 knowledge"), "PlantLineCode (20)", t(locale, "Exact product-line anchor, e.g. TW-C2-L2-NET.", "精確產品線錨點，例如 TW-C2-L2-NET。", "准确产品线锚点，例如 TW-C2-L2-NET。")),
                        (t(locale, "Fixture / ESD inventory", "治具／ESD 庫存", "治具／ESD 库存"), "LineCode (60 test stations)", t(locale, "Exact fixture test-station anchor, e.g. C2-AOI-01.", "精確治具測試站錨點，例如 C2-AOI-01。", "准确治具测试站锚点，例如 C2-AOI-01。")),
                    ),
                    (0.28, 0.30, 0.42),
                    7.2,
                ),
                Callout(
                    t(locale, "Never map one identifier to another", "不得任意映射識別碼", "不得任意映射标识码"),
                    (
                        t(
                            locale,
                            "L2-NET is a catalog line segment, not C2-AOI-01. Do not convert a PlantLineCode to a fixture LineCode or borrow a condition from another station.",
                            "L2-NET 是目錄產線片段，不是 C2-AOI-01；不得將 PlantLineCode 轉成治具 LineCode 或借用其他工站條件。",
                            "L2-NET 是目录产线片段，不是 C2-AOI-01；不得将 PlantLineCode 转成治具 LineCode 或借用其他工位条件。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. Changeover controls", "3. Changeover 控制", "3. Changeover 控制"),
            blocks=(
                Heading(t(locale, "3. Released setup rule", "3. Released setup 規則", "3. Released setup 规则"), 1),
                Table(
                    (
                        t(locale, "Gate", "閘門", "门控"),
                        t(locale, "Evidence before use", "使用前證據", "使用前证据"),
                        t(locale, "Stop condition", "停線條件", "停线条件"),
                    ),
                    (
                        (t(locale, "Line recipe", "Line recipe", "Line recipe"), t(locale, "Released setup and current board / assembly revision.", "已 release setup 與目前 board／assembly revision。", "已 release setup 与当前 board／assembly revision。"), t(locale, "Draft, expired, mismatched, or absent release.", "Draft、過期、不相符或缺少 release。", "Draft、过期、不匹配或缺少 release。")),
                        (t(locale, "Fixture", "Fixture", "Fixture"), t(locale, "Approved fixture, current revision, calibration/interlock evidence.", "核准 fixture、目前版本、校正／interlock 證據。", "获批 fixture、当前版本、校准／interlock 证据。"), t(locale, "Quality or safety approval pending; unsafe fit or no setup sheet.", "Quality 或 Safety 待核准、不安全相容或缺 setup sheet。", "Quality 或 Safety 待审批、不安全兼容或缺 setup sheet。")),
                        (t(locale, "ESD grounding", "ESD grounding", "ESD grounding"), t(locale, "Daily impedance, wrist-strap test, monitor and lead result.", "每日 impedance、wrist-strap、monitor 與 lead 結果。", "每日 impedance、wrist-strap、monitor 与 lead 结果。"), t(locale, "Failed or unverified grounding or bypassed monitor.", "grounding 失敗／未驗證或繞過 monitor。", "grounding 失败／未验证或绕过 monitor。")),
                        (t(locale, "Materials", "Materials", "Materials"), t(locale, "Lot, quantity, next-shift coverage, and owner.", "批次、數量、下一班涵蓋及負責人。", "批次、数量、下一班覆盖和负责人。"), t(locale, "Shortage, wrong lot, or unexplained line-down risk.", "短缺、錯批或無法解釋 line-down 風險。", "短缺、错批或无法解释 line-down 风险。")),
                    ),
                    (0.22, 0.47, 0.31),
                    6.95,
                ),
                Heading(t(locale, "Changeover sequence", "Changeover 順序", "Changeover 顺序"), 2),
                NumberedList(
                    (
                        t(locale, "Identify plant, exact catalog line and fixture station, board/revision, released setup, and shift owner.", "確認廠區、精確目錄線與治具工站、board/revision、released setup 及班別 owner。", "确认工厂、准确目录线与治具工位、board/revision、released setup 和班次 owner。"),
                        t(locale, "Contain the old setup; verify fixture/ESD/material gates and record the incoming revision.", "隔離舊 setup，驗證 fixture／ESD／物料閘門並記錄新版本。", "隔离旧 setup，验证 fixture／ESD／物料门控并记录新版本。"),
                        t(locale, "Run only the released verification/first-piece check and retain its evidence.", "僅執行已 release 驗證／首件檢查並保留證據。", "仅执行已 release 验证／首件检查并保留证据。"),
                        t(locale, "Do not hand off until open approval or safety/quality holds are named and owned.", "核准、safety 或 quality hold 未具名與指派 owner 前不得交接。", "审批、safety 或 quality hold 未命名并指定 owner 前不得交接。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4. Ramp readiness and evidence", "4. Ramp readiness 與證據", "4. Ramp readiness 与证据"),
            blocks=(
                Heading(t(locale, "4. Readiness review", "4. Readiness 覆核", "4. Readiness 复核"), 1),
                Table(
                    (
                        t(locale, "Signal", "訊號", "信号"),
                        t(locale, "Source", "來源", "来源"),
                        t(locale, "Decision rule", "決策規則", "决策规则"),
                    ),
                    (
                        ("UnitsAvailable", t(locale, "Live fixture inventory", "即時治具庫存", "实时治具库存"), t(locale, "Keep only positive stock for the exact plant + fixture LineCode.", "僅保留精確廠區＋治具 LineCode 的正庫存。", "仅保留准确工厂＋治具 LineCode 的正库存。")),
                        ("Yield", t(locale, "Verified production record", "已驗證生產紀錄", "已验证生产记录"), t(locale, "A yield drop below the stop threshold requires containment and escalation.", "Yield 低於停線門檻時須隔離並升級。", "Yield 低于停线阈值时须隔离并升级。")),
                        ("PeakReadiness", t(locale, "Catalog field", "目錄欄位", "目录字段"), t(locale, "Planning flag only; not a quality, safety, fixture, or shipment release.", "僅為規劃旗標，不是 quality、safety、fixture 或出貨放行。", "仅为规划标记，不是 quality、safety、fixture 或发货放行。")),
                        ("Material", t(locale, "Lot / supply record", "批次／供應紀錄", "批次／供应记录"), t(locale, "Escalate a shortage before promising quantity or shipment date.", "短缺時先升級，不得承諾產量或出貨日。", "短缺时先升级，不得承诺产量或发货日。")),
                    ),
                    (0.23, 0.30, 0.47),
                    7.15,
                ),
                Heading(t(locale, "Evidence package", "證據包", "证据包"), 2),
                BulletList(
                    (
                        t(locale, "PlantCode, exact catalog PlantLineCode or fixture LineCode, shift-start date, SKU/board revision, lot, setup/fixture revision, and ReportID.", "PlantCode、精確目錄 PlantLineCode 或治具 LineCode、班次開始日、SKU／board revision、lot、setup／fixture version 及 ReportID。", "PlantCode、准确目录 PlantLineCode 或治具 LineCode、班次开始日、SKU／board revision、lot、setup／fixture version 和 ReportID。"),
                        t(locale, "Owner, decision time, release / hold state, material and yield risk, and measurable next checkpoint.", "owner、決策時間、release／hold 狀態、物料與 yield 風險及可衡量下一查核點。", "owner、决策时间、release／hold 状态、物料和 yield 风险以及可衡量下一检查点。"),
                        t(locale, "Do not copy sensitive employee, access-control, customer, payroll, or unrelated private data into an operating record.", "營運紀錄不得複製敏感員工、門禁、顧客、薪資或無關個資。", "运营记录不得复制敏感员工、门禁、顾客、薪资或无关个人数据。"),
                    )
                ),
                Callout(
                    t(locale, "Readiness does not release", "Readiness 不等於放行", "Readiness 不等于放行"),
                    (t(locale, "Only the authorized Quality/Safety/Operations owner may clear a release gate after checking the source evidence. A summary, flag, or agent answer cannot clear it.", "只有獲授權 Quality／Safety／Operations owner 能在核對來源證據後解除放行閘門；摘要、旗標或 agent 回覆不能代為解除。", "只有获授权 Quality／Safety／Operations owner 能在核对来源证据后解除放行门控；摘要、标记或 agent 回复不能代为解除。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Incident and evidence rules", "5. 事件與證據規則", "5. 事件与证据规则"),
            blocks=(
                Heading(t(locale, "5. Priority matrix", "5. 優先級矩陣", "5. 优先级矩阵"), 1),
                Table(
                    (
                        t(locale, "IncidentType", "IncidentType", "IncidentType"),
                        t(locale, "Priority", "Priority", "Priority"),
                        t(locale, "First action", "第一動作", "第一动作"),
                    ),
                    (
                        ("Safety/ESD event", "Urgent", t(locale, "Stop; protect people/equipment; use site safety/ESD channel immediately.", "停線、保護人員／設備，立即使用廠區 Safety／ESD 通道。", "停线、保护人员／设备，立即使用工厂 Safety／ESD 通道。")),
                        ("Yield drop", "Urgent", t(locale, "Contain WIP; preserve lot/evidence; assign Quality owner before the next handoff.", "隔離 WIP、保留批次／證據，下一次交接前指派 Quality owner。", "隔离 WIP、保留批次／证据，下一次交接前指定 Quality owner。")),
                        ("Line stop", "Standard", t(locale, "Record affected line, cause, released setup, owner, and recovery checkpoint.", "記錄受影響線、原因、released setup、owner 與回復查核點。", "记录受影响线、原因、released setup、owner 与恢复检查点。")),
                        ("AOI false reject", "Standard", t(locale, "Retain first-piece/reject evidence and route to Quality escalation.", "保留首件／false-reject 證據並交 Quality escalation。", "保留首件／false-reject 证据并交 Quality escalation。")),
                        ("Material shortage", "Standard", t(locale, "Quantify next-shift risk and escalate without promising a shipment date.", "量化下一班風險並升級，不得承諾出貨日。", "量化下一班风险并升级，不得承诺发货日。")),
                        ("Other", "Standard", t(locale, "Name source, impact, owner, and next checkpoint.", "具名來源、影響、owner 與下一查核點。", "注明来源、影响、owner 和下一检查点。")),
                    ),
                    (0.31, 0.16, 0.53),
                    6.8,
                ),
                Heading(t(locale, "Source-bounded incident response", "有來源界線的事件回應", "有来源边界的事件响应"), 2),
                BulletList(
                    (
                        t(locale, "Cite the verified row, section, setup, or control-room record; never invent production evidence.", "引用已驗證資料列、章節、setup 或 control-room 紀錄；不得臆造生產證據。", "引用已验证数据行、章节、setup 或 control-room 记录；不得臆造生产证据。"),
                        t(locale, "Do not downgrade a Critical/Urgent control to a routine report because a workflow is slow.", "不得因 workflow 慢而把 Critical／Urgent 控制降為例行報告。", "不得因 workflow 慢而将 Critical／Urgent 控制降为例行报告。"),
                        t(locale, "A ticket, workflow, or agent response is not the emergency response itself.", "工單、workflow 或 agent 回覆本身不是緊急處置。", "工单、workflow 或 agent 回复本身不是紧急处置。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "6. Day/Night handoff and ownership", "6. Day/Night 交接與責任", "6. Day/Night 交接与责任"),
            blocks=(
                Heading(t(locale, "6. Handoff template", "6. 交接範本", "6. 交接模板"), 1),
                Table(
                    (
                        t(locale, "Field", "欄位", "字段"),
                        t(locale, "Required handoff content", "必要交接內容", "必要交接内容"),
                    ),
                    (
                        (t(locale, "Scope", "範圍", "范围"), t(locale, "PlantCode, exact line/station type, shift-start date, outgoing/incoming owner.", "PlantCode、精確線／工站類型、班次開始日、交接前後 owner。", "PlantCode、准确线／工位类型、班次开始日、交接前后 owner。")),
                        (t(locale, "Setup and fixture", "Setup 與治具", "Setup 与治具"), t(locale, "Released recipe/setup, fixture revision, ESD/calibration result, and physical location.", "released recipe／setup、fixture revision、ESD／校正結果及實體位置。", "released recipe／setup、fixture revision、ESD／校准结果和实体位置。")),
                        (t(locale, "Operations", "營運", "运营"), t(locale, "Build quantity, yield, material runway, line-down time, and open ReportID values.", "產量、yield、物料涵蓋、line-down 時間及未結 ReportID。", "产量、yield、物料覆盖、line-down 时间和未结 ReportID。")),
                        (t(locale, "Approval / risk", "核准／風險", "审批／风险"), t(locale, "Quality/Safety/Engineering hold state, owner, decision time, and next gate.", "Quality／Safety／Engineering hold 狀態、owner、決策時間與下一 gate。", "Quality／Safety／Engineering hold 状态、owner、决策时间和下一 gate。")),
                    ),
                    (0.27, 0.73),
                    7.1,
                ),
                Heading(t(locale, "Ownership rule", "責任規則", "责任规则"), 1),
                BulletList(
                    (
                        t(locale, "Every open risk has one accountable owner and one next checkpoint.", "每個未結風險需有一位可追責 owner 與一個下一查核點。", "每个未结风险需有一位可追责 owner 和一个下一检查点。"),
                        t(locale, "A shift change does not reset the incident age, priority, evidence, or hold state.", "班別變更不得重置事件時間、優先級、證據或 hold 狀態。", "班次变更不得重置事件时长、优先级、证据或 hold 状态。"),
                        t(locale, "Escalate if the incoming owner cannot confirm the same source record or physical containment.", "接班 owner 無法確認相同來源紀錄或實體隔離時須升級。", "接班 owner 无法确认相同来源记录或实体隔离时须升级。"),
                    )
                ),
                Callout(
                    t(locale, "Unresolved hold", "未解除 hold", "未解除 hold"),
                    (t(locale, "Carry unresolved holds across every shift. Do not resume, release, or ship because a handoff document is complete; the authorized gate remains required.", "未解除 hold 必須跨班保留；交接文件完成不代表可重啟、放行或出貨，仍須獲授權 gate。", "未解除 hold 必须跨班保留；交接文件完成不代表可重启、放行或发货，仍须获授权 gate。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7. Governance, service levels, and change control", "7. 治理、服務層級與變更控制", "7. 治理、服务级别与变更控制"),
            blocks=(
                Heading(t(locale, "Service and evidence controls", "服務與證據控制", "服务与证据控制"), 1),
                Table(
                    (
                        t(locale, "Control", "控制", "控制"),
                        t(locale, "Required behavior", "必要行為", "必要行为"),
                    ),
                    (
                        (t(locale, "Acknowledgement", "確認", "确认"), t(locale, "Route the issue in the active shift and name the next committed handoff.", "於進行班次內分派事件並指定下一個既定交接。", "在当前班次内分派事件并指定下一次既定交接。")),
                        (t(locale, "Urgent escalation", "緊急升級", "紧急升级"), t(locale, "Safety/ESD and yield-drop conditions bypass the scheduled report cadence.", "Safety／ESD 與 yield-drop 不受排程回報節奏限制。", "Safety／ESD 与 yield-drop 不受计划报告节奏限制。")),
                        (t(locale, "Source precedence", "來源優先序", "来源优先级"), t(locale, "Use the released policy, current inventory/incident row, and approved calendar; a newer effective control wins.", "使用已 release 政策、目前庫存／事件列及核准行事曆；較新且已生效控制優先。", "使用已 release 政策、当前库存／事件行和获批日历；较新且已生效控制优先。")),
                        (t(locale, "Change review", "變更覆核", "变更复核"), t(locale, "Quality, Operations, Engineering, ESD Safety, and HR review material changes in their scope.", "Quality、Operations、Engineering、ESD Safety 與 HR 依範圍審核重大變更。", "Quality、Operations、Engineering、ESD Safety 与 HR 按范围审核重大变更。")),
                    ),
                    (0.31, 0.69),
                    7.3,
                ),
                Heading(t(locale, "Exception closure", "例外結案", "异常关闭"), 2),
                BulletList(
                    (
                        t(locale, "Keep an exception open until the responsible owner records a verified outcome and any follow-up control.", "例外須由負責人記錄驗證結果與後續控制後才結案。", "异常须由负责人记录验证结果和后续控制后才关闭。"),
                        t(locale, "Closed evidence identifies approver, effective time, source, plant/line/station, and affected lot/scope.", "已結證據須列核准人、生效時間、來源、廠／線／工站及受影響批次／範圍。", "已结证据须列审批人、生效时间、来源、厂／线／工位和受影响批次／范围。"),
                        t(locale, "Retain the reason when a proposed remedy is rejected; do not overwrite the original request.", "建議處置遭退回時保留原因，不覆寫原申請。", "建议处置被退回时保留原因，不覆盖原申请。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "8. Worked Peak Ramp scenarios", "8. Peak Ramp 情境演練", "8. Peak Ramp 场景演练"),
            blocks=(
                Heading(t(locale, "Worked decisions", "演練決策", "演练决策"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Controlled response", "受控回應", "受控响应"),
                    ),
                    (
                        (t(locale, "Wrist-strap monitor fails during changeover", "Changeover 時 wrist-strap monitor 失效", "Changeover 时 wrist-strap monitor 失效"), t(locale, "Stop, preserve the failed-test evidence, replace only with approved/verified gear, and route active ESD conditions to Plant Safety.", "停線、保留失效測試證據，只用核准且已驗證設備替換，並將進行中 ESD 交 Plant Safety。", "停线、保留失效测试证据，只用获批且已验证设备替换，并将进行中 ESD 交 Plant Safety。")),
                        (t(locale, "AOI false-reject rate rises after recipe update", "Recipe 更新後 AOI false-reject 上升", "Recipe 更新后 AOI false-reject 上升"), t(locale, "Retain first-piece/reject evidence, confirm released recipe, assign Quality owner, and route to quality escalation.", "保留首件／reject 證據、確認 released recipe、指派 Quality owner 並轉 quality escalation。", "保留首件／reject 证据、确认 released recipe、指定 Quality owner 并转 quality escalation。")),
                        (t(locale, "Next two shifts face material shortage", "下兩班面臨物料短缺", "下两个班次面临物料短缺"), t(locale, "State the verified runway, owner, and next checkpoint; do not promise a build quantity or shipment date.", "說明已驗證涵蓋、owner 與下一查核點；不得承諾產量或出貨日。", "说明已验证覆盖、owner 与下一检查点；不得承诺产量或发货日。")),
                        (t(locale, "Catalog line and fixture station codes are mixed", "目錄線與治具工站碼混用", "目录线与治具工位码混用"), t(locale, "Stop, keep the source contexts separate, ask for PlantCode + exact fixture test-station LineCode, and do not query on a catalog code.", "停止，分離來源情境，要求 PlantCode＋精確治具測試站 LineCode；不得以 catalog code 查詢。", "停止，分离来源场景，要求 PlantCode＋准确治具测试站 LineCode；不得以 catalog code 查询。")),
                    ),
                    (0.40, 0.60),
                    6.95,
                ),
                Heading(t(locale, "Decision boundary", "決策界線", "决策边界"), 1),
                Paragraph(
                    t(
                        locale,
                        "The Playbook supports a policy answer and handoff; a live catalog row, fixture inventory row, quality result, ESD record, or approval system remains required for exact operational decisions.",
                        "本手冊支援政策回答與交接；確切營運決策仍須即時目錄列、治具庫存列、品質結果、ESD 紀錄或核准系統。",
                        "本手册支持政策回答与交接；准确运营决策仍须实时目录行、治具库存行、质量结果、ESD 记录或审批系统。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "9. FAQ and specialist contacts", "9. FAQ 與專責聯絡", "9. FAQ 与专责联系"),
            blocks=(
                Heading(t(locale, "Frequently asked questions", "常見問題", "常见问题"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Answer", "答案", "答案"),
                    ),
                    (
                        (t(locale, "When is Peak Shipment Week?", "Peak Shipment Week 是何時？", "Peak Shipment Week 是何时？"), t(locale, "October 15-21, following October 12-14 freeze and changeover.", "10 月 15-21 日，前置 freeze／changeover 為 10 月 12-14 日。", "10 月 15-21 日，前置 freeze／changeover 为 10 月 12-14 日。")),
                        (t(locale, "Which incident is Urgent?", "哪些事件為 Urgent？", "哪些事件为 Urgent？"), t(locale, "Safety/ESD event and Yield drop.", "Safety/ESD event 與 Yield drop。", "Safety/ESD event 与 Yield drop。")),
                        (t(locale, "Can PeakReadiness release a line?", "PeakReadiness 可以放行產線嗎？", "PeakReadiness 可以放行产线吗？"), t(locale, "No. It is a catalog field, not release approval.", "不可以。它只是目錄欄位，不是 release 核准。", "不可以。它只是目录字段，不是 release 审批。")),
                        (t(locale, "May an agent reserve a fixture?", "agent 可以預留治具嗎？", "agent 可以预留治具吗？"), t(locale, "No. It may only recommend from positive stock after policy checks and keep approvals pending.", "不可以。僅可在政策檢查後從正庫存推薦，核准仍為 Pending。", "不可以。仅可在政策检查后从正库存推荐，审批仍为 Pending。")),
                    ),
                    (0.43, 0.57),
                    7.0,
                ),
                Heading(t(locale, "Specialist routes", "專責路徑", "专责路径"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Contact", "聯絡", "联系"),
                    ),
                    (
                        (t(locale, "Yield, AOI, false reject, quality evidence", "Yield、AOI、false reject、品質證據", "Yield、AOI、false reject、质量证据"), "quality-escalation@tailwindtraders.com / 7101"),
                        (t(locale, "ESD, plant safety, unsafe reach/handling", "ESD、廠區安全、伸取／搬運風險", "ESD、工厂安全、触达／搬运风险"), "plant-safety@tailwindtraders.com / 7119"),
                    ),
                    (0.48, 0.52),
                    7.1,
                ),
                Callout(
                    t(locale, "Escalation contact, not workflow destination", "升級聯絡，不是 workflow 寄送目的地", "升级联系，不是 workflow 发送目的地"),
                    (
                        t(
                            locale,
                            "These contacts support policy escalation only. Do not replace an approved Workflow destination with either specialist address.",
                            "兩個聯絡僅供政策升級；不得把其中一個取代為核准 Workflow 的寄送目的地。",
                            "两个联系仅供政策升级；不得用其中一个替代获批 Workflow 的发送目的地。",
                        ),
                    ),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        "October 12-14",
        "October 15-21",
        "Peak Shipment Week",
        "PlantLineCode",
        "LineCode",
        "Safety/ESD event",
        "Yield drop",
        "quality-escalation@tailwindtraders.com / 7101",
        "plant-safety@tailwindtraders.com / 7119",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Electronics Manufacturing BU | Peak Shipment Week | Operations playbook | Version 2.0",
            "Tailwind Traders 電子製造事業部｜Peak Shipment Week｜營運作戰手冊｜2.0 版",
            "Tailwind Traders 电子制造事业部｜Peak Shipment Week｜运营作战手册｜2.0 版",
        ),
        author=author,
        document_id=document_id,
        version="2.0",
        effective_date="2026-01-01",
        owner=owner,
        review_cycle=t(locale, "Annual and before each Peak Shipment calendar", "每年及每次 Peak Shipment 行事曆前", "每年及每次 Peak Shipment 日历前"),
        applies_to=applies_to,
        system_of_record=t(
            locale,
            "Released production, fixture inventory, incident, quality, ESD, and approved calendar systems.",
            "已 release 生產、治具庫存、事件、品質、ESD 及核准行事曆系統。",
            "已 release 生产、治具库存、事件、质量、ESD 和获批日历系统。",
        ),
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification=t(locale, "Internal operations playbook", "內部營運作戰手冊", "内部运营作战手册"),
        banner_color="#143A53",
        accent_color="#0E8A8A",
        subheading_color="#2D6477",
        table_header_color="#143A53",
        cover_header_gap=18.0,
    )
