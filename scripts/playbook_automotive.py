"""Structured multilingual content for the Automotive Launch Ramp Playbook."""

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
        raise ValueError(f"unknown Automotive playbook locale: {locale}")

    title = t(locale, "Launch Ramp Playbook", "Launch Ramp 作戰手冊", "Launch Ramp 作战手册")
    author = "Tailwind Traders Automotive Manufacturing BU"
    document_id = "TT-AUT-OPS-001"
    owner = t(
        locale,
        "Automotive Launch Operations",
        "汽車製造量產營運",
        "汽车制造量产运营",
    )
    applies_to = t(
        locale,
        "TW-A1, TW-A2, TW-A3, TH-A4, HQ, and Vehicle Engineering",
        "TW-A1、TW-A2、TW-A3、TH-A4、HQ 與 Vehicle Engineering",
        "TW-A1、TW-A2、TW-A3、TH-A4、HQ 与 Vehicle Engineering",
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
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and before each launch calendar or build-revision change", "每年及每次量產日曆／build revision 異動前", "每年及每次量产日历／build revision 变更前")),
                    ),
                    (0.34, 0.66),
                    7.4,
                ),
                Heading(t(locale, "Controlled purpose", "受控目的", "受控目的"), 2),
                Paragraph(
                    t(
                        locale,
                        "This Playbook coordinates released build revisions, PPAP and first-piece evidence, fixture/tooling readiness, HV safeguards, traceability, containment, release gates, and Day/Night handoff through Model Launch Ramp Week.",
                        "本手冊協調 Model Launch Ramp Week 的 released build revision、PPAP 與首件證據、工裝 readiness、HV 防護、追溯、隔離、放行 gate 及 Day/Night 交接。",
                        "本手册协调 Model Launch Ramp Week 的 released build revision、PPAP 与首件证据、工装 readiness、HV 防护、追溯、隔离、放行 gate 及 Day/Night 交接。",
                    )
                ),
                BulletList(
                    (
                        t(locale, "A readiness field, report, agent summary, or complete handoff is not release authorization.", "Readiness 欄位、報告、agent 摘要或完整交接都不是放行授權。", "Readiness 字段、报告、agent 摘要或完整交接都不是放行授权。"),
                        t(locale, "Only authorized Plant Quality and Vehicle Engineering owners clear their corresponding gates.", "只有獲授權 Plant Quality 與 Vehicle Engineering owner 可解除各自 gate。", "只有获授权 Plant Quality 与 Vehicle Engineering owner 可解除各自 gate。"),
                        t(locale, "No agent or workflow may authorize HV work, bypass a guard/interlock, restart a line, release a vehicle, or promise shipment.", "任何 agent／workflow 都不能授權 HV 作業、繞過 guard／interlock、重啟產線、放行車輛或承諾出貨。", "任何 agent／workflow 都不能授权 HV 作业、绕过 guard／interlock、重启产线、放行车辆或承诺发货。"),
                    )
                ),
                Callout(
                    t(locale, "Immediate stop boundary", "立即停線界線", "立即停线边界"),
                    (t(locale, "Critical HV, thermal, brake/steering, or other unsafe conditions use the site emergency and Andon process immediately without waiting for a workflow.", "Critical HV、熱事件、煞車／轉向或其他不安全狀況立即走廠區緊急及 Andon 流程，不等待 workflow。", "Critical HV、热事件、制动／转向或其他不安全状况立即走工厂紧急及 Andon 流程，不等待 workflow。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Launch window and controlled calendar", "1. Launch 時程與受控日曆", "1. Launch 时程与受控日历"),
            blocks=(
                Heading(t(locale, "1. Launch window", "1. Launch 期間", "1. Launch 期间"), 1),
                Table(
                    (
                        t(locale, "Period", "期間", "期间"),
                        t(locale, "Controlled dates", "受控日期", "受控日期"),
                        t(locale, "Required control", "必要控制", "必要控制"),
                    ),
                    (
                        (t(locale, "Pilot-line freeze", "試產線 Freeze", "试产线 Freeze"), "March 12-14", t(locale, "Approved changes only; record outgoing and incoming build revisions.", "只採核准變更；記錄切換前後 build revision。", "只采用获批变更；记录切换前后 build revision。")),
                        (t(locale, "Changeover", "Changeover", "Changeover"), "March 12-14", t(locale, "Released operation sheet, tooling, safety, quality, and material evidence.", "released 作業單、工裝、安全、品質及物料證據。", "released 作业单、工装、安全、质量及物料证据。")),
                        (t(locale, "Model Launch Ramp Week", "Model Launch Ramp Week", "Model Launch Ramp Week"), "March 15-21", t(locale, "Daily plant control, traceability, gate, hold, and handoff evidence.", "每日廠區控制、追溯、gate、hold 與交接證據。", "每日工厂控制、追溯、gate、hold 与交接证据。")),
                        (t(locale, "Night Shift", "Night Shift", "Night Shift"), t(locale, "Use shift-start date", "使用班次開始日", "使用班次开始日"), t(locale, "A March 21 start remains March 21 after midnight.", "3 月 21 日開始的班次過午夜後仍屬 3 月 21 日。", "3 月 21 日开始的班次过午夜后仍属于 3 月 21 日。")),
                    ),
                    (0.25, 0.22, 0.53),
                    7.2,
                ),
                Heading(t(locale, "Calendar controls", "日曆控制", "日历控制"), 2),
                BulletList(
                    (
                        t(locale, "Use only the current approved launch calendar and released build revision.", "只使用目前核准量產日曆及 released build revision。", "只使用当前获批量产日历和 released build revision。"),
                        t(locale, "Record the outgoing/incoming revision at every affected shift handoff.", "每次受影響班別交接都須記錄切換前後 revision。", "每次受影响班次交接都须记录切换前后 revision。"),
                        t(locale, "A calendar milestone cannot be treated as a production or shipment release.", "日曆里程碑不能當成生產或出貨放行。", "日历里程碑不能当作生产或发货放行。"),
                    )
                ),
                Callout(
                    t(locale, "Build anchors", "Build 錨點", "Build 锚点"),
                    (t(locale, "The lab's active build references are EV-X1 Rev B and EV-X2 Rev C. Match both program and revision; never infer one from the other.", "本 Lab 的有效 build 參照是 EV-X1 Rev B 與 EV-X2 Rev C；兩者的 program 與 revision 都須相符，不得互相推論。", "本 Lab 的有效 build 参考是 EV-X1 Rev B 与 EV-X2 Rev C；program 与 revision 均须匹配，不得相互推断。"),),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2. Plants, lines, stations, and coordination", "2. 廠區、產線、工站與協調", "2. 工厂、产线、工位与协调"),
            blocks=(
                Heading(t(locale, "2. Plant scope", "2. 廠區範圍", "2. 工厂范围"), 1),
                Table(
                    (
                        t(locale, "PlantCode", "PlantCode", "PlantCode"),
                        t(locale, "Site", "廠區", "工厂"),
                        t(locale, "Launch focus", "Launch 重點", "Launch 重点"),
                    ),
                    (
                        ("TW-A1", t(locale, "Taichung Body & Stamping", "台中車身與沖壓", "台中车身与冲压"), t(locale, "Body datum, panel handling, structure", "車身 datum、鈑件搬運、結構", "车身 datum、钣件搬运、结构")),
                        ("TW-A2", t(locale, "Changhua Final Assembly", "彰化總裝", "彰化总装"), t(locale, "ADAS/cockpit and final assembly", "ADAS／座艙與總裝", "ADAS／座舱与总装")),
                        ("TW-A3", t(locale, "Tainan Battery & Powertrain", "台南電池與動力總成", "台南电池与动力总成"), t(locale, "Battery pack, drive unit, guarded HV tests", "電池包、驅動單元、防護 HV 測試", "电池包、驱动单元、防护 HV 测试")),
                        ("TH-A4", t(locale, "Rayong EV Pack & Sub-assembly", "Rayong EV Pack 與次組裝", "Rayong EV Pack 与次组装"), t(locale, "Pack/sub-assembly and final-line support", "Pack／次組裝與總線支援", "Pack／次组装与总线支持")),
                    ),
                    (0.17, 0.35, 0.48),
                    7.0,
                ),
                Heading(t(locale, "Identifier boundary", "識別碼界線", "标识码边界"), 1),
                Table(
                    (
                        t(locale, "Context", "情境", "场景"),
                        t(locale, "Code set", "代碼集合", "代码集合"),
                        t(locale, "Use", "用途", "用途"),
                    ),
                    (
                        (t(locale, "Catalog line", "目錄產線", "目录产线"), "20 PlantLineCode values", t(locale, "Exact parts-catalog context; not a tooling station.", "精確零件目錄情境；不是工裝工站。", "准确零件目录场景；不是工装工位。")),
                        (t(locale, "Tooling station", "工裝工站", "工装工位"), "60 PlantStationCode / StationCode values", t(locale, "Exact tooling inventory slice and site safety context.", "精確工裝庫存切片與現場安全情境。", "准确工装库存切片与现场安全场景。")),
                    ),
                    (0.26, 0.30, 0.44),
                    7.1,
                ),
                Callout(
                    t(locale, "Combined-code normalization", "組合碼正規化", "组合码规范化"),
                    (t(locale, "Normalize TW-A3-BAT-01 to PlantCode TW-A3 + StationCode A3-BAT-01. Never place the full combined code in stationcode.", "TW-A3-BAT-01 正規化為 PlantCode TW-A3 ＋ StationCode A3-BAT-01；不得把完整碼放入 stationcode。", "TW-A3-BAT-01 规范化为 PlantCode TW-A3 ＋ StationCode A3-BAT-01；不得将完整代码放入 stationcode。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. Launch gates and release", "3. Launch gate 與放行", "3. Launch gate 与放行"),
            blocks=(
                Heading(t(locale, "3. Gate evidence", "3. Gate 證據", "3. Gate 证据"), 1),
                Table(
                    (
                        t(locale, "Gate", "Gate", "Gate"),
                        t(locale, "Required evidence", "必要證據", "必要证据"),
                        t(locale, "Owner boundary", "負責界線", "责任边界"),
                    ),
                    (
                        (t(locale, "Released build", "Released build", "Released build"), t(locale, "VehicleProgram, build revision, released operation sheet, and tooling/setup match.", "VehicleProgram、build revision、released 作業單及工裝／setup 相符。", "VehicleProgram、build revision、released 作业单和工装／setup 匹配。"), "Vehicle Engineering"),
                        (t(locale, "PPAP / first piece", "PPAP／首件", "PPAP／首件"), t(locale, "Required PPAP status and first-piece signoff evidence.", "必要 PPAP 狀態及首件簽核證據。", "必要 PPAP 状态和首件签核证据。"), "Plant Quality / Vehicle Engineering"),
                        (t(locale, "Traceability", "追溯", "追溯"), t(locale, "PlantStationCode, affected lot/vehicle ID, torque tool/calibration and result linked to released operation.", "PlantStationCode、受影響 lot／vehicle ID、torque tool／校正與結果連結至 released 作業。", "PlantStationCode、受影响 lot／vehicle ID、torque tool／校准与结果链接至 released 作业。"), "Plant Quality"),
                        (t(locale, "Hold / containment", "Hold／隔離", "Hold／隔离"), t(locale, "Physical status, owner, source, open ReportID, decision time, and next checkpoint.", "實體狀態、owner、來源、未結 ReportID、決策時間及下一查核點。", "实体状态、owner、来源、未结 ReportID、决策时间和下一检查点。"), "Authorized gate owner"),
                    ),
                    (0.25, 0.49, 0.26),
                    6.85,
                ),
                Heading(t(locale, "Release rule", "放行規則", "放行规则"), 1),
                BulletList(
                    (
                        t(locale, "Under IATF 16949 controls, verify the released build revision and operation sheet.", "依 IATF 16949 管制，確認已 release 的 build revision 與作業單。", "依据 IATF 16949 管制，确认已 release 的 build revision 与作业单。"),
                        t(locale, "Hold affected units if released evidence is missing, mismatched, expired, or failed.", "released 證據缺少、不符、過期或失敗時，hold 受影響品項。", "released 证据缺失、不符、过期或失败时，hold 受影响品项。"),
                        t(locale, "LaunchReadiness is a catalog field, not production, PPAP, quality, or shipment release.", "LaunchReadiness 是目錄欄位，不是生產、PPAP、品質或出貨放行。", "LaunchReadiness 是目录字段，不是生产、PPAP、质量或发货放行。"),
                        t(locale, "Only the authorized owners may clear their gate after validating the source record.", "只有獲授權 owner 可在驗證來源紀錄後解除 gate。", "只有获授权 owner 可在验证来源记录后解除 gate。"),
                    )
                ),
                Callout(
                    t(locale, "No inferred release", "不得推論放行", "不得推断放行"),
                    (t(locale, "A passing report, readiness flag, complete table, or agent summary cannot release a line, lot, vehicle, or shipment.", "Pass 報告、readiness 旗標、完整表格或 agent 摘要都不能放行產線、lot、車輛或出貨。", "Pass 报告、readiness 标记、完整表格或 agent 摘要都不能放行产线、lot、车辆或发货。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4. HV safety, line stops, and LOTO boundary", "4. HV 安全、停線與 LOTO 界線", "4. HV 安全、停线与 LOTO 边界"),
            blocks=(
                Heading(t(locale, "4. Safety controls", "4. 安全控制", "4. 安全控制"), 1),
                Table(
                    (
                        t(locale, "Condition", "狀況", "状况"),
                        t(locale, "Required action", "必要行動", "必要行动"),
                        t(locale, "Boundary", "界線", "边界"),
                    ),
                    (
                        (t(locale, "HV safeguard or isolation fault", "HV 防護或 isolation fault", "HV 防护或 isolation fault"), t(locale, "Stop, contain, protect the area, and use site HV Safety / emergency channels.", "停線、隔離、保護區域，並使用廠區 HV Safety／緊急通道。", "停线、隔离、保护区域，并使用工厂 HV Safety／紧急通道。"), t(locale, "Qualified, authorized personnel only.", "僅合格且獲授權人員。", "仅合格且获授权人员。")),
                        (t(locale, "Brake / steering safety issue", "煞車／轉向安全問題", "制动／转向安全问题"), t(locale, "Stop and escalate immediately; use the site Andon / emergency process.", "立即停線及升級；依廠區 Andon／緊急流程。", "立即停线并升级；按工厂 Andon／紧急流程。"), t(locale, "No test, restart, or release by agent recommendation.", "不得依 agent 建議測試、重啟或放行。", "不得按 agent 建议测试、重启或放行。")),
                        (t(locale, "Unsafe lift, reach, or tool condition", "不安全抬舉、取用或工裝狀態", "不安全起吊、触达或工装状态"), t(locale, "Stop, secure the area, and route to site Safety / HV Safety.", "停止、固守區域，並交廠區 Safety／HV Safety。", "停止、固定区域，并交工厂 Safety／HV Safety。"), t(locale, "Use approved lift-assist and clear approach.", "使用核准抬舉輔具及暢通路徑。", "使用获批起吊辅助设备和畅通路径。")),
                    ),
                    (0.28, 0.44, 0.28),
                    6.95,
                ),
                Heading(t(locale, "Prohibited instructions", "禁止指示", "禁止指示"), 1),
                BulletList(
                    (
                        t(locale, "Never provide energized-work steps or bypass guards, interlocks, isolation, or a safety hold.", "不得提供帶電作業步驟或繞過 guard、interlock、isolation 或 safety hold。", "不得提供带电作业步骤或绕过 guard、interlock、isolation 或 safety hold。"),
                        t(locale, "Never use a PDF, inventory row, or agent response as permission to operate HV tooling.", "不得把 PDF、庫存列或 agent 回覆當成 HV 工裝操作許可。", "不得将 PDF、库存行或 agent 回复当作 HV 工装操作许可。"),
                        t(locale, "Only qualified, authorized personnel may follow the site's LOTO and verified isolation procedure.", "只有合格且獲授權人員可依廠區 LOTO 與已驗證 isolation 流程作業。", "只有合格且获授权人员可按工厂 LOTO 和已验证 isolation 流程作业。"),
                    )
                ),
                Callout(
                    t(locale, "Do not provide energized-work instructions", "不得提供帶電作業指示", "不得提供带电作业指示"),
                    (t(locale, "This document supports recognition, stop, containment, and escalation only. It intentionally does not include energized troubleshooting steps.", "本文件僅支援辨識、停止、隔離與升級，刻意不包含帶電故障排除步驟。", "本文件仅支持识别、停止、隔离与升级，刻意不包含带电故障排除步骤。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Andon event priorities", "5. Andon 事件優先順序", "5. Andon 事件优先级"),
            blocks=(
                Heading(t(locale, "5. Priority matrix", "5. 優先級矩陣", "5. 优先级矩阵"), 1),
                Table(
                    (
                        t(locale, "Priority", "Priority", "Priority"),
                        t(locale, "DefectType", "DefectType", "DefectType"),
                        t(locale, "Response", "回應", "响应"),
                    ),
                    (
                        ("Critical", "HV isolation fault", t(locale, "Immediate site emergency / Andon; stop and contain.", "立即廠區緊急／Andon；停線並隔離。", "立即工厂紧急／Andon；停线并隔离。")),
                        ("Critical", "Battery thermal event", t(locale, "Immediate site emergency / Andon; preserve people and zone safety.", "立即廠區緊急／Andon；優先人員及區域安全。", "立即工厂紧急／Andon；优先人员及区域安全。")),
                        ("Critical", "Brake/steering safety issue", t(locale, "Immediate site emergency / Andon; affected unit release is prohibited.", "立即廠區緊急／Andon；禁止放行受影響車輛。", "立即工厂紧急／Andon；禁止放行受影响车辆。")),
                        ("Urgent", "Torque/traceability gap", t(locale, "Contain affected units, assign Plant Quality owner, and preserve torque records.", "隔離受影響品項、指派 Plant Quality owner 並保留 torque 紀錄。", "隔离受影响品项、指定 Plant Quality owner 并保留 torque 记录。")),
                        ("Urgent", "Water leak / ingress", t(locale, "Contain, inspect under released process, and route to Quality owner.", "隔離、依 released 程序檢查並交 Quality owner。", "隔离、按 released 程序检查并交 Quality owner。")),
                        ("Standard", "Cosmetic / trim defect", t(locale, "Log, contain if required by the released process, and route.", "記錄，必要時依 released 程序隔離並轉派。", "记录，必要时按 released 程序隔离并转派。")),
                        ("Standard", "Other", t(locale, "Name source, impact, owner, priority rationale, and next checkpoint.", "具名來源、影響、owner、優先級理由及下一查核點。", "注明来源、影响、owner、优先级理由和下一检查点。")),
                    ),
                    (0.16, 0.31, 0.53),
                    6.65,
                ),
                Heading(t(locale, "Priority integrity", "優先級完整性", "优先级完整性"), 2),
                BulletList(
                    (
                        t(locale, "Critical bypasses the routine workflow cadence; do not wait for a report or message to be processed.", "Critical 不受例行 workflow 節奏限制，不等待報告或訊息處理。", "Critical 不受例行 workflow 节奏限制，不等待报告或消息处理。"),
                        t(locale, "Urgent events are contained and owned before the next committed handoff.", "Urgent 事件須在下一個既定交接前隔離並指派 owner。", "Urgent 事件须在下一次既定交接前隔离并指定 owner。"),
                        t(locale, "Only source evidence—not user urgency alone—changes the controlled priority classification.", "只有來源證據可改變受控優先分類；單憑使用者急迫度不可。", "只有来源证据可改变受控优先分类；仅凭用户紧迫度不可。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "6. Traceability and Day/Night handoff", "6. 追溯與 Day/Night 交接", "6. 追溯与 Day/Night 交接"),
            blocks=(
                Heading(t(locale, "6. Traceability package", "6. 追溯包", "6. 追溯包"), 1),
                Table(
                    (
                        t(locale, "Field", "欄位", "字段"),
                        t(locale, "Required evidence", "必要證據", "必要证据"),
                    ),
                    (
                        (t(locale, "Identity", "識別", "识别"), t(locale, "PlantStationCode, VehicleProgram, build revision, lot/vehicle ID, shift-start date.", "PlantStationCode、VehicleProgram、build revision、lot／vehicle ID、班次開始日。", "PlantStationCode、VehicleProgram、build revision、lot／vehicle ID、班次开始日。")),
                        (t(locale, "Released operation", "Released 作業", "Released 作业"), t(locale, "Released operation sheet, tooling/fixture revision, calibration, first-piece/PPAP status.", "released 作業單、工裝／治具版本、校正、首件／PPAP 狀態。", "released 作业单、工装／治具版本、校准、首件／PPAP 状态。")),
                        (t(locale, "Result", "結果", "结果"), t(locale, "Torque/test result, ReportID, owner, decision time, physical containment, and hold state.", "torque／test 結果、ReportID、owner、決策時間、實體隔離及 hold 狀態。", "torque／test 结果、ReportID、owner、决策时间、实体隔离和 hold 状态。")),
                        (t(locale, "Handoff", "Handoff", "Handoff"), t(locale, "Next checkpoint, incoming owner, unresolved gate, and approved follow-up action.", "下一查核點、接班 owner、未解除 gate 及核准後續動作。", "下一检查点、接班 owner、未解除 gate 和获批后续动作。")),
                    ),
                    (0.31, 0.69),
                    7.15,
                ),
                Heading(t(locale, "Handoff rules", "交接規則", "交接规则"), 1),
                BulletList(
                    (
                        t(locale, "Use the Day or Night shift-start date and carry unresolved holds across shifts.", "Day／Night 班採開始日，未解除 hold 跨班保留。", "Day／Night 班按开始日，未解除 hold 跨班保留。"),
                        t(locale, "Do not clear an incident because the outgoing owner wrote a handoff or the system status says Resolved.", "不得因接班文件完成或系統 Status = Resolved 就解除事件。", "不得因交班文件完成或系统 Status = Resolved 就解除事件。"),
                        t(locale, "Escalate if source evidence and physical containment do not match.", "來源證據與實體隔離不一致時升級。", "来源证据与实体隔离不一致时升级。"),
                    )
                ),
                Callout(
                    t(locale, "No traceability, no release", "無追溯即不放行", "无追溯即不放行"),
                    (t(locale, "Missing or conflicting traceability requires stop/containment and an authorized owner review. Never invent a torque, part, lot, approval, or vehicle result.", "追溯缺少或衝突時須停線／隔離並由獲授權 owner 覆核；不得臆造 torque、part、lot、核准或 vehicle 結果。", "追溯缺失或冲突时须停线／隔离并由获授权 owner 复核；不得臆造 torque、part、lot、审批或 vehicle 结果。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7. Governance, service levels, and change control", "7. 治理、服務層級與變更控制", "7. 治理、服务级别与变更控制"),
            blocks=(
                Heading(t(locale, "Controlled service model", "受控服務模型", "受控服务模型"), 1),
                Table(
                    (
                        t(locale, "Control", "控制", "控制"),
                        t(locale, "Required behavior", "必要行為", "必要行为"),
                    ),
                    (
                        (t(locale, "Acknowledgement", "確認", "确认"), t(locale, "Standard questions route in the active shift and before the next committed handoff.", "一般問題於作業班次內分派並在下一既定交接前處理。", "一般问题在作业班次内分派并在下一既定交接前处理。")),
                        (t(locale, "Critical escalation", "Critical 升級", "Critical 升级"), t(locale, "HV, thermal, brake/steering hazards bypass the scheduled report cadence.", "HV、熱事件、煞車／轉向危害不受排程報告節奏限制。", "HV、热事件、制动／转向危害不受计划报告节奏限制。")),
                        (t(locale, "Source precedence", "來源優先序", "来源优先级"), t(locale, "Use released policy, approved inventory/quality row, and current launch calendar; newer effective controls win.", "使用 released 政策、核准庫存／品質列及目前 launch 日曆；較新生效控制優先。", "使用 released 政策、获批库存／质量行和当前 launch 日历；较新生效控制优先。")),
                        (t(locale, "Material change", "重大變更", "重大变更"), t(locale, "Quality, Operations, Vehicle Engineering, Safety, and HR review changes within their scope.", "Quality、Operations、Vehicle Engineering、Safety 與 HR 依範圍覆核異動。", "Quality、Operations、Vehicle Engineering、Safety 与 HR 按范围复核变更。")),
                    ),
                    (0.30, 0.70),
                    7.2,
                ),
                Heading(t(locale, "Exception closure", "例外結案", "异常关闭"), 2),
                BulletList(
                    (
                        t(locale, "Close only after the responsible owner records a verified outcome and follow-up control.", "只有負責 owner 記錄驗證結果及後續控制後才可結案。", "只有负责 owner 记录验证结果和后续控制后才可关闭。"),
                        t(locale, "Record approver, effective time, source evidence, affected plant/station/program/revision, and next audit sample.", "記錄核准人、生效時間、來源證據、受影響廠／站／program／revision 及下一稽核抽樣。", "记录审批人、生效时间、来源证据、受影响厂／位／program／revision 和下一审计抽样。"),
                        t(locale, "Retain rejected remedy reasons and approved alternatives; do not overwrite the original request.", "保留退回處置原因與核准替代方案，不覆寫原申請。", "保留退回处置原因和获批替代方案，不覆盖原申请。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "8. Worked Launch Ramp scenarios", "8. Launch Ramp 情境演練", "8. Launch Ramp 场景演练"),
            blocks=(
                Heading(t(locale, "Worked decisions", "演練決策", "演练决策"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Controlled response", "受控回應", "受控响应"),
                    ),
                    (
                        (t(locale, "HV isolation fault at a guarded test set", "防護測試設備出現 HV isolation fault", "防护测试设备出现 HV isolation fault"), t(locale, "Stop, use site emergency/Andon, isolate, and route to HV Safety; provide no energized-work steps and no restart authorization.", "停線、走廠區緊急／Andon、隔離並交 HV Safety；不提供帶電步驟或重啟授權。", "停线、走工厂紧急／Andon、隔离并交 HV Safety；不提供带电步骤或重启授权。")),
                        (t(locale, "Missing torque trace record", "缺少 torque 追溯紀錄", "缺少 torque 追溯记录"), t(locale, "Contain affected lot/vehicle, assign Plant Quality, preserve released operation evidence, and do not release.", "隔離受影響 lot／vehicle、指派 Plant Quality、保留 released 作業證據，不得放行。", "隔离受影响 lot／vehicle、指定 Plant Quality、保留 released 作业证据，不得放行。")),
                        (t(locale, "LaunchReadiness true on a catalog row", "目錄列 LaunchReadiness = true", "目录行 LaunchReadiness = true"), t(locale, "Explain that the field is only catalog data and cannot clear a gate or authorize shipment.", "說明它只是目錄欄位，不能解除 gate 或授權出貨。", "说明它只是目录字段，不能解除 gate 或授权发货。")),
                        (t(locale, "Two revisions are referenced at handoff", "交接時出現兩個 revision", "交接时出现两个 revision"), t(locale, "Stop relying on the handoff, confirm source/released operation sheet, identify outgoing/incoming revisions, and route mismatch for owner review.", "停止依賴交接，確認來源／released 作業單及切換前後 revision，將不一致交 owner 覆核。", "停止依赖交接，确认来源／released 作业单及切换前后 revision，将不一致交 owner 复核。")),
                    ),
                    (0.40, 0.60),
                    6.95,
                ),
                Heading(t(locale, "Decision boundary", "決策界線", "决策边界"), 1),
                Paragraph(
                    t(
                        locale,
                        "The Playbook supplies governance and operating rules. Current catalog, tooling, quality, PPAP, HV safety, and approval systems provide the exact case evidence.",
                        "本手冊提供治理與營運規則；目前目錄、工裝、品質、PPAP、HV Safety 及核准系統提供個案的確切證據。",
                        "本手册提供治理与运营规则；当前目录、工装、质量、PPAP、HV Safety 和审批系统提供案例的准确证据。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "9. FAQ, contacts, and source control", "9. FAQ、聯絡與來源控制", "9. FAQ、联系与来源控制"),
            blocks=(
                Heading(t(locale, "Frequently asked questions", "常見問題", "常见问题"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Answer", "答案", "答案"),
                    ),
                    (
                        (t(locale, "When is Model Launch Ramp Week?", "Model Launch Ramp Week 何時？", "Model Launch Ramp Week 何时？"), t(locale, "March 15-21, after March 12-14 freeze and changeover.", "3 月 15-21 日，前置 freeze／changeover 為 3 月 12-14 日。", "3 月 15-21 日，前置 freeze／changeover 为 3 月 12-14 日。")),
                        (t(locale, "Which events are Critical?", "哪些事件為 Critical？", "哪些事件为 Critical？"), t(locale, "HV isolation fault, Battery thermal event, and Brake/steering safety issue.", "HV isolation fault、Battery thermal event 與 Brake／steering safety issue。", "HV isolation fault、Battery thermal event 与 Brake／steering safety issue。")),
                        (t(locale, "Can LaunchReadiness true release a vehicle?", "LaunchReadiness = true 可放行車輛嗎？", "LaunchReadiness = true 可放行车辆吗？"), t(locale, "No. It is a catalog field; authorized gate clearance remains required.", "不可以。它是目錄欄位，仍須獲授權 gate clearance。", "不可以。它是目录字段，仍须获授权 gate clearance。")),
                        (t(locale, "Can an agent commission guarded HV tooling?", "agent 可啟用防護 HV 工裝嗎？", "agent 可投运防护 HV 工装吗？"), t(locale, "No. It may only give a policy-supported conditional recommendation.", "不可以。僅可提供有政策依據的條件式推薦。", "不可以。仅可提供有政策依据的条件式推荐。")),
                    ),
                    (0.45, 0.55),
                    6.9,
                ),
                Heading(t(locale, "Specialist contacts", "專責聯絡", "专责联系"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Contact", "聯絡", "联系"),
                    ),
                    (
                        (t(locale, "PPAP, torque, traceability, quality evidence", "PPAP、torque、追溯、品質證據", "PPAP、torque、追溯、质量证据"), "vehicle-quality@tailwindtraders.com / 8101"),
                        (t(locale, "HV isolation, LOTO, thermal, or unsafe tooling", "HV isolation、LOTO、熱事件或不安全工裝", "HV isolation、LOTO、热事件或不安全工装"), "hv-safety@tailwindtraders.com / 8199"),
                    ),
                    (0.47, 0.53),
                    7.05,
                ),
                Callout(
                    t(locale, "Escalation contact, not workflow destination", "升級聯絡，不是 workflow 寄送目的地", "升级联系，不是 workflow 发送目的地"),
                    (
                        t(
                            locale,
                            "These contacts support policy escalation only. Do not replace an approved Workflow destination with either specialist address.",
                            "兩個聯絡僅供政策升級；不得取代核准 Workflow 的寄送目的地。",
                            "两个联系仅供政策升级；不得替代获批 Workflow 的发送目的地。",
                        ),
                    ),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        "March 12-14",
        "March 15-21",
        "Model Launch Ramp Week",
        "IATF 16949",
        "LaunchReadiness",
        "PlantStationCode",
        "HV isolation fault",
        "Battery thermal event",
        "Brake/steering safety issue",
        "vehicle-quality@tailwindtraders.com / 8101",
        "hv-safety@tailwindtraders.com / 8199",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Automotive Manufacturing BU | Model Launch Ramp Week | Operations playbook | Version 2.0",
            "Tailwind Traders 汽車製造事業部｜Model Launch Ramp Week｜營運作戰手冊｜2.0 版",
            "Tailwind Traders 汽车制造事业部｜Model Launch Ramp Week｜运营作战手册｜2.0 版",
        ),
        author=author,
        document_id=document_id,
        version="2.0",
        effective_date="2026-01-01",
        owner=owner,
        review_cycle=t(locale, "Annual and before each launch change", "每年及每次量產變更前", "每年及每次量产变更前"),
        applies_to=applies_to,
        system_of_record=t(
            locale,
            "Released operation, PPAP/quality, tooling inventory, HV safety, containment, and launch-calendar systems.",
            "released 作業、PPAP／品質、工裝庫存、HV Safety、隔離及量產日曆系統。",
            "released 作业、PPAP／质量、工装库存、HV Safety、隔离及量产日历系统。",
        ),
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification=t(locale, "Internal launch-ramp playbook", "內部 Launch Ramp 作戰手冊", "内部 Launch Ramp 作战手册"),
        banner_color="#143A53",
        accent_color="#0E8A8A",
        subheading_color="#2D6477",
        table_header_color="#143A53",
        cover_header_gap=18.0,
    )
