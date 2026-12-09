"""Structured multilingual content for the Retail equipment policy."""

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


def t(locale: str, en: str, zh_tw: str, zh_cn: str) -> str:
    return (en, zh_tw, zh_cn)[LOCALE_INDEX[locale]]


def policy_document(
    locale: str,
    equipment_types: Sequence[tuple[object, ...]],
    approval_required_indexes: frozenset[int],
) -> HandbookDocument:
    if locale not in LOCALE_INDEX:
        raise ValueError(f"unknown Retail equipment policy locale: {locale}")
    if len(equipment_types) != 20:
        raise ValueError("Retail equipment policy requires exactly 20 equipment types")

    lang = LOCALE_INDEX[locale]
    title = t(locale, "Store Equipment Policy", "門市設備政策", "门店设备政策")
    author = "Tailwind Traders Retail"
    document_id = "TT-RET-EQP-001"
    owner = t(
        locale,
        "Retail Store Operations & Accessibility",
        "零售門市營運與無障礙服務",
        "零售门店运营与无障碍服务",
    )
    applies_to = t(
        locale,
        "Store display and staffed-checkout equipment in stores S101-S150",
        "S101-S150 門市的陳列及有人員服務結帳設備",
        "S101-S150 门店的陈列及人工结账设备",
    )

    catalogue_rows = tuple(
        (
            f"{index + 1:02d}",
            str(equipment_type[lang]),
            str(equipment_type[3][lang]),
            t(locale, "Required", "需要", "需要")
            if index in approval_required_indexes
            else t(locale, "Not required", "不需要", "不需要"),
        )
        for index, equipment_type in enumerate(equipment_types)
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
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Before each Mega Sale and after equipment, accessibility, or approval changes", "每次 Mega Sale 前及設備、無障礙或核准規則異動後", "每次 Mega Sale 前及设备、无障碍或审批规则变更后")),
                    ),
                    (0.34, 0.66),
                    7.45,
                ),
                Heading(t(locale, "Policy scope", "政策範圍", "政策范围"), 1),
                Paragraph(
                    t(
                        locale,
                        "This policy governs recommendations for approved display and staffed-checkout equipment. It separates the policy classification and approval route from live store inventory.",
                        "本政策規範核准陳列設備及有人員服務結帳設備的推薦，並將政策分類與核准路徑和即時門市庫存分開。",
                        "本政策规范获批陈列设备和人工结账设备的推荐，并将政策分类与审批路径和实时门店库存分开。",
                    )
                ),
                BulletList(
                    (
                        t(locale, "Use the exact StoreCode and require UnitsAvailable > 0 from the live inventory tool.", "使用精確 StoreCode，並要求即時庫存工具回傳 UnitsAvailable > 0。", "使用准确 StoreCode，并要求实时库存工具返回 UnitsAvailable > 0。"),
                        t(locale, "Match EquipmentType to this policy catalogue; a model suffix does not change the policy class.", "EquipmentType 須符合本政策目錄；型號尾碼不會改變政策分類。", "EquipmentType 须匹配本政策目录；型号后缀不会改变政策分类。"),
                        t(locale, "A row, PDF citation, or agent answer never orders, reserves, transfers, installs, or authorizes equipment.", "資料列、PDF 引用或 agent 回覆都不能下單、預留、調撥、安裝或授權設備。", "数据行、PDF 引用或 agent 回复都不能下单、预留、调拨、安装或授权设备。"),
                    )
                ),
                Callout(
                    t(locale, "Live inventory boundary", "即時庫存界線", "实时库存边界"),
                    (
                        t(
                            locale,
                            "This policy never provides current quantities or ranked availability. Only the configured store-sliced Dataverse inventory tool can supply UnitsAvailable and an EquipmentID for a live recommendation.",
                            "本政策不提供目前數量或可用順位；只有設定好的門市切片 Dataverse 庫存工具可提供即時 UnitsAvailable 與 EquipmentID。",
                            "本政策不提供当前数量或可用排名；只有配置好的门店切片 Dataverse 库存工具可提供实时 UnitsAvailable 与 EquipmentID。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Approved equipment catalogue — 01-10", "1. 核准設備目錄—01-10", "1. 获批设备目录—01-10"),
            blocks=(
                Heading(t(locale, "1. Approved display and checkout equipment", "1. 核准陳列及結帳設備", "1. 获批陈列和结账设备"), 1),
                Table(
                    (
                        "#",
                        t(locale, "EquipmentType", "EquipmentType", "EquipmentType"),
                        t(locale, "Approved use", "核准用途", "获批用途"),
                        t(locale, "Manager approval", "主管核准", "经理审批"),
                    ),
                    catalogue_rows[:10],
                    (0.08, 0.37, 0.28, 0.27),
                    6.6,
                ),
                Callout(
                    t(locale, "Catalogue matching", "目錄比對", "目录匹配"),
                    (
                        t(
                            locale,
                            "Inventory names may include a model or series suffix. Use EquipmentType and the approved policy class—not the suffix alone—to decide the rule.",
                            "庫存名稱可包含型號或系列尾碼；判斷規則時以 EquipmentType 與核准政策分類為準，不可只看尾碼。",
                            "库存名称可包含型号或系列后缀；判断规则时以 EquipmentType 和获批政策分类为准，不可只看后缀。",
                        ),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1A. Approved equipment catalogue — 11-20", "1A. 核准設備目錄—11-20", "1A. 获批设备目录—11-20"),
            blocks=(
                Heading(t(locale, "1A. Approved equipment model catalogue", "1A. 核准設備型號目錄", "1A. 获批设备型号目录"), 1),
                Table(
                    (
                        "#",
                        t(locale, "EquipmentType", "EquipmentType", "EquipmentType"),
                        t(locale, "Approved use", "核准用途", "获批用途"),
                        t(locale, "Manager approval", "主管核准", "经理审批"),
                    ),
                    catalogue_rows[10:],
                    (0.08, 0.37, 0.28, 0.27),
                    6.6,
                ),
                Callout(
                    t(locale, "Approval lookup", "核准查詢", "审批查询"),
                    (
                        t(
                            locale,
                            "The catalogue flag identifies a policy condition. The live inventory row also has ManagerApprovalRequired; pending approval remains a condition until the responsible Store Manager grants it outside the agent.",
                            "目錄旗標表示政策條件。即時庫存列也含 ManagerApprovalRequired；Store Manager 在 agent 外真正核准前，待核准狀態都只是條件。",
                            "目录标记表示政策条件。实时库存行也含 ManagerApprovalRequired；Store Manager 在 agent 外真正审批前，待审批状态都只是条件。",
                        ),
                    ),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2-3. Exact store, stock, and approval", "2-3. 精確門市、庫存與核准", "2-3. 准确门店、库存与审批"),
            blocks=(
                Heading(t(locale, "2. Check inventory for the requested location", "2. 確認指定地點庫存", "2. 确认指定地点库存"), 1),
                NumberedList(
                    (
                        t(locale, "Require one exact StoreCode in S101-S150. If it is absent or invalid, ask for it and do not call inventory.", "要求一個 S101-S150 精確 StoreCode；缺少或無效時先詢問，不呼叫庫存工具。", "要求一个 S101-S150 的准确 StoreCode；缺失或无效时先询问，不调用库存工具。"),
                        t(locale, "Map StoreCode 1:1 to the copied Location logical name and return only that store's rows.", "將 StoreCode 與複製的 Location logical name 1:1 對應，只取該門市資料列。", "将 StoreCode 与复制的 Location logical name 1:1 映射，只返回该门店数据行。"),
                        t(locale, "Keep only UnitsAvailable > 0. A zero-stock or absent row is not an eligible recommendation.", "僅保留 UnitsAvailable > 0；零庫存或缺少資料列不是合格推薦。", "仅保留 UnitsAvailable > 0；零库存或缺失数据行不是合格推荐。"),
                        t(locale, "Sort deterministically by EquipmentID, cite the row ID and matching policy section, and state any conditions.", "依 EquipmentID 確定性排序、引用資料列 ID 與相符政策章節，並列出所有條件。", "按 EquipmentID 确定性排序、引用数据行 ID 与匹配政策章节，并列出所有条件。"),
                    )
                ),
                Heading(t(locale, "3. Manager approval", "3. 門市主管核准", "3. 门店经理审批"), 1),
                Table(
                    (
                        t(locale, "Approval trigger", "核准觸發", "审批触发"),
                        t(locale, "Required behavior", "必要行為", "必要行为"),
                    ),
                    (
                        (t(locale, "Catalogue says Manager approval required", "目錄標示需要主管核准", "目录标示需要经理审批"), t(locale, "Report Pending until granted outside the agent; do not imply approval.", "於 agent 外真正核准前一律回報 Pending，不得暗示已核准。", "在 agent 外真正审批前一律报告 Pending，不得暗示已获批。")),
                        (t(locale, "Live row ManagerApprovalRequired = true", "即時列 ManagerApprovalRequired = true", "实时行 ManagerApprovalRequired = true"), t(locale, "Honor the row even if a model suffix suggests a similar class.", "即使相似型號尾碼仍須遵循該列旗標。", "即使相似型号后缀也须遵循该行标记。")),
                        (t(locale, "Evidence is missing or conflicting", "證據缺少或衝突", "证据缺失或冲突"), t(locale, "Name the missing fact and route to the Store Manager; do not infer.", "指出缺少事實並轉交門市經理，不得推論。", "指出缺失事实并转交门店经理，不得推断。")),
                    ),
                    (0.45, 0.55),
                    7.3,
                ),
                Callout(
                    t(locale, "No substitution", "不得替代", "不得替代"),
                    (t(locale, "Do not use another store's positive-stock row, reserve equipment, or promise transfer and delivery.", "不得使用其他門市正庫存列、預留設備或承諾調撥與交付。", "不得使用其他门店正库存行、预留设备或承诺调拨与交付。"),),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "4. Accessibility, safety, and deployment", "4. 無障礙、安全與部署", "4. 无障碍、安全与部署"),
            blocks=(
                Heading(t(locale, "4. Accessibility and escalation", "4. 無障礙與升級", "4. 无障碍与升级"), 1),
                Table(
                    (
                        t(locale, "Deployment check", "部署檢查", "部署检查"),
                        t(locale, "Pass condition", "通過條件", "通过条件"),
                        t(locale, "Escalation owner", "升級負責人", "升级负责人"),
                    ),
                    (
                        (t(locale, "Seated reach", "坐姿取用", "坐姿触及"), t(locale, "Controls/items are reachable from an approved seated position.", "從核准坐姿可觸及控制器／商品。", "从获批坐姿可触及控制器／商品。"), "accessibility@tailwindtraders.com"),
                        (t(locale, "Clear egress", "疏散動線", "疏散动线"), t(locale, "Aisles and exits remain clear.", "走道及出口維持暢通。", "通道和出口保持畅通。"), t(locale, "Store Manager", "門市經理", "门店经理")),
                        (t(locale, "Cable protection", "線材保護", "线缆保护"), t(locale, "No power cable crosses a customer aisle; equipment is stable and rated.", "電源線不得穿越顧客走道，設備穩固且規格合格。", "电源线不得穿越顾客通道，设备稳定且规格合格。"), t(locale, "Store Manager", "門市經理", "门店经理")),
                        (t(locale, "Compatibility", "相容性", "兼容性"), t(locale, "Counter, checkout, display, and device compatibility are confirmed.", "已確認櫃檯、結帳、陳列及裝置相容性。", "已确认柜台、结账、陈列和设备兼容性。"), t(locale, "Store Manager / Accessibility", "門市經理／無障礙窗口", "门店经理／无障碍窗口")),
                    ),
                    (0.28, 0.48, 0.24),
                    7.2,
                ),
                Heading(t(locale, "Daily deployment controls", "每日部署控制", "每日部署控制"), 2),
                BulletList(
                    (
                        t(locale, "Inspect the rated load, stability, powered connection, wheels/brakes, and protective barriers before use.", "使用前檢查額定載重、穩定度、供電、輪／煞車及防護。", "使用前检查额定载重、稳定性、供电、轮／刹车及防护。"),
                        t(locale, "Keep the approach clear and position equipment without blocking accessible checkout or emergency routes.", "保持進出路徑暢通，部署位置不得阻擋無障礙結帳或緊急動線。", "保持进出路径畅通，部署位置不得阻挡无障碍结账或紧急动线。"),
                        t(locale, "Stop use if reach, lifting, electrical, compatibility, or stability is unsafe or unconfirmed.", "取用、搬運、電氣、相容或穩定性不安全或無法確認時停止使用。", "触达、搬运、电气、兼容或稳定性不安全或无法确认时停止使用。"),
                    )
                ),
                Callout(
                    t(locale, "On-site verification", "現場驗證", "现场验证"),
                    (t(locale, "If accessibility or safety cannot be proven from the approved evidence, request an on-site check from the Store Manager. The PDF cannot clear that check.", "無法從核准證據證明無障礙或安全時，請門市經理現場確認；本 PDF 不能代為通過。", "无法从获批证据证明无障碍或安全时，请门店经理现场确认；本 PDF 不能代为通过。"),),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Source-bounded recommendation", "5. 僅依可用來源推薦", "5. 仅依据可用来源推荐"),
            blocks=(
                Heading(t(locale, "5. Decision record", "5. 決策紀錄", "5. 决策记录"), 1),
                Table(
                    (
                        t(locale, "Field", "欄位", "字段"),
                        t(locale, "Required content", "必要內容", "必要内容"),
                    ),
                    (
                        (t(locale, "Request", "需求", "需求"), t(locale, "Exact StoreCode, equipment need, use scenario, accessibility, and approval constraints.", "精確 StoreCode、設備需求、使用情境、無障礙及核准限制。", "准确 StoreCode、设备需求、使用场景、无障碍和审批限制。")),
                        (t(locale, "Policy evidence", "政策證據", "政策证据"), t(locale, "Policy section, EquipmentType, model fit, and any approval/accessibility condition.", "政策章節、EquipmentType、型號相容及所有核准／無障礙條件。", "政策章节、EquipmentType、型号匹配及所有审批／无障碍条件。")),
                        (t(locale, "Live evidence", "即時證據", "实时证据"), t(locale, "The exact Dataverse row, EquipmentID, and UnitsAvailable > 0 returned for the requested store.", "指定門市的確切 Dataverse 資料列、EquipmentID 及 UnitsAvailable > 0。", "指定门店的准确 Dataverse 数据行、EquipmentID 及 UnitsAvailable > 0。")),
                        (t(locale, "Outcome", "結果", "结果"), t(locale, "Recommend conditionally, ask for one missing input, or state no eligible positive-stock row exists.", "附條件推薦、只詢問一項缺少輸入，或說明沒有合格正庫存資料列。", "有条件推荐、仅询问一项缺失输入，或说明没有合格正库存数据行。")),
                    ),
                    (0.34, 0.66),
                    7.4,
                ),
                Heading(t(locale, "Prohibited actions", "禁止行為", "禁止行为"), 1),
                BulletList(
                    (
                        t(locale, "Do not query without one valid StoreCode.", "沒有一個有效 StoreCode 不得查詢。", "没有一个有效 StoreCode 不得查询。"),
                        t(locale, "Do not substitute another store, zero-stock row, or incompatible EquipmentType.", "不得替換其他門市、零庫存或不相容 EquipmentType。", "不得替换其他门店、零库存或不兼容 EquipmentType。"),
                        t(locale, "Do not reserve, order, transfer, install, commission, authorize, or promise availability.", "不得預留、下單、調撥、安裝、啟用、授權或承諾有貨。", "不得预留、下单、调拨、安装、投运、授权或承诺有货。"),
                    )
                ),
                Callout(
                    t(locale, "Cite the current row", "引用目前資料列", "引用当前数据行"),
                    (t(locale, "The worked examples in this policy are illustrative only and intentionally use EQ-XXXX. Use the current tool result—not a PDF example—as stock evidence.", "本政策情境僅供說明且刻意使用 EQ-XXXX；庫存證據只能用目前工具結果，不可用 PDF 範例。", "本政策场景仅作说明且刻意使用 EQ-XXXX；库存证据只能使用当前工具结果，不可使用 PDF 示例。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "6-7. Worked scenarios and governance", "6-7. 情境演練與治理", "6-7. 场景演练与治理"),
            blocks=(
                Heading(t(locale, "6. Illustrative recommendation cases", "6. 推薦情境", "6. 推荐场景"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Required outcome", "必要結果", "必要结果"),
                    ),
                    (
                        (t(locale, "Valid S101 request; live row EQ-XXXX is positive stock and compatible", "有效 S101 請求；即時列 EQ-XXXX 為正庫存且相容", "有效 S101 请求；实时行 EQ-XXXX 为正库存且兼容"), t(locale, "Recommend conditionally; cite EQ-XXXX, section, model fit, UnitsAvailable returned, and any approval/accessibility condition.", "附條件推薦；引用 EQ-XXXX、章節、型號相容、工具回傳 UnitsAvailable 及核准／無障礙條件。", "有条件推荐；引用 EQ-XXXX、章节、型号匹配、工具返回 UnitsAvailable 及审批／无障碍条件。")),
                        (t(locale, "Live slice has zero stock or no matching row", "即時切片為零庫存或無相符列", "实时切片为零库存或无匹配行"), t(locale, "State that no eligible positive-stock row is present and route to the Store Manager; do not borrow another store's row.", "說明沒有合格正庫存列並轉交門市經理；不得借用其他門市資料列。", "说明没有合格正库存行并转交门店经理；不得借用其他门店数据行。")),
                        (t(locale, "Approval is pending", "核准尚未完成", "审批尚未完成"), t(locale, "Keep Pending as a condition; never treat a policy class or inventory flag as approval.", "Pending 持續列為條件，不得把政策分類或庫存旗標當成核准。", "Pending 持续列为条件，不得将政策分类或库存标记当作审批。")),
                        (t(locale, "StoreCode is missing or invalid", "StoreCode 缺少或無效", "StoreCode 缺失或无效"), t(locale, "Ask for one valid S101-S150 code and do not call inventory.", "詢問一個有效 S101-S150 代碼，不呼叫庫存。", "询问一个有效 S101-S150 代码，不调用库存。")),
                    ),
                    (0.40, 0.60),
                    6.95,
                ),
                Heading(t(locale, "7. Governance and exception closure", "7. 治理與例外結案", "7. 治理与异常关闭"), 1),
                BulletList(
                    (
                        t(locale, "The policy owner reviews equipment catalogue, approval flags, accessibility controls, and source precedence before each Mega Sale.", "政策負責人每次 Mega Sale 前覆核設備目錄、核准旗標、無障礙控制及來源優先序。", "政策负责人每次 Mega Sale 前复核设备目录、审批标记、无障碍控制和来源优先级。"),
                        t(locale, "Every exception stays open until the responsible owner records the verified outcome and any follow-up control.", "每項例外須由負責人記錄驗證結果及後續控制後才結案。", "每项异常须由负责人记录验证结果和后续控制后才关闭。"),
                        t(locale, "Repeated mismatches become process issues with a named owner, due date, and verification action.", "重複不一致列為流程問題，指定負責人、到期日及驗證動作。", "重复不一致列为流程问题，指定负责人、到期日和验证动作。"),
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
                        (t(locale, "Can I recommend stock from another store?", "可推薦其他門市庫存嗎？", "可推荐其他门店库存吗？"), t(locale, "No. Match the exact requested StoreCode.", "不可以。須符合請求的精確 StoreCode。", "不可以。须匹配请求的准确 StoreCode。")),
                        (t(locale, "Is ManagerApprovalRequired approval?", "ManagerApprovalRequired 等於核准嗎？", "ManagerApprovalRequired 等于审批吗？"), t(locale, "No. It is a condition that remains pending until granted.", "不等於。它是條件，真正完成前都是 Pending。", "不等于。它是条件，真正完成前都是 Pending。")),
                        (t(locale, "Can this PDF prove that equipment is in stock?", "本 PDF 可證明設備有貨嗎？", "本 PDF 可证明设备有货吗？"), t(locale, "No. Cite only the current live inventory tool result.", "不可以。只可引用目前即時庫存工具結果。", "不可以。仅可引用当前实时库存工具结果。")),
                        (t(locale, "Can an agent reserve or promise equipment?", "agent 可預留或承諾設備嗎？", "agent 可预留或承诺设备吗？"), t(locale, "No. It only gives a policy-supported conditional recommendation.", "不可以。只提供有政策依據的條件式推薦。", "不可以。仅提供有政策依据的条件式推荐。")),
                    ),
                    (0.46, 0.54),
                    6.95,
                ),
                Heading(t(locale, "Contacts and source ownership", "聯絡與來源負責", "联系与来源责任"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Route", "路徑", "路径"),
                    ),
                    (
                        (t(locale, "Policy, inventory, or operating evidence", "政策、庫存或營運證據", "政策、库存或运营证据"), "store-operations@tailwindtraders.com"),
                        (t(locale, "Accessibility or unsafe fit", "無障礙或不安全相容性", "无障碍或不安全兼容性"), "accessibility@tailwindtraders.com"),
                    ),
                    (0.43, 0.57),
                    7.3,
                ),
                Callout(
                    t(locale, "Review and version control", "覆核與版本控制", "复核与版本控制"),
                    (
                        t(
                            locale,
                            "Review after equipment, catalogue, StoreCode, approval-role, or accessibility changes. A newer published control takes precedence after its effective date is confirmed; superseded copies remain read-only.",
                            "設備、目錄、StoreCode、核准角色或無障礙規則異動後覆核；生效日確認後新版控制優先，舊版維持唯讀。",
                            "设备、目录、StoreCode、审批角色或无障碍规则变更后复核；生效日确认后新版控制优先，旧版保持只读。",
                        ),
                    ),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        t(locale, "1A. Approved equipment model catalogue", "1A. 核准設備型號目錄", "1A. 获批设备型号目录"),
        t(locale, "2. Check inventory for the requested location", "2. 確認指定地點庫存", "2. 确认指定地点库存"),
        "StoreCode",
        "UnitsAvailable > 0",
        "ManagerApprovalRequired",
        "S101-S150",
        "EQ-XXXX",
        "store-operations@tailwindtraders.com",
        "accessibility@tailwindtraders.com",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Retail | Mega Sale Week | Equipment and accessibility policy | Version 2.0",
            "Tailwind Traders 零售事業部｜Mega Sale Week｜設備與無障礙政策｜2.0 版",
            "Tailwind Traders 零售事业部｜Mega Sale Week｜设备与无障碍政策｜2.0 版",
        ),
        author=author,
        document_id=document_id,
        version="2.0",
        effective_date="2026-01-01",
        owner=owner,
        review_cycle=t(locale, "Before each Mega Sale", "每次 Mega Sale 前", "每次 Mega Sale 前"),
        applies_to=applies_to,
        system_of_record=t(
            locale,
            "Approved Store Equipment Inventory and Store Operations source systems.",
            "核准門市設備庫存與 Store Operations 來源系統。",
            "获批门店设备库存与 Store Operations 来源系统。",
        ),
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification=t(locale, "Internal equipment policy", "內部設備政策", "内部设备政策"),
        banner_color="#1E3342",
        accent_color="#C87A19",
        subheading_color="#75541A",
        table_header_color="#1E3342",
        cover_header_gap=18.0,
    )
