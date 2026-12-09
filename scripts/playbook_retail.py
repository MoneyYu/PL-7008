"""Structured multilingual content for the Retail Mega Sale Playbook."""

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
        raise ValueError(f"unknown Retail playbook locale: {locale}")

    title = t(locale, "Mega Sale Playbook", "Mega Sale 活動手冊", "Mega Sale 活动手册")
    author = "Tailwind Traders Retail"
    document_id = "TT-RET-OPS-001"
    owner = t(
        locale,
        "Retail Store Operations & Mega Sale Project Team",
        "零售門市營運與 Mega Sale 專案團隊",
        "零售门店运营与 Mega Sale 项目团队",
    )
    applies_to = t(
        locale,
        "Stores S101-S150, Head Office, Mega Sale support teams, and the online shop",
        "S101-S150 門市、總部、Mega Sale 支援團隊與線上商店",
        "S101-S150 门店、总部、Mega Sale 支持团队和网上商城",
    )
    delivery_rule = t(
        locale,
        "Free delivery on orders over 500 during Mega Sale Week.",
        "Mega Sale Week 期間，訂單滿 500 免運費。",
        "Mega Sale Week 期间，订单满 500 免运费。",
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
                        (t(locale, "Review cycle", "覆核週期", "复核周期"), t(locale, "Before each Mega Sale and after a material operating change", "每次 Mega Sale 前及重大營運異動後", "每次 Mega Sale 前及重大运营变更后")),
                    ),
                    (0.34, 0.66),
                    7.5,
                ),
                Heading(t(locale, "Operating principles", "營運原則", "运营原则"), 2),
                BulletList(
                    (
                        t(
                            locale,
                            "Use one central price, one approved evidence source, and one named escalation owner.",
                            "所有門市採用同一中央價格、同一核准證據來源及同一指定升級負責人。",
                            "所有门店使用同一中央价格、同一获批证据来源和同一指定升级负责人。",
                        ),
                        t(
                            locale,
                            "The Playbook defines operating policy; the product catalog remains the read-only source for exact SKU price, stock, and eligibility.",
                            "本手冊定義營運政策；產品目錄仍是查詢確切 SKU 價格、庫存與資格的唯讀來源。",
                            "本手册定义运营政策；产品目录仍是查询确切 SKU 价格、库存与资格的只读来源。",
                        ),
                        t(
                            locale,
                            "A workflow, agent answer, or readiness note never creates stock, changes a price, grants an approval, or promises delivery.",
                            "workflow、agent 回覆或 readiness 記錄都不能建立庫存、變更價格、授權核准或承諾交付。",
                            "workflow、agent 回复或 readiness 记录都不能创建库存、变更价格、授予审批或承诺交付。",
                        ),
                    )
                ),
                Callout(
                    t(locale, "Purpose and boundary", "目的與界線", "目的与边界"),
                    (
                        t(
                            locale,
                            "This guide aligns store, Head Office, project, customer-care, and online-shop actions for Mega Sale Week. It supports decisions; it does not replace a live transaction, inventory, or approval record.",
                            "本指南統一 Mega Sale Week 的門市、總部、專案、客服與線上商店作業。它用於支援判斷，不取代即時交易、庫存或核准紀錄。",
                            "本指南统一 Mega Sale Week 的门店、总部、项目、客服与网上商城作业。它用于支持判断，不取代实时交易、库存或审批记录。",
                        ),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "1. Mega Sale Week at a glance", "1. Mega Sale Week 概覽", "1. Mega Sale Week 概览"),
            blocks=(
                Heading(t(locale, "1. Calendar and scope", "1. 日程與範圍", "1. 日程与范围"), 1),
                Table(
                    (
                        t(locale, "Milestone", "里程碑", "里程碑"),
                        t(locale, "Controlled timing", "受控時間", "受控时间"),
                        t(locale, "Owner / evidence", "負責人／證據", "负责人／证据"),
                    ),
                    (
                        (t(locale, "Mega Sale Week", "Mega Sale Week", "Mega Sale Week"), t(locale, "December 1-7", "12 月 1-7 日", "12 月 1-7 日"), t(locale, "All stores S101-S150 and online shop", "全部 S101-S150 門市與線上商店", "全部 S101-S150 门店和网上商城")),
                        (t(locale, "Stock preparation", "備貨", "备货"), t(locale, "November 28-30", "11 月 28-30 日", "11 月 28-30 日"), t(locale, "Store and stockroom readiness record", "門市及後場庫存準備紀錄", "门店和库房库存准备记录")),
                        (t(locale, "Display deadline", "陳列期限", "陈列期限"), t(locale, "22:00 on November 30", "11 月 30 日 22:00", "11 月 30 日 22:00"), t(locale, "Store Manager photo and Area Manager handoff", "門市經理照片及 Area Manager 交接", "门店经理照片和 Area Manager 交接"),
                        ),
                        (t(locale, "Daily event close", "每日活動結束", "每日活动结束"), t(locale, "By the local store close", "依各門市閉店時間", "按各门店关店时间"), t(locale, "Open issue owner and next checkpoint", "未結事件負責人與下一查核點", "未结事件负责人和下一个检查点")),
                    ),
                    (0.25, 0.25, 0.50),
                    7.3,
                ),
                Heading(t(locale, "Accountable roles", "責任角色", "责任角色"), 2),
                BulletList(
                    (
                        t(locale, "Store team: receive stock, set approved displays, check labels, serve customers, and log issues with a source record.", "門市團隊：驗收庫存、設置核准陳列、檢查標籤、服務顧客，並依來源紀錄建置事件。", "门店团队：验收库存、设置获批陈列、检查标签、服务顾客，并按来源记录登记事件。"),
                        t(locale, "Store Manager: approve local execution actions, confirm queue and safety readiness, and route exceptions to the Area Manager.", "門市經理：核准現場執行動作、確認排隊與安全準備，並將例外交由 Area Manager 處理。", "门店经理：审批现场执行动作、确认排队与安全准备，并将异常交由 Area Manager 处理。"),
                        t(locale, "Mega Sale project team (Head Office): own the event calendar, central price rules, display plan, and cross-store decisions.", "Mega Sale 專案團隊（總部）：負責活動日曆、中央價格規則、陳列計畫與跨門市決策。", "Mega Sale 项目团队（总部）：负责活动日历、中央价格规则、陈列计划与跨门店决策。"),
                    )
                ),
                Callout(
                    t(locale, "Missing display materials", "陳列材料缺失", "陈列物料缺失"),
                    (
                        t(
                            locale,
                            "If display materials are missing or damaged by November 28, report them to the Area Manager the same day with the store code and affected display. Do not improvise a central campaign message.",
                            "11 月 28 日仍缺少或發現陳列材料損壞時，當日附門市代碼與受影響陳列回報 Area Manager；不得自行改作中央活動訊息。",
                            "11 月 28 日仍缺少或发现陈列物料损坏时，当日附门店代码与受影响陈列报告 Area Manager；不得自行改作中央活动信息。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2. Discount rules", "2. 折扣規則", "2. 折扣规则"),
            blocks=(
                Heading(t(locale, "2. Central pricing", "2. 中央定價", "2. 中央定价"), 1),
                Table(
                    (
                        t(locale, "Rule", "規則", "规则"),
                        t(locale, "Required result", "必要結果", "必要结果"),
                        t(locale, "Boundary", "界線", "边界"),
                    ),
                    (
                        (t(locale, "Selected products", "指定商品", "指定商品"), t(locale, "20%-50% off", "享 20%-50% 折扣", "享受 20%-50% 折扣"), t(locale, "Use the centrally configured price and catalog record.", "採用中央設定價格及目錄資料。", "使用中央配置价格和目录记录。")),
                        (t(locale, "Opening Day, December 1", "12 月 1 日開幕日", "12 月 1 日开幕日"), t(locale, "Extra 10% off selected skincare", "指定保養品再享 10% 折扣", "指定护肤品再享 10% 折扣"), t(locale, "Applies only where the live transaction and catalog show eligibility.", "僅限即時交易與目錄均顯示符合資格。", "仅限实时交易和目录均显示符合资格。")),
                        (t(locale, "Fixed bundle", "固定組合價", "固定套装价"), t(locale, "PriceType = FixedBundle", "PriceType = FixedBundle", "PriceType = FixedBundle"), t(locale, "Do not validate Skincare Starter Bundle as a percentage discount.", "Skincare Starter Bundle 不以百分比折扣驗證。", "Skincare Starter Bundle 不按百分比折扣验证。")),
                        (t(locale, "Store-specific discount", "門市自訂折扣", "门店自定义折扣"), t(locale, "Not allowed", "不允許", "不允许"), t(locale, "Stores cannot create, replace, or stack an unapproved local discount.", "門市不得建立、取代或疊加未核准的現場折扣。", "门店不得创建、替换或叠加未经批准的现场折扣。")),
                    ),
                    (0.27, 0.31, 0.42),
                    7.35,
                ),
                Heading(t(locale, "Required catalog checks", "必要目錄檢查", "必要目录检查"), 2),
                BulletList(
                    (
                        t(locale, "Use the exact SKU or precise ProductName; do not enumerate all 1,500 rows.", "使用精確 SKU 或 ProductName；不得列出全部 1,500 筆資料。", "使用准确 SKU 或 ProductName；不得列出全部 1,500 行数据。"),
                        t(locale, "A normal sale row uses PriceType = PercentOff and DiscountPercent from 20 through 50.", "一般促銷資料列使用 PriceType = PercentOff，DiscountPercent 為 20-50。", "常规促销数据行使用 PriceType = PercentOff，DiscountPercent 为 20-50。"),
                        t(locale, "If Category, MegaSaleEligible, and ExclusionReason disagree, report the catalog inconsistency; do not guess the selling rule.", "Category、MegaSaleEligible 與 ExclusionReason 不一致時，回報目錄不一致，不得猜測售價規則。", "Category、MegaSaleEligible 与 ExclusionReason 不一致时，报告目录不一致，不得猜测售价规则。"),
                    )
                ),
                Callout(
                    t(locale, "Read-only evidence", "唯讀證據", "只读证据"),
                    (t(locale, "The Playbook never supplies an inventory quantity or authorizes a write. The current catalog or transaction record remains authoritative for SKU-level values.", "本手冊不提供庫存數量，也不授權寫入；SKU 層級值仍以目前目錄或交易紀錄為準。", "本手册不提供库存数量，也不授权写入；SKU 级值仍以当前目录或交易记录为准。"),),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "2.1 Exclusions and 2.2 checkout correction", "2.1 排除商品與 2.2 結帳修正", "2.1 非参与商品与 2.2 结账纠正"),
            blocks=(
                Heading(t(locale, "2.1 Excluded items", "2.1 不適用折扣商品", "2.1 不参与折扣商品"), 1),
                Table(
                    (
                        t(locale, "Excluded class", "排除類別", "排除类别"),
                        t(locale, "Catalog control", "目錄控制", "目录控制"),
                        t(locale, "Coupon / sale boundary", "優惠券／折扣界線", "优惠券／折扣边界"),
                    ),
                    (
                        (t(locale, "Prescription medicines", "處方藥品", "处方药品"), "MegaSaleEligible = false", t(locale, "Sale and e-coupon do not apply.", "不適用折扣及電子優惠券。", "不适用折扣及电子优惠券。")),
                        (t(locale, "Infant formula", "嬰幼兒配方奶粉", "婴幼儿配方奶粉"), "MegaSaleEligible = false", t(locale, "Sale and e-coupon do not apply.", "不適用折扣及電子優惠券。", "不适用折扣及电子优惠券。")),
                        (t(locale, "Gift cards", "禮品卡", "礼品卡"), "MegaSaleEligible = false", t(locale, "Sale and e-coupon do not apply.", "不適用折扣及電子優惠券。", "不适用折扣及电子优惠券。")),
                        (t(locale, "Clearance items", "出清商品", "清仓商品"), "MegaSaleEligible = false", t(locale, "Sale and e-coupon do not apply.", "不適用折扣及電子優惠券。", "不适用折扣及电子优惠券。")),
                    ),
                    (0.29, 0.31, 0.40),
                    7.4,
                ),
                Heading(t(locale, "2.2 If the discount does not apply at the till", "2.2 結帳時折扣未生效", "2.2 结账时折扣未生效"), 1),
                NumberedList(
                    (
                        t(locale, "Verify that the item is not excluded and that the catalog/source record shows the expected Mega Sale rule.", "確認商品不屬排除類別，且目錄／來源資料顯示預期 Mega Sale 規則。", "确认商品不属于排除类别，且目录／来源记录显示预期 Mega Sale 规则。"),
                        t(locale, "Re-scan the item and check the live shelf and till values.", "重新掃描商品並核對即時貨架與收銀系統值。", "重新扫描商品并核对实时货架与收银系统值。"),
                        t(locale, "If the price is still wrong, a supervisor uses an approved manual price-override code under the Store Execution Guide, section 3, Checkout.", "價格仍錯誤時，由主管依《門市執行指南》第 3 節 Checkout 使用核准的手動改價碼。", "价格仍错误时，由主管按《门店执行指南》第 3 节 Checkout 使用获批手动改价代码。"),
                        t(locale, "If many items are affected, notify the Store Manager, who escalates to the Area Manager and Mega Sale project team.", "若多項商品受影響，通知門市經理，再由其升級至 Area Manager 與 Mega Sale 專案團隊。", "若多项商品受影响，通知门店经理，再由其升级至 Area Manager 与 Mega Sale 项目团队。"),
                    )
                ),
                Callout(
                    t(locale, "Customer-price evidence", "顧客價格證據", "顾客价格证据"),
                    (
                        t(
                            locale,
                            "For a single affected customer, honour the lower displayed price when required by the approved Store Execution Guide. Record the item, shelf label, time, supervisor decision, and source used.",
                            "單一顧客受影響時，依核准的《門市執行指南》要求履行較低貨架顯示價；並記錄商品、貨架標籤、時間、主管決策及所用來源。",
                            "单个顾客受影响时，按获批的《门店执行指南》履行较低货架显示价；并记录商品、货架标签、时间、主管决策及所用来源。",
                        ),
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "3. Tailwind Rewards and 4. Coupon stacking", "3. Tailwind Rewards 與 4. 優惠券併用", "3. Tailwind Rewards 与 4. 优惠券叠加"),
            blocks=(
                Heading(t(locale, "3. Tailwind Rewards", "3. Tailwind Rewards", "3. Tailwind Rewards"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Controlled answer", "受控答案", "受控答案"),
                    ),
                    (
                        (t(locale, "Who gets double points?", "誰可獲雙倍點數？", "谁可获双倍积分？"), t(locale, "All members during Mega Sale Week, in store and online.", "Mega Sale Week 期間所有會員，門市與線上皆適用。", "Mega Sale Week 期间所有会员，门店和线上均适用。")),
                        (t(locale, "When are points added?", "點數何時入帳？", "积分何时到账？"), t(locale, "Within 48 hours of purchase.", "購買後 48 小時內。", "购买后 48 小时内。")),
                        (t(locale, "When can a missing-points report be made?", "何時可回報點數缺少？", "何时可反馈积分缺失？"), t(locale, "After the 48-hour threshold, through the Tailwind Rewards app.", "滿 48 小時後，透過 Tailwind Rewards app 回報。", "满 48 小时后，通过 Tailwind Rewards app 反馈。")),
                    ),
                    (0.36, 0.64),
                    7.6,
                ),
                Heading(t(locale, "4. Coupon stacking", "4. 優惠券併用", "4. 优惠券叠加"), 1),
                BulletList(
                    (
                        t(locale, "A sale discount may combine with one Tailwind Rewards e-coupon per transaction.", "每筆交易可將特價折扣與一張 Tailwind Rewards 電子優惠券併用。", "每笔交易可将促销折扣与一张 Tailwind Rewards 电子优惠券叠加。"),
                        t(locale, "An e-coupon cannot be used on an excluded item.", "電子優惠券不可用於不適用折扣商品。", "电子优惠券不能用于不参与折扣商品。"),
                        t(locale, "Paper coupons and partner vouchers cannot combine with the sale discount.", "紙本優惠券及合作廠商禮券不可與特價折扣併用。", "纸质优惠券和合作商家代金券不能与促销折扣叠加。"),
                        t(locale, "A staff discount cannot combine with the sale discount; the better discount applies.", "員工折扣不可與促銷折扣併用；採優惠較大者。", "员工折扣不可与促销折扣叠加；取优惠更大者。"),
                    )
                ),
                Callout(
                    t(locale, "No points or coupon write-through", "不得代寫點數或優惠券", "不得代写积分或优惠券"),
                    (
                        t(
                            locale,
                            "A store or agent may explain the reporting path, but may not add points, reactivate a coupon, or claim that a correction has completed.",
                            "門市或 agent 可說明申報路徑，但不得加點、重新啟用優惠券，或宣稱修正已完成。",
                            "门店或 agent 可说明申报路径，但不得加积分、重新启用优惠券或宣称修正已完成。",
                        ),
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "5. Online shop, stockout, and fulfilment", "5. 線上商店、缺貨與履約", "5. 网上商城、缺货与履约"),
            blocks=(
                Heading(t(locale, "5. Online shop rule set", "5. 線上商店規則", "5. 网上商城规则"), 1),
                Table(
                    (
                        t(locale, "Control", "控制項", "控制项"),
                        t(locale, "Required handling", "必要處理", "必要处理"),
                    ),
                    (
                        (t(locale, "Price parity", "價格一致", "价格一致"), t(locale, "Online prices match store prices.", "線上價格與門市價格相同。", "网上价格与门店价格相同。")),
                        (t(locale, "Delivery threshold", "免運門檻", "免运门槛"), delivery_rule),
                        (t(locale, "Inventory", "庫存", "库存"), t(locale, "Use the live online-shop stock record; the Playbook is not a stock system.", "使用即時線上商店庫存紀錄；本手冊不是庫存系統。", "使用实时网上商城库存记录；本手册不是库存系统。")),
                        (t(locale, "Excluded items", "不適用商品", "非参与商品"), t(locale, "Sale exclusions apply consistently online and in store.", "排除規則在線上與門市一致。", "排除规则在线上与门店一致。")),
                    ),
                    (0.31, 0.69),
                    7.45,
                ),
                Heading(t(locale, "Promoted item out of stock", "促銷商品缺貨", "促销商品缺货"), 1),
                NumberedList(
                    (
                        t(locale, "Check the current stockroom and the approved stock system; do not infer availability from a past issue or the Playbook.", "確認目前後場與核准庫存系統；不得從過去事件或本手冊推測可用量。", "确认当前库房和获批库存系统；不得从过去事件或本手册推测可用量。"),
                        t(locale, "Offer an equivalent product or an online order only when live evidence supports the alternative.", "僅在即時證據支持替代方案時，提供相近商品或線上訂購。", "仅在实时证据支持替代方案时，提供相近商品或网上订购。"),
                        t(locale, "Report promoted out-of-stock items to the Store Manager and Area Manager with the SKU and store code.", "將促銷缺貨附 SKU 與門市代碼回報門市經理及 Area Manager。", "将促销缺货附 SKU 和门店代码报告门店经理及 Area Manager。"),
                        t(locale, "Never promise a transfer, restock, pickup, or delivery date that is not present in an approved system.", "不得承諾核准系統中沒有的調撥、補貨、取貨或交付日期。", "不得承诺获批系统中没有的调拨、补货、取货或交付日期。"),
                    )
                ),
                Callout(
                    t(locale, "Escalation record", "升級紀錄", "升级记录"),
                    (t(locale, "Record StoreCode, SKU, ProductName, UnitsInStock when returned by a live source, request time, owner, and the next check. Never copy sensitive customer data into an operating note.", "記錄 StoreCode、SKU、ProductName、即時來源回傳的 UnitsInStock、申請時間、負責人及下一查核；營運備註不得複製敏感顧客資料。", "记录 StoreCode、SKU、ProductName、实时来源返回的 UnitsInStock、申请时间、负责人及下一检查；运营备注不得复制敏感顾客数据。"),),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "7. Store readiness, displays, labels, and queues", "7. 門市準備、陳列、標籤與排隊", "7. 门店准备、陈列、标签与排队"),
            blocks=(
                Heading(t(locale, "Readiness checklist", "準備檢查表", "准备检查表"), 1),
                Table(
                    (
                        t(locale, "When", "時間", "时间"),
                        t(locale, "Check", "檢查", "检查"),
                        t(locale, "Pass evidence / owner", "通過證據／負責人", "通过证据／负责人"),
                    ),
                    (
                        (t(locale, "November 28", "11 月 28 日", "11 月 28 日"), t(locale, "Stock and display materials received", "庫存與陳列材料已收", "库存与陈列物料已收"), t(locale, "Store Manager / receiving record", "門市經理／收貨紀錄", "门店经理／收货记录")),
                        (t(locale, "Every morning", "每日開店前", "每日开店前"), t(locale, "Sale labels checked against approved sources", "依核准來源檢查特價標籤", "按获批来源检查特价标签"), t(locale, "Opening checklist / shift lead", "開店檢查表／班別主管", "开店检查表／班次主管")),
                        (t(locale, "Peak 12:00-14:00", "尖峰 12:00-14:00", "高峰 12:00-14:00"), t(locale, "All required tills open and queue host assigned", "開啟所需收銀台並安排排隊引導", "开启所需收银台并安排排队引导"), t(locale, "Store queue log / Store Manager", "門市排隊紀錄／門市經理", "门店排队记录／门店经理")),
                        (t(locale, "Peak 18:00-21:00", "尖峰 18:00-21:00", "高峰 18:00-21:00"), t(locale, "Queue, safety, and incident handoff confirmed", "確認排隊、安全及事件交接", "确认排队、安全和事件交接"), t(locale, "Shift handoff / next owner", "班別交接／下一負責人", "班次交接／下一负责人")),
                    ),
                    (0.23, 0.42, 0.35),
                    7.25,
                ),
                Heading(t(locale, "Display and label handling", "陳列與標籤處理", "陈列与标签处理"), 2),
                BulletList(
                    (
                        t(locale, "Use the approved planogram; keep emergency exits, accessible reach, and customer flow clear.", "使用核准 planogram；保持緊急出口、無障礙取用及顧客動線暢通。", "使用获批 planogram；保持紧急出口、无障碍触及及顾客动线畅通。"),
                        t(locale, "Correct a repeated or detected label error immediately and notify the Store Manager.", "偵測到或重複出現標籤錯誤時立即更正，並通知門市經理。", "检测到或重复出现标签错误时立即更正，并通知门店经理。"),
                        t(locale, "Photo evidence or checklist completion records readiness; it does not waive missing source approval.", "照片證據或檢查表完成僅記錄準備度，不免除缺少的來源核准。", "照片证据或检查表完成仅记录准备度，不免除缺少的来源审批。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "8. Issue triage, evidence, and escalation", "8. 事件分流、證據與升級", "8. 事件分流、证据与升级"),
            blocks=(
                Heading(t(locale, "Issue priority matrix", "事件優先級矩陣", "事件优先级矩阵"), 1),
                Table(
                    (
                        t(locale, "IssueType", "IssueType", "IssueType"),
                        t(locale, "Priority", "Priority", "Priority"),
                        t(locale, "First response", "第一步回應", "第一步响应"),
                    ),
                    (
                        ("Discount not applied at checkout", "Urgent", t(locale, "Re-scan; verify source; supervisor approval code; escalate if widespread.", "重新掃描、驗證來源、主管核准碼；若大規模發生則升級。", "重新扫描、验证来源、主管审批代码；若大范围发生则升级。")),
                        ("Price label error", "Urgent", t(locale, "Correct label; apply approved customer-price handling; notify Store Manager.", "更正標籤、依核准流程處理顧客價格並通知門市經理。", "更正标签、按获批流程处理顾客价格并通知门店经理。")),
                        ("Out of stock", "Standard", t(locale, "Check live stockroom/source; offer supported alternative; log owner.", "確認即時後場／來源、提供有證據的替代方案並記錄負責人。", "确认实时库房／来源、提供有证据的替代方案并记录负责人。")),
                        ("Customer complaint", "Standard", t(locale, "Acknowledge; collect only necessary transaction evidence; route to Customer Care.", "確認、只蒐集必要交易證據，並轉派 Customer Care。", "确认、只收集必要交易证据，并转派 Customer Care。")),
                        ("Other", "Standard", t(locale, "Identify source, owner, next checkpoint, and required approval.", "辨識來源、負責人、下一查核點與必要核准。", "识别来源、负责人、下一个检查点与必要审批。")),
                    ),
                    (0.31, 0.16, 0.53),
                    6.9,
                ),
                Heading(t(locale, "Evidence package", "證據包", "证据包"), 2),
                BulletList(
                    (
                        t(locale, "Required: ReportID, StoreCode, issue type, product/SKU when applicable, source section or row, owner, status, decision time, and next checkpoint.", "必要：ReportID、StoreCode、IssueType、適用的商品／SKU、來源章節或資料列、負責人、Status、決策時間及下一查核點。", "必要：ReportID、StoreCode、IssueType、适用的商品／SKU、来源章节或数据行、负责人、Status、决策时间及下一检查点。"),
                        t(locale, "Do not copy loyalty account numbers, payment data, identity details, passwords, or unrelated private customer information.", "不得複製會員帳號、付款資料、身分細節、密碼或無關的顧客個資。", "不得复制会员账号、付款数据、身份详情、密码或无关顾客个人数据。"),
                        t(locale, "A closed record names the verified outcome and approver; a rejected remedy retains its reason and approved alternative.", "已結紀錄須載明驗證結果及核准人；退回處置須保留原因與核准替代方案。", "已结记录须注明验证结果和审批人；被退回处置须保留原因与获批替代方案。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "9. Worked scenarios and source boundary", "9. 情境演練與來源界線", "9. 场景演练与来源边界"),
            blocks=(
                Heading(t(locale, "Worked responses", "演練回覆", "演练回复"), 1),
                Table(
                    (
                        t(locale, "Scenario", "情境", "场景"),
                        t(locale, "Correct response path", "正確回覆路徑", "正确回复路径"),
                    ),
                    (
                        (t(locale, "Discount failed for one skincare item", "單一保養品折扣未生效", "单个护肤品折扣未生效"), t(locale, "Verify exact SKU/source, re-scan, use supervisor override if still wrong, record the decision; do not create a store-specific sale rule.", "核對精確 SKU／來源並重新掃描；仍錯誤時由主管改價並記錄決策，不得建立門市自訂促銷。", "核对准确 SKU／来源并重新扫描；仍错误时由主管改价并记录决策，不得建立门店自定义促销。")),
                        (t(locale, "Coupon rejected on a gift card", "禮品卡拒用電子優惠券", "礼品卡拒收电子优惠券"), t(locale, "Explain that gift cards are excluded; do not bypass or activate the coupon.", "說明禮品卡為排除類，不得繞過或啟用優惠券。", "说明礼品卡属于排除类，不得绕过或启用优惠券。")),
                        (t(locale, "Member reports missing points after 48 hours", "會員在 48 小時後回報點數缺少", "会员在 48 小时后反馈积分缺失"), t(locale, "Direct the customer to the Tailwind Rewards app; provide VIP Customer Care contact if needed; do not edit points.", "引導顧客使用 Tailwind Rewards app；必要時提供 VIP Customer Care 聯絡，不得修改點數。", "引导顾客使用 Tailwind Rewards app；必要时提供 VIP Customer Care 联系，不得修改积分。")),
                        (t(locale, "Broad request: list all 1,500 products", "廣泛要求：列出全部 1,500 項商品", "宽泛请求：列出全部 1,500 项商品"), t(locale, "Ask for an exact SKU, ProductName, or bounded category; do not dump or summarize the whole table.", "要求提供精確 SKU、ProductName 或具界線類別；不得匯出或摘要整表。", "要求提供准确 SKU、ProductName 或有边界类别；不得导出或摘要整表。")),
                    ),
                    (0.39, 0.61),
                    7.1,
                ),
                Heading(t(locale, "Source hierarchy", "來源層級", "来源层级"), 1),
                NumberedList(
                    (
                        t(locale, "Use the current transaction, approved catalog, or approved system row for exact SKU and stock facts.", "確切 SKU 與庫存以目前交易、核准目錄或核准系統資料列為準。", "准确 SKU 与库存以当前交易、获批目录或获批系统数据行为准。"),
                        t(locale, "Use this Playbook, the Store Execution Guide, and the Mega Sale FAQ for operating rules.", "營運規則使用本手冊、《門市執行指南》與《Mega Sale FAQ》。", "运营规则使用本手册、《门店执行指南》与《Mega Sale FAQ》。"),
                        t(locale, "If evidence is missing or conflicts, name the missing fact and route to the accountable owner instead of filling the gap.", "證據缺少或衝突時指出缺少事實並轉派負責人，不得自行補足。", "证据缺失或冲突时指出缺失事实并转派负责人，不得自行补全。"),
                    )
                ),
            ),
        ),
        HandbookPage(
            title=t(locale, "10. FAQ, contacts, and governance", "10. FAQ、聯絡與治理", "10. FAQ、联系与治理"),
            blocks=(
                Heading(t(locale, "Frequently asked questions", "常見問題", "常见问题"), 1),
                Table(
                    (
                        t(locale, "Question", "問題", "问题"),
                        t(locale, "Answer", "答案", "答案"),
                    ),
                    (
                        (t(locale, "May stores create local discounts?", "門市可自行建立折扣嗎？", "门店可自行创建折扣吗？"), t(locale, "No. Use only centrally approved pricing.", "不可以。僅使用中央核准價格。", "不可以。仅使用中央获批价格。")),
                        (t(locale, "When does the display need to be ready?", "陳列何時須完成？", "陈列何时须完成？"), t(locale, "By 22:00 on November 30.", "11 月 30 日 22:00 前。", "11 月 30 日 22:00 前。")),
                        (t(locale, "Which items are excluded?", "哪些商品排除？", "哪些商品排除？"), t(locale, "Prescription medicines, infant formula, gift cards, and clearance items.", "處方藥品、嬰幼兒配方奶粉、禮品卡與出清商品。", "处方药品、婴幼儿配方奶粉、礼品卡和清仓商品。")),
                        (t(locale, "Can an agent promise stock, a transfer, or points correction?", "agent 可承諾庫存、調撥或點數修正嗎？", "agent 可承诺库存、调拨或积分修正吗？"), t(locale, "No. It explains the rule and route only.", "不可以。僅說明規則與路徑。", "不可以。仅说明规则与路径。")),
                    ),
                    (0.46, 0.54),
                    7.1,
                ),
                Heading(t(locale, "Support routes", "支援路徑", "支持路径"), 1),
                Table(
                    (
                        t(locale, "Need", "需求", "需求"),
                        t(locale, "Contact / route", "聯絡／路徑", "联系／路径"),
                    ),
                    (
                        (t(locale, "Store pricing and campaign escalation", "門市定價與活動升級", "门店定价与活动升级"), "mega-sale-project@tailwindtraders.com / 6401"),
                        (t(locale, "Loyalty and customer care", "會員與客服", "会员与客服"), "vip-care@tailwindtraders.com / 6200"),
                        (t(locale, "Store operations", "門市營運", "门店运营"), "store-operations@tailwindtraders.com"),
                        (t(locale, "Accessibility", "無障礙", "无障碍"), "accessibility@tailwindtraders.com"),
                    ),
                    (0.43, 0.57),
                    7.2,
                ),
                Callout(
                    t(locale, "Governance and review", "治理與覆核", "治理与复核"),
                    (
                        t(
                            locale,
                            "Review before each Mega Sale and after any material calendar, catalogue, approval-role, or operating change. Keep superseded copies read-only and record the new document version and effective time in the source of record.",
                            "每次 Mega Sale 前及行事曆、目錄、核准角色或營運有重大異動時覆核；舊版維持唯讀，並在正式來源記錄新版本及生效時間。",
                            "每次 Mega Sale 前及日历、目录、审批角色或运营重大变更时复核；旧版保持只读，并在正式来源记录新版本及生效时间。",
                        ),
                    ),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        t(locale, "December 1-7", "12 月 1-7 日", "12 月 1-7 日"),
        t(locale, "22:00 on November 30", "11 月 30 日 22:00", "11 月 30 日 22:00"),
        t(locale, "one Tailwind Rewards e-coupon per transaction", "一張 Tailwind Rewards 電子優惠券", "一张 Tailwind Rewards 电子优惠券"),
        "MegaSaleEligible = false",
        "PriceType = FixedBundle",
        delivery_rule,
        "mega-sale-project@tailwindtraders.com / 6401",
        "vip-care@tailwindtraders.com / 6200",
    )

    return HandbookDocument(
        locale=locale,
        title=title,
        subtitle=t(
            locale,
            "Tailwind Traders Retail | Mega Sale Week | Operations playbook | Version 2.0",
            "Tailwind Traders 零售事業部｜Mega Sale Week｜營運作戰手冊｜2.0 版",
            "Tailwind Traders 零售事业部｜Mega Sale Week｜运营作战手册｜2.0 版",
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
            "The approved transaction, catalog, issue tracker, and Store Operations source systems are authoritative for live values.",
            "核准交易、目錄、事件追蹤及 Store Operations 來源系統是即時值的正式來源。",
            "获批交易、目录、事件跟踪和 Store Operations 来源系统是实时值的正式来源。",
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
