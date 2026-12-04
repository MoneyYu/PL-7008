---
layout: default
title: PL-7008 Retail Hands-On Labs
lang: en
---

# PL-7008 Retail Hands-On Labs

**English** \| [繁體中文](zh-tw/index.md) \| [简体中文](zh-cn/index.md)

[← Back to the PL-7008 lab hub](../index.md)

**Tailwind Traders** is a fictional health and beauty retailer with physical stores and an online shop. During **Mega Sale Week (December 1–7)**, Store Operations needs consistent answers about discounts, displays, stock, and issue handling. HR checks leave requests against the **November 28–December 7** restriction window and the applicable rules in the HR guide. The labs use these scenarios to teach two ways of building agents in Copilot Studio.

> [!NOTE]
> The Retail labs adapt **Microsoft Copilot Studio (Session 2)** from [Kristen Chan (`kristenchan/Agent-Retail`)](https://github.com/kristenchan/Agent-Retail), with the author's permission, at commit [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842). Exactly **12 Session 2 PDF/DOCX files** (four per language) are copied **byte-for-byte** into the shared Retail assets: `Employee-Leave-and-Benefits-Guide.pdf`, `Mega-Sale-Playbook.pdf`, `Store-Execution-Guide.docx`, and `Mega-Sale-FAQ.docx`. The CSV, XLSX, equipment policy PDF, and Skill ZIP supplied separately by this course are supplementary assets. Session 1 (Microsoft 365 Copilot Agent Builder) is not part of these labs.

## Choose a track

Start with a Microsoft Entra work or school account and a Power Platform training or developer environment where you can create agents and required assets. For the Standard track, use the **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) or an approved training solution. Download the files linked in the chosen lab.

| Track | Harness and authoring experience | Licensing and environment checks |
|---|---|---|
| Standard · M01–M04 | **Standard harness**, Copilot Studio **classic experience**. Choose **Open classic experience** if you start in the new experience. | Use a [Copilot Studio license or eligible trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). A trial supports building and testing in **Test**, not agent publishing. Check capacity, connections, and publishing permissions for the full exercises; the limited Teams plan does not include generative orchestration. |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**, new Copilot Studio experience. | Confirm tenant access to this harness and that the training environment has [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Building, testing, running workflows, and evaluating can consume credits before publishing. Ask the administrator to confirm capacity and feature availability. |

[Compare Copilot Studio harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) before choosing. The two tracks use different authoring experiences; use the harness specified by each lab.

## Labs and prerequisites

| Track / module | Retail lab | Additional prerequisites for the full exercise |
|---|---|---|
| Standard · M01 | [Mega Sale Info Agent](standard-01-create-agents/en/index.md) · [Languages](standard-01-create-agents/index.md) | Access to templates and public website knowledge; permission to publish to the **Demo website**. |
| Standard · M02 | [Ask HR Leave Pre-check](standard-02-manage-topics/en/index.md) · [Languages](standard-02-manage-topics/index.md) | HR policy PDF and permission to add file knowledge; a training mailbox and allowed Outlook connector for optional result email. |
| Standard · M03 | [Mega Sale Knowledge Agent](standard-03-manage-knowledge/en/index.md) · [Languages](standard-03-manage-knowledge/index.md) | **Environment Maker** and Dataverse access to import the catalog; public website access; Microsoft Entra ID and permission to publish to Microsoft Teams. |
| Standard · M04 | [Mega Sale Issue & Operations Agent](standard-04-workflow-tools/en/index.md) · [Languages](standard-04-workflow-tools/index.md) | Permission to build and publish agent flows; a training Teams channel or Outlook mailbox; OneDrive for Business and **Excel Online (Business)** for the tracker. |
| Copilot · Lab 01 | [Retail Benefits & Leave Assistant](copilot-01-policy-agent/en/index.md) · [Languages](copilot-01-policy-agent/index.md) | HR policy PDF and permission to add file and public website knowledge. |
| Copilot · Lab 02 | [Store Equipment & Display Advisor](copilot-02-knowledge-tools-skills/en/index.md) · [Languages](copilot-02-knowledge-tools-skills/index.md) | Training SharePoint site and list creation/read rights, permission to use **Get items**, and access to Skills. |
| Copilot · Lab 03 | [Mega Sale Action Alert Agent](copilot-03-workflow-automation/en/index.md) · [Languages](copilot-03-workflow-automation/index.md) | Permission to build and run a workflow; an approved Teams channel or Outlook mailbox for notifications. |
| Copilot · Lab 04 | [Retail Support Policy Agent + Escalation Specialist](copilot-04-evaluate-publish/en/index.md) · [Languages](copilot-04-evaluate-publish/index.md) | Permission to publish and connect agents, **Evaluate** access (including **Classification** and **Capability use** if available), and a training Teams channel for publication testing. |

## Training data and connector policy

> [!IMPORTANT]
> The company, people, policy examples, and records are fictional and for training only. Keep lab agents, connections, Dataverse tables, SharePoint lists, and OneDrive workbooks in the approved training environment or tenant and separate from production data. Use your own lab workbook and an approved training recipient or channel. Do not upload employee or customer records, reuse production credentials, or send messages to a real operations mailbox.

- If permissions, licensing, or a tenant data policy blocks a connector or feature, do not bypass the policy. Before sending, verify the destination and use only a connector and connection your administrator permits. With Outlook or Teams blocked, use the lab's permitted alternative or keep the summary in chat; don't claim it was sent. With OneDrive/Excel blocked, keep the report in chat and mark the tracker step as not run.
- When a connector, Dataverse, SharePoint list creation, or Skill upload is unavailable, follow the lab's approved fallback or skip and record the affected exercise. Use a manual Skill only where **Create from blank** is allowed. A fallback does not verify the blocked integration.
- If publishing is blocked, use the **Test** pane and record the channel check as not completed. If **Classification** or **Capability use** is unavailable, record it as not run; manual preview is useful for inspection but is not a substitute for either automated evaluation method.
