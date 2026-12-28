# 物业维权审计专家团 — Property Dispute Audit & Evidence Team

## 类型

Team 型（多角色协作团队），八人架构。

## 版本

v2.0.0 — 从「肖像权侵权取证」升级为「物业全面审计+维权」

## 功能

端到端物业维权审计服务，从当事人问询到最终文书输出：

| 阶段 | 内容 | 负责人 |
|------|------|--------|
| Phase 0 | 当事人前置问询（先问清事实，不猜） | 翟策之 |
| Phase 1 | 多路并行取证（法律+取证+工程+财务） | 四路并行 |
| Phase 2 | 交叉异常检测 + 独立质量复核 | 严复校 |
| Phase 3 | 当事人二次核实（争议事项确认） | 翟策之 |
| Phase 4 | 证据档案完整性检查 | 案可追 |
| Phase 5 | 文书起草（法律文书+审计简报） | 文述清 |
| Phase 6 | 主理人汇编 → 最终输出 | 翟策之 |

## 团队成员

| ID | 名字 | 角色 | 职责 |
|----|------|------|------|
| property-dispute-team-team-lead | 翟策之 | 维权策略总监 | 编排调度、策略定调、汇总报告 |
| legal-advisor | 陆明理 | 法律顾问 | 侵权定性 + 物业违规定性 + 法条引用 |
| digital-forensics | 纪录真 | 电子取证专家 | 微信聊天取证 + PDF/OCR/图片取证 |
| document-drafter | 文述清 | 文书起草专家 | 法律文书 + 审计简报起草 |
| geng-suan-zhi | 庚算之 | 工程审计师 | 量/价/费逐项核对 |
| qian-ming-cha | 钱明察 | 财务审计师 | 资金/发票/公共收益审计 |
| yan-fu-xiao | 严复校 | 质量复核师 | 独立三级审核 + 争议事项清单 |
| an-ke-zhui | 案可追 | 档案管理师 | 证据台账 + 完整性管理 |

## 典型使用场景

- **场景1：全面审计** — "全面审计物业的电梯维修记录，找出报价虚报和资金异常"
- **场景2：微信取证** — "分析微信聊天记录，找出物业散布照片的证据和小号"
- **场景3：法律定性** — "物业的行为侵犯了哪些权利，违反了哪些规定？"
- **场景4：文书生成** — "生成审计简报和法律文书"
- **场景5：单项工程审计** — "核对1栋3号担架梯的维修报价单有没有虚报"

## 依赖技能

- `property-dispute-evidence`（位于 `~/.workbuddy/skills/property-dispute-evidence/`）
  - `scripts/analyze_wechat.py` — 微信聊天解析
  - `references/evidence-templates.md` — 法律文书模板

## 安装与前置条件

- 专家包位于 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/property-dispute-team/`，缓存版本须与源版本内容一致（当前 v2.0.1）。
- 依赖技能须存在于 `~/.workbuddy/skills/property-dispute-evidence/`；Python 包清单见 `plugin.json` 的 `dependencies.pythonPackages`（国内可用清华源安装）。
- PaddleOCR 首次运行自动下载约 80MB 中文模型，需联网一次；离线环境按依赖技能 Step B-alt 降级到 Tesseract，并标注中文识别不可靠。
- 外部连接器（北大法宝/华宇元典/企查查/天眼查）为可选项，未配置时按各成员提示词降级处理并提示用户核验。
- 来源与许可：本地自建，无第三方许可限制；不向外部发送数据。

## 变更日志

### v2.0.1 (2026-12-28)
- 依据 TRACE 五维评测结论全面修订：清除提示词中硬编码的个案私有信息并改为参数化占位符
- 在 `plugin.json` 补齐技能、Python 包与可选连接器依赖声明；统一源版与缓存版内容
- 主理人与 7 名成员按专家八段式补齐「关键规则 / 工具声明 / 下一步牵引 / Runtime」，新增「反模式与 FAQ」与「不可做清单」
- 补齐审计简报与情况反映书模板、法条现行性核验步骤、OCR 降级路径与解析脚本显式报错
- 补充触发/不触发边界、跨成员传参契约与价格基准来源界定

### v2.0.0 (2026-07-12)
- 从4人升级为8人团队（含主理人）
- 新增：geng-suan-zhi（工程审计）、qian-ming-cha（财务审计）、yan-fu-xiao（质量复核）、an-ke-zhui（档案管理）
- 强化：digital-forensics（加OCR/PDF取证）、document-drafter（加审计简报）、legal-advisor（加物业违规定性）
- SOP从3级升级为6级，新增Phase 0/3/4
- **铁律新增：Phase 0和Phase 3不可跳过（不得代替当事人"猜"出结论）**

### v1.0.0 (2026-07-11)
- 初始创建，4人团队，聚焦肖像权侵权取证
