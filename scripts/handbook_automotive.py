"""Structured multilingual content for the Automotive employee handbook."""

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


def handbook_document(locale: str) -> HandbookDocument:
    if locale not in LOCALE_INDEX:
        raise ValueError(f"unknown Automotive handbook locale: {locale}")

    title = t(
        locale,
        "Employee Leave and Benefits Guide",
        "員工休假與福利指南",
        "员工休假与福利指南",
    )
    author = "Tailwind Traders Automotive Manufacturing BU"
    document_id = "TT-AUT-HR-001"
    owner = t(
        locale,
        "Automotive Manufacturing Human Resources",
        "汽車製造事業部人資",
        "汽车制造事业部人力资源",
    )
    applies_to = t(
        locale,
        "Shop Floor and HQ / Vehicle Engineering employees at TW-A1, TW-A2, TW-A3, TH-A4, and Headquarters",
        "TW-A1、TW-A2、TW-A3、TH-A4 與總部之 Shop Floor 及 HQ / Vehicle Engineering 員工",
        "TW-A1、TW-A2、TW-A3、TH-A4 与总部的 Shop Floor 及 HQ / Vehicle Engineering 员工",
    )
    system_of_record = t(
        locale,
        "MyHR is the system of record for balances, evidence, requests, approvals, and employee-status changes.",
        "MyHR 是假別餘額、證明、申請、核准及員工狀態異動的正式系統。",
        "MyHR 是假期余额、证明、申请、审批及员工状态变更的正式系统。",
    )

    pages = (
        HandbookPage(
            title=t(locale, "Guide overview", "指南總覽", "指南总览"),
            blocks=(
                Heading(t(locale, "Document control", "文件控制", "文件控制"), 1),
                Table(
                    (
                        t(locale, "Field", "欄位", "字段"),
                        t(locale, "Controlled value", "受控值", "受控值"),
                    ),
                    (
                        (t(locale, "Document ID", "文件編號", "文件编号"), document_id),
                        ("Version / " + t(locale, "effective date", "生效日", "生效日"), "2.0 / 2026-01-01"),
                        (t(locale, "Policy owner", "政策負責人", "政策负责人"), owner),
                        (t(locale, "Applies to", "適用對象", "适用对象"), applies_to),
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and after a material launch calendar, policy, or site change", "每年及重大量產日曆、政策或廠區變更後", "每年及重大量产日历、政策或工厂变更后")),
                        (t(locale, "System of record", "正式系統", "正式系统"), system_of_record),
                    ),
                    (0.34, 0.66),
                    7.65,
                ),
                Heading(t(locale, "Quick section map", "快速章節導覽", "快速章节导览"), 2),
                Table(
                    (
                        t(locale, "Section", "章節", "章节"),
                        t(locale, "Employee question", "員工問題", "员工问题"),
                        t(locale, "Primary answer", "主要答案", "主要答案"),
                    ),
                    (
                        ("1-2", t(locale, "Which workgroup, plant, and shift date applies?", "適用哪個工作族群、廠區及班別日期？", "适用哪个工作群体、工厂及班次日期？"), t(locale, "Shop Floor / HQ & Vehicle Engineering; shift-start date", "Shop Floor／HQ & Vehicle Engineering；班次開始日", "Shop Floor／HQ & Vehicle Engineering；班次开始日")),
                        ("3", t(locale, "How does marriage leave work?", "婚假如何辦理？", "婚假如何办理？"), t(locale, "5 paid days within 3 months of registration", "登記後 3 個月內 5 天有薪", "登记后 3 个月内 5 天带薪")),
                        ("4", t(locale, "How much notice is needed?", "需要多久通知？", "需要多久通知？"), t(locale, "MyHR process and notice table", "MyHR 流程與通知表", "MyHR 流程与通知表")),
                        ("5", t(locale, "What changes during Launch Ramp?", "Launch Ramp 期間有哪些變化？", "Launch Ramp 期间有哪些变化？"), t(locale, "March 12-21 matrix for planned Annual / Personal leave", "3 月 12-21 日預排年假／事假矩陣", "3 月 12-21 日计划年假／事假矩阵")),
                        ("6-12", t(locale, "What boundaries, benefits, examples, and contacts apply?", "有哪些界線、福利、範例與聯絡窗口？", "有哪些边界、福利、示例与联系窗口？"), t(locale, "Privacy, leave, total rewards, FAQ, and site HR", "隱私、假別、整體福利、FAQ 與廠區 HR", "隐私、假期、整体福利、FAQ 与工厂 HR")),
                    ),
                    (0.15, 0.45, 0.40),
                    7.35,
                ),
                Callout(
                    t(locale, "Pre-check boundary", "預檢界線", "预检边界"),
                    (
                        t(
                            locale,
                            "This handbook supports leave pre-checks and employee planning. It does not approve or submit a request, reveal a balance, reserve tooling, release work, or authorize production action.",
                            "本手冊供休假預檢與員工規劃，不核准或送出申請，也不揭露餘額、預留工裝、放行作業或授權生產行動。",
                            "本手册供休假预检与员工规划，不审批或提交申请，也不披露余额、预留工装、放行作业或授权生产行动。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Scope and 2. workgroups / shift date", "1. 適用範圍與 2. 工作族群／班別日期", "1. 适用范围与 2. 工作群体／班次日期"),
            blocks=(
                Heading(t(locale, "1. Scope, eligibility, and system of record", "1. 適用範圍、資格與正式系統", "1. 适用范围、资格与正式系统"), 1),
                Paragraph(
                    t(
                        locale,
                        "This guide applies to eligible Shop Floor and HQ / Vehicle Engineering employees at TW-A1, TW-A2, TW-A3, TH-A4, and Headquarters. Company leave is administered in MyHR; statutory leave follows the employee's Taiwan or Thailand rule and local HR process.",
                        "本指南適用於 TW-A1、TW-A2、TW-A3、TH-A4 與總部之符合資格 Shop Floor 及 HQ / Vehicle Engineering 員工。公司假別在 MyHR 管理；法定假別依員工適用之台灣或泰國規定及當地 HR 流程辦理。",
                        "本指南适用于 TW-A1、TW-A2、TW-A3、TH-A4 与总部的符合资格 Shop Floor 及 HQ / Vehicle Engineering 员工。公司假期在 MyHR 管理；法定假期按员工适用的台湾或泰国规定及当地 HR 流程办理。",
                    )
                ),
                Table(
                    (
                        t(locale, "Site", "廠區", "工厂"),
                        t(locale, "Primary launch context", "主要量產情境", "主要量产场景"),
                        t(locale, "Site code family", "廠區代碼", "工厂代码"),
                    ),
                    (
                        ("TW-A1", t(locale, "Body and stamping", "Body & Stamping", "Body & Stamping"), "TW-A1"),
                        ("TW-A2", t(locale, "Final assembly", "Final Assembly", "Final Assembly"), "TW-A2"),
                        ("TW-A3", t(locale, "Battery and powertrain", "Battery & Powertrain", "Battery & Powertrain"), "TW-A3"),
                        ("TH-A4", t(locale, "EV pack and sub-assembly", "EV Pack & Sub-assembly", "EV Pack & Sub-assembly"), "TH-A4"),
                    ),
                    (0.22, 0.48, 0.30),
                    7.7,
                ),
                Heading(t(locale, "2.1 Shop Floor and HQ / Vehicle Engineering", "2.1 Shop Floor 與 HQ / Vehicle Engineering", "2.1 Shop Floor 与 HQ / Vehicle Engineering"), 1),
                BulletList(
                    (
                        t(locale, "Shop Floor absence requires station-level staffing, qualification, work instruction handoff, and a trained relief person for the exact station and process.", "Shop Floor 缺勤須確認工站級人力、資格、作業指示交接及該精確工站／製程之合格代理人。", "Shop Floor 缺勤须确认工位级人员、资质、作业指示交接及该精确工位／工艺的合格代理人。"),
                        t(locale, "HQ / Vehicle Engineering follows program, build, design-release, and launch deliverable coverage. A support assignment must be explicitly confirmed for March 12-21.", "HQ / Vehicle Engineering 依專案、build、設計 release 與量產交付涵蓋；3 月 12-21 日支援狀態須明確確認。", "HQ / Vehicle Engineering 按项目、build、设计 release 与量产交付覆盖；3 月 12-21 日支持状态须明确确认。"),
                        t(locale, "A pre-check cannot replace a station, infer qualification, release a vehicle program, or clear an HV / quality / safety gate.", "預檢不得替換工站、推測資格、放行車輛專案或解除 HV／品質／安全關卡。", "预检不得替换工位、推测资质、放行车辆项目或解除 HV／质量／安全关卡。"),
                    )
                ),
                Heading(t(locale, "2.2 Day and Night shift date attribution", "2.2 Day/Night 班日期歸屬", "2.2 Day/Night 班日期归属"), 1),
                Callout(
                    t(locale, "Shift-start date", "班次開始日", "班次开始日"),
                    (
                        t(locale, "Use the shift-start date for both Day and Night shifts, not the date the shift ends. A Night shift starting March 21 and ending March 22 remains a March 21 shift.", "Day 與 Night 班均以班次開始日認定，不以結束日計算；3 月 21 日開始、3 月 22 日結束的 Night 班仍屬 3 月 21 日。", "Day 与 Night 班均按班次开始日认定，不按结束日计算；3 月 21 日开始、3 月 22 日结束的 Night 班仍属 3 月 21 日。"),
                        t(locale, "Planned leave duration includes the first and last shift-start dates.", "預排請假期間包含起日與迄日的班次開始日。", "计划请假期间包含起始日与结束日的班次开始日。"),
                    ),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. Marriage leave and 4. MyHR process", "3. 婚假與 4. MyHR 流程", "3. 婚假与 4. MyHR 流程"),
            blocks=(
                Heading(t(locale, "3. Marriage leave", "3. 婚假", "3. 婚假"), 1),
                Callout(
                    t(locale, "Marriage leave entitlement", "婚假權益", "婚假权益"),
                    (
                        t(locale, "Employees receive 5 paid days of marriage leave. The leave must be completed within 3 months of the marriage registration date, and the marriage certificate copy is uploaded to MyHR.", "員工享 5 天有薪婚假，須於結婚登記日起 3 個月內請畢，並將結婚證書影本上傳 MyHR。", "员工享 5 天带薪婚假，须在结婚登记日起 3 个月内请完，并将结婚证书副本上传 MyHR。"),
                        t(locale, "Continuous or split use is coordinated for Shop Floor station coverage or HQ / Vehicle Engineering program handoff. Marriage leave uses normal HR approval and is not treated as planned Annual or Personal leave under section 5.", "連續或分段請休須協調 Shop Floor 工站涵蓋或 HQ / Vehicle Engineering 專案交接。婚假採正常 HR 核准，不列入第 5 節預排年假／事假矩陣。", "连续或分段请休须协调 Shop Floor 工位覆盖或 HQ / Vehicle Engineering 项目交接。婚假走正常 HR 审批，不列入第 5 节计划年假／事假矩阵。"),
                    ),
                    "policy",
                ),
                Table(
                    (
                        t(locale, "Marriage-leave step", "婚假步驟", "婚假步骤"),
                        t(locale, "Required action", "必要動作", "必要动作"),
                        t(locale, "Boundary", "界線", "边界"),
                    ),
                    (
                        (t(locale, "Confirm dates", "確認日期", "确认日期"), t(locale, "Check the registration date and planned use within the 3-month window.", "確認登記日期及 3 個月內預計使用日。", "确认登记日期及 3 个月内计划使用日。"), t(locale, "Do not defer the completion deadline by moving the MyHR request date.", "不得藉由移動 MyHR 申請日延後完成期限。", "不得通过移动 MyHR 申请日延后完成期限。")),
                        (t(locale, "Plan handoff", "規劃交接", "规划交接"), t(locale, "Confirm qualified station relief or program / build deliverable coverage.", "確認合格工站代理或專案／build 交付涵蓋。", "确认合格工位代理或项目／build 交付覆盖。"), t(locale, "Coverage is an operating requirement, not another approval matrix.", "涵蓋是營運要求，不是另一套核准矩陣。", "覆盖是运营要求，不是另一套审批矩阵。")),
                        (t(locale, "Submit", "送出申請", "提交申请"), t(locale, "Upload the certificate copy in MyHR and wait for Approved.", "於 MyHR 上傳證書影本並等待 Approved。", "在 MyHR 上传证书副本并等待 Approved。"), t(locale, "Do not put family or identity detail in the agent chat.", "不得於 agent 對話置入家庭或身分細節。", "不得在 agent 对话中放入家庭或身份细节。")),
                    ),
                    (0.25, 0.44, 0.31),
                    7.35,
                ),
                Heading(t(locale, "4. How to apply for leave", "4. 如何申請請假", "4. 如何申请请假"), 1),
                NumberedList(
                    (
                        t(locale, "Identify employee workgroup, plant, station or HQ program context, leave type, shift, and first / last shift-start dates.", "確認員工工作族群、廠區、工站或 HQ 專案情境、假別、班別及首／末班次開始日。", "确认员工工作群体、工厂、工位或 HQ 项目情境、假期类型、班次及首／末班次开始日。"),
                        t(locale, "Confirm qualified relief and any March 12-21 Launch Ramp support role before requesting planned leave.", "預排請假前先確認合格代理及任何 3 月 12-21 Launch Ramp 支援角色。", "计划请假前先确认合格代理及任何 3 月 12-21 Launch Ramp 支持角色。"),
                        t(locale, "Submit the request in MyHR with only required evidence and explicit overlap or approval facts.", "於 MyHR 送出申請，只附必要證明並明確重疊或核准事實。", "在 MyHR 提交申请，只附必要证明并明确重叠或审批事实。"),
                        t(locale, "Wait for every required approval and confirm the MyHR Approved status.", "等待每位必要核准人，並確認 MyHR 顯示 Approved。", "等待每位必要审批人，并确认 MyHR 显示 Approved。"),
                    )
                ),
                Paragraph(
                    t(
                        locale,
                        "Changing dates or leave type creates a new MyHR review. Cancelled approved leave must be recorded so staffing, station qualification, and program handoffs can be restored.",
                        "日期或假別變更會在 MyHR 重新審核；已核准請假取消時須更新紀錄，讓人力、工站資格及專案交接恢復。",
                        "日期或假期类型变更会在 MyHR 重新审核；已批准请假取消时须更新记录，让人员、工位资质及项目交接恢复。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4. Notice and station / program handover", "4. 通知期與工站／專案交接", "4. 通知期与工位／项目交接"),
            blocks=(
                Heading(t(locale, "4.2 Advance notice requirements", "4.2 事前通知規則", "4.2 提前通知规则"), 1),
                Table(
                    (
                        t(locale, "Planned leave", "預排請假", "计划请假"),
                        t(locale, "Minimum notice", "最低通知期", "最低通知期"),
                        t(locale, "Counting and exemption", "計算與豁免", "计算与豁免"),
                    ),
                    (
                        (t(locale, "1 or 2 leave days", "1-2 天請假", "1-2 天请假"), t(locale, "At least 3 Monday-Friday working days", "至少 3 個 Monday-Friday 工作日", "至少 3 个 Monday-Friday 工作日"), t(locale, "Count qualifying working days before the first shift-start date.", "自首個班次開始日前計算合格工作日。", "自第一个班次开始日前计算合格工作日。")),
                        (t(locale, "3 or more consecutive days", "連續 3 天以上", "连续 3 天以上"), t(locale, "At least 14 calendar days", "至少 14 個日曆日", "至少 14 个日历日"), t(locale, "Include weekends and public holidays.", "包含週末與國定假日。", "包含周末与国定假日。")),
                        (t(locale, "Sick or bereavement leave", "病假或喪假", "病假或丧假"), t(locale, "No advance notice required", "免事前通知", "无需提前通知"), t(locale, "Use the normal reporting route; the Launch Ramp restriction does not apply.", "走正常通報路徑；不適用 Launch Ramp 限制。", "走正常报告路径；不适用 Launch Ramp 限制。")),
                    ),
                    (0.28, 0.33, 0.39),
                    7.35,
                ),
                Heading(t(locale, "4.3 Station relief and qualification handover", "4.3 工站代理與資格交接", "4.3 工位代理与资格交接"), 1),
                BulletList(
                    (
                        t(locale, "For the leave pre-check, provide the exact PlantCode and PlantStationCode for Shop Floor absence. Before the absence begins, the manager confirms a current qualified relief person.", "休假預檢須提供 Shop Floor 的精確 PlantCode 與 PlantStationCode；缺勤開始前，由主管確認目前合格代理人。", "休假预检须提供 Shop Floor 的精确 PlantCode 与 PlantStationCode；缺勤开始前，由经理确认当前合格代理人。"),
                        t(locale, "HV, battery, brake / steering, PPAP, first-piece, traceability, and launch-release work remains assigned only to authorized qualified owners.", "HV、電池、煞車／轉向、PPAP、首件、追溯及量產放行工作只交由獲授權且合格負責人。", "HV、电池、制动／转向、PPAP、首件、追溯及量产放行工作只交由获授权且合格负责人。"),
                        t(locale, "Record the responsible owner, open work, next checkpoint, exact build / program, and any hold or escalation state.", "記錄負責人、未結工作、下一查核點、精確 build／專案及任何 hold／升級狀態。", "记录负责人、未结工作、下一检查点、精确 build／项目及任何 hold／升级状态。"),
                        t(locale, "Qualification or release-state gaps are operating handoff items. They do not stop a valid leave-rule pre-check when the role, dates, leave type, and exact station context are already known; route the gap separately to the responsible owner.", "資格或放行狀態缺口屬營運交接事項。角色、日期、假別及精確工站情境已知時，不因此停止有效的休假規則預檢；缺口另交由負責人處理。", "资质或放行状态缺口属运营交接事项。角色、日期、假期及精确工位情境已知时，不因此停止有效的休假规则预检；缺口另交由负责人处理。"),
                    )
                ),
                Callout(
                    t(locale, "Notice example", "通知範例", "通知示例"),
                    (
                        t(locale, "A Shop Floor request for 2 days beginning Friday must be submitted at least 3 Monday-Friday working days earlier. A 3-day request submitted 13 calendar days before the first shift does not meet the 14-day minimum.", "Shop Floor 申請自週五開始的 2 天假，須至少提前 3 個 Monday-Friday 工作日；3 天假若僅提前 13 個日曆日送出，未達 14 天最低期限。", "Shop Floor 申请从周五开始的 2 天假，须至少提前 3 个 Monday-Friday 工作日；3 天假若仅提前 13 个日历日提交，未达 14 天最低期限。"),
                    ),
                    "info",
                ),
                Heading(t(locale, "Urgent care and site emergency path", "緊急照護與廠區緊急路徑", "紧急照护与工厂紧急路径"), 2),
                Paragraph(
                    t(
                        locale,
                        "Medical, HV, thermal-event, brake / steering, fire, or other safety emergencies use the site emergency and medical process. No pre-check, staffing discussion, or approval step may delay urgent care.",
                        "醫療、HV、熱事件、煞車／轉向、火災或其他安全緊急事件，依廠區緊急及醫療流程處理；任何預檢、人力討論或核准步驟都不得延誤緊急照護。",
                        "医疗、HV、热事件、制动／转向、火灾或其他安全紧急事件，按工厂紧急及医疗流程处理；任何预检、人员讨论或审批步骤都不得延误紧急照护。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Model Launch Ramp leave restrictions (March 12-21)", "5. Model Launch Ramp 休假限制（3 月 12-21 日）", "5. Model Launch Ramp 休假限制（3 月 12-21 日）"),
            blocks=(
                Heading(t(locale, "5.1 Controlled launch calendar and scope", "5.1 管制量產日曆與範圍", "5.1 管制量产日历与范围"), 1),
                Table(
                    (
                        t(locale, "Period", "期間", "期间"),
                        t(locale, "Dates", "日期", "日期"),
                        t(locale, "Meaning", "意義", "含义"),
                    ),
                    (
                        (t(locale, "Pilot-line freeze and changeover", "試產線凍結與換線", "试产线冻结与换线"), "March 12-14", t(locale, "Controlled pilot line, build, and changeover.", "受控試產線、build 與換線。", "受控试产线、build 与换线。")),
                        (t(locale, "Model Launch Ramp Week", "Model Launch Ramp Week", "Model Launch Ramp Week"), "March 15-21", t(locale, "Model launch ramp production window.", "車型 Launch Ramp 生產期間。", "车型 Launch Ramp 生产期间。")),
                        (t(locale, "Complete restriction window", "完整限制期", "完整限制期"), "March 12-21 " + t(locale, "inclusive", "（含首尾）", "（含首尾）"), t(locale, "Any overlap triggers the role check for planned Annual / Personal leave.", "任何重疊都觸發預排年假／事假角色檢核。", "任何重叠都触发计划年假／事假角色检查。")),
                    ),
                    (0.32, 0.25, 0.43),
                    7.35,
                ),
                Callout(
                    t(locale, "Planned Annual and Personal leave only", "僅適用預排年假與事假", "仅适用于计划年假与事假"),
                    (
                        t(
                            locale,
                            "The extra approver matrix below applies only to planned Annual leave and Personal leave overlapping March 12-21. It must not be generalized to every other leave type.",
                            "下列額外核准矩陣僅適用於與 3 月 12-21 日重疊的預排年假與事假，不得擴大套用至所有其他假別。",
                            "下列额外审批矩阵仅适用于与 3 月 12-21 日重叠的计划年假与事假，不得扩大套用于所有其他假期。",
                        ),
                    ),
                    "warning",
                ),
                Heading(t(locale, "5.2 Role-based approval matrix", "5.2 角色別核准矩陣", "5.2 角色级审批矩阵"), 1),
                Table(
                    (
                        t(locale, "Employee context", "員工情境", "员工情境"),
                        t(locale, "Planned annual / personal leave", "預排年假／事假", "计划年假／事假"),
                        t(locale, "Approval / next step", "核准／下一步", "审批／下一步"),
                    ),
                    (
                        (t(locale, "Shop Floor", "Shop Floor", "Shop Floor"), t(locale, "Restricted during March 12-21", "3/12-21 期間受限制", "3/12-21 期间受限制"), t(locale, "Production Manager and HR must both approve; confirm exact station relief.", "須 Production Manager 與 HR 共同核准，並確認精確工站代理。", "须 Production Manager 与 HR 共同批准，并确认精确工位代理。")),
                        (t(locale, "HQ / Vehicle Engineering supporting Launch Ramp", "支援 Launch Ramp 的 HQ / Vehicle Engineering", "支持 Launch Ramp 的 HQ / Vehicle Engineering"), t(locale, "Restricted during March 12-21", "3/12-21 期間受限制", "3/12-21 期间受限制"), t(locale, "Director approval is required.", "須 Director 核准。", "须 Director 批准。")),
                        (t(locale, "HQ / Vehicle Engineering explicitly not supporting", "明確不支援 Launch Ramp 的 HQ / Vehicle Engineering", "明确不支持 Launch Ramp 的 HQ / Vehicle Engineering"), t(locale, "Standard manager approval", "標準主管核准", "标准经理审批"), t(locale, "A blank or unknown status must never be treated as No.", "空白或未知狀態不得視為 No。", "空白或未知状态不得视为 No。")),
                        (t(locale, "Outside March 12-21", "3/12-21 之外", "3/12-21 之外"), t(locale, "Standard manager route", "標準主管流程", "标准经理流程"), t(locale, "Use the section 4 notice rule and MyHR.", "套用第 4 節通知規則及 MyHR。", "应用第 4 节通知规则及 MyHR。")),
                    ),
                    (0.33, 0.29, 0.38),
                    6.75,
                ),
                Heading(t(locale, "5.3 Exemptions and overlap", "5.3 豁免與重疊", "5.3 豁免与重叠"), 1),
                BulletList(
                    (
                        t(locale, "Sick and bereavement leave are exempt from the notice and Launch Ramp restrictions and use their normal urgent reporting paths.", "病假與喪假豁免通知期及 Launch Ramp 限制，走正常緊急通報路徑。", "病假与丧假豁免通知期及 Launch Ramp 限制，走正常紧急报告路径。"),
                        t(locale, "Marriage leave (section 3) and statutory / parental / special leave (section 7.5) remain under their own HR / statutory processes, not the Annual / Personal matrix.", "婚假（第 3 節）及法定／育嬰／特別假（第 7.5 節）維持各自 HR／法規流程，不進入年假／事假矩陣。", "婚假（第 3 节）及法定／育儿／特别假（第 7.5 节）保持各自 HR／法规流程，不进入年假／事假矩阵。"),
                        t(locale, "If any requested date overlaps March 12-21, section 5 applies. A March 21 Night Shift is still in the window because its shift-start date is March 21.", "任何日期重疊即套用第 5 節；3/21 Night Shift 仍在限制期，因其開始日為 3/21。", "任何日期重叠即应用第 5 节；3/21 Night Shift 仍在限制期，因为其开始日为 3/21。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "6. Privacy and 7. other leave types", "6. 隱私與 7. 其他假別", "6. 隐私与 7. 其他假期"),
            blocks=(
                Heading(t(locale, "6. Privacy, approval boundaries, and emergency use", "6. 隱私、核准界線與緊急使用", "6. 隐私、审批边界与紧急使用"), 1),
                BulletList(
                    (
                        t(locale, "A pre-check determines the rule path; it never approves or submits. Only MyHR is the personal balance and approval status source.", "預檢只判定規則路徑，不核准或送出；個人餘額與核准狀態僅以 MyHR 為準。", "预检只判断规则路径，不审批或提交；个人余额与审批状态仅以 MyHR 为准。"),
                        t(locale, "Provide role, plant, station, dates, and leave category only. Do not record medical diagnosis, payroll, identity, financial, door-access, badge, or vehicle-control data in a policy conversation.", "政策對話只提供角色、廠區、工站、日期及假別類別；不記錄醫療診斷、薪資、身分、金融、門禁、識別證或車輛控制資料。", "政策对话只提供角色、工厂、工位、日期及假期类别；不记录医疗诊断、薪资、身份、金融、门禁、胸牌或车辆控制数据。"),
                        t(locale, "Managers and HR use only the minimum operating fact. One employee's leave record must not be disclosed to another employee.", "主管與 HR 僅使用最低必要營運事實；一位員工的請假紀錄不得揭露給其他員工。", "经理与 HR 仅使用最低必要运营事实；一位员工的请假记录不得披露给其他员工。"),
                    )
                ),
                Callout(
                    t(locale, "Emergency boundary", "緊急界線", "紧急边界"),
                    (
                        t(locale, "HV, thermal, brake / steering, medical, fire, or other urgent hazards use site emergency procedures immediately. No leave or staffing check may delay urgent care, evacuation, or isolation.", "HV、熱事件、煞車／轉向、醫療、火災或其他緊急危害須立即走廠區緊急程序；任何請假或人力檢核都不得延誤急救、疏散或隔離。", "HV、热事件、制动／转向、医疗、火灾或其他紧急危险须立即走工厂紧急程序；任何请假或人员检查都不得延误急救、疏散或隔离。"),
                    ),
                    "warning",
                ),
                Heading(t(locale, "7. Annual, personal, sick, bereavement, and statutory leave", "7. 年假、事假、病假、喪假與法定假", "7. 年假、事假、病假、丧假与法定假"), 1),
                Heading(t(locale, "7.1 Annual leave and 7.2 personal leave", "7.1 年假與 7.2 事假", "7.1 年假与 7.2 事假"), 2),
                Table(
                    (
                        t(locale, "Service", "年資", "年资"),
                        t(locale, "Annual leave", "每年特休", "每年年假"),
                        t(locale, "Shift rule", "班別規則", "班次规则"),
                    ),
                    (
                        (t(locale, "Less than 1 year", "未滿 1 年", "未满 1 年"), "7 " + t(locale, "days, pro-rated", "天（按比例）", "天（按比例）"), t(locale, "Use the active site and shift calendar.", "使用現行廠區及班別行事曆。", "使用当前工厂及班次日历。")),
                        ("1-2 " + t(locale, "years", "年", "年"), "10 " + t(locale, "days", "天", "天"), t(locale, "Partial-shift use follows HR's approved hour conversion.", "部分班次依 HR 核准時數換算。", "部分班次按 HR 核准工时换算。")),
                        ("3-4 " + t(locale, "years", "年", "年"), "12 " + t(locale, "days", "天", "天"), t(locale, "Record shift-start dates.", "記錄班次開始日。", "记录班次开始日。")),
                        ("5-9 " + t(locale, "years", "年", "年"), "15 " + t(locale, "days", "天", "天"), t(locale, "Confirm launch / plant coverage.", "確認量產／廠區涵蓋。", "确认量产／工厂覆盖。")),
                        (t(locale, "10 years or more", "10 年以上", "10 年以上"), "18 " + t(locale, "days", "天", "天"), t(locale, "Carry-over remains limited by section 9.", "遞延仍受第 9 節限制。", "结转仍受第 9 节限制。")),
                    ),
                    (0.29, 0.28, 0.43),
                    7.35,
                ),
                Paragraph(
                    t(
                        locale,
                        "Personal leave is available up to 7 unpaid days per year with manager approval and confirmed Shop Floor qualification / relief or HQ / Vehicle Engineering program coverage.",
                        "事假每年最多 7 天無薪，須主管核准，並確認 Shop Floor 資格／代理或 HQ / Vehicle Engineering 專案涵蓋。",
                        "事假每年最多 7 天无薪，须经理批准，并确认 Shop Floor 资质／代理或 HQ / Vehicle Engineering 项目覆盖。",
                    )
                ),
                Heading(t(locale, "7.3 Sick leave and 7.4 bereavement leave", "7.3 病假與 7.4 喪假", "7.3 病假与 7.4 丧假"), 2),
                Paragraph(
                    t(
                        locale,
                        "Notify the manager as early as practical. Sick leave of 2 or more consecutive days requires a medical certificate uploaded within 3 working days after return. Bereavement leave is up to 3 paid days for immediate family and 1 day for another relative. Both are exempt from section 5.",
                        "可行時盡早通知主管；連續病假 2 天以上須附醫師證明，返工後 3 個工作日內上傳。喪假直系親屬最多 3 天有薪、其他親屬 1 天；兩者均豁免第 5 節限制。",
                        "可行时尽早通知经理；连续病假 2 天以上须附医生证明，返岗后 3 个工作日内上传。丧假直系亲属最多 3 天带薪、其他亲属 1 天；两者均豁免第 5 节限制。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7.5 Statutory leave and 8. overtime / shift support", "7.5 法定假與 8. 加班／班別支援", "7.5 法定假与 8. 加班／班次支持"),
            blocks=(
                Heading(t(locale, "7.5 Statutory, parental, and special leave", "7.5 法定、育嬰與特別假", "7.5 法定、育儿与特别假"), 1),
                Paragraph(
                    t(
                        locale,
                        "Maternity, paternity, parental, family-care, public-service, military-service, and local-market statutory leave follows Taiwan or Thailand law. Local site HR confirms eligibility, duration, evidence, pay, benefits, and return-to-work requirements. These leave types do not enter the Annual / Personal Launch Ramp matrix in section 5.",
                        "產假、陪產假、育嬰假、家庭照顧假、公假、兵役召集及其他法定假依台灣或泰國法規辦理。當地廠區 HR 確認資格、期間、證明、薪資、福利及復職條件；這些假別不進入第 5 節年假／事假 Launch Ramp 矩陣。",
                        "产假、陪产假、育儿假、家庭照顾假、公假、兵役召集及其他法定假按台湾或泰国法规办理。当地工厂 HR 确认资格、期限、证明、薪资、福利及复岗条件；这些假期不进入第 5 节年假／事假 Launch Ramp 矩阵。",
                    )
                ),
                Table(
                    (
                        t(locale, "Market", "市場", "市场"),
                        t(locale, "Site route", "廠區路徑", "工厂路径"),
                        t(locale, "Control", "控制點", "控制点"),
                    ),
                    (
                        (t(locale, "Taiwan", "台灣", "台湾"), "TW-A1 / TW-A2 / TW-A3 / HQ HR", t(locale, "Do not infer current statutory entitlement without the local source.", "缺少當地來源時不得推測現行法定權益。", "缺少当地来源时不得推测现行法定权益。")),
                        (t(locale, "Thailand", "泰國", "泰国"), "TH-A4 HR", t(locale, "Do not apply a Taiwan statutory value as a Thailand substitute.", "不得以台灣法定值取代泰國流程。", "不得用台湾法定值替代泰国流程。")),
                    ),
                    (0.22, 0.39, 0.39),
                    7.45,
                ),
                Heading(t(locale, "8. Overtime, shift differentials, and time off in lieu", "8. 加班、班別津貼與補休", "8. 加班、班次补贴与调休"), 1),
                Table(
                    (
                        t(locale, "Control", "控制項", "控制项"),
                        t(locale, "Rule", "規則", "规则"),
                        t(locale, "Required action", "必要動作", "必要动作"),
                    ),
                    (
                        (t(locale, "Prior approval", "事前核准", "事前审批"), t(locale, "Overtime is agreed in advance except a documented emergency response.", "加班須事前同意；緊急應變除外但須留存紀錄。", "加班须事前同意；紧急响应除外但须留存记录。"), t(locale, "Record site, station or program, shift, hours, and business reason.", "記錄廠區、工站或專案、班別、時數與業務原因。", "记录工厂、工位或项目、班次、时数与业务原因。")),
                        (t(locale, "Night / launch support allowance", "Night／Launch 支援津貼", "Night／Launch 支持补贴"), t(locale, "The active site payroll table determines eligible shift, launch-support, meal, and transport allowance bands.", "依現行廠區薪資表決定合格班別、量產支援、餐食及交通津貼級距。", "按现行工厂薪资表确定合格班次、量产支持、餐食及交通补贴级别。"), t(locale, "Never promise an amount absent from the source.", "不得承諾來源未載明的金額。", "不得承诺来源未载明的金额。")),
                        (t(locale, "Time off in lieu", "補休", "调休"), t(locale, "Choose paid overtime or 1:1 time off; time off expires after 60 days and is then paid out.", "可選加班費或 1:1 補休；補休 60 天未用即改發加班費。", "可选加班费或 1:1 调休；调休 60 天未用即改发加班费。"), t(locale, "Book and approve it in MyHR before absence.", "缺勤前於 MyHR 預約並核准。", "缺勤前在 MyHR 预约并批准。")),
                        (t(locale, "Rest and fatigue", "休息與防疲勞", "休息与防疲劳"), t(locale, "Launch support does not waive required rest intervals, safe scheduling, transport, or qualified-owner rules.", "量產支援不免除必要休息間隔、安全排班、交通或合格負責人規則。", "量产支持不免除必要休息间隔、安全排班、交通或合格负责人规则。"), t(locale, "Manager confirms the coverage plan before the shift.", "主管須於班前確認涵蓋規劃。", "经理须在班前确认覆盖计划。")),
                    ),
                    (0.24, 0.43, 0.33),
                    6.85,
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "9. Carry-over / holidays and 10. benefits", "9. 遞延／假日與 10. 員工福利", "9. 结转／假日与 10. 员工福利"),
            blocks=(
                Heading(t(locale, "9. Annual leave carry-over, public holidays, and settlement", "9. 年假遞延、國定假日與結算", "9. 年假结转、国定假日与结算"), 1),
                BulletList(
                    (
                        t(locale, "Up to 5 unused annual-leave days may be carried to the next year and must be used by March 31.", "未用年假最多可遞延 5 天至次年，須於 3 月 31 日前使用。", "未用年假最多可结转 5 天至次年，须于 3 月 31 日前使用。"),
                        t(locale, "Taiwan and Thailand public holidays are applied by the receiving site's calendar and local law; Launch Ramp schedules may require a separately approved shift replacement or compensation route.", "台灣與泰國國定假日依工作地行事曆及法規套用；Launch Ramp 排班如需替代或補償，須另經核准。", "台湾与泰国国定假日按工作地日历及法规应用；Launch Ramp 排班如需替代或补偿，须另经批准。"),
                        t(locale, "Transfer or separation triggers an HR balance and benefit settlement. No manager may promise a value not confirmed by the current HR process.", "調動或離職由 HR 執行餘額及福利結算；主管不得承諾未經現行 HR 流程確認的金額。", "调动或离职由 HR 执行余额及福利结算；经理不得承诺未经现行 HR 流程确认的金额。"),
                    )
                ),
                Heading(t(locale, "10. Employee benefits and plant allowances", "10. 員工福利與廠區津貼", "10. 员工福利与工厂补贴"), 1),
                Table(
                    (
                        t(locale, "Benefit category", "福利類別", "福利类别"),
                        t(locale, "Available support", "可用支援", "可用支持"),
                        t(locale, "Eligibility / route", "資格／路徑", "资格／路径"),
                    ),
                    (
                        (t(locale, "Health and medical", "健康與醫療", "健康与医疗"), t(locale, "Annual health check, industrial / ergonomic / HV exposure surveillance, group medical, dental, life, accident cover, and EAP", "年度健檢、工業／人因／HV 暴露監測、團體醫療／牙科／壽險／意外險及 EAP", "年度体检、工业／人因／HV 暴露监测、团体医疗／牙科／寿险／意外险及 EAP"), t(locale, "Based on service, role, site, hazard exposure, and enrollment pack.", "依年資、角色、廠區、危害暴露及申請包。", "按年资、角色、工厂、危害暴露及申请包。")),
                        (t(locale, "Plant meals and transport", "廠區餐費與交通", "工厂餐费与交通"), t(locale, "Cafeteria / night-shift meal support, shuttle, transport, and parking assistance", "廠區餐廳／夜班餐費、交通車、交通與停車補助", "工厂餐厅／夜班餐费、班车、交通与停车补助"), t(locale, "Use the active site and shift roster.", "依有效廠區及班別名冊。", "按有效工厂及班次名单。")),
                        (t(locale, "PPE and safety footwear", "PPE 與安全鞋", "PPE 与安全鞋"), t(locale, "Approved safety footwear, arc-rated / HV PPE, uniform, and job-specific protective equipment", "核准安全鞋、防電弧／HV PPE、制服及職務專用防護裝備", "批准安全鞋、防电弧／HV PPE、制服及岗位专用防护装备"), t(locale, "Only qualified site safety sources can approve substitutions.", "只有合格廠區安全來源可核准替代品。", "只有合格工厂安全来源可批准替代品。")),
                        (t(locale, "Life events and recognition", "生活事件與表揚", "生活事件与表彰"), t(locale, "Birthday, festival, marriage, bereavement, new-baby, service, and EV launch recognition", "生日、節慶、婚喪、生育、年資及 EV 量產表揚", "生日、节庆、婚丧、生育、年资及 EV 量产表彰"), t(locale, "Apply by the published deadline in MyHR or the approved benefits channel.", "於期限前透過 MyHR 或核准福利管道申請。", "在期限前通过 MyHR 或批准福利渠道申请。")),
                        (t(locale, "Learning and certification", "學習與證照", "学习与认证"), t(locale, "Tailwind Learning, IATF 16949, PPAP, HV, engineering, quality, and manager-development support", "Tailwind Learning、IATF 16949、PPAP、HV、工程、品質及主管培訓支援", "Tailwind Learning、IATF 16949、PPAP、HV、工程、质量及经理培养支持"), t(locale, "Course, certification, and expense approval is required before commitment.", "承諾前須取得課程、證照及費用核准。", "承诺前须取得课程、认证及费用批准。")),
                    ),
                    (0.25, 0.44, 0.31),
                    6.65,
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "11. Onboarding, transfers, and worked scenarios", "11. 到職、調動與實務情境", "11. 入职、调动与实务场景"),
            blocks=(
                Heading(t(locale, "11. Onboarding, probation, transfers, and life events", "11. 到職、試用、調動與生活事件", "11. 入职、试用、调动与生活事件"), 1),
                Table(
                    (
                        t(locale, "Change", "異動", "变更"),
                        t(locale, "Handbook rule", "手冊規則", "手册规则"),
                    ),
                    (
                        (t(locale, "New hire / probation", "新進／試用期", "新员工／试用期"), t(locale, "Annual leave and benefits start on the approved service / enrollment schedule; no manager may promise an earlier date.", "年假與福利依核准之年資／申請時程生效；主管不得承諾更早日期。", "年假与福利按批准的年资／申请时程生效；经理不得承诺更早日期。")),
                        (t(locale, "Shop Floor / HQ / Vehicle Engineering transfer", "Shop Floor／HQ／Vehicle Engineering 轉調", "Shop Floor／HQ／Vehicle Engineering 调动"), t(locale, "Reassess station qualification, coverage, shift date, and Launch support. Approved leave is not silently cancelled.", "重新評估工站資格、涵蓋、班次日期與 Launch 支援；既有核准假不得靜默取消。", "重新评估工位资质、覆盖、班次日期与 Launch 支持；既有批准假不得静默取消。")),
                        (t(locale, "Cross-site assignment", "跨廠區指派", "跨工厂指派"), t(locale, "The receiving site's HR, public-holiday calendar, safety qualification, and benefits route applies after confirmed transfer.", "轉調確認後，依接收廠區 HR、國定假日、安全資格及福利路徑辦理。", "调动确认后，按接收工厂 HR、国定假日、安全资质及福利路径办理。")),
                        (t(locale, "Leave without pay / return / separation", "留職停薪／復職／離職", "停薪留职／复岗／离职"), t(locale, "Local HR recalculates eligibility, benefit continuity, balance, and return / settlement steps.", "當地 HR 重新計算資格、福利續保、餘額及復職／結算步驟。", "当地 HR 重新计算资格、福利续保、余额及复岗／结算步骤。")),
                    ),
                    (0.32, 0.68),
                    7.05,
                ),
                Heading(t(locale, "Worked scenarios", "實務情境", "实务场景"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Correct result", "正確結果", "正确结果"),
                    ),
                    (
                        (t(locale, "TW-A3 Shop Floor annual leave March 19-20", "TW-A3 Shop Floor 3/19-20 年假", "TW-A3 Shop Floor 3/19-20 年假"), t(locale, "Restricted; Production Manager and HR must both approve.", "受限制；須 Production Manager 與 HR 共同核准。", "受限制；须 Production Manager 与 HR 共同批准。")),
                        (t(locale, "HQ / Vehicle Engineering planned annual / personal leave supports Launch Ramp, March 19-20", "HQ / Vehicle Engineering 3/19-20 預排年假／事假，並支援 Launch Ramp", "HQ / Vehicle Engineering 3/19-20 计划年假／事假，并支持 Launch Ramp"), t(locale, "Director approval is required.", "須 Director 核准。", "须 Director 批准。")),
                        (t(locale, "HQ / Vehicle Engineering planned annual / personal leave March 19-20, explicitly does not support", "HQ / Vehicle Engineering 3/19-20 預排年假／事假，明確不支援", "HQ / Vehicle Engineering 3/19-20 计划年假／事假，明确不支持"), t(locale, "Standard manager approval; do not treat a blank as No.", "標準主管核准；不得把空白視為 No。", "标准经理审批；不得把空白视为 No。")),
                        (t(locale, "Night shift starts March 21 and ends March 22", "Night shift 3/21 開始、3/22 結束", "Night shift 3/21 开始、3/22 结束"), t(locale, "The shift is attributed to March 21 and remains in the restriction window.", "班次歸屬 3/21，仍在限制期。", "班次归属 3/21，仍在限制期。")),
                        (t(locale, "Sick leave during March 15-17", "3/15-17 病假", "3/15-17 病假"), t(locale, "Exempt from the notice and Launch Ramp extra-approver matrix.", "免通知期及 Launch Ramp 額外核准矩陣。", "免通知期及 Launch Ramp 额外审批矩阵。")),
                        (t(locale, "Marriage leave starts March 18", "婚假自 3/18 開始", "婚假自 3/18 开始"), t(locale, "Use section 3 and normal HR approval, not the Annual / Personal Launch Ramp matrix.", "依第 3 節及正常 HR 核准，不適用年假／事假 Launch Ramp 矩陣。", "按第 3 节及正常 HR 审批，不适用年假／事假 Launch Ramp 矩阵。")),
                    ),
                    (0.53, 0.47),
                    6.9,
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "12. FAQ, site HR contacts, and governance", "12. FAQ、廠區 HR 與治理", "12. FAQ、工厂 HR 与治理"),
            blocks=(
                Heading(t(locale, "12. Frequently asked questions", "12. 常見問題", "12. 常见问题"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Answer", "答案", "答案"),
                    ),
                    (
                        (t(locale, "How many paid marriage-leave days?", "婚假有幾天？", "婚假有几天？"), t(locale, "5 paid days within 3 months of registration; cite section 3.", "5 天有薪，登記後 3 個月內；引用第 3 節。", "5 天带薪，登记后 3 个月内；引用第 3 节。")),
                        (t(locale, "Which date applies to a Night shift?", "Night shift 以哪日判定？", "Night shift 按哪天判定？"), t(locale, "The shift-start date. March 21 remains March 21; section 2.", "班次開始日；3/21 仍算 3/21；第 2 節。", "班次开始日；3/21 仍算 3/21；第 2 节。")),
                        (t(locale, "How much notice is needed for 2 days?", "2 天通知期？", "2 天通知期？"), t(locale, "At least 3 Monday-Friday working days; section 4.", "至少 3 個 Monday-Friday 工作日；第 4 節。", "至少 3 个 Monday-Friday 工作日；第 4 节。")),
                        (t(locale, "How much notice is needed for 3+ days?", "3 天以上通知期？", "3 天以上通知期？"), t(locale, "At least 14 calendar days; section 4.", "至少 14 個日曆日；第 4 節。", "至少 14 个日历日；第 4 节。")),
                        (t(locale, "Who approves Shop Floor annual leave March 19-20?", "Shop Floor 3/19-20 年假由誰核准？", "Shop Floor 3/19-20 年假由谁批准？"), t(locale, "Production Manager and HR must both approve under section 5.", "依第 5 節須 Production Manager 與 HR 共同核准。", "按第 5 节须 Production Manager 与 HR 共同批准。")),
                        (t(locale, "Does every leave type use the Launch Ramp matrix?", "每種假別都套用 Launch Ramp 矩陣嗎？", "每种假期都套用 Launch Ramp 矩阵吗？"), t(locale, "No. Extra approvals in section 5 are only for planned Annual / Personal leave.", "不會。第 5 節額外核准僅限預排年假／事假。", "不会。第 5 节额外审批仅限计划年假／事假。")),
                        (t(locale, "Can HQ / Vehicle Engineering be treated as No when support is blank?", "HQ / Vehicle Engineering 支援狀態空白能否視為 No？", "HQ / Vehicle Engineering 支持状态空白能否视为 No？"), t(locale, "No. Confirm the support status before selecting a route.", "不可以；選擇路徑前須確認支援狀態。", "不可以；选择路径前须确认支持状态。")),
                        (t(locale, "Can a pre-check approve or access a balance?", "預檢可核准或查餘額嗎？", "预检可审批或查余额吗？"), t(locale, "No. It is advisory; use MyHR for balance and approval.", "不可以；預檢僅供參考，餘額與核准請用 MyHR。", "不可以；预检仅供参考，余额与审批请用 MyHR。")),
                    ),
                    (0.47, 0.53),
                    6.8,
                ),
                Heading(t(locale, "Site HR and policy governance", "廠區 HR 與政策治理", "工厂 HR 与政策治理"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Contact / route", "聯絡／路徑", "联系／路径"),
                        t(locale, "Include", "提供內容", "提供内容"),
                    ),
                    (
                        (t(locale, "TW-A1 / TW-A2 / TW-A3 / HQ / Vehicle Engineering", "TW-A1／TW-A2／TW-A3／HQ／Vehicle Engineering", "TW-A1／TW-A2／TW-A3／HQ／Vehicle Engineering"), "automotive-hr@tailwindtraders.com", t(locale, "Site, role, dates, leave type, and section; no medical or HV procedure detail.", "廠區、角色、日期、假別與章節；不含醫療或 HV 作業細節。", "工厂、角色、日期、假期与章节；不含医疗或 HV 作业细节。")),
                        ("TH-A4", t(locale, "TH-A4 HR / Thailand statutory route", "TH-A4 HR／泰國法規路徑", "TH-A4 HR／泰国法规路径"), t(locale, "Thailand site and local-law topic.", "泰國工作地與當地法規議題。", "泰国工作地与当地法规议题。")),
                        (t(locale, "Benefits enrollment", "福利申請", "福利申请"), "benefits-aut@tailwindtraders.com", t(locale, "Benefit, site, enrollment window, and approved employee identifier.", "福利、廠區、申請期間與核准員工識別碼。", "福利、工厂、申请期间与批准员工标识。")),
                        (t(locale, "MyHR access", "MyHR 存取", "MyHR 访问"), "myhr-support@tailwindtraders.com", t(locale, "Error time and message; never a password, token, medical, or vehicle-control secret.", "錯誤時間與訊息；不得包含密碼、權杖、醫療或車輛控制機密。", "错误时间与信息；不得包含密码、令牌、医疗或车辆控制机密。")),
                        (t(locale, "Policy control", "政策控制", "政策控制"), owner, t(locale, "Annual review and review after launch-calendar, law, benefit, site, or approver changes.", "每年及量產日曆、法律、福利、廠區或核准人變更後覆核。", "每年及量产日历、法律、福利、工厂或审批人变更后复核。")),
                    ),
                    (0.27, 0.34, 0.39),
                    6.6,
                ),
            ),
        ),
    )

    contracts = (
        t(locale, "2.2 Day and Night shift date attribution", "2.2 Day/Night 班日期歸屬", "2.2 Day/Night 班日期归属"),
        t(locale, "3. Marriage leave", "3. 婚假", "3. 婚假"),
        t(locale, "4.2 Advance notice requirements", "4.2 事前通知規則", "4.2 提前通知规则"),
        t(locale, "5. Model Launch Ramp leave restrictions", "5. Model Launch Ramp 休假限制", "5. Model Launch Ramp 休假限制"),
        t(locale, "5 paid days of marriage leave", "5 天有薪婚假", "5 天带薪婚假"),
        t(locale, "At least 3 Monday-Friday working days", "至少 3 個 Monday-Friday 工作日", "至少 3 个 Monday-Friday 工作日"),
        "March 12-21",
        t(
            locale,
            "HQ / Vehicle Engineering planned annual / personal leave",
            "HQ / Vehicle Engineering 3/19-20 預排年假／事假",
            "HQ / Vehicle Engineering 3/19-20 计划年假／事假",
        ),
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Automotive Manufacturing BU | Employee and Launch Ramp policy | Version 2.0",
            "Tailwind Traders 汽車製造事業部｜員工與 Launch Ramp 政策｜2.0 版",
            "Tailwind Traders 汽车制造事业部｜员工与 Launch Ramp 政策｜2.0 版",
        ),
        author=author,
        document_id=document_id,
        version="2.0",
        effective_date="2026-01-01",
        owner=owner,
        review_cycle=t(locale, "Annual", "每年", "每年"),
        applies_to=applies_to,
        system_of_record=system_of_record,
        pages=pages,
        contract_phrases=contracts,
    )
