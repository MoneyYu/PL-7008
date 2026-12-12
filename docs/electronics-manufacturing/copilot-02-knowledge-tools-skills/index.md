---
layout: default
title: Copilot 02 - FATP Fixture Knowledge, Tool, and Skill
lang: en
---

# Copilot 02 - FATP Fixture Knowledge, Tool, and Skill

**Microsoft Copilot harness · new experience**

Continue **FATP Operations Assistant** with a 1,500-row Dataverse fixture inventory, a `Get plant fixture inventory` connector tool, Peak Ramp knowledge, and the packaged Skill.

- English: [Open the full lab](en/index.md) · [Electronics Manufacturing Labs](../index.md)
- 繁體中文：[開啟完整 Lab](zh-tw/index.md) · [電子製造業實作 Lab](../zh-tw/index.md)
- 简体中文：[打开完整实验](zh-cn/index.md) · [电子制造业动手实验](../zh-cn/index.md)

The lab accepts exactly **1,500** rows across 60 fixture test stations × 25 rows. The `Get plant fixture inventory` tool uses the Microsoft Dataverse connector action **List rows from selected environment** with **Row count `50`**, the approved **Environment**, only the copied Logical Names required for the exact OData filter and ascending EquipmentID sort, and no optional `Select columns` input. It starts with a fixed **Custom value** filter for one slice, then moves to **Fill with AI** for the second slice and the missing-code 0-call check.

## Packaged Skill source

```markdown
---
name: fixture-recommendation
description: "Recommend approved fixture or ESD equipment from the exact plant fixture-test-station inventory slice."
---

# Fixture recommendation

Required inputs: PlantCode, fixture test station LineCode, equipment need, product/board revision, safety, quality, and accessibility requirements. If PlantCode or fixture test station LineCode is missing, ask and do not call the inventory tool. Never treat a catalog PlantLineCode as a fixture test station code.

1. Read `Fixture-and-ESD-Policy.pdf` first. Confirm EquipmentType, released setup, product/board revision, ESD, safety, and accessibility requirements.
2. Call `Get plant fixture inventory` only after obtaining both exact identifiers. Filter by the copied `<prefix>_plantcode` and `<prefix>_linecode` logical names, sort by `<prefix>_equipmentid asc`, and retain only `UnitsAvailable > 0`.
3. Apply QualityApprovalRequired and SafetyApprovalRequired. A pending flag remains a condition; it is never treated as approval.
4. Recommend only a policy-supported positive-stock row. Cite EquipmentID and the policy section, and state the product, station, and approval fit.
5. Never substitute another plant/station or promise availability. If no eligible row exists, explain the result and route active quality or ESD conditions to the named specialist contact.
```
