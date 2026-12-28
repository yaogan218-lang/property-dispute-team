# property-dispute-team — 物业维权审计专家团

八人架构的 WorkBuddy 专家团（Team 型），端到端物业维权审计与取证服务。

## 这个仓库里有什么

```
property-dispute-team/     专家包本体（agents 角色提示词 + 头像 + 插件配置）
skills/property-dispute-evidence/   依赖技能（微信聊天解析脚本 + 证据/审计/法条模板）
```

## 八人团队

| 角色 | 职责 |
|------|------|
| 翟策之（team-lead） | 维权策略总监：编排调度、策略定调、汇总报告 |
| 陆明理（legal-advisor） | 法律顾问：侵权定性 + 物业违规定性 + 法条引用 |
| 纪录真（digital-forensics） | 电子取证：微信聊天取证 + PDF/OCR/图片取证 |
| 文述清（document-drafter） | 文书起草：法律文书 + 审计简报 |
| 庚算之（geng-suan-zhi） | 工程审计：量/价/费逐项核对 |
| 钱明察（qian-ming-cha） | 财务审计：资金/发票/公共收益审计 |
| 严复校（yan-fu-xiao） | 质量复核：独立三级审核 + 争议事项清单 |
| 案可追（an-ke-zhui） | 档案管理：证据台账 + 完整性管理 |

## 工作流程（7 个阶段）

1. **Phase 0** 当事人前置问询（先问清事实，不猜）
2. **Phase 1** 多路并行取证（法律 + 取证 + 工程 + 财务）
3. **Phase 2** 交叉异常检测 + 独立质量复核
4. **Phase 3** 当事人二次核实（争议事项确认）
5. **Phase 4** 证据档案完整性检查
6. **Phase 5** 文书起草（法律文书 + 审计简报）
7. **Phase 6** 主理人汇编 → 最终输出

## 安装

1. 把 `property-dispute-team/` 整个文件夹放进你的 WorkBuddy 专家市场目录（`~/.workbuddy/plugins/marketplaces/<你的市场>/plugins/`）
2. 把 `skills/property-dispute-evidence/` 放进 `~/.workbuddy/skills/`
3. Python 依赖见 `property-dispute-team/.codebuddy-plugin/plugin.json` 的 `dependencies.pythonPackages`（国内可用清华源安装）
4. PaddleOCR 首次运行自动下载约 80MB 中文模型，需联网一次；离线环境降级到 Tesseract（中文识别不可靠，会标注）

## 说明

- 本地自建，无第三方许可限制
- 不向外部发送数据；外部法律数据连接器（北大法宝/华宇元典/企查查/天眼查）为可选项，未配置时按各成员提示词降级处理