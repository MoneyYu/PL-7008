# /// script
# requires-python = "==3.12.13"
# dependencies = [
#     "Pillow==11.2.1",
#     "pypdf==7.1.1",
#     "pypdfium2==5.15.2",
#     "reportlab==5.1.2",
# ]
# [tool.uv]
# override-dependencies = ["Pillow==11.2.1"]
# ///
"""Generate and verify the PL-7008 seed-data IT policy PDFs."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from leave_handbook_pdf import (
    BODY_INK_COVERAGE_MINIMUM,
    PAGE_MARGIN,
    BulletList,
    Callout,
    HandbookDocument,
    HandbookPage,
    Heading,
    NumberedList,
    Paragraph,
    Table,
    build_handbook_pdf,
    handbook_expected_pages,
)


os.environ["RL_useA85"] = "0"

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = Path("seed-data", "scenarios", "pl7008-it-helpdesk-20260831")
DEMO_FILE = SCENARIO / "DEMO-FILE"
FIXED_TIME = datetime(2000, 1, 1, tzinfo=UTC)
FONT_DIRECTORY = Path(r"C:\Windows\Fonts")
FONT_SPECS = (
    ("msjh.ttc", 21404172, "1fd5fc7046e0eea753988ee06d1a5a731df68475614e2174fbba9b4800f392ac"),
    ("msjhbd.ttc", 14441188, "7d55cd4801102131d991630cea74534dcf73a9fabf4a33e54fe05dfb4f5aa790"),
)
PACKAGE_INDEX = "https://packagefeedproxy.microsoft.io/pypi/simple/"
PYTHON_VERSION = (3, 12, 13)
DEPENDENCIES = {
    "Pillow": "11.2.1",
    "pypdf": "7.1.1",
    "pypdfium2": "5.15.2",
    "reportlab": "5.1.2",
}
PASSWORD_FILE = "IT政策_密碼規範.pdf"
EQUIPMENT_FILE = "IT政策_設備使用規則.pdf"
ANTI_BOILERPLATE = re.compile(
    r"(?i)(?:example\.invalid|fictional training contact only|training report only|"
    r"fictional training data|for training only|fictitious|虛構的|虚构的|"
    r"僅供虛構訓練|仅限虚构培训|僅供訓練使用|仅供培训使用|"
    r"虛構內容|虚构内容|虛構訓練資料|虚构培训数据)"
)


class AssetError(ValueError):
    """Raised when a seed PDF or its source contract is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssetError(message)


def sha256(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def require_clean_text(text: str, context: str) -> None:
    require(not ANTI_BOILERPLATE.search(text), f"immersion-breaking boilerplate in {context}")
    require("\x00" not in text, f"NUL character in {context}")


def pdf_fonts() -> tuple[str, str]:
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    fonts = []
    for style, (name, size, digest) in zip(("regular", "bold"), FONT_SPECS, strict=True):
        path = FONT_DIRECTORY / name
        data = path.read_bytes()
        require(
            len(data) == size and sha256(data) == digest,
            f"unexpected CJK font size/SHA-256: {path}",
        )
        registered = f"pl7008-seed-{style}"
        pdfmetrics.registerFont(TTFont(registered, io.BytesIO(data), subfontIndex=0))
        fonts.append(registered)
    return tuple(fonts)


def password_document() -> HandbookDocument:
    document_id = "IT-SEC-POL-001"
    pages = (
        HandbookPage(
            title="政策總覽",
            blocks=(
                Heading("文件控制", 1),
                Table(
                    ("欄位", "受控值"),
                    (
                        ("文件編號", document_id),
                        ("版本／生效日", "v3.2 / 2026/01/01"),
                        ("政策負責人", "IT 服務台 Christie Cline"),
                        ("適用對象", "所有公司 AD 帳號、員工、約聘、外包與實習生"),
                        ("覆核週期", "每年及資安政策／平台重大異動後"),
                    ),
                    (0.34, 0.66),
                    7.45,
                ),
                Heading("一、適用範圍", 1),
                Paragraph(
                    "本規範適用於所有公司 AD 帳號與 Microsoft 365、SAP、SharePoint、Power Platform、ERP、CRM、VPN 及所有單一登入（SSO）整合系統。特殊高敏感系統仍須遵守其資料擁有者的額外控制。"
                ),
                BulletList(
                    (
                        "密碼、MFA、解鎖與重設作業以本政策及正式工單紀錄為準；agent 回覆不得代替身分驗證或核准。",
                        "所有重設、MFA 變更及特權帳號操作須保留可追溯紀錄並寫入 SIEM。",
                        "遇到可疑外洩、釣魚、來源 IP 異常或無法驗證身分時，立即改走資安事件流程。",
                    )
                ),
                Callout(
                    "關鍵界線",
                    (
                        "本文件僅說明政策與服務路徑，不會揭露、修改或推測任何人的密碼、MFA 狀態、員工身分資料或存取權杖。",
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title="二、密碼複雜度與歷史密碼",
            blocks=(
                Heading("密碼複雜度要求", 1),
                Table(
                    ("控制項", "公司要求", "處理方式"),
                    (
                        ("最小長度", "一般系統 12 個字元；SAP 等高敏感系統 14 個字元", "不符合即拒絕設定"),
                        ("字元類別", "至少包含大寫、小寫、數字、特殊符號中的 3 種", "不以字元外觀或相似字替代"),
                        ("禁止內容", "不得包含帳號名、姓名、生日、員工編號、常見單字字典詞", "系統與使用者雙重檢查"),
                        ("歷史密碼", "不得重複最近 12 組歷史密碼", "保留於密碼系統，不在工單揭露"),
                    ),
                    (0.23, 0.50, 0.27),
                    7.1,
                ),
                Heading("實務選擇原則", 2),
                BulletList(
                    (
                        "優先使用公司核准密碼管理員產生獨一且較長的密碼，避免在不同服務重用。",
                        "密碼不得只因大小寫、單字尾碼或季節月份不同而重複使用。",
                        "不得把密碼放入 Email、Teams、LINE、便利貼、白板、檔案或工單描述。",
                    )
                ),
                Callout(
                    "有效密碼不等於可分享密碼",
                    (
                        "即使密碼符合複雜度，仍只能由帳號本人使用；同事、主管、廠商與 IT 人員都不得代持或要求使用者提供明文密碼。",
                    ),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title="三、密碼有效期、提醒與帳號鎖定",
            blocks=(
                Heading("密碼有效期", 1),
                Table(
                    ("帳號類型", "最長有效期", "控制"),
                    (
                        ("一般帳號", "90 天", "到期前 14 天以 Email + Teams 提醒"),
                        ("特權帳號（系統管理員／DBA）", "60 天", "納入特權帳號稽核與最小權限覆核"),
                        ("服務帳號（Service Account）", "180 天", "變更需 IT 主管核可並保留變更紀錄"),
                    ),
                    (0.36, 0.24, 0.40),
                    7.3,
                ),
                Heading("四、帳號鎖定政策", 1),
                Table(
                    ("事件", "系統回應", "使用者／IT 動作"),
                    (
                        ("連續 5 次密碼錯誤", "帳號鎖定 60 分鐘", "60 分鐘後自動解鎖；急需使用時開 SVC-001"),
                        ("可疑來源 IP 連續嘗試", "觸發 SOC 告警", "IT 主動聯繫使用者並核對來源；不得只要求重設"),
                        ("已確認帳密外洩或釣魚", "資安事件處理", "立即停用／輪替、containment、SIEM 記錄與事件後覆核"),
                    ),
                    (0.29, 0.32, 0.39),
                    7.1,
                ),
                Callout(
                    "不可自行繞過鎖定",
                    (
                        "不得反覆嘗試密碼或要求同事代登入。無法自助解鎖時請走 SVC-001；若有釣魚或外洩跡象，優先走資安事件而非僅處理解鎖。",
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title="五、多因子驗證與 MFA 重置",
            blocks=(
                Heading("MFA 基本要求", 1),
                Table(
                    ("項目", "要求", "備援／例外"),
                    (
                        ("預設方法", "全公司強制 Microsoft Authenticator app", "初次設定參考 https://aka.ms/MFASetup"),
                        ("備援方法", "簡訊（手機號碼）+ 工作 Email", "僅作受控備援，不取代主 MFA"),
                        ("公司電話／裝置", "工作裝置與工作電話須保持可驗證狀態", "汰換或遺失時立即申請重置"),
                        ("MFA 重置", "本人到 IT 服務台辦理", "需員工編號 + 直屬主管核可"),
                    ),
                    (0.25, 0.43, 0.32),
                    7.15,
                ),
                Heading("MFA 變更流程", 2),
                NumberedList(
                    (
                        "使用者先停止使用遺失或可疑裝置，並通知 IT 服務台；不要只移除舊裝置後直接登入。",
                        "IT 驗證員工編號、直屬主管核可及聯絡資訊；敏感情境另依資安事件處理。",
                        "本人完成 Authenticator 或核准備援方法重設，IT 記錄操作者、時間與結果。",
                        "完成後，檢查所有公司服務登入與舊裝置 session 是否仍需撤銷。",
                    )
                ),
                Callout(
                    "MFA 不是身分證明的替代品",
                    (
                        "單有簡訊驗證或語音回覆，不代表受理人員可略過員工編號與主管核可；工單與 SIEM 必須同時保存身分核驗結果。",
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title="六、密碼重設與 SVC-001",
            blocks=(
                Heading("情境一：忘記密碼／可自助", 1),
                NumberedList(
                    (
                        "登入頁選擇「忘記密碼」，完成核准 MFA 驗證。",
                        "依本政策設定符合複雜度、未重複使用的新密碼。",
                        "確認所有公司裝置與應用程式重新驗證；整個流程約 2～5 分鐘。",
                    )
                ),
                Heading("情境二：鎖定或無法自助", 1),
                Table(
                    ("受理管道", "必要資訊", "時效與限制"),
                    (
                        ("IT 服務台分機 #5168", "員工編號 + 直屬主管核可", "上班時間 09:00～18:00；SVC-001 SLA 2 小時內回應"),
                        ("Copilot Studio「IT 服務小幫手」", "同樣須驗證員工編號 + 直屬主管核可", "建立 SVC-001 工單；agent 不代為核准"),
                        ("高敏感系統", "系統名稱、業務理由、核准人與適用 owner", "高敏感系統需另開單"),
                    ),
                    (0.31, 0.36, 0.33),
                    7.0,
                ),
                Heading("臨時密碼控管", 2),
                BulletList(
                    (
                        "IT 只在受控管道提供臨時密碼；不得用公開 Email、Teams 群組訊息或簡訊明文共用。",
                        "重設後 24 小時內必須變更為使用者自訂密碼；逾期仍為未完成重設。",
                        "若無法完成本人身分驗證，SVC-001 不得繞過核驗規則直接重設。",
                    )
                ),
                Callout(
                    "SVC-001 結案條件",
                    (
                        "只有在員工編號與主管核可完成驗證、重設／解鎖結果可追蹤、臨時密碼使用期限與後續自訂密碼要求已說明後，工單才可結案。",
                    ),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title="七、禁止事項與推薦工具",
            blocks=(
                Heading("密碼禁止事項", 1),
                Table(
                    ("禁止行為", "風險", "正確替代"),
                    (
                        ("公司密碼重用於 Gmail、Facebook、PChome 等私人服務", "一處外洩擴大到公司帳號", "每一服務使用獨立密碼"),
                        ("在便利貼、白板、文件中明文記錄", "旁觀、拍照或文件外流", "使用公司密碼管理員"),
                        ("透過 Email、Teams、LINE 傳送密碼", "訊息與附件可被轉寄／保留", "以受控重設流程交付"),
                        ("與同事或廠商共用個人帳號", "無法追蹤操作者與責任", "申請受控 RBAC 權限或臨時存取"),
                        ("違反規範仍繼續使用", "可能構成資安事件", "停止操作並向 IT／SOC 回報"),
                    ),
                    (0.36, 0.29, 0.35),
                    6.65,
                ),
                Heading("推薦工具", 1),
                BulletList(
                    (
                        "公司提供企業版密碼管理員功能（Microsoft Edge / Authenticator 內建），支援自動填入、生成與受控同步。",
                        "Windows Hello 個人 PIN 可作為 MFA 的使用者驗證環節，提升登入便利性，但不是密碼的共用或顯示機制。",
                        "工作裝置若出現未知自動填入、過期密碼或不明彈窗，先停止登入並通報 IT。",
                    )
                ),
                Callout(
                    "密碼管理員不是白名單繞過",
                    (
                        "即使工具可自動填入，使用者仍須確認網址與系統名稱；任何不熟悉網域、MFA 提示或急迫匯款要求都先走釣魚回報流程。",
                    ),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title="八、事件處置、稽核與情境演練",
            blocks=(
                Heading("事件處置", 1),
                Table(
                    (
                        "情境",
                        "第一步",
                        "必要證據",
                    ),
                    (
                        ("疑似密碼外洩", "停止使用、斷開可疑裝置並聯繫 #5168 / SOC", "發生時間、來源、受影響服務、最後成功登入"),
                        ("帳號被鎖但本人可證明", "先核對 MFA 與舊密碼快取；必要時 SVC-001", "員工編號、主管核可、裝置／IP 狀態"),
                        ("手機遺失", "本人到服務台重置 MFA、撤銷舊 session", "員工編號、主管核可、遺失時間"),
                        ("系統要求臨時密碼", "透過受控管道交付並在 24 小時內改密碼", "重設操作者、時間、完成確認"),
                    ),
                    (0.30, 0.37, 0.33),
                    6.85,
                ),
                Heading("稽核控制", 2),
                BulletList(
                    (
                        "特權密碼、MFA 重置與管理員重設 100% 紀錄到 SIEM。",
                        "IT 每月覆核逾期密碼、異常重設、失敗登入集中度與服務帳號變更核可。",
                        "資安委員會針對高敏感系統例外建立 owner、到期日與驗證動作。",
                    )
                ),
                Callout(
                    "工單關閉不等於事件結案",
                    (
                        "若仍有未撤銷 session、可疑登入、重複 MFA 裝置或未完成 24 小時自訂密碼，SVC-001 只算部分完成，不可宣稱完整結案。",
                    ),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title="九、FAQ、聯絡與相關文件",
            blocks=(
                Heading("常見問題", 1),
                Table(
                    ("問題", "答案"),
                    (
                        ("忘記密碼怎麼辦？", "先自助重設；無法自助則以 SVC-001 處理。"),
                        ("多久必須換密碼？", "一般 90 天、特權 60 天、服務帳號 180 天；14 天前提醒。"),
                        ("手機遺失怎麼重置 MFA？", "本人到服務台，需員工編號 + 直屬主管核可。"),
                        ("臨時密碼要多久改掉？", "24 小時內改為自訂密碼。"),
                        ("IT 能在 Email 或 Teams 要我的明文密碼嗎？", "不能。不得傳送或索取明文密碼。"),
                    ),
                    (0.40, 0.60),
                    7.1,
                ),
                Heading("支援路徑", 1),
                Table(
                    ("需求", "路徑"),
                    (
                        ("密碼重設／解鎖", "IT 服務台 #5168 或 Copilot Studio「IT 服務小幫手」/ SVC-001"),
                        ("MFA 遺失或重置", "IT 服務台；本人驗證 + 主管核可"),
                        ("資安事件 24 小時專線", "security@company.local / Teams #soc-alerts"),
                    ),
                    (0.43, 0.57),
                    7.2,
                ),
                Heading("相關文件", 2),
                BulletList(
                    (
                        "IT政策_資安守則.docx — 釣魚、MFA、USB、VPN、雲端與資安事件。",
                        "IT 政策_帳號生命週期管理.docx — onboarding、異動、暫停與離職。",
                        "IT_FAQ 常見問題.docx — 員工自助說明與常見服務路徑。",
                    )
                ),
                Callout(
                    "版本控制",
                    ("本文件由 IT 服務台維護；新控制生效日前須更新文件、Copilot Studio Knowledge 與 SharePoint 副本，舊版保留唯讀。",),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        "12 個字元",
        "14 個字元",
        "3 種",
        "最近 12 組",
        "90 天",
        "60 天",
        "180 天",
        "14 天",
        "連續 5 次",
        "60 分鐘",
        "Microsoft Authenticator",
        "SVC-001",
        "2 小時",
        "員工編號 + 直屬主管核可",
        "高敏感系統需另開單",
        "24 小時內",
        "security@company.local",
    )
    return HandbookDocument(
        locale="zh-tw",
        title="公司密碼規範",
        subtitle="IT 服務台｜帳號密碼、MFA、重設與安全政策｜v3.2",
        author="IT 服務台 Christie Cline",
        document_id=document_id,
        version="v3.2",
        effective_date="2026/01/01",
        owner="IT 服務台 Christie Cline",
        review_cycle="每年及重大資安／平台異動後",
        applies_to="所有公司 AD、Microsoft 365、SAP、SharePoint、Power Platform、ERP、CRM、VPN 與 SSO 帳號",
        system_of_record="AD / Microsoft 365 身分系統、服務工單、MFA 管理及 SIEM 稽核紀錄",
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification="內部 IT 安全政策",
        banner_color="#1E2E4F",
        accent_color="#0078D4",
        subheading_color="#24557A",
        table_header_color="#1E2E4F",
        cover_header_gap=18.0,
    )


def equipment_document() -> HandbookDocument:
    document_id = "IT-AST-POL-002"
    pages = (
        HandbookPage(
            title="政策總覽",
            blocks=(
                Heading("文件控制", 1),
                Table(
                    ("欄位", "受控值"),
                    (
                        ("文件編號", document_id),
                        ("版本／生效日", "v2.5 / 2026/01/01"),
                        ("政策負責人", "IT 服務台 Isaiah Langer"),
                        ("適用對象", "公司筆電、行動配件、周邊、借用設備與出差裝置"),
                        ("覆核週期", "每年及資產標準／資安政策重大異動後"),
                    ),
                    (0.34, 0.66),
                    7.45,
                ),
                Heading("一、政策範圍", 1),
                Paragraph(
                    "本規則涵蓋公司設備配發、升級、故障汰換、短期借用、使用責任、出差攜帶與離職交接。設備資訊必須以公司資產清冊、工單與收回紀錄為準。"
                ),
                BulletList(
                    (
                        "公司設備僅供受控業務使用；不得用於加密貨幣挖礦、非法檔案傳輸、商業牟利或私人軟體測試。",
                        "借用、配發與交接均需明確使用者、資產編號、期間、主管核可與交接證據。",
                        "agent 只說明政策與申請路徑，不可代替取貨簽收、資產歸戶、保險報案或管理員核准。",
                    )
                ),
                Callout(
                    "資料與設備是同一項資產控制",
                    ("設備規範必須搭配 OneDrive／SharePoint 資料保存、MFA、BitLocker、MDM 與資安守則；只交回硬體不等於完成帳號與資料撤銷。",),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title="二、設備類型與配發標準",
            blocks=(
                Heading("2026 配發標準", 1),
                Table(
                    ("使用族群", "標準配置", "附加項目／限制"),
                    (
                        ("一般員工", "14 吋商務筆電 + 16GB RAM + 512GB SSD", "2026 年起標準配置"),
                        ("工程師／設計", "15.6 吋高效能筆電 + 32GB RAM + 1TB SSD", "依軟體／GPU 與職務需求核准"),
                        ("業務／出差", "13 吋輕薄筆電 + 8GB RAM + 256GB SSD", "行動熱點、充電器及出差配件"),
                        ("主管／經理", "商務筆電 + 27 吋外接螢幕 + 無線鍵鼠組", "顯示器及配件均列資產"),
                    ),
                    (0.25, 0.46, 0.29),
                    6.85,
                ),
                Heading("新進與異動配發", 2),
                NumberedList(
                    (
                        "新進員工：報到日由 IT 服務台統一交付，包含初始密碼信封、MFA、資產編號與簽收。",
                        "設備升級：直屬主管提出申請，IT 評估業務需求、相容性與預算後排程。",
                        "職務異動：IT 依實際工作需求調整硬體與軟體權限，不因職稱名稱自動預設全部權限。",
                        "個人 Mac／BYOD：原則不允許；特殊業務需求須另申請並安裝公司 MDM，仍遵守資料分級與 DLP。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title="三、設備升級、故障汰換與備援機",
            blocks=(
                Heading("汰換原則", 1),
                Table(
                    ("情境", "判斷", "預期時程／證據"),
                    (
                        ("故障可修復", "依維修工單與保固／原廠評估修理", "保留維修記錄及臨時備援機交付紀錄"),
                        ("主機板／螢幕判定無法修復", "進入資產報廢＋重新配發", "依使用滿 3 年原則優先汰換"),
                        ("一般汰換等待", "視資產庫存、維修與配發排程", "預估 1～2 週"),
                        ("緊急備援", "先開設備故障工單並由 IT 核准借用", "備援機最長借用 7 天"),
                    ),
                    (0.25, 0.42, 0.33),
                    7.0,
                ),
                Heading("備援機使用控制", 2),
                BulletList(
                    (
                        "備援機（例如 NB-LOAN-*）只用於已核准工單與指定使用者，不可任意調撥。",
                        "本機檔案限 20GB；使用者應以 OneDrive 已知資料夾備份及 SharePoint 同步為主。",
                        "歸還前備份 OneDrive／SharePoint、清點配件、登出公司帳號並解綁 MFA。",
                        "原機若進原廠維修，仍由 IT 追蹤資產狀態；agent 不得承諾修復或新機到貨日。",
                    )
                ),
                Callout(
                    "緊急支援不等於永久配發",
                    ("備援機領取後仍須確認使用期限、資料同步、資產編號與歸還條件；期限到期沒有自動變更為永久配發。",),
                    "info",
                ),
            ),
        ),
        HandbookPage(
            title="四、短期設備借用與 SVC-002",
            blocks=(
                Heading("借用範圍與期限", 1),
                Table(
                    ("項目", "規則", "控制"),
                    (
                        ("可借設備", "投影機、行動熱點、會議攝影機、耳機、外接硬碟、簡報遙控筆", "依庫存與用途核准"),
                        ("一般借用", "借用期上限：30 天", "SVC-002；SLA 8 小時內回應"),
                        ("商業出差", "另案申請最長 60 天", "需目的地、期間、主管核可與交接人"),
                        ("緊急設備借用", "依服務規則建立受控例外", "筆電備援機最長 7 天"),
                    ),
                    (0.26, 0.38, 0.36),
                    6.95,
                ),
                Heading("SVC-002 受理方式", 2),
                BulletList(
                    (
                        "原則填寫設備借用申請單，至少包含項目、數量、借用期間、用途、領取人與直屬主管核可。",
                        "若申請 Email 已完整包含項目、數量、期間與主管核可，IT 可將該 Email 轉入設備管理系統作為借用紀錄，不要求使用者重複填表。",
                        "取用地點：IT 服務台 B1 樓 LOAN 收納櫃；取用時簽領並確認電源、線材、轉接頭、收納盒與配件。",
                    )
                ),
                Heading("歸還", 2),
                NumberedList(
                    (
                        "歸還日 18:00 前交回 IT 服務台並完成點交。",
                        "逾期 24 小時後，系統自動寄信提醒。",
                        "逾期 7 天仍未歸還，escalate 直屬主管並依資產政策處理。",
                    )
                ),
                Callout(
                    "領取簽收不是申請核准",
                    ("LOAN 收納櫃領取單只證明設備交付；設備借用申請仍須有完整項目、期間與主管核可，可用完整 Email 作為受理紀錄。",),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title="五、使用責任、USB 與遺失／毀損",
            blocks=(
                Heading("使用責任", 1),
                Table(
                    ("行為", "公司規則", "處理"),
                    (
                        ("商業挖礦／非法傳輸／私人營利", "禁止", "停用、SOC／IT 事件及員工守則處置"),
                        ("自行拆裝、加 RAM／SSD、刷機、root／越獄", "禁止", "開單申請核准維修／升級"),
                        ("公司設備安裝私人軟體", "須依白名單與授權政策", "未核准軟體交 IT 移除，不使用破解版"),
                        ("設備遺失／失竊", "24 小時內通報 IT + 主管", "依資產政策報案並啟動遠端保護／撤銷"),
                        ("設備毀損", "依事故與使用情況評估", "人為過失依折舊賠償機制"),
                    ),
                    (0.30, 0.37, 0.33),
                    6.7,
                ),
                Heading("USB Mass Storage 控制", 1),
                Paragraph(
                    "公司筆電預設依 DLP 政策停用 USB Mass Storage。業務必要時，須開工單申請 30 天臨時權限，且 USB 必須是公司配發的加密 USB；個人隨身碟、手機儲存空間或未核准外接硬碟仍禁止。詳見 IT政策_資安守則.docx 第三節。"
                ),
                BulletList(
                    (
                        "USB 例外到期後自動失效；延長需重新申請，不得當成永久白名單。",
                        "資料分類、DLP、Sensitivity Label 與加密控制仍適用於已核准 USB。",
                        "遺失公司 USB 時視同資安事件，立即通知 IT 服務台與 security@company.local。",
                    )
                ),
            ),
        ),
        HandbookPage(
            title="六、國內／海外出差與行動安全",
            blocks=(
                Heading("出差攜帶規則", 1),
                Table(
                    ("情境", "必要動作", "風險控制"),
                    (
                        ("國內出差", "可直接攜帶已配發設備", "全程保管並使用公司網路／VPN"),
                        ("海外出差", "事前申請「海外出差登記」", "開通國際漫遊、VPN 強化、目的地與期間確認"),
                        ("過海關／機場安檢", "貼身保管；若要求開機通電配合", "不要交給無法識別人員"),
                        ("高風險地區", "依外交部紅色警示申請特殊控制", "全碟加密、裝置追蹤、旅程與緊急聯絡核對"),
                    ),
                    (0.25, 0.42, 0.33),
                    7.0,
                ),
                Heading("網路與 VPN", 2),
                BulletList(
                    (
                        "公共 Wi-Fi 使用前必須先連公司 VPN，再開啟任何業務應用程式。",
                        "VPN client 維持公司公告最新版；異常開 SVC-005，不自行安裝來源不明 VPN。",
                        "行動熱點為核准備援連線，不得在沒有 SOC 監控的公共網路上處理敏感資料。",
                    )
                ),
                Callout(
                    "出差裝置不可臨時借給他人",
                    ("筆電、熱點、投影機與配件僅供核准使用者與行程；不得因出差便利轉借客戶、旅伴或第三方。",),
                    "warning",
                ),
            ),
        ),
        HandbookPage(
            title="七、離職交接、資料邊界與情境演練",
            blocks=(
                Heading("離職交接", 1),
                NumberedList(
                    (
                        "離職前 3 個工作日聯繫 IT 服務台預約交接時段。",
                        "交回筆電、行動配件、員工識別證、識別磁卡、外接設備及核准借用物。",
                        "完成 MFA 解綁、BitLocker／資產狀態、OneDrive 商務內容與必要帳號委派。",
                        "IT 簽署交接清單後，HR 才核發離職證明；設備交回不代表帳號已自動撤銷。",
                    )
                ),
                Heading("情境演練", 2),
                Table(
                    ("情境", "正確處置", "禁止承諾"),
                    (
                        ("筆電黑屏、當天急需簡報", "開故障工單，由 IT 核准 7 天備援機；確認 OneDrive／SharePoint 同步", "不得保證主機板維修或新機到貨日"),
                        ("借投影機 3 天", "SVC-002；完整 Email 或申請單包含項目、數量、期間與主管核可", "不得略過領取簽收與配件點交"),
                        ("USB 資料交換", "申請 30 天臨時 USB Mass Storage 權限並用公司加密 USB", "不得批准個人隨身碟例外"),
                        ("離職前想帶走個人檔案", "只可保存真正屬個人的 OneDrive 內容", "不得帶走業務、客戶或專案檔案"),
                    ),
                    (0.30, 0.43, 0.27),
                    6.65,
                ),
                Callout(
                    "資料所有權",
                    ("業務檔案、客戶資料、專案文件與公司通訊仍屬公司紀錄；只有經 HR／IT 指示的個人 OneDrive 內容可由本人下載。",),
                    "policy",
                ),
            ),
        ),
        HandbookPage(
            title="八、FAQ、支援窗口與相關文件",
            blocks=(
                Heading("常見問題", 1),
                Table(
                    ("問題", "答案"),
                    (
                        ("筆電壞了怎麼辦？", "開設備故障工單；緊急情境可申請最長 7 天備援機。"),
                        ("投影機／熱點怎麼借？", "開 SVC-002；一般 30 天、出差最多 60 天。"),
                        ("可以自行加 RAM／SSD 嗎？", "不可以；開工單申請核准升級。"),
                        ("個人 USB 可以連公司筆電嗎？", "不可以；例外只限工單核准 30 天的公司加密 USB。"),
                        ("離職前幾天預約交接？", "離職前 3 個工作日聯繫 IT。"),
                    ),
                    (0.43, 0.57),
                    7.0,
                ),
                Heading("支援路徑", 1),
                Table(
                    ("需求", "聯絡／路徑"),
                    (
                        ("設備借用", "IT 服務台 #5168 或 Copilot Studio「IT 服務小幫手」/ SVC-002"),
                        ("設備故障／遺失", "IT 服務台、主管；資安事件同步 security@company.local"),
                        ("USB Mass Storage 例外", "依資安守則開工單申請 30 天臨時權限"),
                    ),
                    (0.42, 0.58),
                    7.1,
                ),
                Heading("相關文件", 2),
                BulletList(
                    (
                        "IT政策_資安守則.docx — USB、VPN、資料分級、雲端白名單與事件回報。",
                        "IT 政策_帳號生命週期管理.docx — 離職帳號、資料保留與撤銷。",
                        "IT_FAQ 常見問題.docx — 設備故障、借用、BYOD、VPN 與軟體服務。",
                    )
                ),
                Callout(
                    "版本控制",
                    ("本文件由 IT 服務台維護；資產標準、MDM、DLP 或借用流程異動時，須同步更新 PDF、Copilot Studio Knowledge 與 SharePoint 副本。",),
                    "policy",
                ),
            ),
        ),
    )

    contracts = (
        "16GB RAM + 512GB SSD",
        "32GB RAM + 1TB SSD",
        "借用期上限：30 天",
        "SVC-002",
        "8 小時",
        "60 天",
        "7 天",
        "24 小時",
        "逾期 7 天",
        "20GB",
        "離職前 3 個工作日",
        "USB Mass Storage",
        "30 天臨時權限",
        "公司配發的加密 USB",
        "IT政策_資安守則.docx",
    )
    return HandbookDocument(
        locale="zh-tw",
        title="公司設備使用規則",
        subtitle="IT 服務台｜設備配發、借用、出差與離職交接｜v2.5",
        author="IT 服務台 Isaiah Langer",
        document_id=document_id,
        version="v2.5",
        effective_date="2026/01/01",
        owner="IT 服務台 Isaiah Langer",
        review_cycle="每年及重大資產／資安異動後",
        applies_to="公司筆電、行動配件、周邊設備、備援機、出差裝置與短期借用設備",
        system_of_record="公司資產清冊、服務工單、LOAN 交接紀錄及 Microsoft 365 資料系統",
        pages=pages,
        contract_phrases=contracts,
        min_pages=8,
        max_pages=10,
        classification="內部 IT 設備政策",
        banner_color="#1E2E4F",
        accent_color="#0078D4",
        subheading_color="#24557A",
        table_header_color="#1E2E4F",
        cover_header_gap=18.0,
    )


DOCUMENTS = {
    PASSWORD_FILE: password_document,
    EQUIPMENT_FILE: equipment_document,
}


def check_runtime() -> None:
    require(sys.version_info[:3] == PYTHON_VERSION, f"Python {'.'.join(map(str, PYTHON_VERSION))} required")
    for package, expected in DEPENDENCIES.items():
        try:
            actual = version(package)
        except PackageNotFoundError as error:
            raise AssetError(f"missing dependency {package}=={expected}") from error
        require(actual == expected, f"{package}=={expected} required; found {actual}")
    pdf_fonts()


def validate_source_invariants(root: Path = ROOT) -> None:
    scenario = root / SCENARIO
    files_manifest = json.loads((scenario / "files-manifest.json").read_text(encoding="utf-8-sig"))
    sharepoint = json.loads((scenario / "sharepoint-sites.json").read_text(encoding="utf-8-sig"))
    emails = json.loads((scenario / "emails.json").read_text(encoding="utf-8-sig"))

    manifest_names = {entry["localName"] for entry in files_manifest["files"]}
    require(
        {PASSWORD_FILE, EQUIPMENT_FILE} <= manifest_names,
        "files-manifest.json is missing a seed IT policy PDF",
    )
    sharepoint_text = json.dumps(sharepoint, ensure_ascii=False)
    require(PASSWORD_FILE in sharepoint_text and EQUIPMENT_FILE in sharepoint_text,
            "sharepoint-sites.json no longer references both IT policy PDFs")

    service_items = {
        item["Title"]: item
        for site in sharepoint["sites"]
        for lst in site["lists"]
        for item in lst.get("items", ())
        if item.get("Title", "").startswith("SVC-")
    }
    svc1 = service_items["SVC-001"]
    require(
        svc1["SLA"] == 2
        and "員工編號" in svc1["Description"]
        and "主管核可" in svc1["Description"]
        and "高敏感系統需另開單" in svc1["Description"],
        "SVC-001 source contract changed",
    )
    svc2 = service_items["SVC-002"]
    require(
        svc2["SLA"] == 8
        and "30 天" in svc2["Description"]
        and "借用" in svc2["Description"],
        "SVC-002 source contract changed",
    )

    email_text = json.dumps(emails, ensure_ascii=False)
    for phrase in (
        "主管核可",
        "不需要再另填表",
        "NB-LOAN-005",
        "最長 7 天",
        "20GB",
    ):
        require(phrase in email_text, f"emails.json source contract missing {phrase!r}")


def build_pdf(document: HandbookDocument) -> bytes:
    regular, bold = pdf_fonts()
    return build_handbook_pdf(
        document,
        regular,
        bold,
        fixed_time=FIXED_TIME,
        validate_text=require_clean_text,
        require=require,
    )


def expected_pages(document: HandbookDocument) -> tuple[tuple[str, ...], ...]:
    regular, bold = pdf_fonts()
    return handbook_expected_pages(
        document,
        regular,
        bold,
        validate_text=require_clean_text,
        require=require,
    )


def validate_pdf(data: bytes, document: HandbookDocument) -> None:
    import pypdfium2 as pdfium
    from pypdf import PdfReader
    from reportlab.lib.pagesizes import A4

    expected = expected_pages(document)
    require(
        document.min_pages <= len(expected) <= document.max_pages,
        f"{document.title} expected {document.min_pages}-{document.max_pages} pages; found {len(expected)}",
    )
    with closing(pdfium.PdfDocument(data)) as pdf:
        require(
            len(pdf) == len(expected),
            f"{document.title} PDF renderer page count changed",
        )
        for index in range(len(pdf)):
            with closing(pdf[index]) as page, closing(
                page.render(scale=1.5, fill_color=(255, 255, 255, 255))
            ) as bitmap:
                with bitmap.to_pil() as image, image.convert("L") as gray:
                    coverage = sum(gray.histogram()[:245]) / (gray.width * gray.height)
                    body_left = int(PAGE_MARGIN * 1.5)
                    body_top = int(62 * 1.5)
                    body_right = gray.width - body_left
                    body_bottom = gray.height - int(54 * 1.5)
                    body = gray.crop((body_left, body_top, body_right, body_bottom))
                    body_coverage = sum(body.histogram()[:245]) / (body.width * body.height)
            require(coverage >= 0.001, f"{document.title} page {index + 1} is blank")
            if index > 0:
                require(
                    body_coverage >= BODY_INK_COVERAGE_MINIMUM,
                    (
                        f"{document.title} page {index + 1} has insufficient body ink coverage "
                        f"({body_coverage:.3%})"
                    ),
                )

    reader = PdfReader(io.BytesIO(data), strict=True)
    require(len(reader.pages) == len(expected), f"{document.title} unexpected PDF page count")
    require(
        reader.metadata is not None
        and reader.metadata.creation_date == reader.metadata.modification_date == FIXED_TIME,
        f"{document.title} PDF dates are not fixed",
    )
    require(
        reader.metadata.title == document.title
        and reader.metadata.author == document.author,
        f"{document.title} PDF metadata mismatch",
    )
    for index, (page, page_expected) in enumerate(zip(reader.pages, expected, strict=True), 1):
        require(
            abs(float(page.mediabox.width) - A4[0]) < 0.01
            and abs(float(page.mediabox.height) - A4[1]) < 0.01,
            f"{document.title} page {index} is not A4",
        )
        found = " ".join(page.extract_text().split())
        required = " ".join(" ".join(page_expected).split())
        require_clean_text(found, f"{document.title} page {index}")
        require(found == required, f"{document.title} page {index} text differs from expected content")


def write_generated(root: Path) -> int:
    outputs = {}
    for filename, factory in DOCUMENTS.items():
        document = factory()
        data = build_pdf(document)
        validate_pdf(data, document)
        outputs[root / DEMO_FILE / filename] = data
    for path, data in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return len(outputs)


def validate_repository(root: Path) -> dict[str, bytes]:
    result = {}
    for filename, factory in DOCUMENTS.items():
        path = root / DEMO_FILE / filename
        require(path.is_file(), f"missing seed PDF: {path}")
        data = path.read_bytes()
        validate_pdf(data, factory())
        result[path.relative_to(root).as_posix()] = data
    return result


def page_count(data: bytes) -> int:
    from pypdf import PdfReader

    return len(PdfReader(io.BytesIO(data)).pages)


def with_added_blank_page(data: bytes) -> bytes:
    from pypdf import PdfReader, PdfWriter

    writer = PdfWriter()
    writer.append_pages_from_reader(PdfReader(io.BytesIO(data)))
    writer.add_blank_page()
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def with_removed_page(data: bytes) -> bytes:
    from pypdf import PdfReader, PdfWriter

    reader = PdfReader(io.BytesIO(data))
    writer = PdfWriter()
    writer.append_pages_from_reader(reader)
    writer.remove_page(len(reader.pages) - 1)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def self_test() -> None:
    regular, bold = pdf_fonts()
    for filename, factory in DOCUMENTS.items():
        document = factory()
        valid = build_pdf(document)
        pages = page_count(valid)
        require(8 <= pages <= 10, f"{filename} has {pages} pages, expected 8-10")
        try:
            validate_pdf(with_added_blank_page(valid), document)
        except AssetError:
            pass
        else:
            raise AssetError(f"{filename} negative fixture accepted a blank page")
        try:
            validate_pdf(with_removed_page(valid), document)
        except AssetError:
            pass
        else:
            raise AssetError(f"{filename} negative fixture accepted a removed page")

        tainted_page = replace(
            document.pages[0],
            blocks=(*document.pages[0].blocks, Paragraph("僅供訓練使用")),
        )
        tainted = replace(document, pages=(tainted_page, *document.pages[1:]))
        try:
            build_handbook_pdf(
                tainted,
                regular,
                bold,
                fixed_time=FIXED_TIME,
                validate_text=require_clean_text,
                require=require,
            )
        except AssetError:
            pass
        else:
            raise AssetError(f"{filename} negative fixture accepted immersion-breaking text")


def compare(reference: dict[str, bytes], other: dict[str, bytes], label: str) -> None:
    require(reference.keys() == other.keys(), f"{label}: generated file list differs")
    drift = [
        path for path in sorted(reference)
        if reference[path] != other[path]
    ]
    require(not drift, f"{label}: generated byte drift in {', '.join(drift)}")


def verify() -> int:
    validate_source_invariants()
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".seed-pdf-verify-") as folder:
        results = []
        for seed in ("1", "2"):
            target = Path(folder) / seed
            worker = (
                "from pathlib import Path; import sys; "
                "from generate_seed_demo_pdfs import check_runtime, validate_source_invariants, write_generated; "
                "check_runtime(); validate_source_invariants(); write_generated(Path(sys.argv[1]))"
            )
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    worker,
                    str(target),
                ],
                cwd=ROOT / "scripts",
                env={**os.environ, "PYTHONHASHSEED": seed, "PYTHONUTF8": "1", "RL_useA85": str(seed != "1")},
                check=True,
            )
            results.append(validate_repository(target))
        first, second = results
        compare(first, second, "independent generations")
        self_test()
        compare(first, validate_repository(ROOT), "repository PDFs")
    return len(first)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare two clean runs and repository PDFs")
    mode.add_argument("--check-structure", action="store_true", help="validate existing PDFs without regenerating")
    args = parser.parse_args()
    try:
        check_runtime()
        validate_source_invariants()
        if args.verify:
            count = verify()
            print(f"PASS: seed demo - {count} PDFs byte-identical across two clean runs and repository")
        elif args.check_structure:
            count = len(validate_repository(ROOT))
            print(f"PASS: seed demo - {count} PDF structure checks")
        else:
            count = write_generated(ROOT)
            print(f"PASS: seed demo - generated and validated {count} PDFs")
    except (AssetError, OSError, UnicodeError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
