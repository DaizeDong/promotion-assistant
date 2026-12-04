# promotion-assistant

<!-- generated:languages -->
[English](README.md) | **简体中文**
<!-- /generated:languages -->

一个 Claude Code skill，用来在邮件、帖子、论坛回帖和私信几条渠道上规划产品推广。每个投放目标在发出前都要过审，渠道效果靠漏斗反馈来学，学习用的是带折扣的 Thompson Sampling bandit。默认只做 dry-run，不真发。

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v0.4.1](https://img.shields.io/badge/Version-v0.4.1-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## 它能做什么，不做什么

它是一套不绑定具体产品的推广引擎，面向已经上线的产品。里面有渠道矩阵、fail-closed 的合规检查（CAN-SPAM、GDPR、退订名单）、带预热的按账号限流、六层转化漏斗、可审阅可续跑的投放记录，还有一个人工把关的社区参与助手，专门对付会给新人 shadowban 的社区。产品文案、受众、运行记录和凭据引用都放在你自己建的 PRIVATE 伴生仓里，不进这个公开仓。

它不负责排期（排期交给 `schedule-reminder`），也不做市场调研（用 `market-intel`），更不是绕开平台规则的工具：selfbot、给陌生人发私信、规避分类器，这些它一概不自动化；人工准备的帖子和社区参与帖，都由真人自己发。为什么这样设计，见 [PHILOSOPHY.md](PHILOSOPHY.md)（英文）。

## 安装

<!-- generated:install -->
```text
/plugin install github:DaizeDong/promotion-assistant
```
<!-- /generated:install -->

也可以直接克隆到 `~/.claude/plugins/promotion-assistant`。运行需要 Python 3.11+、Git、`jsonschema>=4.17`，以及负责解析伴生仓的 `fleet_guards` 运行时包。做排期还要装一个兼容的 `schedule-reminder`（[对接说明](skills/promotion-assistant/reference/integration.md)）。

先建一个空的 PRIVATE 仓库并克隆下来，再初始化、检查：

```bash
python skills/promotion-assistant/scripts/config_cli.py init --config-dir <private clone>
python skills/promotion-assistant/scripts/config_cli.py set product /name <your product> --config-dir <private clone>
python skills/promotion-assistant/scripts/config_cli.py doctor --config-dir <private clone>
```

每项设置、默认值和它引用的凭据都列在 [CONFIG.md](CONFIG.md)，由 [config.schema.json](config.schema.json) 生成；伴生仓存什么、留多久，见 [DATA.md](DATA.md)。之后让 Claude 帮你推广产品就行，也可以直接用 [SKILL.md](skills/promotion-assistant/SKILL.md#cli) 里列的命令行。

## 局限

- 真发要按渠道单独开，而且要有意为之：产品配置里要写 `send_mode: "live"`，进程里还要有 `PROMO_LIVE_AUTHORIZED_<CHANNEL>`。两样缺一样，整个流程都只是模拟，什么都不会离开本机。模拟出来的事件既证明不了送达，也证明不了转化。
- 邮件、自有 Discord 服务器、Mastodon 和 Bluesky 有自动发送的适配器，每条都要拿到对应的服务商回执才算发出。邮件还需要一个实现了 [reviewed-email-v1 契约](skills/promotion-assistant/reference/email-helper-contract.md)的发送助手。Reddit、Product Hunt、Hacker News 和 JanitorAI 角色卡只生成准备好的文案，由人去发。X 不做自动化。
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
