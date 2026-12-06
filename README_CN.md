# promotion-assistant

<!-- generated:languages -->
[English](README.md) | **简体中文**
<!-- /generated:languages -->

这个 Claude Code 技能帮产品团队通过邮件、社交媒体和论坛推广已上线的产品。发送前可以预览每条消息，之后可以按渠道查看点击、回复和转化。

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v0.5.0](https://img.shields.io/badge/Version-v0.5.0-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## 怎么用它做推广

每条推广文案都有对应的收件人或发帖位置。技能会逐条检查，默认只保存预览。开启实发模式并给渠道授权后，可以发邮件，也可以在自己的社交账号或服务器上发帖。在 Reddit 和 Hacker News，它会准备好文案和发布清单，由你发帖。受众资料和推广记录保存在你自己的私有伴生仓库里。[设计原则（英文）](PHILOSOPHY.md)

## 同类项目

<!-- generated:comparison -->
| 项目 | 能准备什么 | 怎么发出去 |
|---|---|---|
| **[promotion-assistant](skills/promotion-assistant/SKILL.md)** | 逐个目标预览推广内容，按渠道查看转化漏斗 | 授权后可发邮件或在自有账号和服务器上发帖。论坛帖由人发布。 |
| [marketing-skill](https://github.com/marcosmodly/marketing-skill#readme) | 内容日历、系列邮件，以及按社区规则起草的帖子 | 确认内容后交给 webhook，或通过平台 API 发布。 |
| [Postiz Agent CLI](https://github.com/gitroomhq/postiz-agent#readme) | 可附带图片等素材的社交帖子，以及单篇帖子的效果数据 | 可以存草稿，也可以为已连接的社交账号定时发帖。 |
| [cold-email (marketingskills)](https://github.com/coreyhaines31/marketingskills/blob/main/skills/cold-email/SKILL.md) | 针对潜在企业客户起草初次联系邮件和后续跟进邮件 | 提供 Instantly、lemlist 和 Outreach 的发信与跟进设置指南。 |

资料核对日期为 2026-12-06，项目链接指向各自的说明。

- 在全新配置中，Claude Code 2.1.337 成功安装并启用了这个插件。在本地仓库根目录运行 `claude plugin install promotion-assistant --marketplace ./` 即可复现。 (2026-12-06, [marketplace.json](.claude-plugin/marketplace.json))
<!-- /generated:comparison -->

## 安装

<!-- generated:install -->
```text
/plugin install promotion-assistant --marketplace DaizeDong/promotion-assistant
```

```bash
npx skills add DaizeDong/promotion-assistant
```
<!-- /generated:install -->

上面的插件安装命令需要 Claude Code 2.1.275 或更高版本。技能运行需要 Python 3.11+、Git、`jsonschema>=4.17`，以及负责解析伴生仓的 `fleet_guards` 运行时包。做排期还要装一个兼容的 `schedule-reminder`（[对接说明](skills/promotion-assistant/reference/integration.md)）。

先建一个空的私有仓库并克隆到本机。在终端中把 `PROMOTION_ASSISTANT_CONFIG` 设为这个私有仓库的路径，把 `PRODUCT_NAME` 设为产品名称，再回到技能仓库根目录运行以下命令。

```bash
python skills/promotion-assistant/scripts/config_cli.py init --config-dir "$PROMOTION_ASSISTANT_CONFIG"
python skills/promotion-assistant/scripts/config_cli.py set product /name "$PRODUCT_NAME" --config-dir "$PROMOTION_ASSISTANT_CONFIG"
python skills/promotion-assistant/scripts/config_cli.py doctor --config-dir "$PROMOTION_ASSISTANT_CONFIG"
```

每项设置、默认值和它引用的凭据都列在 [CONFIG.md](CONFIG.md)，由 [config.schema.json](config.schema.json) 生成；伴生仓存什么、留多久，见 [DATA.md](DATA.md)。之后让 Claude 帮你推广产品就行，也可以直接用 [SKILL.md](skills/promotion-assistant/SKILL.md#cli) 里列的命令行。

## 局限

- 真发要按渠道单独开，而且要有意为之：产品配置里要写 `send_mode: "live"`，进程里还要有 `PROMO_LIVE_AUTHORIZED_<CHANNEL>`。缺少任一项时只做模拟。漏斗的第一列也计入模拟发送次数。要确认平台是否已接收自动发送的内容，请查看平台回执。
- 邮件、自有 Discord 服务器、Mastodon 和 Bluesky 有自动发送的适配器，运行记录拿到对应的平台回执后，才会将该条消息标为已发送。邮件还需要一个实现了 [reviewed-email-v1 契约](skills/promotion-assistant/reference/email-helper-contract.md)的发送助手。Reddit、Product Hunt、Hacker News 和 JanitorAI 角色卡只生成准备好的文案，由人去发。X 不做自动化。
- 限流只能压低账号活动的风险，既不代表平台认可，也没有实测过能减少封号。平台条款照样适用。

## 文档

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)（英文）
- [DATA.md](DATA.md)（英文）
- [PHILOSOPHY.md](PHILOSOPHY.md)（英文）
- [ROADMAP.md](ROADMAP.md)（英文）
<!-- /generated:docs -->

## 致谢与引用

本仓库用 [skill-smith](https://github.com/DaizeDong/skill-smith)（MIT）构建，promotion-assistant 使用自己的 [LICENSE](LICENSE)。引用 promotion-assistant 请用 [CITATION.cff](CITATION.cff)（GitHub 上的 "Cite this repository"）。
