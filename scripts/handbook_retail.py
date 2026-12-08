"""Structured multilingual content for the Retail employee handbook."""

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
        raise ValueError(f"unknown Retail handbook locale: {locale}")

    title = t(
        locale,
        "Employee Leave and Benefits Guide",
        "員工休假與福利指南",
        "员工休假与福利指南",
    )
    author = "Tailwind Traders Retail"
    document_id = "TT-RET-HR-001"
    owner = t(locale, "Retail Human Resources", "零售事業部人資", "零售事业部人力资源")
    applies_to = t(
        locale,
        "Permanent and eligible employees in stores S101-S150 and Head Office",
        "S101-S150 門市與總部之正職及符合資格員工",
        "S101-S150 门店与总部的正式及符合资格员工",
    )
    system_of_record = t(
        locale,
        "MyHR is the system of record for balances, evidence, requests, approvals, and changes.",
        "MyHR 是假別餘額、證明、申請、核准與異動的正式紀錄系統。",
        "MyHR 是假期余额、证明、申请、审批与变更的正式记录系统。",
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
                        (t(locale, "Version / effective date", "版本／生效日", "版本／生效日"), "2.0 / 2026-01-01"),
                        (t(locale, "Policy owner", "政策負責人", "政策负责人"), owner),
                        (t(locale, "Applies to", "適用對象", "适用对象"), applies_to),
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Annual and after a material policy change", "每年及重大政策變更後", "每年及重大政策变更后")),
                        (t(locale, "System of record", "正式系統", "正式系统"), system_of_record),
                    ),
                    (0.34, 0.66),
                    7.8,
                ),
                Heading(t(locale, "Quick section map", "快速章節導覽", "快速章节导览"), 2),
                Table(
                    (
                        t(locale, "Sections", "章節", "章节"),
                        t(locale, "Employee question", "員工問題", "员工问题"),
                        t(locale, "Primary answer", "主要答案", "主要答案"),
                    ),
                    (
                        (
                            "1-2",
                            t(locale, "Who is covered and what leave is available?", "適用誰、有哪些假別？", "适用于谁、有哪些假期？"),
                            t(locale, "Eligibility, entitlements, evidence, and local-law route", "資格、額度、證明與當地法規銜接", "资格、额度、证明与当地法规衔接"),
                        ),
                        (
                            "3",
                            t(locale, "How and when do I apply?", "何時、如何申請？", "何时、如何申请？"),
                            t(locale, "MyHR workflow and advance-notice table", "MyHR 流程與事前通知表", "MyHR 流程与提前通知表"),
                        ),
                        (
                            "4",
                            t(locale, "What changes during Mega Sale?", "Mega Sale 期間有哪些限制？", "Mega Sale 期间有哪些限制？"),
                            t(locale, "Restriction window and approval route", "限制期間與核准路徑", "限制期间与审批路径"),
                        ),
                        (
                            "5-7",
                            t(locale, "What about overtime and benefits?", "加班與福利如何辦理？", "加班与福利如何办理？"),
                            t(locale, "Time off in lieu, carry-over, discount, health, and learning", "補休、遞延、折扣、健康與學習", "补休、结转、折扣、健康与学习"),
                        ),
                        (
                            "8-12",
                            t(locale, "Who owns privacy, questions, and exceptions?", "隱私、問題與例外由誰負責？", "隐私、问题与例外由谁负责？"),
                            t(locale, "Confidentiality, examples, FAQ, and HR contacts", "保密、情境、FAQ 與 HR 聯絡", "保密、场景、FAQ 与 HR 联系"),
                        ),
                    ),
                    (0.16, 0.43, 0.41),
                    7.5,
                ),
                Callout(
                    t(locale, "Important boundary", "重要界線", "重要边界"),
                    (
                        t(
                            locale,
                            "A pre-check explains the rule path. It does not approve, submit, or change a request. Only MyHR shows the final approval status.",
                            "預檢只說明規則路徑，不代表核准、送出或變更申請；只有 MyHR 能顯示最終核准狀態。",
                            "预检只说明规则路径，不代表审批、提交或变更申请；只有 MyHR 能显示最终审批状态。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Scope and 2.1-2.2 Leave entitlements", "1. 適用範圍與 2.1-2.2 休假權益", "1. 适用范围与 2.1-2.2 休假权益"),
            blocks=(
                Heading(t(locale, "1. About this guide", "1. 關於本指南", "1. 关于本指南"), 1),
                Paragraph(
                    t(
                        locale,
                        "This guide covers day-to-day company leave and benefits for permanent and eligible Tailwind Traders Retail employees. Statutory maternity, paternity, parental, public-service, and other leave remains governed by the law of the employee's market; employees must contact local HR where a statutory route applies.",
                        "本指南涵蓋 Tailwind Traders 零售事業部正職及符合資格員工的日常公司假別與福利。產假、陪產假、育嬰假、公假及其他法定假別仍依員工所在地市場法規辦理；涉及法定程序時，員工須聯絡當地 HR。",
                        "本指南适用于 Tailwind Traders 零售事业部正式及符合资格员工的日常公司假期与福利。产假、陪产假、育儿假、公假及其他法定假期仍按员工所在市场法规办理；涉及法定程序时，员工须联系当地 HR。",
                    )
                ),
                BulletList(
                    (
                        system_of_record,
                        t(locale, "Managers check coverage and operational readiness; HR owns policy interpretation and employee-file controls.", "主管確認業務涵蓋與營運準備度；HR 負責政策解釋與員工檔案控制。", "经理确认业务覆盖与运营准备度；HR 负责政策解释与员工档案控制。"),
                        t(locale, "A request is not approved until the MyHR status is Approved.", "MyHR 狀態顯示 Approved 前，申請都不算核准。", "MyHR 状态显示 Approved 前，申请都不算批准。"),
                    )
                ),
                Heading(t(locale, "2. Leave types and entitlements", "2. 假別與權益", "2. 假期与权益"), 1),
                Heading(t(locale, "2.1 Annual leave", "2.1 特休", "2.1 年假"), 2),
                Table(
                    (
                        t(locale, "Completed service", "已完成年資", "已完成年资"),
                        t(locale, "Annual entitlement", "每年特休", "每年年假"),
                        t(locale, "Practical rule", "實務規則", "实务规则"),
                    ),
                    (
                        (t(locale, "Less than 1 year", "未滿 1 年", "未满 1 年"), "7 " + t(locale, "days, pro-rated", "天（按比例）", "天（按比例）"), t(locale, "Accrual follows the current service period.", "依目前在職期間按比例計算。", "按当前在职期间比例计算。")),
                        ("1-2 " + t(locale, "years", "年", "年"), "10 " + t(locale, "days", "天", "天"), t(locale, "Book in MyHR after manager coverage check.", "主管確認涵蓋後於 MyHR 預約。", "经理确认覆盖后在 MyHR 预约。")),
                        ("3-4 " + t(locale, "years", "年", "年"), "12 " + t(locale, "days", "天", "天"), t(locale, "One- or two-day requests use the short-leave notice rule.", "1-2 天申請依短期請假通知規則。", "1-2 天申请按短期请假通知规则。")),
                        ("5-9 " + t(locale, "years", "年", "年"), "15 " + t(locale, "days", "天", "天"), t(locale, "Longer requests require earlier coverage planning.", "較長申請須提早規劃代理與交接。", "较长申请须提前规划代理与交接。")),
                        (t(locale, "10 years or more", "10 年以上", "10 年以上"), "18 " + t(locale, "days", "天", "天"), t(locale, "Top entitlement; unused days remain subject to carry-over limits.", "最高額度；未使用天數仍受遞延限制。", "最高额度；未使用天数仍受结转限制。")),
                    ),
                    (0.29, 0.23, 0.48),
                    7.7,
                ),
                Heading(t(locale, "2.2 Personal leave", "2.2 事假", "2.2 事假"), 2),
                Paragraph(
                    t(
                        locale,
                        "Employees may request up to 7 days of unpaid personal leave each year for personal matters, subject to manager approval. Explain the operating impact and proposed coverage; the request must not contain unnecessary private details.",
                        "員工每年最多可申請 7 天無薪事假處理個人事項，須經主管核准。申請僅需說明營運影響與建議代理方式，不須填寫不必要的私人細節。",
                        "员工每年最多可申请 7 天无薪事假处理个人事项，须经经理审批。申请只需说明运营影响与建议代理方式，无须填写不必要的私人细节。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2.3-2.6 Sick, marriage, bereavement, and statutory leave", "2.3-2.6 病假、婚假、喪假與法定假", "2.3-2.6 病假、婚假、丧假与法定假"),
            blocks=(
                Heading(t(locale, "2.3 Sick leave", "2.3 病假", "2.3 病假"), 1),
                BulletList(
                    (
                        t(locale, "Tell the manager as early as possible on the first day. Use the emergency contact route when an employee cannot access MyHR.", "生病第一天請盡早通知主管；無法使用 MyHR 時改走緊急聯絡路徑。", "生病第一天请尽早通知经理；无法使用 MyHR 时改走紧急联系路径。"),
                        t(locale, "A medical certificate is required for 2 or more consecutive days of sick leave.", "連續病假 2 天以上須附醫師證明。", "连续病假 2 天以上须附医生证明。"),
                        t(locale, "Upload the certificate to MyHR within 3 working days after returning. Provide only the evidence required for eligibility.", "返工後 3 個工作日內將證明上傳 MyHR；僅提供資格判定所需證明。", "返岗后 3 个工作日内将证明上传 MyHR；仅提供资格判断所需证明。"),
                        t(locale, "Sick leave does not require advance notice and is not blocked by the Mega Sale restriction period.", "病假免事前通知，亦不受 Mega Sale 限制期阻擋。", "病假无需提前通知，也不受 Mega Sale 限制期阻挡。"),
                    )
                ),
                Heading(t(locale, "2.4 Marriage leave", "2.4 婚假", "2.4 婚假"), 1),
                Callout(
                    t(locale, "Marriage leave entitlement", "婚假權益", "婚假权益"),
                    (
                        t(locale, "Employees receive 5 days of paid marriage leave. The leave must be completed within 3 months of the marriage registration date, and a copy of the marriage certificate is uploaded to MyHR.", "員工可請 5 天有薪婚假，須在結婚登記日起 3 個月內請畢，並將結婚證書影本上傳至 MyHR。", "员工可请 5 天带薪婚假，须在结婚登记日起 3 个月内请完，并将结婚证书副本上传至 MyHR。"),
                        t(locale, "Continuous or split use is coordinated with the manager for store or Head Office coverage. A pre-check is not the marriage-leave approval.", "連續或分段請休須與主管協調門市／總部涵蓋；預檢不等於婚假核准。", "连续或分段请假须与经理协调门店／总部覆盖；预检不等于婚假审批。"),
                    ),
                    "policy",
                ),
                Heading(t(locale, "2.5 Bereavement leave", "2.5 喪假", "2.5 丧假"), 1),
                Table(
                    (
                        t(locale, "Relationship category", "親屬類別", "亲属类别"),
                        t(locale, "Paid leave", "有薪天數", "带薪天数"),
                        t(locale, "Administration", "辦理方式", "办理方式"),
                    ),
                    (
                        (t(locale, "Immediate family member", "直系親屬", "直系亲属"), t(locale, "Up to 3 days", "最多 3 天", "最多 3 天"), t(locale, "Tell the manager; HR confirms the applicable definition and evidence.", "通知主管；由 HR 確認適用定義及證明。", "通知经理；由 HR 确认适用定义及证明。")),
                        (t(locale, "Other relative", "其他親屬", "其他亲属"), "1 " + t(locale, "day", "天", "天"), t(locale, "Use the same urgent reporting path; no advance notice is required.", "同採緊急通報路徑，不需事前通知。", "同走紧急报告路径，无需提前通知。")),
                    ),
                    (0.29, 0.18, 0.53),
                    7.8,
                ),
                Heading(t(locale, "2.6 Statutory, parental, and special leave", "2.6 法定、育嬰與特別假", "2.6 法定、育儿与特别假"), 1),
                Paragraph(
                    t(
                        locale,
                        "Maternity, paternity, parental, family-care, public-service, jury, and local-market statutory leave is processed under the employee's applicable law. Contact local HR for eligibility, duration, pay treatment, evidence, and return-to-work requirements; those rules may supersede a company convenience rule.",
                        "產假、陪產假、育嬰假、家庭照顧假、公假、司法服務假及各市場法定假別，依員工適用法規辦理。資格、期間、薪資、證明及復職條件須洽當地 HR；法定規則可優先於公司便利性規則。",
                        "产假、陪产假、育儿假、家庭照顾假、公假、司法服务假及各市场法定假期，按员工适用法规办理。资格、期限、薪资、证明及复岗条件须联系当地 HR；法定规则可优先于公司便利性规则。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. MyHR leave process and 3.1 advance notice", "3. MyHR 請假流程與 3.1 事前通知", "3. MyHR 请假流程与 3.1 提前通知"),
            blocks=(
                Heading(t(locale, "3. How to apply for leave", "3. 如何申請請假", "3. 如何申请请假"), 1),
                NumberedList(
                    (
                        t(locale, "Review the leave date, type, policy route, and expected staffing impact. Agree the coverage plan with the manager before submitting planned leave.", "確認請假日期、假別、政策路徑與預估人力影響；預排假須先與主管協調代理安排。", "确认请假日期、假期类型、政策路径与预计人员影响；计划假须先与经理协调代理安排。"),
                        t(locale, "Create the request in MyHR, select the correct leave type, attach only required evidence, and identify any Mega Sale restriction overlap.", "於 MyHR 建立申請、選擇正確假別、僅附必要證明，並標註任何 Mega Sale 限制期重疊。", "在 MyHR 创建申请、选择正确假期类型、仅附必要证明，并标记任何 Mega Sale 限制期重叠。"),
                        t(locale, "The manager approves or rejects the request in MyHR. Extra approvers identified in section 4 must complete their part before the request is fully approved.", "主管在 MyHR 核准或退回；第 4 節所列額外核准人均完成程序後，申請才算核准完畢。", "经理在 MyHR 批准或退回；第 4 节所列额外审批人均完成程序后，申请才算完全审批。"),
                        t(locale, "Check the MyHR status. Only Approved means the request is approved. A chat response, email draft, calendar block, or pre-check card is not approval.", "檢查 MyHR 狀態；只有 Approved 才表示已核准。聊天回覆、電子郵件草稿、行事曆或預檢卡片都不等於核准。", "检查 MyHR 状态；只有 Approved 才表示已批准。聊天回复、电子邮件草稿、日历或预检卡片都不等于审批。"),
                    )
                ),
                Heading(t(locale, "3.1 Advance notice requirements", "3.1 提前申請期", "3.1 提前申请期"), 1),
                Table(
                    (
                        t(locale, "Planned leave length", "預排請假天數", "计划请假天数"),
                        t(locale, "Minimum notice", "最晚申請時間", "最晚申请时间"),
                        t(locale, "Counting method", "計算方式", "计算方式"),
                    ),
                    (
                        (t(locale, "1 or 2 days", "1 或 2 天", "1 或 2 天"), t(locale, "At least 3 Monday-Friday working days before the first day", "請假首日前至少 3 個 Monday-Friday 工作日", "请假首日前至少 3 个 Monday-Friday 工作日"), t(locale, "Count qualifying working days; do not count the weekend as notice days.", "只計合格工作日，週末不列入通知日。", "只计合格工作日，周末不计入通知日。")),
                        (t(locale, "3 or more consecutive days", "連續 3 天以上", "连续 3 天以上"), t(locale, "At least 2 weeks / 14 calendar days before the first day", "請假首日前至少 2 週／14 個日曆日", "请假首日前至少 2 周／14 个日历日"), t(locale, "Count calendar days, including weekends and public holidays.", "計算日曆日，包含週末與國定假日。", "计算日历日，包含周末与国定假日。")),
                        (t(locale, "Sick or bereavement leave", "病假或喪假", "病假或丧假"), t(locale, "No advance notice required", "不需事前通知", "无需提前通知"), t(locale, "Report as early as practical through the emergency route.", "依實際可行盡早走緊急通報路徑。", "按实际情况尽早走紧急报告路径。")),
                    ),
                    (0.28, 0.39, 0.33),
                    7.4,
                ),
                Heading(t(locale, "Changing or cancelling a request", "變更或取消申請", "变更或取消申请"), 2),
                Paragraph(
                    t(
                        locale,
                        "A change to dates or leave type creates a new MyHR review. Do not edit a local copy or ask the manager to treat an earlier pre-check as approval. If an approved absence is cancelled, update MyHR immediately so the manager and HR can restore coverage and balances.",
                        "日期或假別變更會重新觸發 MyHR 審核；不得只改本機副本，也不得把先前預檢視為核准。若已核准請假取消，應立即更新 MyHR，讓主管與 HR 恢復涵蓋與餘額。",
                        "日期或假期类型变更会重新触发 MyHR 审核；不得只修改本地副本，也不得把先前预检视为批准。若已批准请假取消，应立即更新 MyHR，让经理与 HR 恢复覆盖与余额。",
                    )
                ),
                Callout(
                    t(locale, "Short-leave example", "短期請假範例", "短期请假示例"),
                    (
                        t(locale, "If a two-day leave begins Monday, the employee must have at least the prior three Monday-Friday working days available for notice; a 14-calendar-day request is reviewed under the longer-leave row.", "若 2 天請假從星期一開始，員工必須提早至少 3 個前置 Monday-Friday 工作日；14 個日曆日的申請則採較長假別列規則。", "若 2 天请假从星期一开始，员工必须提前至少 3 个 Monday-Friday 工作日；14 个日历日的申请则按较长假期行规则。"),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4. Mega Sale leave restriction period", "4. Mega Sale 請假限制期", "4. Mega Sale 休假限制期"),
            blocks=(
                Heading(t(locale, "4. Controlled period and objective", "4. 管制期間與目的", "4. 管制期间与目的"), 1),
                Paragraph(
                    t(
                        locale,
                        "Mega Sale Week is December 1-7. The full leave restriction period is November 28-December 7 inclusive: stock preparation runs November 28-30 and the sale runs December 1-7.",
                        "Mega Sale Week 為 12 月 1-7 日。完整請假限制期為 11 月 28 日至 12 月 7 日（含首尾）：備貨期為 11 月 28-30 日，促銷期為 12 月 1-7 日。",
                        "Mega Sale Week 为 12 月 1-7 日。完整休假限制期为 11 月 28 日至 12 月 7 日（含首尾）：备货期为 11 月 28-30 日，促销期为 12 月 1-7 日。",
                    )
                ),
                Callout(
                    t(locale, "Section 4 scope by employee role", "第 4 節依員工角色適用", "第 4 节按员工角色适用"),
                    (
                        t(
                            locale,
                            "For Store staff, the restriction applies to planned Annual and Personal leave. For Head Office staff supporting Mega Sale, every planned leave type except Sick and Bereavement requires Department Head approval. Sick and Bereavement leave remain exempt for everyone and use the urgent route.",
                            "Store staff 僅將限制套用於預排年假與事假；支援 Mega Sale 的 Head Office staff 除病假、喪假外，各類預排假均須 Department Head 核准。病假與喪假對所有人豁免，並走緊急通報路徑。",
                            "Store staff 仅将限制适用于计划年假与事假；支持 Mega Sale 的 Head Office staff 除病假、丧假外，各类计划假均须 Department Head 批准。病假与丧假对所有人豁免，并走紧急报告路径。",
                        ),
                    ),
                    "warning",
                ),
                Heading(t(locale, "Role-based approval route", "角色別核准路徑", "按角色审批路径"), 2),
                Table(
                    (
                        t(locale, "Employee context", "員工情境", "员工情境"),
                        t(locale, "Restriction result", "限制結果", "限制结果"),
                        t(locale, "Required action", "必要動作", "必要动作"),
                    ),
                    (
                        (t(locale, "Store staff at S101-S150", "S101-S150 門市人員", "S101-S150 门店人员"), t(locale, "Annual / Personal leave is not normally approved", "年假／事假原則不予核准", "年假／事假原则上不予批准"), t(locale, "For Annual or Personal leave, an exception needs Area Manager approval in addition to the normal manager route.", "年假／事假之例外須經 Area Manager 核准，另保留標準主管流程。", "年假／事假例外须经 Area Manager 批准，另保留标准经理流程。")),
                        (t(locale, "Head Office supporting Mega Sale", "支援 Mega Sale 的總部人員", "支持 Mega Sale 的总部人员"), t(locale, "Any planned non-exempt leave requires Department Head approval", "除病假／喪假外之預排假須 Department Head 核准", "除病假／丧假外的计划假须 Department Head 批准"), t(locale, "This includes marriage leave. Name the supporting plan and extra approver in MyHR.", "包含婚假；於 MyHR 註明支援計畫與額外核准人。", "包括婚假；在 MyHR 注明支持计划与额外审批人。")),
                        (t(locale, "Head Office not supporting Mega Sale", "未支援 Mega Sale 的總部人員", "未支持 Mega Sale 的总部人员"), t(locale, "Standard manager route after support status is confirmed", "確認支援狀態後採標準主管流程", "确认支持状态后走标准经理流程"), t(locale, "Do not assume the support status; the employee or manager must confirm it in MyHR.", "不得推測支援狀態；須由員工或主管於 MyHR 確認。", "不得推测支持状态；须由员工或经理在 MyHR 确认。")),
                        (t(locale, "Everyone: sick or bereavement", "所有人：病假或喪假", "所有人：病假或丧假"), t(locale, "Exempt", "豁免", "豁免"), t(locale, "Use the urgent reporting path. The restriction must never delay care or bereavement notice.", "走緊急通報路徑；限制不得延誤就醫或喪親通報。", "走紧急报告路径；限制不得延误就医或丧亲报告。")),
                    ),
                    (0.31, 0.31, 0.38),
                    7.15,
                ),
                Heading(t(locale, "How the automated pre-check uses section 4", "自動化預檢如何套用第 4 節", "自动化预检如何应用第 4 节"), 2),
                Paragraph(
                    t(
                        locale,
                        "Because the pre-check does not know a Head Office employee's support assignment, it gives a conservative Department Head screening warning to a non-exempt Head Office request during November 28-December 7. The employee or manager must then confirm support status in MyHR. The warning is a screening control, not proof that a Department Head approval has been granted.",
                        "因預檢不知道總部員工是否支援促銷，11 月 28 日至 12 月 7 日內所有非豁免的總部申請都會先收到保守性的 Department Head 篩檢提醒；員工或主管須再於 MyHR 確認支援狀態。該提醒是篩檢控制，不代表 Department Head 已核准。",
                        "由于预检不知道总部员工是否支持促销，11 月 28 日至 12 月 7 日内所有非豁免的总部申请都会先收到保守的 Department Head 筛检提醒；员工或经理须再在 MyHR 确认支持状态。该提醒是筛检控制，不代表 Department Head 已批准。",
                    )
                ),
                Callout(
                    t(locale, "Overlap rule", "重疊規則", "重叠规则"),
                    (
                        t(locale, "If any leave date overlaps the restriction window, apply section 4 by role and leave type, and record an extra approver only where the table requires one. Requests outside the window use the normal manager route and section 3 notice rules.", "只要任何請假日落入限制期，就依角色與假別套用第 4 節，僅在表格要求時記錄額外核准人；限制期外採標準主管流程與第 3 節通知期。", "只要任何请假日落入限制期，就按角色与假期类型应用第 4 节，仅在表格要求时记录额外审批人；限制期外走标准经理流程与第 3 节通知期。"),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Overtime and time off in lieu; 6. carry-over", "5. 加班與補休；6. 特休遞延", "5. 加班与调休；6. 年假结转"),
            blocks=(
                Heading(t(locale, "5. Overtime and time off in lieu", "5. 加班與補休", "5. 加班与调休"), 1),
                Table(
                    (
                        t(locale, "Control", "控制項", "控制项"),
                        t(locale, "Company rule", "公司規則", "公司规则"),
                        t(locale, "Employee action", "員工動作", "员工动作"),
                    ),
                    (
                        (t(locale, "Authorization", "事前核准", "事前审批"), t(locale, "Overtime must be agreed with the manager in advance.", "加班須事前獲主管同意。", "加班须事前获经理同意。"), t(locale, "Record the planned time and operational need before starting.", "開始前記錄預計時段與營運需要。", "开始前记录预计时段与运营需要。")),
                        (t(locale, "Compensation choice", "補償選擇", "补偿选择"), t(locale, "Choose paid overtime or time off in lieu at 1:1: one hour of overtime equals one hour off.", "可選擇加班費或 1:1 補休：加班 1 小時折抵 1 小時。", "可选择加班费或 1:1 调休：加班 1 小时折抵 1 小时。"), t(locale, "Make one recorded selection so payroll and time records do not conflict.", "完成一致紀錄，避免薪資與工時紀錄衝突。", "完成一致记录，避免薪资与工时记录冲突。")),
                        (t(locale, "Expiry", "使用期限", "使用期限"), t(locale, "Time off in lieu must be used within 60 days of the overtime; otherwise it is paid out.", "補休須在加班後 60 天內使用，否則改發加班費。", "调休须在加班后 60 天内使用，否则改发加班费。"), t(locale, "Book and complete the approved time off by day 60; retain the Approved MyHR status.", "第 60 天前預約並實際完成核准補休，保留 MyHR Approved 狀態。", "第 60 天前预约并实际完成批准调休，保留 MyHR Approved 状态。")),
                    ),
                    (0.22, 0.45, 0.33),
                    7.5,
                ),
                Heading(t(locale, "Mega Sale work protection", "Mega Sale 工作保護", "Mega Sale 工作保护"), 2),
                Paragraph(
                    t(
                        locale,
                        "Store staffing, meal and rest breaks, closing support, travel arrangements, and manager coverage must be recorded before extended sale-period hours. Overtime payment or time off does not replace required safety, fatigue, accessibility, or transport controls.",
                        "促銷期間延長工時前，須先記錄門市人力、用餐與休息、閉店支援、交通安排及主管涵蓋。加班費或補休不能取代必要的安全、防疲勞、無障礙與交通控制。",
                        "促销期间延长工时前，须先记录门店人员、用餐与休息、闭店支持、交通安排及经理覆盖。加班费或调休不能取代必要的安全、防疲劳、无障碍与交通控制。",
                    )
                ),
                Heading(t(locale, "6. Annual leave carry-over", "6. 特休遞延", "6. 年假结转"), 1),
                BulletList(
                    (
                        t(locale, "Up to 5 days of unused annual leave can be carried to the next year.", "未休完的特休最多可遞延 5 天至下一年度。", "未休完的年假最多可结转 5 天至下一年度。"),
                        t(locale, "Carried days must be used by March 31 of the following year or they are lost.", "遞延天數須在次年 3 月 31 日前休畢，否則作廢。", "结转天数须在次年 3 月 31 日前休完，否则作废。"),
                        t(locale, "December carry-over is visible in MyHR. Managers must not promise a later use date outside the policy limit.", "12 月遞延資訊可在 MyHR 查看；主管不得承諾超過政策期限的使用日。", "12 月结转信息可在 MyHR 查看；经理不得承诺超过政策期限的使用日。"),
                        t(locale, "For transfer or termination, HR calculates the final balance under the current employment terms and local law.", "調動或離職時，由 HR 依現行僱用條件與當地法規結算最終餘額。", "调动或离职时，由 HR 按现行雇用条件与当地法规结算最终余额。"),
                    )
                ),
                Callout(
                    t(locale, "Carry-over example", "遞延範例", "结转示例"),
                    (
                        t(locale, "An employee carries 4 annual-leave days from December and books March 28 as 4 days off. The employee must still obtain approval and cannot rely on the carry-over entitlement alone.", "員工遞延 4 天特休至次年，若預訂 3 月 28 日起連休 4 天，仍須完成核准，不能只憑遞延權益自行休假。", "员工结转 4 天年假至次年，若预订 3 月 28 日起连休 4 天，仍须完成审批，不能只凭结转权益自行休假。"),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7. Employee benefits and total rewards", "7. 員工福利與整體報酬", "7. 员工福利与整体薪酬"),
            blocks=(
                Heading(t(locale, "7. Employee benefits", "7. 員工福利", "7. 员工福利"), 1),
                Heading(t(locale, "7.1 Staff discount and rewards", "7.1 員工折扣與點數", "7.1 员工折扣与积分"), 2),
                Table(
                    (
                        t(locale, "Benefit", "福利", "福利"),
                        t(locale, "Employee value", "員工權益", "员工权益"),
                        t(locale, "Limit or condition", "限制或條件", "限制或条件"),
                    ),
                    (
                        (t(locale, "Staff discount", "員工折扣", "员工折扣"), t(locale, "20% off most in-store and online products (80% of regular price)", "門市與線上多數商品享 20% 折扣（8 折）", "门店与线上多数商品享 20% 折扣（8 折）"), t(locale, "Reasonable personal use; products, bundles, partners, and policy exclusions may vary.", "限合理自用；品項、組合、合作夥伴與政策排除品可能不同。", "限合理自用；商品、组合、合作伙伴与政策排除品可能不同。")),
                        (t(locale, "Mega Sale discount choice", "Mega Sale 折扣選擇", "Mega Sale 折扣选择"), t(locale, "The better of the staff or sale discount applies", "以員工折扣或促銷折扣較優惠者為準", "按员工折扣或促销折扣中较优惠者为准"), t(locale, "Staff and sale discounts cannot be combined; apply the current checkout rule.", "員工與促銷折扣不得合併；依當次結帳規則執行。", "员工与促销折扣不得合并；按当次结账规则执行。")),
                        (t(locale, "Tailwind Rewards", "Tailwind Rewards", "Tailwind Rewards"), t(locale, "Points continue to apply to eligible staff purchases", "符合資格之員工購物可繼續累積點數", "符合资格的员工购物可继续累积积分"), t(locale, "Do not promise points on an excluded or ineligible item.", "不得承諾排除品或不符資格品項可獲點數。", "不得承诺排除品或不符合资格商品可获积分。")),
                    ),
                    (0.28, 0.34, 0.38),
                    7.25,
                ),
                Heading(t(locale, "7.2 Health, medical, and well-being", "7.2 健康、醫療與身心照顧", "7.2 健康、医疗与身心照顾"), 2),
                BulletList(
                    (
                        t(locale, "An annual health check is available after 1 year of service; HR publishes the enrollment window and approved providers.", "年資滿 1 年可參加年度健康檢查；HR 公布登錄期間與核准院所。", "年资满 1 年可参加年度健康检查；HR 公布登记期间与核准机构。"),
                        t(locale, "Eligible employees receive group medical, dental, life, accident, and local-market cover as stated in the current benefits enrollment pack.", "符合資格員工依現行福利申請包享團體醫療、牙科、壽險、意外險與市場保險。", "符合资格员工按现行福利申请包享团体医疗、牙科、寿险、意外险与市场保险。"),
                        t(locale, "The confidential Employee Assistance Programme provides short-term well-being and counselling navigation; it is not a payroll or performance process.", "保密的 Employee Assistance Programme 提供短期身心與諮詢資源，不是薪資或績效流程。", "保密的 Employee Assistance Programme 提供短期身心与咨询资源，不属于薪资或绩效流程。"),
                    )
                ),
                Heading(t(locale, "7.3 Milestones, uniform, and learning", "7.3 里程碑、制服與學習", "7.3 里程碑、制服与学习"), 2),
                Table(
                    (
                        t(locale, "Benefit", "福利", "福利"),
                        t(locale, "Rule", "規則", "规则"),
                    ),
                    (
                        (t(locale, "Birthday voucher", "生日禮券", "生日礼券"), t(locale, "Issued during the employee's birthday month; use is governed by the current voucher terms.", "生日當月發放；依當期禮券條款使用。", "生日当月发放；按当期礼券条款使用。")),
                        (t(locale, "Uniform and footwear", "制服與鞋類", "制服与鞋类"), t(locale, "Approved store uniform and eligible safety footwear allowance follows role and location.", "核准門市制服與符合資格安全鞋依角色及地點核定。", "核准门店制服与符合资格安全鞋按角色及地点核定。")),
                        (t(locale, "Tailwind Learning", "Tailwind Learning", "Tailwind Learning"), t(locale, "Free product, accessibility, retail-operations, and manager development courses are available after enrollment approval.", "核准後可免費參加產品、無障礙、零售營運與主管發展課程。", "批准后可免费参加产品、无障碍、零售运营与经理发展课程。")),
                        (t(locale, "Milestone recognition", "年資與服務表揚", "年资与服务表彰"), t(locale, "Service recognition and eligible life-event gifts follow the published annual schedule.", "服務年資表揚與符合資格生活事件禮金依年度公告辦理。", "服务年资表彰与符合资格生活事件礼金按年度公告办理。")),
                    ),
                    (0.31, 0.69),
                    7.35,
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "8. Privacy and 9. onboarding, probation, and status changes", "8. 隱私與 9. 到職、試用與狀態異動", "8. 隐私与 9. 入职、试用与状态变更"),
            blocks=(
                Heading(t(locale, "8. Privacy, confidentiality, and approval boundaries", "8. 隱私、保密與核准界線", "8. 隐私、保密与审批边界"), 1),
                BulletList(
                    (
                        t(locale, "Leave balance, history, medical evidence, payroll, and approval records are personal data. Employees view their own record in MyHR.", "假別餘額、歷史、醫療證明、薪資與核准紀錄均為個人資料；員工僅在 MyHR 查看自己的紀錄。", "假期余额、历史、医疗证明、薪资与审批记录均为个人数据；员工仅在 MyHR 查看自己的记录。"),
                        t(locale, "Managers use only the minimum fact needed for coverage and approval. HR does not disclose one employee's leave details to another employee.", "主管僅使用涵蓋與核准所需最少事實；HR 不向其他員工揭露個別請假細節。", "经理仅使用覆盖与审批所需最少事实；HR 不向其他员工披露个别请假细节。"),
                        t(locale, "Policy chats must not collect a medical diagnosis, identity number, card number, bank details, payroll change, or access-control data.", "政策對話不得蒐集醫療診斷、身分證號、卡號、銀行資料、薪資異動或門禁資料。", "政策对话不得收集医疗诊断、身份证号、卡号、银行信息、薪资变更或门禁数据。"),
                        t(locale, "A pre-check is advisory. It cannot access a balance, approve leave, submit MyHR, or change payroll or benefits.", "預檢僅供參考，不能查詢餘額、核准請假、代送 MyHR 或變更薪資／福利。", "预检仅供参考，不能查询余额、审批请假、代提交 MyHR 或变更薪资／福利。"),
                    )
                ),
                Callout(
                    t(locale, "If evidence is sensitive or missing", "若證據敏感或缺漏", "若证据敏感或缺漏"),
                    (
                        t(locale, "Record only the category and the required MyHR document. Route a policy interpretation to local HR; never guess eligibility, approval, or a hidden balance.", "只記錄假別類別與 MyHR 必要文件；政策解釋交由當地 HR，絕不推測資格、核准或隱藏餘額。", "只记录假期类别与 MyHR 必要文件；政策解释交由当地 HR，绝不推测资格、审批或隐藏余额。"),
                    ),
                    "warning",
                ),
                Heading(t(locale, "9. Onboarding, probation, transfers, and status changes", "9. 到職、試用、調動與狀態異動", "9. 入职、试用、调动与状态变更"), 1),
                Table(
                    (
                        t(locale, "Life or work event", "人員或工作事件", "人员或工作事件"),
                        t(locale, "Leave / benefit handling", "假別與福利處理", "假期与福利处理"),
                        t(locale, "Required owner", "負責人", "负责人"),
                    ),
                    (
                        (t(locale, "New hire / probation", "新進／試用期", "新员工／试用期"), t(locale, "Annual leave is pro-rated where applicable; benefits start only on the enrollment date in the benefits pack.", "適用時特休按比例；福利僅自福利包載明之生效日起算。", "适用时年假按比例；福利仅自福利包载明的生效日起算。"), "HR / " + t(locale, "manager", "主管", "经理")),
                        (t(locale, "Transfer between stores S101-S150", "S101-S150 門市間調動", "S101-S150 门店间调动"), t(locale, "Leave balance follows the employee; Mega Sale staffing is reassessed at the new store.", "假別餘額隨員工移轉；Mega Sale 人力須於新門市重新評估。", "假期余额随员工转移；Mega Sale 人员须在新门店重新评估。"), t(locale, "Current and receiving manager", "原任與新任主管", "原任与新任经理")),
                        (t(locale, "Transfer to Head Office or return to store", "調往總部或回任門市", "调往总部或回任门店"), t(locale, "HR confirms entitlement basis and manager coverage; existing approved leave is not silently cancelled.", "HR 確認權益基礎與主管涵蓋；既有核准假不得被靜默取消。", "HR 确认权益基础与经理覆盖；既有批准假不得被静默取消。"), "HR"),
                        (t(locale, "Leave without pay, return from leave, or separation", "留職停薪、復職或離職", "停薪留职、复岗或离职"), t(locale, "HR recalculates eligibility, benefits status, unused leave, and return-to-work steps under local law.", "HR 依當地法規重新計算資格、福利狀態、未用假與復職步驟。", "HR 按当地法规重新计算资格、福利状态、未用假与复岗步骤。"), t(locale, "Local HR", "當地 HR", "当地 HR")),
                    ),
                    (0.29, 0.48, 0.23),
                    7.15,
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "10. Worked leave and benefit scenarios", "10. 休假與福利實務情境", "10. 休假与福利实务场景"),
            blocks=(
                Heading(t(locale, "10. Use these examples as decision aids", "10. 以情境協助判斷", "10. 以场景协助判断"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Policy result", "政策結果", "政策结果"),
                        t(locale, "Why / next step", "原因／下一步", "原因／下一步"),
                    ),
                    (
                        (t(locale, "Store employee at S101 requests annual leave December 2-4", "S101 門市員工申請 12/2-4 年假", "S101 门店员工申请 12/2-4 年假"), t(locale, "Inside the restriction window; not normally approved", "位於限制期；原則不核准", "位于限制期；原则上不批准"), t(locale, "An exception requires Area Manager approval; submit in MyHR and wait for Approved.", "例外須 Area Manager 核准；於 MyHR 送出並等待 Approved。", "例外须 Area Manager 批准；在 MyHR 提交并等待 Approved。")),
                        (t(locale, "Head Office employee asks about December 2-4", "總部員工詢問 12/2-4", "总部员工询问 12/2-4"), t(locale, "Pre-check gives a Department Head screening warning first", "預檢先給 Department Head 保守篩檢提醒", "预检先给 Department Head 保守筛检提醒"), t(locale, "Confirm whether the employee supports Mega Sale in MyHR; if not, use the standard manager path.", "於 MyHR 確認是否支援 Mega Sale；若不支援，改採標準主管流程。", "在 MyHR 确认是否支持 Mega Sale；若不支持，改走标准经理流程。")),
                        (t(locale, "Two-day leave begins Monday", "2 天請假自星期一開始", "2 天请假从星期一开始"), t(locale, "At least 3 Monday-Friday working days are needed", "至少需 3 個 Monday-Friday 工作日", "至少需 3 个 Monday-Friday 工作日"), t(locale, "Count prior working days, excluding the weekend; submit before the first leave day.", "計算前置工作日並排除週末；須在首日休假前送出。", "计算前置工作日并排除周末；须在首个休假日前提交。")),
                        (t(locale, "Marriage registered September 10; 5 days requested January 5", "9/10 結婚登記；欲於 1/5 請 5 天", "9/10 结婚登记；拟于 1/5 请 5 天"), t(locale, "Outside the 3-month marriage-leave completion period", "超過 3 個月婚假期限", "超出 3 个月婚假期限"), t(locale, "The company marriage-leave entitlement no longer applies; consult HR about another leave type.", "公司婚假期限已過；請洽 HR 是否可使用其他假別。", "公司婚假期限已过；请咨询 HR 是否可使用其他假期。")),
                        (t(locale, "Sick leave for 3 days during Mega Sale", "Mega Sale 期間病假 3 天", "Mega Sale 期间病假 3 天"), t(locale, "Exempt from notice and restriction", "免通知期與限制", "免通知期与限制"), t(locale, "Report promptly, upload the medical certificate, and do not delay care.", "盡早通報並上傳醫師證明，不得延誤就醫。", "尽早报告并上传医生证明，不得延误就医。")),
                        (t(locale, "4 overtime hours with time off in lieu chosen", "加班 4 小時並選擇補休", "加班 4 小时并选择调休"), t(locale, "The 4 hours must actually be used within 60 days", "4 小時補休須於 60 天內實際使用", "4 小时调休须在 60 天内实际使用"), t(locale, "Book and complete the approved MyHR absence by day 60. A booking for a later date does not satisfy the rule; unused time is paid out.", "須於第 60 天前完成核准的 MyHR 補休；預約更晚日期不符合規則，未使用時數改發加班費。", "须在第 60 天前完成批准的 MyHR 调休；预约更晚日期不符合规则，未使用时数改发加班费。")),
                    ),
                    (0.36, 0.28, 0.36),
                    6.95,
                ),
                Callout(
                    t(locale, "Scenario method", "情境判斷步驟", "场景判断步骤"),
                    (
                        t(locale, "Identify the leave type, date overlap, employee role, required notice, and evidence. Apply the correct section, then route to MyHR for the actual approval.", "依序確認假別、日期重疊、員工角色、通知期與證明；套用正確章節後再將實際核准交回 MyHR。", "依次确认假期类型、日期重叠、员工角色、通知期与证明；应用正确章节后再将实际审批交回 MyHR。"),
                    ),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "11. Frequently asked questions and 12. support", "11. 常見問題與 12. 支援", "11. 常见问题与 12. 支持"),
            blocks=(
                Heading(t(locale, "11. Frequently asked questions", "11. 常見問題", "11. 常见问题"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Answer", "答案", "答案"),
                    ),
                    (
                        (t(locale, "Can this guide read my leave balance?", "本指南可以查看我的假別餘額嗎？", "本指南可以查看我的假期余额吗？"), t(locale, "No. Check MyHR; the guide never stores or infers a personal balance.", "不可以。請查 MyHR；指南不保存也不推測個人餘額。", "不可以。请查 MyHR；指南不保存也不推测个人余额。")),
                        (t(locale, "When is leave approved?", "何時算請假核准？", "何时算请假批准？"), t(locale, "Only when MyHR displays Approved.", "只有 MyHR 顯示 Approved。", "只有 MyHR 显示 Approved。")),
                        (t(locale, "How many marriage-leave days are available?", "婚假有幾天？", "婚假有几天？"), t(locale, "5 paid days within 3 months of registration; see section 2.4.", "5 天有薪，須在登記後 3 個月內使用；見 2.4。", "5 天带薪，须在登记后 3 个月内使用；见 2.4。")),
                        (t(locale, "How much notice is needed for 3 consecutive days?", "連續 3 天要提前多久？", "连续 3 天要提前多久？"), t(locale, "At least 2 weeks / 14 calendar days; see section 3.1.", "至少 2 週／14 個日曆日；見 3.1。", "至少 2 周／14 个日历日；见 3.1。")),
                        (t(locale, "Can Store staff always take leave December 2-4?", "門市人員可以照常在 12/2-4 請假嗎？", "门店人员可以照常在 12/2-4 请假吗？"), t(locale, "Planned annual/personal leave is not normally approved; an exception needs Area Manager approval. See section 4.", "預排年假／事假原則不核准；例外須 Area Manager 核准。見第 4 節。", "计划年假／事假原则不批准；例外须 Area Manager 批准。见第 4 节。")),
                        (t(locale, "Does the pre-check approve a Head Office request?", "總部請假預檢算核准嗎？", "总部请假预检算批准吗？"), t(locale, "No. It may show a conservative Department Head screening warning; confirm support status and final approval in MyHR.", "不算。預檢可能顯示保守的 Department Head 篩檢提醒；支援狀態與最終核准仍以 MyHR 為準。", "不算。预检可能显示保守的 Department Head 筛检提醒；支持状态与最终审批仍以 MyHR 为准。")),
                        (t(locale, "Are medical details required in a policy chat?", "政策對話需要醫療細節嗎？", "政策对话需要医疗细节吗？"), t(locale, "No. Use the leave category and attach the required document only in MyHR.", "不需要。只說假別類別，必要文件僅上傳 MyHR。", "不需要。只说假期类别，必要文件仅上传 MyHR。")),
                        (t(locale, "Can time off in lieu be held beyond 60 days?", "補休可以保留超過 60 天嗎？", "调休可以保留超过 60 天吗？"), t(locale, "No. It is paid out if not used within 60 days.", "不可以；逾 60 天未使用即改發加班費。", "不可以；逾 60 天未使用即改发加班费。")),
                        (t(locale, "How much annual leave can I carry over?", "特休最多可遞延多少？", "年假最多可结转多少？"), t(locale, "Up to 5 days, used by March 31 of the following year.", "最多 5 天，須於次年 3 月 31 日前使用。", "最多 5 天，须于次年 3 月 31 日前使用。")),
                        (t(locale, "Who decides a local statutory leave?", "當地法定假由誰判定？", "当地法定假由谁判定？"), t(locale, "Local HR under applicable law; this guide does not replace legal requirements.", "依適用法規由當地 HR 判定；本指南不取代法律要求。", "按适用法规由当地 HR 判定；本指南不取代法律要求。")),
                    ),
                    (0.42, 0.58),
                    6.6,
                ),
                Heading(t(locale, "12. HR contacts, MyHR self-service, and governance", "12. HR 聯絡、MyHR 自助服務與治理", "12. HR 联系、MyHR 自助服务与治理"), 1),
                Table(
                    (
                        t(locale, "Support need", "支援需求", "支持需求"),
                        t(locale, "Contact / route", "聯絡方式／路徑", "联系方式／路径"),
                        t(locale, "Include", "提供內容", "提供内容"),
                    ),
                    (
                        (t(locale, "Leave and eligibility", "休假與資格", "休假与资格"), "retail-hr@tailwindtraders.com", t(locale, "Store code or Head Office, leave type, dates, and policy section; no medical details.", "門市代碼或總部、假別、日期與政策章節；不含醫療細節。", "门店代码或总部、假期类型、日期与政策章节；不含医疗细节。")),
                        (t(locale, "Benefits enrollment", "福利申請", "福利申请"), "benefits@tailwindtraders.com", t(locale, "Enrollment window, benefit name, and employee ID in the approved channel.", "申請期間、福利名稱與經核准管道中的員工 ID。", "申请期间、福利名称与经核准渠道中的员工 ID。")),
                        (t(locale, "MyHR access", "MyHR 存取", "MyHR 访问"), "it-servicedesk@tailwindtraders.com", t(locale, "Error message and time; never send a password or access token.", "錯誤訊息與時間；不得寄送密碼或存取權杖。", "错误信息与时间；不得发送密码或访问令牌。")),
                        (t(locale, "Policy change control", "政策變更控制", "政策变更控制"), owner, t(locale, "Review annually and after law, benefit, operating-calendar, or approval-role changes.", "每年及法律、福利、營運日曆或核准角色變更後覆核。", "每年及法律、福利、运营日历或审批角色变更后复核。")),
                    ),
                    (0.25, 0.34, 0.41),
                    6.8,
                ),
            ),
        ),
    )

    contracts = (
        t(locale, "2.4 Marriage leave", "2.4 婚假", "2.4 婚假"),
        t(locale, "3.1 Advance notice requirements", "3.1 提前申請期", "3.1 提前申请期"),
        t(locale, "4. Mega Sale leave restriction period", "4. Mega Sale 請假限制期", "4. Mega Sale 休假限制期"),
        t(locale, "5 days of paid marriage leave", "5 天有薪婚假", "5 天带薪婚假"),
        t(locale, "At least 3 Monday-Friday working days", "至少 3 個 Monday-Friday 工作日", "至少 3 个 Monday-Friday 工作日"),
        t(locale, "November 28-December 7", "11 月 28 日至 12 月 7 日", "11 月 28 日至 12 月 7 日"),
        t(
            locale,
            "Any planned non-exempt leave requires Department Head approval",
            "除病假／喪假外之預排假須 Department Head 核准",
            "除病假／丧假外的计划假须 Department Head 批准",
        ),
        t(locale, "Overtime must be agreed with the manager in advance", "加班須事前獲主管同意", "加班须事前获经理同意"),
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Retail | Employee policy | Version 2.0",
            "Tailwind Traders 零售事業部｜員工政策｜2.0 版",
            "Tailwind Traders 零售事业部｜员工政策｜2.0 版",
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
