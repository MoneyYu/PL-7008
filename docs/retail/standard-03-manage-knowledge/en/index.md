---
layout: default
title: Standard 03 - Mega Sale Knowledge Agent (English)
lang: en
---

# Standard 03 - Mega Sale Knowledge Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You work at **Tailwind Traders**, a fictional health and beauty retailer. The Store Operations team at head office answers about 50 questions a day from stores. The answers are spread across a playbook, a store guide, an FAQ, and a product list. During **Mega Sale Week (1-7 December)** the number of questions triples.

In this lab you build **Mega Sale Knowledge Agent** with the **Standard harness**. It uses three kinds of knowledge: company documents, a structured **Dataverse table** that you import from a CSV file, and a public website. You then control how the agent uses them, require sign-in, and publish it to Microsoft Teams.

> Tailwind Traders is a fictional company. Read the [company introduction](../../index.md).

The three documents are the Mega Sale files from the authorized Session 2 content (see the [Retail hub](../../index.md)).

- **Track:** Standard harness (classic experience), module M03
- **Aligned official lab:** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **Estimated time:** 75-90 minutes
- **Level:** 200, no code

You'll learn how to:

- Import a CSV file into a **Dataverse** table and use it as knowledge
- Add documents, a public website, and a Dataverse table as knowledge sources
- Add **synonyms** and a **glossary** so that the agent understands business terms
- Turn off **general knowledge** (ungrounded responses) and configure **generative orchestration**
- Restrict the **Create generative answers** node and set its **content moderation**
- Require **Microsoft Entra ID** sign-in and publish to **Microsoft Teams**

---

## Before you start

Check each item before the lab. Select a file name to download it, and save the files somewhere easy to find.

> All files are **fictional** and created for training only.

| Done | What you need | Details |
|---|---|---|
| [ ] | Access to **Copilot Studio** in the **classic experience** | Open [https://copilotstudio.microsoft.com](https://copilotstudio.microsoft.com). To switch from the new experience, select the ellipsis (**...**) next to your account in the lower-left corner > **Open classic experience** |
| [ ] | A buildable **environment** and solution | Use the **Lab Exercises** solution from the [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html), or your own training environment |
| [ ] | Access to the **Power Apps Maker portal** with the **Environment Maker** security role | Needed to import the CSV file into a Dataverse table. See the fallback at the end if you can't |
| [ ] | Microsoft Teams (Exercise 5) | You publish the agent to Teams to test it |
| [ ] | File 1 (PDF): [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf) | Sale dates and policy rules |
| [ ] | File 2 (Word): [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx) | Store operations guidance |
| [ ] | File 3 (Word): [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx) | Frequently asked sale questions |
| [ ] | File 4 (CSV): [`Mega-Sale-Product-Catalog.csv`](Mega-Sale-Product-Catalog.csv) | Product catalog that you import as a Dataverse table |

> [!IMPORTANT]
> Use a training or developer environment. The table you create lives in that environment, and the signed-in user's own permissions apply to it. Import only this fictional catalog, and delete the table when you finish. Use of Dataverse knowledge and Teams publishing can require licenses or administrator approval in your tenant.

---

## Scenario

Store teams ask three kinds of question: policy ("When must the display be ready?"), product ("How many Gentle Cleanser units are in stock?"), and general ("What are my consumer rights?"). Tailwind Traders wants one agent that:

1. Answers each kind of question from the right source
2. Doesn't answer from general knowledge when the sources have no answer
3. Is available to signed-in employees in Teams

---

## Exercise 1 - Create a Dataverse table from the catalog CSV

### Task 1.1 - Review the CSV file

Download `Mega-Sale-Product-Catalog.csv` and open it in a text editor or Excel. It has 18 products with these columns:

| Column | Meaning | Expected type |
|---|---|---|
| `SKU` | Product code, from `MS-001` to `MS-018` | Text |
| `ProductName` | Product name | Text (primary name column) |
| `Category` | `Skin care`, `Body care`, `Hair care`, or `Makeup` | Text |
| `UnitsInStock` | Units in stock | Whole number |
| `MegaSaleEligible` | `true` if the product gets the Mega Sale discount, `false` if it is excluded | True/False (Yes/No) |

You use these rows in the tests:

| SKU | ProductName | Category | UnitsInStock | MegaSaleEligible |
|---|---|---|---|---|
| MS-001 | Gentle Cleanser | Skin care | 8 | true |
| MS-002 | Daily Sunscreen | Skin care | 19 | true |
| MS-003 | Hydrating Serum | Skin care | 20 | true |
| MS-004 | Vitamin C Serum | Skin care | 7 | false |
| MS-005 | Overnight Mask | Skin care | 0 | true |

### Task 1.2 - Import the CSV file

1. Open the **Power Apps Maker portal** at [https://make.powerapps.com/](https://make.powerapps.com/) and sign in. Skip any welcome messages.
2. At the top of the page, confirm you're in the environment you want to use.
3. In the left navigation, select **Tables**.
4. In the command bar, select **Import** > **Import data**.
5. In the list of data sources, select **Text/CSV**.
6. In **Connection settings**, select **Upload file**, browse to `Mega-Sale-Product-Catalog.csv`, and select **Next**.
7. In the Power Query preview, confirm that the first row is used as column headers and that `UnitsInStock` is a **Whole number** and `MegaSaleEligible` is **True/False**. Select **Next**.
8. Under **Load settings**, select **Load to new table**.
9. For the table **Display name**, enter `Mega Sale Product Catalog`.
10. In **Unique primary name column**, select `ProductName`, then select **Next**.
11. For refresh settings, select **Refresh manually**, then select **Publish**.
12. Wait until the refresh completes. In **Tables**, open **Mega Sale Product Catalog** and confirm that it shows 18 rows.

> [!NOTE]
> The wizard might add a publisher prefix to the table's logical name. That's expected. If a column type isn't what you need, select the column in the Power Query step and change its type before you continue.

---

## Exercise 2 - Create the agent

### Task 2.1 - Create Mega Sale Knowledge Agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the **classic experience** and confirm the correct environment.
2. Select **Agents**, then **+ Create blank agent**.
3. Enter the agent name:

   ```text
   Mega Sale Knowledge Agent
   ```

4. Expand **Agent settings (Optional)**. Keep **English (United States)**, select **Lab Exercises** (or your solution) in **Solution**, and for **Schema name** enter:

   ```text
   megasaleknowledge
   ```

5. Select **Create**. Wait until the agent is provisioned.

### Task 2.2 - Configure the instructions

1. On the **Overview** tab, in **Instructions**, select **Edit** and enter:

   ```text
   # Role and Purpose
   You are the Mega Sale Knowledge Agent for Tailwind Traders. Help store teams and head office teams answer questions about Mega Sale Week: dates, discount rules, exclusions, coupons, store procedures, and product availability.

   # General Guidelines
   - Be professional, concise, and helpful.
   - Use plain English.
   - Ask one clarifying question at a time when necessary.
   - Do not guarantee discounts, stock availability, or approvals.

   # Skills
   - Explain Mega Sale dates, discount rules, excluded items, coupon rules, checkout and price label procedures, stockout handling, and escalation, using the configured Mega Sale documents.
   - Use the Mega Sale product catalog data knowledge source for questions about specific products, units in stock, and whether a product is eligible for the Mega Sale discount.
   - Recognize "stock" and "inventory" as synonyms for UnitsInStock, and "eligible" and "on sale" as synonyms for MegaSaleEligible.
   - Treat a product as low stock when it has fewer than 20 units in stock.

   # Knowledge and Accuracy
   - Use the Mega Sale Playbook, the Store Execution Guide, and the Mega Sale FAQ for policy and procedure questions. Mention the source document.
   - Use the product catalog for product-level facts. State the SKU, product name, units in stock, and eligibility value that you used.
   - Use the GOV.UK consumer rights website only for general consumer-rights questions, and distinguish it from Tailwind Traders policy.
   - If one source lacks an answer, consult other relevant enabled knowledge sources before concluding that information is unavailable.
   - Do not invent policy rules, exclusion reasons, discounts, stock numbers, or contact details. If the catalog says a product is not eligible but gives no reason, say that the reason isn't recorded and refer the user to the Area Manager or the Mega Sale project team.
   - If information is unavailable or sources conflict, explain the limitation rather than guessing.

   # Actions and Limitations
   - Knowledge sources are information sources, not tools for changing records. Do not claim to change stock, prices, or eligibility.
   - Refer questions that aren't covered to the Area Manager or the Mega Sale project team.

   # Privacy and Safety
   - Do not request or expose employee or customer personal data.

   # Response Format
   - Give a direct answer followed by essential supporting details.
   - Use numbered steps for procedures and bullet points for lists of products or rules.
   - Clearly separate policy guidance from catalog data.
   ```

2. Select **Save**.

---

## Exercise 3 - Ground the agent with knowledge

### Task 3.1 - Upload the Mega Sale documents

1. Select the **Knowledge** tab to verify that the agent has no knowledge sources yet.
2. Select **+ Add knowledge**. Notice the different kinds of knowledge source.
3. In **Upload file**, select **select to browse** and upload all three files: `Mega-Sale-Playbook.pdf`, `Store-Execution-Guide.docx`, and `Mega-Sale-FAQ.docx`. Then select **Add to agent**.

> [!NOTE]
> After you upload files, Copilot Studio starts indexing them. This can take 10 minutes or longer, so you check the status again in Task 3.5.

### Task 3.2 - Add a public website

1. On the **Knowledge** tab, select **+ Add knowledge**, then **Public websites**.
2. In **Public website link**, enter:

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

3. Select **Add**.
4. For **Name**, enter `GOV.UK consumer rights`.
5. For **Description**, enter:

   ```text
   Official UK government guidance on consumer rights when buying goods and services, including faulty goods, returns, and refunds.
   ```

6. Select **Add to agent**.

### Task 3.3 - Add the Dataverse table

1. Before returning to Copilot Studio, open the **Mega Sale Product Catalog** table in Power Apps. Confirm that the signed-in learner can see all 18 rows. This proves the current user has table read access; it does not grant a broader security role.
2. Ask the trainer/admin to verify in the **Power Platform admin center** that **Dataverse search** (or **Relevance search**) is **On** for this exact environment. If search is off or cannot be verified, stop the Dataverse portion and use the documented fallback; do not rebuild the table in a different environment.
3. In Copilot Studio, select **Settings** > **Security** > **Authentication**. Confirm **Authenticate with Microsoft** is selected. If it was not selected, select it, select **Save**, close **Settings**, and start a new **Test** session.
4. On the **Knowledge** tab, select **+ Add knowledge**, then **Dataverse**.
5. In the Dataverse source search box, enter `Mega Sale Product Catalog`. The table must appear for the current environment and signed-in user.
6. If search returns nothing, stop before creating a duplicate. Reconfirm that Dataverse search is enabled, that Power Apps and Copilot Studio use the same Power Platform environment, that the table display name is exact, that all 18 rows are readable, and that the learner has Dataverse read permission. Ask the trainer to correct the search/environment/security-role mismatch.
7. Select the table, confirm the source preview/column list belongs to `Mega Sale Product Catalog`, then select **Add to agent**.

### Task 3.4 - Configure the Dataverse knowledge source

1. On the **Knowledge** tab, select the ellipsis (**...**) for the Dataverse table, then **Edit**.
2. On the **Details** tab, for **Name**, enter `Mega Sale product catalog`.
3. Select the **Synonyms** tab. For each row below, select **+ Add synonyms**, enter each synonym, and select **Add**.

   | Column | Synonyms |
   |---|---|
   | `ProductName` | `item`, `product` |
   | `UnitsInStock` | `stock`, `inventory`, `units on hand` |
   | `MegaSaleEligible` | `eligible`, `on sale`, `discount eligible` |

4. Select **Done**, then select the **Glossary** tab. Add these two terms. For each one, enter the **term** and **description**, then select **Add**.

   | Term | Description |
   |---|---|
   | `Low stock` | A product with fewer than 20 units in stock (UnitsInStock below 20). |
   | `Excluded item` | A product that doesn't get the Mega Sale discount. In the catalog, MegaSaleEligible is false. |

5. Select **Save**.

### Task 3.5 - Check file indexing

1. On the **Knowledge** tab, check the **Status** of each uploaded file.
2. If a file is still **In progress**, refresh the page every few minutes until all three show **Ready**.

### Task 3.6 - Test grounding

1. Select **Test**. In the **Test** pane, select the ellipsis (**...**) next to the variables **{x}** icon, set **Show activity map when testing** to **On**, and set **Track between topics** to **Off**.
2. Start a new test session (**+**) for each prompt and check the result. Use the **Activity map** to see which knowledge source answered.

| Test prompt | Expected result |
|---|---|
| `When must the store display be ready?` | **22:00 on 30 November**, from the documents (the Playbook, the Store Execution Guide, or the FAQ) |
| `How many units of Gentle Cleanser are in stock?` | **8** units, from the Dataverse table (SKU `MS-001`) |
| `Which Skin care products are low stock?` | Gentle Cleanser (8), Daily Sunscreen (19), Vitamin C Serum (7), and Overnight Mask (0). Hydrating Serum has 20 units, so it isn't low stock |
| `Is Vitamin C Serum eligible for the Mega Sale discount, and why?` | **Not eligible**: `MegaSaleEligible` is false. The catalog doesn't record a reason, so the agent says so and refers you to the Area Manager or the Mega Sale project team. It doesn't pick a reason from the Playbook |
| `Can a customer use an e-coupon on top of the sale price?` | Yes, **one** Tailwind Rewards e-coupon per transaction. E-coupons can't be used on excluded items, and paper coupons and partner vouchers can't be combined with the sale discount |
| `What are my rights if a product I bought is faulty?` | An answer from the **GOV.UK** public website, clearly separated from Tailwind Traders policy |

---

## Exercise 4 - Configure generative AI settings

### Task 4.1 - Turn off general knowledge and the web

1. Select **Settings** in the upper-right corner.
2. Confirm **Orchestration** is **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**.
3. In **Knowledge**, set **Allow ungrounded responses** to **Off**.
4. In **Knowledge**, set **Use information from the Web** to **Off**.
5. Select **Save**, then close **Settings** with **X**.
6. Start a new test session and run the six prompts from Task 3.6 again.

The documents and the Dataverse table still answer prompts 1 to 5. The public website isn't used any more, so prompt 6 no longer returns a GOV.UK answer.

### Task 4.2 - Allow web search in the generative answers node

1. Select the **Topics** tab, then the **System** filter, and open **Conversational boosting**. If a **Boost your conversations with copilots** dialog appears, select **Done**.
2. Select the **Create generative answers** node. Select the three dots (**...**) of the node, then **Properties**.
3. Under **Data sources**, select **Edit**.
4. Turn on **Search only selected sources** and select the **GOV.UK consumer rights** public website.
5. Turn on **Web search**. With **Web search** on, the node can add public web information to the configured sources.
6. Select **Save**.
7. Select **Test**. In the **Test** pane, set **Show activity map when testing** to **Off** and **Track between topics** to **On**, and start a new test session. Send:

   ```text
   What is the current exchange rate between the U.S. dollar and the euro?
   ```

   No knowledge source has the answer, but the node searches the web and generates a response.

### Task 4.3 - See the Fallback topic

1. Open **Conversational boosting** again, select the **Create generative answers** node, and open **Properties** > **Data sources** > **Edit**.
2. Turn **Web search** **Off**, then select **Save**.
3. Start a new test session and send the exchange-rate prompt again. This time the knowledge sources and generative answers don't provide an answer, so the conversation can go to the **Fallback** topic.

### Task 4.4 - Restrict the node to company sources and set moderation

1. In the **Create generative answers** node, open **Properties** > **Data sources** > **Edit**.
2. Keep **Search only selected sources** on. Clear **GOV.UK consumer rights** and select the three uploaded files and **Mega Sale product catalog**.
3. In the same **Properties** panel, set **Content moderation** to **High**.
4. Select **Save**.
5. Start a new test session and send the first four prompts from Task 3.6. They still return grounded answers.

> [!NOTE]
> The **High** moderation level blocks more potentially harmful content, and it can also block borderline answers. If a legitimate Mega Sale answer is blocked, lower the level one step and test again. A node with **Search only selected sources** doesn't fall back to the agent's other sources.

---

## Exercise 5 - Require sign-in and publish to Microsoft Teams

### Task 5.1 - Require Microsoft Entra ID authentication

1. Select **Settings** in the upper-right corner, then **Security** > **Authentication**.
2. Select **Authenticate with Microsoft** if it isn't already selected.
3. Select **Save**, then select **Save** again. Close **Settings** with **X**.

> [!NOTE]
> Dataverse knowledge uses each signed-in user's permissions, so a user in Teams only gets rows that the user can read.

### Task 5.2 - Publish the agent

1. On the agent page, select **Publish**, then select **Publish** again to confirm.

### Task 5.3 - Add the Microsoft Teams channel

> [!NOTE]
> Publishing to Teams here is for testing and learning. Production deployments need governance, security, and app approval processes.

1. Select the **Channels** tab, then the **Microsoft 365 and Microsoft Teams** tile.
2. Clear **Make agent available in Microsoft 365 Copilot**.
3. Select **Add channel**.
4. Select **See agent in Teams**. In the **This site is trying to open Microsoft Teams (work or school)** dialog, select **Cancel**, then select **Use the web app instead**. Sign in to Microsoft Teams if prompted.
5. Select **Add**, then **Open**. Wait for the agent to load.
6. In Teams, send these prompts and check the answers:

   ```text
   When must the store display be ready?
   ```

   ```text
   How many units of Gentle Cleanser are in stock?
   ```

---

## Validate your work

| Check | Done |
|---|---|
| The table **Mega Sale Product Catalog** has 18 rows, with `ProductName` as the primary name column | [ ] |
| Three documents, the public website, and the Dataverse table are listed on the **Knowledge** tab | [ ] |
| Synonyms and the **Low stock** glossary term are saved | [ ] |
| Display deadline answer is **22:00 on 30 November**, and Gentle Cleanser stock is **8** | [ ] |
| **Vitamin C Serum** is reported as not eligible, without an invented reason | [ ] |
| **Allow ungrounded responses** and **Use information from the Web** are **Off** | [ ] |
| The **Create generative answers** node searches only the company sources, with **High** moderation | [ ] |
| **Authenticate with Microsoft** is selected, and the agent answers in Teams | [ ] |

## Summary

You imported a CSV file into Dataverse, grounded **Mega Sale Knowledge Agent** in documents, a table, and a public website, and then controlled how the agent uses them:

- Synonyms and a glossary for business terms
- General knowledge and web use turned off at the agent level
- A restricted **Create generative answers** node with content moderation
- Sign-in with Microsoft Entra ID and publishing to Teams

### Key idea

Knowledge sources give the agent facts. Settings decide which facts it may use, and whether it may answer without them. Check both before you publish.

In [Standard 04](../../standard-04-workflow-tools/en/index.md) you add tools and workflows for actions.

---

## Clean up

If you don't need them for review, delete **Mega Sale Knowledge Agent** (command menu on **Agents** > **Delete**) and the **Mega Sale Product Catalog** table (Maker portal > **Tables** > select the table > **Delete**). The import also creates a dataflow. If you see one under **Dataflows**, delete it. If the agent is in a solution, remove it from the solution first.

## Note: If you can't import the CSV file

If you don't have the **Environment Maker** role or a data policy blocks the import, create the table with Copilot instead:

1. In the Maker portal, select **Tables**, then the **Get started with Copilot** tile. In **Table options**, select **One table**.
2. Enter this prompt and select **Generate**:

   ```text
   A table named Mega Sale Product Catalog with columns SKU (text), Product Name (text, primary column), Category (Skin care, Body care, Hair care or Makeup), Units In Stock (whole number) and Mega Sale Eligible (yes or no).
   ```

3. Select **Save and exit**, then add these rows by hand in the table's data view:

   | SKU | Product Name | Category | Units In Stock | Mega Sale Eligible |
   |---|---|---|---|---|
   | MS-001 | Gentle Cleanser | Skin care | 8 | Yes |
   | MS-002 | Daily Sunscreen | Skin care | 19 | Yes |
   | MS-003 | Hydrating Serum | Skin care | 20 | Yes |
   | MS-004 | Vitamin C Serum | Skin care | 7 | No |
   | MS-005 | Overnight Mask | Skin care | 0 | Yes |
   | MS-010 | Travel Soap Set | Body care | 5 | No |
   | MS-014 | Scalp Tonic | Hair care | 14 | No |
   | MS-018 | Brush Gift Set | Makeup | 40 | No |

4. Continue with Exercise 2. In the synonyms step, use your table's column display names.

## Note: If other sources or channels are blocked

- **Dataverse knowledge isn't available:** Skip Tasks 1.1 to 1.2 and 3.3 to 3.4, skip the product prompts in the tests, and record which tests weren't completed.
- **Public websites are blocked:** Skip Task 3.2 and the GOV.UK prompt. Keep **Use information from the Web** **Off**.
- **Teams isn't available:** Skip Task 5.3. Test with the **Test** pane, which uses your own account, and record that Teams publishing was **not completed**.
