---
name: lark-skills
description: "飞书 / Lark（lark-cli）skill loader。任何飞书、Lark、lark-cli 操作时使用，覆盖文档、知识库、多维表格（Base/BaseApp）、电子表格、幻灯片、画板、思维笔记、消息群聊、日历会议室、视频会议与妙记、邮件、任务、审批、通讯录、云盘、OKR、考勤、妙搭（Spark/Miaoda）、事件、OpenAPI 及认证授权；遇到 feishu.cn、larksuite.com、feishuapp.com 或 doubao.com 下的 /docx/、/wiki/、/base/、/sheets/、/slides/、/minutes/、/app/、/page/ 链接时同样触发。"
---

# lark-skills

## 加载步骤

1. **列举并匹配**：运行 `lark-cli skills list`，按用户意图与各 skill 的 `description` 选出目标 skill（遇到 URL 时按路径模式而非域名匹配，含 `doubao.com`）。
2. **先读再执行**：在运行任何业务 `lark-cli` 命令前，运行 `lark-cli skills read <skill-name>`，按其 `SKILL.md` 执行。
3. **按需读引用**：所有内置文档均在 `lark-cli` 二进制内，只通过 `lark-cli skills` 读取当前分支用到的文件：
   - 同 skill 引用（`references/xxx.md`）：`lark-cli skills read <skill-name>/<relative-path>`
   - 跨 skill 引用（`../<other-skill>/...`，去开头 `../`）：`lark-cli skills read <other-skill>/<relative-path>`
   - 列出子目录：`lark-cli skills list <skill-name>[/<subpath>]`

## `lark-shared` 触发条件

满足任一条件时，先运行 `lark-cli skills read lark-shared` 并遵循其规则：
- 目标 skill 的 `metadata.requires` 声明了 `lark-shared`；
- 涉及登录认证、`--as user`/`--as bot` 身份选择、缺少 scope、退出码 `10` 高风险确认门禁，或需按 JSON 输出契约编写脚本。
