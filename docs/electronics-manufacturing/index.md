---
layout: default
title: PL-7008 Electronics Manufacturing Hands-On Labs
lang: en
---

# PL-7008 Electronics Manufacturing Hands-On Labs

**English** \| [繁體中文](zh-tw/index.md) \| [简体中文](zh-cn/index.md)

[← Back to the PL-7008 lab hub](../index.md)

**Tailwind Traders Electronics Manufacturing BU** is a fictional EMS-ODM serving AI server, 5G and networking, industrial power, automotive electronics, and edge/IoT programs. The business has four Final Assembly and Test (FATP) plants—`TW-N1` Taoyuan, `TW-C2` Hsinchu, `TW-S3` Kaohsiung, and `MY-P4` Penang—plus HQ/R&D.

Every October, line changeover and production freeze run **12–14 October**, followed by **Peak Shipment Week, 15–21 October**. These labs use that controlled period to practice grounded HR answers, line knowledge, incident intake, fixture and ESD advice, shift-handoff alerts, and quality escalation.

> [!NOTE]
> **Provenance (append-only):** the shared and lab-specific assets used by this BU are deterministic, original PL-7008 Electronics assets generated only for these training labs. All company, plant, product, people, policy, contact, inventory, and incident data are fictional.

> [!IMPORTANT]
> This is training-only content. Keep all agents, files, connections, Dataverse tables, SharePoint lists, workflows, and trackers in an approved training environment. Do not upload real customer, employee, production, safety, quality, or supplier data. Do not use these labs to authorize release, stop shipment, bypass IATF/EMS controls, or make a safety decision.

## Choose a track

Use a Microsoft Entra work or school account and a Power Platform training or developer environment where you can create agents and the lab-specific assets. The Standard track uses the **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) or another approved training solution.

| Track | Harness and authoring experience | Licensing and environment checks |
|---|---|---|
| Standard · M01–M04 | **Standard harness**, Copilot Studio **classic experience**. Select **Open classic experience** if the new experience opens first. | A [Copilot Studio license or eligible trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) is required. A trial supports **Test** but not publishing. Confirm capacity, Dataverse, connector, and channel permissions. |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**, new Copilot Studio experience. | Confirm access to the harness and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Build, Preview, workflow, and evaluation runs can consume credits before publication. |

The tracks use different authoring experiences; use the harness named in each lab. [Compare Copilot Studio harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview).

## Labs and prerequisites

| Track / module | Electronics Manufacturing lab | Additional prerequisites for the complete exercise |
|---|---|---|
| Standard · M01 | [FATP Ops Info Agent](standard-01-create-agents/en/index.md) · [Languages](standard-01-create-agents/index.md) | Template and public website access; permission to publish and test on **Demo website** |
| Standard · M02 | [Ask HR — Plant Leave Pre-check](standard-02-manage-topics/en/index.md) · [Languages](standard-02-manage-topics/index.md) | Shared HR PDF; file knowledge; optional approved Outlook mailbox and connection |
| Standard · M03 | [Peak Ramp Knowledge Agent](standard-03-manage-knowledge/en/index.md) · [Languages](standard-03-manage-knowledge/index.md) | Environment Maker, Dataverse search, readable Dataverse rows, Microsoft authentication, and Teams publication |
| Standard · M04 | [Factory Incident & Escalation Agent](standard-04-workflow-tools/en/index.md) · [Languages](standard-04-workflow-tools/index.md) | Agent flows, approved Teams/Outlook destination, OneDrive for Business, and Excel Online (Business) |
| Copilot · Lab 01 | [FATP Benefits & Leave Assistant](copilot-01-policy-agent/en/index.md) · [Languages](copilot-01-policy-agent/index.md) | Shared HR PDF and one approved public labor reference |
| Copilot · Lab 02 | [Test Fixture & ESD Advisor](copilot-02-knowledge-tools-skills/en/index.md) · [Languages](copilot-02-knowledge-tools-skills/index.md) | Training SharePoint site, list rights, **Get items**, and Skill upload access |
| Copilot · Lab 03 | [Peak Ramp Shift Handoff Alert Agent](copilot-03-workflow-automation/en/index.md) · [Languages](copilot-03-workflow-automation/index.md) | Workflow permission and an exact approved training recipient or channel |
| Copilot · Lab 04 | [Manufacturing Ops Policy Agent + Quality Escalation Specialist](copilot-04-evaluate-publish/en/index.md) · [Languages](copilot-04-evaluate-publish/index.md) | Publish/connect agents; **Evaluate** methods; Teams + Microsoft 365 channel permission |

## Data, safety, and connector policy

- FATP line decisions remain subject to the plant's approved process-control, quality, EHS, and ESD procedures. A lab agent may summarize training material; it must not release product, stop or restart a line, reserve equipment, promise shipment, or replace a manager, quality, or safety approval.
- Keep customer names, drawings, firmware, credentials, device identifiers, and production records out of chat, test datasets, and screenshots. Use only the supplied fictional SKUs and plant codes.
- If a connector or feature is blocked, do not bypass the policy. Use the lab's explicit fallback and record the integration as **not run**. A fallback verifies the conversational path only, not the blocked connector or channel.
- Never infer a recipient or destination. Verify every mailbox, SharePoint site, OneDrive workbook, Teams channel, connected agent, and app-install target before an action.
- Start a fresh **Test** or **Preview** conversation after every Save or Publish. Record published-channel evidence separately from authoring-time tests.
