---
layout: default
title: PL-7008 Automotive Manufacturing Hands-On Labs
lang: en
---

# PL-7008 Automotive Manufacturing Hands-On Labs

**English** \| [繁體中文](zh-tw/index.md) \| [简体中文](zh-cn/index.md)

[← Back to the PL-7008 lab hub](../index.md)

**Tailwind Traders Automotive Manufacturing BU** is a fictional vehicle and EV manufacturer with four plants and an HQ / Vehicle Engineering organization.

| Plant | Site and function |
|---|---|
| `TW-A1` | Taichung Body & Stamping |
| `TW-A2` | Changhua Final Assembly |
| `TW-A3` | Tainan Battery & Powertrain |
| `TH-A4` | Rayong EV Pack & Sub-assembly |

Pilot-line freeze and changeover run **March 12–14**, followed by **Model Launch Ramp Week, March 15–21**. The labs cover HR policy, launch-readiness knowledge, quality-stop intake, tooling and high-voltage (HV) safety, containment alerts, and escalation routing.

> [!NOTE]
> **Provenance (append-only):** All shared and lab-specific assets are deterministic, original PL-7008 Automotive assets created for these labs. All Tailwind Traders sites, programs, policies, inventories, contacts, and events are fictional. Linked public references are separate from the fictional assets and do not establish Tailwind Traders policy.

> [!IMPORTANT]
> Use only an approved training environment. Do not upload real customer, employee, vehicle, supplier, production, or safety data. These labs do not authorize production, product release, restart, rework, shipment, energized work, or a safety disposition. Follow the actual site's approved quality and safety processes, including IATF 16949 controls, torque traceability, and lockout/tagout (LOTO).

## Choose a track

Use a Microsoft Entra work or school account and a Power Platform training or developer environment with maker permissions. Use the **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) or a trainer-approved solution.

| Track | Authoring experience | Licensing and environment checks |
|---|---|---|
| Standard · M01–M04 | **Standard harness**, Copilot Studio **classic experience**. Choose **Open classic experience** if the new experience opens first. | Use an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). A trial supports authoring and **Test**, not publishing. Check Dataverse, connector, and channel permissions separately. |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**, new Copilot Studio experience. | Confirm harness access, a Dataverse environment, and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Building, running workflows, testing, and evaluating can consume credits before publication. |

[Compare Copilot Studio harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview). Use the harness named in each lab; the authoring interfaces and capabilities are not interchangeable.

## Labs and prerequisites

| Track / module | Automotive Manufacturing lab | Additional prerequisites |
|---|---|---|
| Standard · M01 | [EV Plant Info Agent](standard-01-create-agents/en/index.md) · [Languages](standard-01-create-agents/index.md) | Public website knowledge and **Demo website** publishing permission |
| Standard · M02 | [Ask HR — EV Plant Leave Pre-check](standard-02-manage-topics/en/index.md) · [Languages](standard-02-manage-topics/index.md) | Shared HR PDF, custom entities and topics, optional approved Outlook connection |
| Standard · M03 | [EV Launch Knowledge Agent](standard-03-manage-knowledge/en/index.md) · [Languages](standard-03-manage-knowledge/index.md) | Dataverse search, table creation and row read access, Microsoft authentication, Teams |
| Standard · M04 | [Andon & Quality Escalation Agent](standard-04-workflow-tools/en/index.md) · [Languages](standard-04-workflow-tools/index.md) | Agent flows, approved Teams/Outlook destination, OneDrive for Business and Excel Online (Business) |
| Copilot · Lab 01 | [EV Plant Benefits & Leave Assistant](copilot-01-policy-agent/en/index.md) · [Languages](copilot-01-policy-agent/index.md) | Shared HR PDF and public labor reference |
| Copilot · Lab 02 | [Assembly Tooling & HV Safety Advisor](copilot-02-knowledge-tools-skills/en/index.md) · [Languages](copilot-02-knowledge-tools-skills/index.md) | Training SharePoint site and list rights, **Get items**, Skill upload or creation |
| Copilot · Lab 03 | [Launch Gate Containment Alert Agent](copilot-03-workflow-automation/en/index.md) · [Languages](copilot-03-workflow-automation/index.md) | Workflow permission and one exact approved Outlook mailbox or Teams channel |
| Copilot · Lab 04 | [Plant Quality Policy Agent + IATF Escalation Specialist](copilot-04-evaluate-publish/en/index.md) · [Languages](copilot-04-evaluate-publish/index.md) | Publish and connect agents, **Evaluate** methods, Teams + Microsoft 365 channel access |

## Data, safety, and connector rules

- Keep all files, agents, connections, Dataverse tables, SharePoint lists, and workflows in the training environment. Do not paste VINs, work instructions, drawings, credentials, or real incident details into chat, evaluations, or screenshots.
- An agent may summarize a supplied source, record a training report, or identify a fictional escalation contact. It cannot certify compliance, lift containment, bypass LOTO, verify torque records, or grant production or safety approval.
- Fix and verify each approved mailbox, site, list, workbook, Team/channel, and installation target before running an action. Do not bypass blocked connectors or publication policies; follow the lab fallback and record the integration as **not run**.
- After editing, **Save** or **Publish** as directed and start a fresh **Test** or **Preview** conversation. Record published-channel evidence separately. Clean up only the exact lab resources you created.
