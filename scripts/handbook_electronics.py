"""Structured multilingual content for the Electronics employee handbook."""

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
        raise ValueError(f"unknown Electronics handbook locale: {locale}")

    title = t(
        locale,
        "Employee Leave and Benefits Guide",
        "員工休假與福利指南",
        "员工休假与福利指南",
    )
    author = "Tailwind Traders Electronics Manufacturing BU"
    document_id = "TT-ELM-HR-001"
    owner = t(
        locale,
        "Electronics Manufacturing Human Resources",
        "電子製造事業部人資",
        "电子制造事业部人力资源",
    )
    applies_to = t(
        locale,
        "Day and Night shift employees at TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D",
        "TW-N1、TW-C2、TW-S3、MY-P4、HQ 與 R&D 之 Day/Night 班員工",
        "TW-N1、TW-C2、TW-S3、MY-P4、HQ 与 R&D 的 Day/Night 班员工",
    )
    system_of_record = t(
        locale,
        "MyHR is the system of record for employee balances, requests, evidence, approvals, and changes.",
        "MyHR 是員工假別餘額、申請、證明、核准與異動的正式系統。",
        "MyHR 是员工假期余额、申请、证明、审批与变更的正式系统。",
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
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and after a material policy or site-calendar change", "每年及重大政策或廠區行事曆異動後", "每年及重大政策或工厂日历变更后")),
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
                        t(locale, "Primary rule", "主要規則", "主要规则"),
                    ),
                    (
                        ("1-2", t(locale, "Which site, role, and shift rule applies?", "適用哪個廠區、角色與班別規則？", "适用哪个工厂、角色与班次规则？"), t(locale, "Production Line / Office & R&D and shift-start date", "Production Line／Office & R&D 與班次開始日", "Production Line／Office & R&D 与班次开始日")),
                        ("3", t(locale, "How does marriage leave work?", "婚假如何辦理？", "婚假如何办理？"), t(locale, "5 paid days within 3 months of registration", "登記後 3 個月內 5 天有薪", "登记后 3 个月内 5 天带薪")),
                        ("4", t(locale, "How much notice and handover is required?", "需要多久通知與交接？", "需要多久通知与交接？"), t(locale, "MyHR, notice table, relief coverage", "MyHR、通知表、代理涵蓋", "MyHR、通知表、代理覆盖")),
                        ("5", t(locale, "What changes during Peak Shipment?", "Peak Shipment 期間有哪些變化？", "Peak Shipment 期间有哪些变化？"), t(locale, "October 12-21 approval matrix for Annual / Personal leave", "10 月 12-21 年假／事假核准矩陣", "10 月 12-21 年假／事假审批矩阵")),
                        ("6-12", t(locale, "What privacy, benefits, examples, and contacts apply?", "隱私、福利、範例與聯絡窗口為何？", "隐私、福利、示例与联系窗口为何？"), t(locale, "Approval boundary, total rewards, FAQ, and site HR", "核准界線、整體福利、FAQ 與廠區 HR", "审批边界、整体福利、FAQ 与工厂 HR")),
                    ),
                    (0.15, 0.45, 0.40),
                    7.35,
                ),
                Callout(
                    t(locale, "Pre-check boundary", "預檢界線", "预检边界"),
                    (
                        t(
                            locale,
                            "This handbook supports leave pre-checks and employee planning. It does not approve or submit a request and does not expose an employee's balance; responsible HR and business managers retain approval authority.",
                            "本手冊供休假預檢與員工規劃，不核准或送出申請，也不揭露個人餘額；核准權仍由負責 HR 與事業主管保留。",
                            "本手册供休假预检与员工规划，不审批或提交申请，也不披露个人余额；审批权仍由责任 HR 与业务主管保留。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Scope and 2. employee workgroups / shifts", "1. 適用範圍與 2. 員工族群／班別", "1. 适用范围与 2. 员工群体／班次"),
            blocks=(
                Heading(t(locale, "1. Scope, eligibility, and system of record", "1. 適用範圍、資格與正式系統", "1. 适用范围、资格与正式系统"), 1),
                Paragraph(
                    t(
                        locale,
                        "This guide applies to eligible employees at TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D across Day and Night shifts. Company leave is administered in MyHR; statutory leave continues to follow the employee's applicable Taiwan or Malaysia rule and local HR process.",
                        "本指南適用於 TW-N1、TW-C2、TW-S3、MY-P4、HQ 與 R&D 的 Day/Night 班符合資格員工。公司假別在 MyHR 管理；法定假別仍依員工適用之台灣或馬來西亞規定及當地 HR 流程辦理。",
                        "本指南适用于 TW-N1、TW-C2、TW-S3、MY-P4、HQ 与 R&D 的 Day/Night 班符合资格员工。公司假期在 MyHR 管理；法定假期仍按员工适用的台湾或马来西亚规定及当地 HR 流程办理。",
                    )
                ),
                Table(
                    (
                        t(locale, "Population", "族群", "群体"),
                        t(locale, "Typical setting", "典型情境", "典型情境"),
                        t(locale, "Coverage expectation", "涵蓋要求", "覆盖要求"),
                    ),
                    (
                        (t(locale, "Production Line", "Production Line", "Production Line"), "FATP / SMT / AOI / PWR", t(locale, "Staffing, line handoff, qualification, and a trained relief person must be confirmed.", "確認人力、產線交接、資格及合格代理人。", "确认人员、产线交接、资格及合格代理人。")),
                        (t(locale, "Office / R&D", "Office / R&D", "Office / R&D"), "HQ / R&D", t(locale, "Use business-deliverable coverage; do not automatically apply Production Line restrictions.", "以業務交付涵蓋規則為準，不自動套用 Production Line 限制。", "以业务交付覆盖规则为准，不自动套用 Production Line 限制。")),
                        (t(locale, "Night Shift", "Night Shift", "Night Shift"), t(locale, "Overnight shift", "跨日夜班", "跨日夜班"), t(locale, "Use the shift-start date for the policy calendar.", "政策日曆以班次開始日判定。", "政策日历按班次开始日判定。")),
                    ),
                    (0.25, 0.26, 0.49),
                    7.5,
                ),
                Heading(t(locale, "2.1 Production Line and Office / R&D coverage", "2.1 Production Line 與 Office / R&D 涵蓋", "2.1 Production Line 与 Office / R&D 覆盖"), 1),
                BulletList(
                    (
                        t(locale, "Production Line leave requires plant staffing, a line handoff, equipment or process ownership, and trained relief for the affected station or process.", "Production Line 請假須確認廠區人力、產線交接、設備／製程責任及受影響工站或流程的合格代理人。", "Production Line 请假须确认工厂人员、产线交接、设备／工艺责任及受影响工站或流程的合格代理人。"),
                        t(locale, "Office / R&D follows business coverage. If Peak Shipment support is relevant, the employee must state that support role rather than rely on a line label.", "Office / R&D 依業務涵蓋；涉及 Peak Shipment 支援時，員工須明確說明支援角色，不得僅依產線標籤推測。", "Office / R&D 按业务覆盖；涉及 Peak Shipment 支持时，员工须明确说明支持角色，不得仅按产线标签推测。"),
                        t(locale, "An employee cannot be moved to another line, role, or qualification just to make the pre-check pass.", "不得為了讓預檢通過而任意改派其他產線、角色或資格。", "不得为了让预检通过而任意改派其他产线、角色或资格。"),
                    )
                ),
                Heading(t(locale, "2.2 Day and Night shift date attribution", "2.2 Day/Night 班日期歸屬", "2.2 Day/Night 班日期归属"), 1),
                Callout(
                    t(locale, "Shift-start date", "班次開始日", "班次开始日"),
                    (
                        t(locale, "A Night Shift is attributed to the date the shift starts. A shift that starts October 21 and ends October 22 is an October 21 shift and must not be moved to October 22.", "Night Shift 以班次開始日期判定；10 月 21 日開始、10 月 22 日結束的班次仍屬 10 月 21 日，不得改算為 10 月 22 日。", "Night Shift 按班次开始日期判定；10 月 21 日开始、10 月 22 日结束的班次仍属 10 月 21 日，不得改算为 10 月 22 日。"),
                        t(locale, "Start and end dates are inclusive when calculating planned leave duration.", "預排請假期間包含起日與迄日。", "计划请假期间包含起始日与结束日。"),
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
                        t(locale, "Employees receive 5 paid days of marriage leave after approval. The leave must be completed within 3 months of the marriage registration date, and a copy of the marriage certificate is uploaded to MyHR.", "員工經核准後享 5 天有薪婚假，須於結婚登記日起 3 個月內請畢，並將結婚證書影本上傳 MyHR。", "员工经审批后享 5 天带薪婚假，须在结婚登记日起 3 个月内请完，并将结婚证书副本上传 MyHR。"),
                        t(locale, "Continuous or split use is coordinated for plant coverage. Marriage leave is governed by this section and the normal HR approval process; it is not treated as planned Annual or Personal leave under the Peak Shipment matrix in section 5.", "連續或分段請休須協調廠區涵蓋。婚假依本節及正常 HR 核准程序辦理，不列入第 5 節 Peak Shipment 年假／事假額外核准矩陣。", "连续或分段请休须协调工厂覆盖。婚假按本节及正常 HR 审批程序办理，不列入第 5 节 Peak Shipment 年假／事假额外审批矩阵。"),
                    ),
                    "policy",
                ),
                Table(
                    (
                        t(locale, "Marriage-leave step", "婚假步驟", "婚假步骤"),
                        t(locale, "Employee action", "員工動作", "员工动作"),
                        t(locale, "Boundary", "界線", "边界"),
                    ),
                    (
                        (t(locale, "Confirm eligibility", "確認資格", "确认资格"), t(locale, "Check the registration date and planned use dates.", "確認登記日期與預計使用日期。", "确认登记日期与计划使用日期。"), t(locale, "The 3-month completion window is mandatory.", "3 個月完成期限不可忽略。", "3 个月完成期限不可忽略。")),
                        (t(locale, "Plan coverage", "規劃涵蓋", "规划覆盖"), t(locale, "Name the qualified Production Line relief or Office/R&D handoff owner.", "確認 Production Line 合格代理人或 Office/R&D 交接負責人。", "确认 Production Line 合格代理人或 Office/R&D 交接负责人。"), t(locale, "Coverage is an operating step, not an alternate leave type.", "涵蓋是營運步驟，不是替代假別。", "覆盖是运营步骤，不是替代假期。")),
                        (t(locale, "Submit evidence", "提交證明", "提交证明"), t(locale, "Upload the marriage certificate copy and request in MyHR.", "於 MyHR 上傳結婚證書影本與申請。", "在 MyHR 上传结婚证书副本与申请。"), t(locale, "Do not place identity or family details in a policy chat.", "不得於政策對話放置身分或家庭細節。", "不得在政策对话中放置身份或家庭细节。")),
                    ),
                    (0.25, 0.43, 0.32),
                    7.45,
                ),
                Heading(t(locale, "4. How to apply and what to record", "4. 如何申請及應記錄內容", "4. 如何申请及应记录内容"), 1),
                NumberedList(
                    (
                        t(locale, "Identify employee group, plant, line when applicable, leave type, shift, start date, end date, and expected notice.", "確認員工族群、廠區、適用時的產線、假別、班別、起日、迄日與預估通知期。", "确认员工群体、工厂、适用时的产线、假期类型、班次、起始日、结束日与预计通知期。"),
                        t(locale, "Agree handover and qualified relief with the manager; use the shift-start date for Day and Night shifts.", "與主管確認交接及合格代理；Day/Night 皆使用班次開始日。", "与经理确认交接及合格代理；Day/Night 均使用班次开始日。"),
                        t(locale, "Create the request in MyHR, add required evidence, and identify any October 12-21 overlap.", "於 MyHR 建立申請、附必要證明並標示任何 10 月 12-21 重疊。", "在 MyHR 创建申请、附必要证明并标记任何 10 月 12-21 重叠。"),
                        t(locale, "Wait for all required approvals. A card, agent response, email, or calendar entry does not prove approval.", "等待所有必要核准；卡片、agent 回覆、郵件或行事曆都不構成核准證明。", "等待所有必要审批；卡片、agent 回复、邮件或日历都不构成审批证明。"),
                    )
                ),
                Paragraph(
                    t(
                        locale,
                        "For a changed date or leave type, MyHR starts a new review. Cancelled approved leave must be updated promptly so the plant can restore staffing and records.",
                        "日期或假別變更會在 MyHR 重新審核；已核准請假若取消，須立即更新以恢復廠區人力與紀錄。",
                        "日期或假期类型变更会在 MyHR 重新审核；已批准请假若取消，须立即更新以恢复工厂人员与记录。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4. Notice rules and Production Line handover", "4. 通知期與 Production Line 交接", "4. 通知期与 Production Line 交接"),
            blocks=(
                Heading(t(locale, "4.2 Advance notice requirements", "4.2 事前通知規則", "4.2 提前通知规则"), 1),
                Table(
                    (
                        t(locale, "Leave request", "請假申請", "请假申请"),
                        t(locale, "Minimum notice", "最低通知期", "最低通知期"),
                        t(locale, "Counting and exception", "計算與例外", "计算与例外"),
                    ),
                    (
                        (t(locale, "1 or 2 leave days", "1-2 天請假", "1-2 天请假"), t(locale, "At least 3 Monday-Friday working days", "至少 3 個 Monday-Friday 工作日", "至少 3 个 Monday-Friday 工作日"), t(locale, "Count qualifying Monday-Friday days before the first shift-start date.", "自首個班次開始日前計算合格 Monday-Friday 工作日。", "自第一个班次开始日前计算合格 Monday-Friday 工作日。")),
                        (t(locale, "3 or more consecutive days", "連續 3 天以上", "连续 3 天以上"), t(locale, "At least 14 calendar days", "至少 14 個日曆日", "至少 14 个日历日"), t(locale, "Include weekends and public holidays in the calendar-day count.", "日曆日計算包含週末及國定假日。", "日历日计算包含周末及国定假日。")),
                        (t(locale, "Sick or bereavement leave", "病假或喪假", "病假或丧假"), t(locale, "No advance notice required", "免事前通知", "无需提前通知"), t(locale, "Use the emergency route; the Peak Shipment restriction does not apply.", "走緊急路徑；Peak Shipment 限制不適用。", "走紧急路径；Peak Shipment 限制不适用。")),
                    ),
                    (0.28, 0.33, 0.39),
                    7.35,
                ),
                Callout(
                    t(locale, "Notice examples", "通知範例", "通知示例"),
                    (
                        t(locale, "A one-day request submitted on Thursday for a Monday absence does not meet 3 Monday-Friday working days. A five-day request submitted 15 calendar days before the first shift-start date meets the 14-day minimum, before any role-specific Peak check.", "週四送出星期一 1 天假申請，未達 3 個 Monday-Friday 工作日；若 5 天假於首班日前 15 個日曆日送出，已達 14 天最低通知期，仍須另做角色別 Peak 檢核。", "周四提交星期一 1 天假申请，未达 3 个 Monday-Friday 工作日；若 5 天假在首班日前 15 个日历日提交，已达 14 天最低通知期，仍须另做角色级 Peak 检查。"),
                    ),
                    "info",
                ),
                Heading(t(locale, "4.3 Production Line relief and handover checklist", "4.3 Production Line 代理與交接清單", "4.3 Production Line 代理与交接清单"), 1),
                BulletList(
                    (
                        t(locale, "Name the trained relief owner and confirm their current qualification for the affected line or process.", "指定合格代理人並確認其對受影響產線或製程的有效資格。", "指定合格代理人并确认其对受影响产线或工艺的有效资质。"),
                        t(locale, "Record material, equipment, yield, ESD, quality, and open-work status in the approved shift handoff system.", "於核准班次交接系統記錄物料、設備、良率、ESD、品質與未結工作狀態。", "在批准班次交接系统记录物料、设备、良率、ESD、质量与未结工作状态。"),
                        t(locale, "Name the next checkpoint and responsible shift owner; never infer staffing readiness from an inventory or production document alone.", "指定下一查核點及班別負責人；不得僅憑庫存或生產文件推論人力就緒。", "指定下一检查点及班次负责人；不得仅凭库存或生产文件推断人员就绪。"),
                        t(locale, "If relief coverage or a qualification cannot be confirmed, escalate the scheduling decision before submitting a planned request.", "若代理涵蓋或資格無法確認，須先升級排班決策再送預排申請。", "若代理覆盖或资格无法确认，须先升级排班决策再提交计划申请。"),
                    )
                ),
                Heading(t(locale, "Emergency and safety path", "緊急與安全路徑", "紧急与安全路径"), 2),
                Paragraph(
                    t(
                        locale,
                        "Safety, ESD, medical, or urgent care situations use site emergency procedures. No staffing, notice, or policy check may delay urgent care or the employee's immediate safety reporting.",
                        "安全、ESD、醫療或緊急照護依廠區緊急程序辦理；任何人力、通知期或政策檢核都不得延誤緊急照護或立即安全通報。",
                        "安全、ESD、医疗或紧急照护按工厂紧急程序办理；任何人员、通知期或政策检查都不得延误紧急照护或立即安全报告。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Peak Shipment leave restrictions (October 12-21)", "5. Peak Shipment 休假限制（10 月 12-21 日）", "5. Peak Shipment 休假限制（10 月 12-21 日）"),
            blocks=(
                Heading(t(locale, "5.1 Controlled calendar and scope", "5.1 管制日曆與適用範圍", "5.1 管制日历与适用范围"), 1),
                Table(
                    (
                        t(locale, "Period", "期間", "期间"),
                        t(locale, "Dates", "日期", "日期"),
                        t(locale, "Meaning", "意義", "含义"),
                    ),
                    (
                        (t(locale, "Freeze and changeover", "Freeze 與 changeover", "Freeze 与 changeover"), "October 12-14", t(locale, "Controlled setup, line change, and readiness period.", "受控建置、換線與就緒期間。", "受控配置、换线与就绪期间。")),
                        (t(locale, "Peak Shipment Week", "Peak Shipment Week", "Peak Shipment Week"), "October 15-21", t(locale, "Highest controlled shipment period.", "最高管制出貨期間。", "最高管制出货期间。")),
                        (t(locale, "Complete restriction window", "完整限制期", "完整限制期"), "October 12-21 " + t(locale, "inclusive", "（含首尾）", "（含首尾）"), t(locale, "Any overlap triggers the role check for planned Annual / Personal leave.", "任何重疊都觸發預排年假／事假的角色檢核。", "任何重叠都触发计划年假／事假的角色检查。")),
                    ),
                    (0.3, 0.25, 0.45),
                    7.35,
                ),
                Callout(
                    t(locale, "Planned Annual and Personal leave only", "僅適用預排年假與事假", "仅适用于计划年假与事假"),
                    (
                        t(
                            locale,
                            "The extra approver matrix below applies only to planned Annual leave and Personal leave overlapping October 12-21. It must not be generalized to every other leave type.",
                            "下列額外核准矩陣僅適用於與 10 月 12-21 日重疊的預排年假與事假，不得擴大套用至所有其他假別。",
                            "下列额外审批矩阵仅适用于与 10 月 12-21 日重叠的计划年假与事假，不得扩大套用于所有其他假期。",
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
                        (t(locale, "Production Line", "Production Line", "Production Line"), t(locale, "Restricted during October 12-21", "10/12-21 期間受限制", "10/12-21 期间受限制"), t(locale, "Plant Manager and HR must both approve; confirm relief and line handoff.", "須 Plant Manager 與 HR 共同核准，並確認代理及產線交接。", "须 Plant Manager 与 HR 共同批准，并确认代理及产线交接。")),
                        (t(locale, "Office / R&D supporting Peak Shipment", "支援 Peak Shipment 的 Office / R&D", "支持 Peak Shipment 的 Office / R&D"), t(locale, "Restricted during October 12-21", "10/12-21 期間受限制", "10/12-21 期间受限制"), t(locale, "Department Head approval is required.", "須 Department Head 核准。", "须 Department Head 批准。")),
                        (t(locale, "Office / R&D not supporting Peak Shipment", "未支援 Peak Shipment 的 Office / R&D", "未支持 Peak Shipment 的 Office / R&D"), t(locale, "Standard manager approval", "標準主管核准", "标准经理审批"), t(locale, "Confirm the non-support status; never infer it. Apply the section 4 notice rule.", "確認非支援狀態且不得推測；仍套用第 4 節通知規則。", "确认非支持状态且不得推测；仍应用第 4 节通知规则。")),
                        (t(locale, "Outside October 12-21", "10/12-21 之外", "10/12-21 之外"), t(locale, "Standard manager route", "標準主管路徑", "标准经理路径"), t(locale, "Use MyHR and section 4 notice rules.", "使用 MyHR 與第 4 節通知規則。", "使用 MyHR 与第 4 节通知规则。")),
                    ),
                    (0.3, 0.31, 0.39),
                    7.0,
                ),
                Heading(t(locale, "5.3 Exemptions and overlap", "5.3 豁免與重疊", "5.3 豁免与重叠"), 1),
                BulletList(
                    (
                        t(locale, "Sick and bereavement leave are exempt from the notice rule and the Peak Shipment restriction; use the emergency or normal bereavement reporting path.", "病假與喪假豁免通知規則及 Peak Shipment 限制；改走緊急或正常喪親通報路徑。", "病假与丧假豁免通知规则及 Peak Shipment 限制；改走紧急或正常丧亲报告路径。"),
                        t(locale, "Marriage leave (section 3) and statutory / parental / special leave (section 7.5) do not enter the Annual / Personal extra-approver matrix.", "婚假（第 3 節）及法定／育嬰／特別假（第 7.5 節）不進入年假／事假額外核准矩陣。", "婚假（第 3 节）及法定／育儿／特别假（第 7.5 节）不进入年假／事假额外审批矩阵。"),
                        t(locale, "If any date overlaps the window, section 5 applies. An October 21 Night Shift is still in the window because the shift-start date is October 21.", "任一日期重疊即套用第 5 節；10 月 21 日 Night Shift 仍屬限制期，因判定日為班次開始日。", "任一日期重叠即应用第 5 节；10 月 21 日 Night Shift 仍属限制期，因为判断日为班次开始日。"),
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
                        t(locale, "A pre-check is not approval or submission. MyHR is the source for personal balance and final status.", "預檢不等於核准或送出；MyHR 才是個人餘額與最終狀態來源。", "预检不等于审批或提交；MyHR 才是个人余额与最终状态来源。"),
                        t(locale, "Policy questions should provide role, plant, line, shift dates, and leave category only. Do not include medical diagnosis, payroll, identity, bank, door-access, or badge details.", "政策查詢只提供角色、廠區、產線、班次日期與假別類別，不含醫療診斷、薪資、身分、銀行、門禁或識別證細節。", "政策查询只提供角色、工厂、产线、班次日期与假期类别，不含医疗诊断、薪资、身份、银行、门禁或胸牌细节。"),
                        t(locale, "Plant safety or medical emergencies always use the site emergency process; no approval matrix may delay urgent care.", "廠區安全或醫療緊急事件一律走現場緊急流程；任何核准矩陣都不得延誤緊急照護。", "工厂安全或医疗紧急事件一律走现场紧急流程；任何审批矩阵都不得延误紧急照护。"),
                    )
                ),
                Heading(t(locale, "7. Annual, personal, sick, bereavement, and statutory leave", "7. 年假、事假、病假、喪假與法定假", "7. 年假、事假、病假、丧假与法定假"), 1),
                Heading(t(locale, "7.1 Annual leave and 7.2 personal leave", "7.1 年假與 7.2 事假", "7.1 年假与 7.2 事假"), 2),
                Table(
                    (
                        t(locale, "Service", "年資", "年资"),
                        t(locale, "Annual leave", "每年特休", "每年年假"),
                        t(locale, "Shift conversion rule", "班別換算", "班次换算"),
                    ),
                    (
                        (t(locale, "Less than 1 year", "未滿 1 年", "未满 1 年"), "7 " + t(locale, "days, pro-rated", "天（按比例）", "天（按比例）"), t(locale, "A partial shift use follows HR's approved hour conversion.", "部分班次依 HR 核准時數換算。", "部分班次按 HR 核准工时换算。")),
                        ("1-2 " + t(locale, "years", "年", "年"), "10 " + t(locale, "days", "天", "天"), t(locale, "12-hour shift records use the scheduled shift day.", "12 小時班依排定班次日記錄。", "12 小时班按排定班次日记录。")),
                        ("3-4 " + t(locale, "years", "年", "年"), "12 " + t(locale, "days", "天", "天"), t(locale, "Do not convert by the previous day's shift end.", "不得以前一天班次結束點換算。", "不得按前一天班次结束点换算。")),
                        ("5-9 " + t(locale, "years", "年", "年"), "15 " + t(locale, "days", "天", "天"), t(locale, "Use the employee's active site calendar.", "使用員工現行廠區行事曆。", "使用员工当前工厂日历。")),
                        (t(locale, "10 years or more", "10 年以上", "10 年以上"), "18 " + t(locale, "days", "天", "天"), t(locale, "Unused days remain subject to carry-over limits.", "未使用天數仍受遞延限制。", "未使用天数仍受结转限制。")),
                    ),
                    (0.29, 0.28, 0.43),
                    7.35,
                ),
                Paragraph(
                    t(
                        locale,
                        "Personal leave is available up to 7 unpaid days per year with manager approval and confirmed Production Line relief or Office / R&D business coverage.",
                        "事假每年最多 7 天無薪，須主管核准，並確認 Production Line 合格代理或 Office / R&D 業務涵蓋。",
                        "事假每年最多 7 天无薪，须经理批准，并确认 Production Line 合格代理或 Office / R&D 业务覆盖。",
                    )
                ),
                Heading(t(locale, "7.3 Sick leave and 7.4 bereavement leave", "7.3 病假與 7.4 喪假", "7.3 病假与 7.4 丧假"), 2),
                Paragraph(
                    t(
                        locale,
                        "Notify the manager before the shift where practical. Sick leave of 2 or more consecutive days requires a medical certificate uploaded to MyHR within 3 working days after return. Bereavement leave is up to 3 paid days for immediate family and 1 paid day for another relative. Sick and bereavement leave are exempt from section 5.",
                        "可行時於開班前通知主管；連續病假 2 天以上須附醫師證明，返工後 3 個工作日內上傳 MyHR。喪假直系親屬最多 3 天有薪、其他親屬 1 天有薪；病假與喪假均豁免第 5 節限制。",
                        "可行时在开班前通知经理；连续病假 2 天以上须附医生证明，返岗后 3 个工作日内上传 MyHR。丧假直系亲属最多 3 天带薪、其他亲属 1 天带薪；病假与丧假均豁免第 5 节限制。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7.5 Statutory leave and 8. shift compensation", "7.5 法定假與 8. 班別補償", "7.5 法定假与 8. 班次补偿"),
            blocks=(
                Heading(t(locale, "7.5 Statutory, parental, and special leave", "7.5 法定、育嬰與特別假", "7.5 法定、育儿与特别假"), 1),
                Paragraph(
                    t(
                        locale,
                        "Maternity, paternity, parental, family-care, public-service, military-service, and other statutory leave follows the employee's applicable Taiwan or Malaysia rule. Local site HR confirms eligibility, evidence, pay treatment, benefit continuity, and return-to-work requirements. These leave types are not placed into the Annual / Personal Peak Shipment matrix in section 5.",
                        "產假、陪產假、育嬰假、家庭照顧假、公假、兵役召集及其他法定假，依員工適用的台灣或馬來西亞規定辦理。當地廠區 HR 確認資格、證明、薪資、福利續保及復職條件；這些假別不進入第 5 節年假／事假 Peak Shipment 矩陣。",
                        "产假、陪产假、育儿假、家庭照顾假、公假、兵役召集及其他法定假，按员工适用的台湾或马来西亚规定办理。当地工厂 HR 确认资格、证明、薪资、福利续保及复岗条件；这些假期不进入第 5 节年假／事假 Peak Shipment 矩阵。",
                    )
                ),
                Table(
                    (
                        t(locale, "Site market", "市場", "市场"),
                        t(locale, "Site HR route", "廠區 HR 路徑", "工厂 HR 路径"),
                        t(locale, "Do not infer", "不得推測", "不得推测"),
                    ),
                    (
                        (t(locale, "Taiwan", "台灣", "台湾"), "TW-N1 / TW-C2 / TW-S3 / HQ / R&D HR", t(locale, "Eligibility, statutory duration, pay, or evidence without the local policy.", "在缺乏當地政策時，不推測資格、法定期間、薪資或證明。", "缺少当地政策时，不推测资格、法定期限、薪资或证明。")),
                        (t(locale, "Malaysia", "馬來西亞", "马来西亚"), "MY-P4 HR", t(locale, "Taiwan entitlement as a substitute for the Malaysia route.", "不得以台灣權益取代馬來西亞路徑。", "不得用台湾权益替代马来西亚路径。")),
                    ),
                    (0.22, 0.39, 0.39),
                    7.5,
                ),
                Heading(t(locale, "8. Overtime, shift differentials, and time off in lieu", "8. 加班、班別津貼與補休", "8. 加班、班次补贴与调休"), 1),
                Table(
                    (
                        t(locale, "Control", "控制項", "控制项"),
                        t(locale, "Rule", "規則", "规则"),
                        t(locale, "Employee / manager action", "員工／主管動作", "员工／经理动作"),
                    ),
                    (
                        (t(locale, "Prior approval", "事前核准", "事前审批"), t(locale, "Overtime requires advance manager approval except a documented emergency response.", "加班須事前經主管核准；緊急應變除外但須留存紀錄。", "加班须事前经经理批准；紧急响应除外但须留存记录。"), t(locale, "Confirm hours, line, shift, and reason before work.", "工作前確認時數、產線、班別與原因。", "工作前确认时数、产线、班次与原因。")),
                        (t(locale, "Night shift differential", "夜班津貼", "夜班补贴"), t(locale, "The current site payroll table defines the eligible Night Shift hours and allowance band.", "依現行廠區薪資表認定合格 Night Shift 時段及津貼級距。", "按现行工厂薪资表认定合格 Night Shift 时段及补贴级别。"), t(locale, "Do not promise an amount not present in the local payroll source.", "不得承諾當地薪資來源未載明的金額。", "不得承诺当地薪资来源未载明的金额。")),
                        (t(locale, "Peak Shipment support", "Peak Shipment 支援", "Peak Shipment 支持"), t(locale, "Meal, transport, rest interval, and fatigue controls apply during extended shift coverage.", "延長班別涵蓋期間適用供餐、交通、休息間隔與防疲勞控制。", "延长班次覆盖期间适用供餐、交通、休息间隔与防疲劳控制。"), t(locale, "Managers document the coverage plan before the shift.", "主管須於班前記錄涵蓋規劃。", "经理须在班前记录覆盖计划。")),
                        (t(locale, "Time off in lieu", "補休", "调休"), t(locale, "Choose paid overtime or 1:1 time off; time off must be used within 60 days or is paid out.", "可選加班費或 1:1 補休；補休須於 60 天內使用，否則改發加班費。", "可选加班费或 1:1 调休；调休须在 60 天内使用，否则改发加班费。"), t(locale, "Book time off through MyHR and obtain approval before absence.", "透過 MyHR 預約補休並於缺勤前取得核准。", "通过 MyHR 预约调休并在缺勤前取得批准。")),
                    ),
                    (0.23, 0.42, 0.35),
                    6.95,
                ),
                Callout(
                    t(locale, "Fatigue control", "防疲勞控制", "防疲劳控制"),
                    (
                        t(locale, "An employee may not be scheduled contrary to required rest intervals or qualified-station rules. Overtime compensation does not replace a safe schedule.", "不得安排違反必要休息間隔或工站資格規則的班表；加班補償不能取代安全排班。", "不得安排违反必要休息间隔或工位资质规则的班表；加班补偿不能取代安全排班。"),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "9. Carry-over / holidays and 10. benefits", "9. 遞延／假日與 10. 員工福利", "9. 结转／假日与 10. 员工福利"),
            blocks=(
                Heading(t(locale, "9. Annual leave carry-over and year-end settlement", "9. 年假遞延與年終結算", "9. 年假结转与年终结算"), 1),
                BulletList(
                    (
                        t(locale, "Up to 5 unused annual-leave days can be carried to the next year and must be used by March 31 or they are lost.", "未用年假最多可遞延 5 天至次年，須於 3 月 31 日前使用，否則作廢。", "未用年假最多可结转 5 天至次年，须于 3 月 31 日前使用，否则作废。"),
                        t(locale, "Taiwan and Malaysia public-holiday calendars remain site-specific. A shift may be rescheduled, compensated, or replaced only under the active site calendar and local law.", "台灣及馬來西亞國定假日採廠區行事曆；班別只能依有效行事曆及當地法規重新排班、補償或補休。", "台湾及马来西亚国定假日按工厂日历；班次只能依据有效日历及当地法规重新排班、补偿或补休。"),
                        t(locale, "At transfer or termination, site HR calculates unused leave, compensation, and restored balances; managers must not invent a settlement amount.", "調動或離職時，由廠區 HR 計算未用假、補償及回復餘額；主管不得自行承諾結算金額。", "调动或离职时，由工厂 HR 计算未用假、补偿及恢复余额；经理不得自行承诺结算金额。"),
                    )
                ),
                Heading(t(locale, "10. Employee benefits and plant allowances", "10. 員工福利與廠區補助", "10. 员工福利与工厂补助"), 1),
                Table(
                    (
                        t(locale, "Benefit category", "福利類別", "福利类别"),
                        t(locale, "Available support", "可用支援", "可用支持"),
                        t(locale, "Eligibility / route", "資格／路徑", "资格／路径"),
                    ),
                    (
                        (t(locale, "Health and medical", "健康與醫療", "健康与医疗"), t(locale, "Annual health check, applicable cleanroom / manufacturing surveillance, group medical, dental, life, accident cover, and EAP", "年度健檢、適用無塵室／製造作業監測、團體醫療／牙科／壽險／意外險及 EAP", "年度体检、适用洁净室／制造作业监测、团体医疗／牙科／寿险／意外险及 EAP"), t(locale, "Based on service, job exposure, site, and enrollment pack.", "依年資、作業暴露、廠區及申請包。", "按年资、作业暴露、工厂及申请包。")),
                        (t(locale, "Plant meals and transport", "廠區餐費與交通", "工厂餐费与交通"), t(locale, "Cafeteria / night-shift meal support, approved shuttle, transport, and parking support", "廠區餐廳／夜班餐費、核准交通車、交通與停車補助", "工厂餐厅／夜班餐费、批准班车、交通与停车补助"), t(locale, "Use the current site roster and shift-assignment route.", "依現行廠區名冊及班別指派路徑。", "按现行工厂名单及班次指派路径。")),
                        (t(locale, "ESD / PPE / uniform", "ESD／PPE／制服", "ESD／PPE／制服"), t(locale, "ESD footwear, cleanroom garment, protective equipment, and approved uniform allowances", "ESD 安全鞋、無塵衣、防護裝備與核准制服津貼", "ESD 安全鞋、洁净服、防护装备与批准制服补贴"), t(locale, "Follow site safety requirements; never substitute an unapproved item.", "依廠區安全規範；不得替換未核准品項。", "按工厂安全规范；不得替换未批准物品。")),
                        (t(locale, "Life events and recognition", "生活事件與表揚", "生活事件与表彰"), t(locale, "Birthday, festival, marriage, bereavement, new-baby, and service-award support where eligible", "符合資格之生日、三節、婚喪、生育及年資獎勵", "符合资格的生日、节日、婚丧、生育及年资奖励"), t(locale, "Apply in MyHR or the published benefits channel before the stated window closes.", "於 MyHR 或公告福利管道在期限前申請。", "在 MyHR 或公告福利渠道于期限前申请。")),
                        (t(locale, "Learning and certification", "學習與證照", "学习与认证"), t(locale, "Tailwind Learning, approved IPC / quality / ESD / manufacturing certifications, and manager development", "Tailwind Learning、核准 IPC／品質／ESD／製造證照及主管培訓", "Tailwind Learning、批准 IPC／质量／ESD／制造认证及经理培养"), t(locale, "Course and expense pre-approval is required before enrollment.", "報名或支出前須取得課程及費用預先核准。", "报名或支出前须取得课程及费用预先批准。")),
                    ),
                    (0.25, 0.43, 0.32),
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
                        (t(locale, "New hire / probation", "新進／試用期", "新员工／试用期"), t(locale, "Annual leave and benefits start on the approved service / enrollment schedule; managers cannot promise an earlier date.", "年假與福利依核准之年資／申請時程生效；主管不得承諾更早日期。", "年假与福利按批准的年资／申请时程生效；经理不得承诺更早日期。")),
                        (t(locale, "Day / Night or line / Office transfer", "Day／Night 或產線／Office 轉調", "Day／Night 或产线／Office 调动"), t(locale, "Reassess qualification, coverage, shift date, and Peak support status; existing approved leave is not silently cancelled.", "重新評估資格、涵蓋、班次日期與 Peak 支援狀態；既有核准假不得靜默取消。", "重新评估资质、覆盖、班次日期与 Peak 支持状态；既有批准假不得静默取消。")),
                        (t(locale, "Cross-site assignment", "跨廠區指派", "跨工厂指派"), t(locale, "The employee follows the receiving site's HR process and public-holiday calendar after transfer confirmation.", "轉調確認後，員工依接收廠區 HR 流程及國定假日行事曆辦理。", "调动确认后，员工按接收工厂 HR 流程及国定假日日历办理。")),
                        (t(locale, "Leave without pay / return / separation", "留職停薪／復職／離職", "停薪留职／复岗／离职"), t(locale, "Local HR recalculates eligibility, benefit continuity, balance, and return or settlement steps.", "當地 HR 重新計算資格、福利續保、餘額及復職／結算步驟。", "当地 HR 重新计算资格、福利续保、余额及复岗／结算步骤。")),
                    ),
                    (0.29, 0.71),
                    7.15,
                ),
                Heading(t(locale, "Worked scenarios", "實務情境", "实务场景"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Correct result", "正確結果", "正确结果"),
                    ),
                    (
                        (t(locale, "TW-N1 Production Line annual leave October 18-19", "TW-N1 Production Line 申請 10/18-19 年假", "TW-N1 Production Line 申请 10/18-19 年假"), t(locale, "Restricted; both Plant Manager and HR approval are required.", "受限制；須 Plant Manager 與 HR 共同核准。", "受限制；须 Plant Manager 与 HR 共同批准。")),
                        (t(locale, "Office / R&D annual leave October 18-20, supports Peak Shipment", "Office / R&D 申請 10/18-20 年假並支援 Peak", "Office / R&D 申请 10/18-20 年假并支持 Peak"), t(locale, "Department Head approval is required.", "須 Department Head 核准。", "须 Department Head 批准。")),
                        (t(locale, "Office / R&D annual leave October 18-20, does not support Peak", "Office / R&D 申請 10/18-20 年假且不支援 Peak", "Office / R&D 申请 10/18-20 年假且不支持 Peak"), t(locale, "Use the standard manager route after non-support is explicitly confirmed.", "明確確認不支援後採標準主管流程。", "明确确认不支持后走标准经理流程。")),
                        (t(locale, "Night Shift starts October 21 and ends October 22", "Night Shift 10/21 開始、10/22 結束", "Night Shift 10/21 开始、10/22 结束"), t(locale, "The shift is attributed to October 21 and remains inside the restriction window.", "班次歸屬 10/21，仍在限制期內。", "班次归属 10/21，仍在限制期内。")),
                        (t(locale, "Sick leave during October 15-16", "10/15-16 病假", "10/15-16 病假"), t(locale, "Exempt from the notice and Peak extra-approver matrix; use the emergency path.", "免通知及 Peak 額外核准矩陣；走緊急路徑。", "免通知及 Peak 额外审批矩阵；走紧急路径。")),
                        (t(locale, "Marriage leave starts October 18", "婚假自 10/18 開始", "婚假自 10/18 开始"), t(locale, "Use section 3 and normal HR approval, not the Annual / Personal Peak matrix.", "依第 3 節及正常 HR 核准，不適用年假／事假 Peak 矩陣。", "按第 3 节及正常 HR 审批，不适用年假／事假 Peak 矩阵。")),
                    ),
                    (0.52, 0.48),
                    7.0,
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
                        (t(locale, "When is a Night Shift attributed?", "Night Shift 何日判定？", "Night Shift 按哪天判定？"), t(locale, "The shift-start date. October 21 Night Shift remains October 21.", "班次開始日；10/21 Night Shift 仍算 10/21。", "班次开始日；10/21 Night Shift 仍算 10/21。")),
                        (t(locale, "How much notice is required for 1-2 days?", "1-2 天通知期？", "1-2 天通知期？"), t(locale, "At least 3 Monday-Friday working days; section 4.", "至少 3 個 Monday-Friday 工作日；第 4 節。", "至少 3 个 Monday-Friday 工作日；第 4 节。")),
                        (t(locale, "How much notice is required for 3+ consecutive days?", "連續 3 天以上通知期？", "连续 3 天以上通知期？"), t(locale, "At least 14 calendar days; section 4.", "至少 14 個日曆日；第 4 節。", "至少 14 个日历日；第 4 节。")),
                        (t(locale, "Can Production Line annual leave be taken October 18-19?", "Production Line 可於 10/18-19 請年假嗎？", "Production Line 可于 10/18-19 请年假吗？"), t(locale, "It is restricted; Plant Manager and HR must both approve under section 5.", "受限制；須依第 5 節由 Plant Manager 與 HR 共同核准。", "受限制；须按第 5 节由 Plant Manager 与 HR 共同批准。")),
                        (t(locale, "Does every leave type use the Peak matrix?", "每種假別都套用 Peak 矩陣嗎？", "每种假期都套用 Peak 矩阵吗？"), t(locale, "No. Section 5 extra approvals are only for planned Annual / Personal leave; marriage and statutory paths remain separate.", "不會。第 5 節額外核准僅限預排年假／事假；婚假與法定假別維持獨立流程。", "不会。第 5 节额外审批仅限计划年假／事假；婚假与法定假期保持独立流程。")),
                        (t(locale, "Can the guide report a leave balance?", "指南可回報個人假別餘額嗎？", "指南可报告个人假期余额吗？"), t(locale, "No. Use MyHR.", "不可以；請查 MyHR。", "不可以；请查 MyHR。")),
                        (t(locale, "Can an agent approve or submit leave?", "Agent 可核准或送出請假嗎？", "Agent 可审批或提交请假吗？"), t(locale, "No. A pre-check is advisory only.", "不可以；預檢僅供參考。", "不可以；预检仅供参考。")),
                    ),
                    (0.46, 0.54),
                    6.75,
                ),
                Heading(t(locale, "Site HR and policy governance", "廠區 HR 與政策治理", "工厂 HR 与政策治理"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Contact / route", "聯絡／路徑", "联系／路径"),
                        t(locale, "Include", "提供內容", "提供内容"),
                    ),
                    (
                        (t(locale, "TW-N1 / TW-C2 / TW-S3 / HQ / R&D", "TW-N1／TW-C2／TW-S3／HQ／R&D", "TW-N1／TW-C2／TW-S3／HQ／R&D"), "electronics-hr@tailwindtraders.com", t(locale, "Site, role, dates, leave type, and section; no medical detail.", "廠區、角色、日期、假別與章節；不含醫療細節。", "工厂、角色、日期、假期与章节；不含医疗细节。")),
                        ("MY-P4", t(locale, "MY-P4 HR / local statutory route", "MY-P4 HR／當地法規路徑", "MY-P4 HR／当地法规路径"), t(locale, "Malaysia work location and the requested local-law topic.", "馬來西亞工作地與所需當地法規議題。", "马来西亚工作地与所需当地法规议题。")),
                        (t(locale, "Benefits enrollment", "福利申請", "福利申请"), "benefits-elm@tailwindtraders.com", t(locale, "Benefit name, site, enrollment window, and employee ID through the approved channel.", "福利名稱、廠區、申請期間與核准管道中的員工 ID。", "福利名称、工厂、申请期间与批准渠道中的员工 ID。")),
                        (t(locale, "MyHR access", "MyHR 存取", "MyHR 访问"), "myhr-support@tailwindtraders.com", t(locale, "Error time and message; never a password, medical record, or access token.", "錯誤時間與訊息；不得包含密碼、醫療紀錄或存取權杖。", "错误时间与信息；不得包含密码、医疗记录或访问令牌。")),
                        (t(locale, "Policy control", "政策控制", "政策控制"), owner, t(locale, "Annual review and review after calendar, law, benefit, site, or approver changes.", "每年及行事曆、法律、福利、廠區或核准人變更後覆核。", "每年及日历、法律、福利、工厂或审批人变更后复核。")),
                    ),
                    (0.25, 0.35, 0.40),
                    6.65,
                ),
            ),
        ),
    )

    contracts = (
        t(locale, "2.2 Day and Night shift date attribution", "2.2 Day/Night 班日期歸屬", "2.2 Day/Night 班日期归属"),
        t(locale, "3. Marriage leave", "3. 婚假", "3. 婚假"),
        t(locale, "4.2 Advance notice requirements", "4.2 事前通知規則", "4.2 提前通知规则"),
        t(locale, "5. Peak Shipment leave restrictions", "5. Peak Shipment 休假限制", "5. Peak Shipment 休假限制"),
        t(locale, "5 paid days of marriage leave", "5 天有薪婚假", "5 天带薪婚假"),
        t(locale, "At least 3 Monday-Friday working days", "至少 3 個 Monday-Friday 工作日", "至少 3 个 Monday-Friday 工作日"),
        "October 12-21",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Electronics Manufacturing BU | Employee and shift policy | Version 2.0",
            "Tailwind Traders 電子製造事業部｜員工與班別政策｜2.0 版",
            "Tailwind Traders 电子制造事业部｜员工与班次政策｜2.0 版",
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
