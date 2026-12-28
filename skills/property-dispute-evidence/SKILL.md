---
name: property-dispute-evidence
description: Comprehensive property-dispute evidence skill covering WeChat chat forensics, scanned PDF OCR (PaddleOCR), document pricing/financial anomaly detection, and legal document drafting for portrait/privacy/a
udit cases.
---

# Property Dispute Legal Evidence & Audit

## Overview

This skill codifies a repeatable workflow for turning WeChat chat-record exports AND property-issued documents (PDF报价单、合同、发票) into a defensible legal-evidence / audit package in Chinese property-management (物业) disputes. It covers three domains: (1) chat forensics (unauthorized photo spread, alternate accounts), (2) document OCR and pricing anomaly detection, and (3) financial flow tracking—plus legal document drafting and audit briefing.

Load `references/legal-basis.md` for statutory articles, `references/evidence-templates.md` for document templates.

## When to use

- The user supplies chat exports or property-side documents (PDF/DOCX/XLSX/images) and wants evidence analysis.
- The user mentions 物业 / 电梯维修 / 报价虚报 / 公共收益 / 发票 / 合同欺诈 / 采访照片 / 肖像权 / 隐私权 / 名誉权.
- The user asks for pricing cross-comparison, OCR on scanned documents, fund-tracking, or audit briefing generation.

## Workflow

### Step 1 — Intake and format check

Confirm the export format before parsing:

- **Readable directly**: HTML / JSON / TXT / CSV produced by third-party WeChat export tools. Proceed to Step 2.
- **Not readable**: WeChat's native "聊天记录迁移/备份" `.bak` is encrypted and cannot be parsed without the phone. Tell the user to re-export via a third-party tool, or to manually screenshot + notarize.

Ask the user for the folder path or have them place it in the project workspace. Do not scan personal directories (Desktop/Downloads/Documents) on your own—only read what the user explicitly hands over.

### Step 2 — Analyze the chat export

Run the extractor and review its output:

```bash
python3 scripts/analyze_wechat.py <path-to-folder-or-file> --out report.json
```

The script walks the path, parses each file, and emits a structured report of every message that contains an image/media reference, including sender, timestamp, group/file context, and message text. It also groups senders to help spot alternate accounts (小号) that repost identical content. If no files are found, parsing fails, or 0 messages are parsed, the script exits with a non-zero code and an explicit error on stderr — always investigate the export format; never treat 0 parsed messages as "no infringement evidence".

Review the report to locate: (a) every group/message where the target photo appears; (b) the publishing accounts; (c) repeated content across groups that suggests one operator using multiple accounts.

### Step 3 — Identify infringing posts and alternate accounts

For each image-bearing message, record:

- The exact group / chat name the message appeared in.
- The publisher's display name, avatar description, and any identifier shown.
- The publish timestamp.
- The surrounding text (especially any insulting or derogatory wording → 名誉权 angle).
- Whether the same image/text recurs under different accounts → candidate 小号.

Build a timeline: sort all infringing messages by time. This timeline is the backbone of both the police report and the indictment.

### Step 4 — Map violations to legal articles

Load `references/legal-basis.md` and map each finding to the correct article:

- Unconsented public photo → **肖像权** (民法典 1018 / 1019).
- Multi-group spread of personal info → **隐私权 / 个人信息** (民法典 1032 / 1034; 个人信息保护法).
- Insulting or defamatory captions → **名誉权** (民法典 1024).
- Public spreading of private info / retaliation against a whistleblower → **治安违法** (治安管理处罚法 42 条) — report to police.

### Step 5 — Build the evidence package

Evidence degrades; fix it early:

1. **Screenshot + screen-record** each infringing message showing group name, publisher, time, content.
2. **Notarize** (公证处证据保全) or use a **可信时间戳 / 区块链存证** service for the recordings—courts weight these far above bare screenshots.
3. Keep the **original TV report** as context proving the user was a whistleblower (supports "打击报复" characterization → heavier penalty under 治安管理处罚法 42).
4. Send a written **demand to delete + apologize** and preserve the read/delivered receipt as proof of the other side's knowledge and refusal.
5. Distinguish responsibilities: the user self-fixes civil-evidence; the **police** obtain investigative power (subpoena platform for account registration info / confirm 小号 identity) only after a 治安管理处罚法 42 report is accepted.

### Step 6 — Draft legal documents

Load `references/evidence-templates.md` and fill:

- **要求删除并赔礼道歉函** — sent to the property side; establishes "停止侵害" demand and bad-faith evidence.
- **报警陈述提纲** — for the 派出所, framed on 治安管理处罚法 42 (散布隐私 / 侮辱 / 打击报复举报人).
- **民事起诉状** —肖像权 / 隐私权 infringement, claiming 删除、赔礼道歉、消除影响、赔偿损失.

Always append the disclaimer that this is legal-information guidance, not formal legal advice, and recommend a licensed lawyer review before filing.

---

## Document Forensics & OCR (v2.0 addition)

When the user supplies scanned PDFs / images of 报价单, 合同, 发票, or other property documents:

### Step A — Try direct text extraction
```bash
pip install pdfplumber
python3 -c "
import pdfplumber
with pdfplumber.open('path.pdf') as pdf:
    for p in pdf.pages:
        t = p.extract_text()
        if t: print(t)
"
```
If text length < 20 chars per page, the PDF is image-based → use OCR.

### Step B — OCR with PaddleOCR (primary; measured 2026-12-24: near-perfect on Chinese scans, Tesseract garbles them)
```bash
pip install paddlepaddle paddleocr   # 国内源: -i https://pypi.tuna.tsinghua.edu.cn/simple
python3 << 'EOF'
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang="ch", use_doc_orientation_classify=False,
                use_doc_unwarping=False, use_textline_orientation=False)
for r in ocr.predict("path.pdf"):   # 首次运行自动下载模型(~80MB)
    print(r["rec_texts"])           # 逐行文本列表
EOF
```
- Supports PDF directly (no pdf2image pre-conversion needed); also accepts image files.
- For numbers/amounts cross-check, pair OCR text with pdfplumber table extraction when available.

### Step B-alt — Tesseract fallback (only when PaddleOCR unavailable)
```bash
pip install pytesseract pdf2image Pillow
python3 << 'EOF'
import pytesseract
from pdf2image import convert_from_path
images = convert_from_path('path.pdf', dpi=300)
for img in images:
    text = pytesseract.image_to_string(img, lang='chi_sim+eng')
    print(text)
EOF
```
- ⚠️ Known limitation (measured): Chinese recognition quality is poor — digits survive, CJK often garbled. Treat its output as unreliable for legal evidence; prefer PaddleOCR.

### Step C — Cross-document pricing audit (anomaly detection)

Compare multiple quotes by creating a pivot table:

| Field | Lift A | Lift B | Lift C |
|-------|--------|--------|--------|
| Date | 2024-12 | 2025-01 | 2025-06 |
| Single-rope replacement | ¥4,876 | ¥4,876 | ¥4,876 |
| Full rope+sheave | N/A | ¥37,728 | ¥26,559 |
| Tax (6%) | ¥276 | ¥276 | ¥276 |
| Legal clauses | ❌ | ✅ (F8 only) | ❌ |

**Anomaly patterns to flag:**
- **Template pricing**: identical amounts across different lifts with no technical justification
- **Placeholder artifacts**: "梯号: URL" or other unfilled template fields
- **Bait-and-switch legal coverage**: expensive option has full legal protection; cheap option doesn't
- **Unit price inversion**: more work (7 ropes) costs same as less work (6 ropes)
- **Orphan payments**: invoice amount (`[发票金额]`) matches no single quote

### Step D — Financial flow tracking
- Extract all monetary values from chat + documents (元/万元 patterns).
- Map: 发票 → 报价单 → 合同 → 聊天记录中的付款确认.
- Mark 'orphan' items: paid but no corresponding work order, or work ordered but no payment record.
- Check who the invoice is issued to: 物业 or 业委会 — this determines who actually paid.

## Resources (v2.0 additions)

### references/audit-template.md
Standard audit briefing and situation-report formats: issue summary → data tables → timeline → evidence index → action plan. Load when drafting audit briefings or department complaints.

### 批量 PDF OCR 的替代方案
暂不单独提供 `scripts/ocr_pdf.py`：按 Step A → Step B 逐份执行 PaddleOCR 预测并合并文本；需批量处理时遍历目录复用同一流程即可。

## 来源与许可
本技能为本地自建，无第三方许可限制；仅使用本地脚本与用户主动提供的材料，不向外部发送数据。

## Resources

### references/legal-basis.md
Exact statutory articles (民法典, 个人信息保护法, 治安管理处罚法, 刑法, 电子证据规则) with trigger conditions. Load when mapping facts to law.

### references/evidence-templates.md
Fill-in templates for the apology-demand letter, police report statement, and civil indictment. Load when drafting documents.

### scripts/analyze_wechat.py
Tolerant parser for WeChat HTML/JSON/TXT exports. Extracts image-bearing messages with sender/time/context and groups senders to surface alternate accounts. Tune the regex/class heuristics if the user's exporter uses a non-standard layout.
