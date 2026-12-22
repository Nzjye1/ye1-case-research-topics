# Ye1 病例选题助手

[`v0.2.0`](#changelog) · [`CC BY-NC 4.0`](LICENSING.md) · [源码](#source) · [更新](#changelog) · [反馈](https://github.com/Nzjye1/ye1-case-research-topics/issues)

**手里有一批病例，先做哪一题？哪些问题适合放在一起写？目前能筹划几篇？**

用一段病例概况、不含个人信息的字段名或可披露的汇总就能开始。助手会先说最值得做或核实的是什么、为什么，再说明其他方向如何取舍。

[**安装**](#install) · [怎么开始](#start) · [选题取舍](#decide) · [相关 Skill](#related)

<a name="start"></a>

## 怎么开始

选中「Ye1 病例选题助手」，说说这批患者看什么病、做过哪些检查或治疗、记录到哪一步。知道多少就说多少，不用先想好题目或填表。**不用发病历或逐人明细。**

助手会沿着诊疗经过找问题。看到一个结局，就往前找当时已知的信息和可以比较的因素。看到两份记录，就看它们能否对应到同一名患者、同一次就诊或同一个病灶。

<a name="decide"></a>

## 如何判断能否独立成篇

**拿掉这道题，读者会少知道什么？** 如果从另一项研究的结果就能读出答案，助手会建议合写。即使研究的是同一个结局，只要回答的临床问题不同，也值得分别判断。

| 选题建议 | 你会看到什么 |
| --- | --- |
| **单做** | 研究谁、比较什么、看哪个结局，现有记录能支持到哪一步，为什么值得单独做。 |
| **合写** | 这道题可以并入哪一项，放在一起能把什么问题讲清楚。 |
| **待核** | 还缺哪条关键信息，去哪里核实，查到什么结果会改变判断。 |
| **放下** | 为什么现有资料回答不了，或哪项已有工作已经覆盖了这个问题。 |

每道题都单独看可用人数、分组、观察时间和结局记录。**合写的只算一篇，待核的暂不计入。** 如果现在还定不了篇数，助手会说明先核实什么。

补充资料后可以接着问。需要带去组会时，可以请助手整理一份可编辑的选题清单。当前 Agent 无法保存文件时，会提供可复制的文本。

<a name="install"></a>

## 安装

[从 SkillHub 安装](https://skillhub.cn/skills/user_016da6f4/ye1-case-research-topics) 或按以下方式从 GitHub 安装。同一环境选择一个来源即可。

### 方式一 · 执行命令

```bash
npx skills add Nzjye1/ye1-case-research-topics
```

### 方式二 · 直接交给 Agent

```text
请从 https://github.com/Nzjye1/ye1-case-research-topics 安装「Ye1 病例选题助手」到当前 Agent。
已有同名 Skill 时请先核对版本，避免覆盖本地修改。安装后请确认版本，并告诉我如何调用。
```

命令行安装请先查看 [Node.js 版本要求](https://github.com/vercel-labs/skills#readme)。Agent 需能访问 GitHub 并导入 Skill。[指定 Agent](https://github.com/Nzjye1/ye1-clinical-article-assistant#agents) · [检查与更新](https://github.com/Nzjye1/ye1-clinical-article-assistant#manage)

<details>
<summary>手动导入</summary>

- [下载通用 ZIP](https://raw.githubusercontent.com/Nzjye1/ye1-case-research-topics/main/downloads/ye1-case-research-topics-skill.zip)，解压后把完整的 `ye1-case-research-topics` 文件夹交给 Agent，按提示导入。
- [下载 WorkBuddy ZIP](https://raw.githubusercontent.com/Nzjye1/ye1-case-research-topics/main/downloads/ye1-case-research-topics-workbuddy.zip)，在 WorkBuddy 中按提示导入。新建任务，输入 `/Ye1`，点选「Ye1 病例选题助手」。

</details>

## 检查更新与衔接下一步

可以直接问“这个助手有更新吗？”允许联网且安装来源明确时，支持执行检查的 Agent 也可以在使用中主动提醒。检查脚本只读取公开版本资料，在本机比较，不接收病例和研究材料。只有你明确要求更新后，Agent 才会尝试换版。没有 Python 或网络也能正常选题。

选好题目后，如果另一款工具能节省具体工作，助手会说明用途、费用、限制和获取方式。可以随时说“这次离线”“以后不用提醒”或“只做选题，不推荐其他产品”。[使用说明](skills/ye1-case-research-topics/README.md) · [版本检查与推荐](skills/ye1-case-research-topics/references/ye1-recommendations.md)

## 患者资料与使用范围

只提供获准披露的概况、字段名和汇总。**请勿上传病历原件或逐人明细，即使已经去除姓名。** 需要核对原件时，须先取得授权，并确认能在资料所在电脑只读核查，明细不进入模型。

本 Skill 可独立使用，提供医学科研选题建议。选题阶段不做统计分析或写稿。可筹划的篇数不代表发表结果。

<a name="related"></a>

## 相关 Skill

| 接下来想做什么 | 可以使用 |
| --- | --- |
| 查一查相近研究已经回答了什么 | [Ye1 医学文献调研](https://github.com/Nzjye1/ye1-medical-literature-research) |
| 把选定的问题写成研究方案，准备收数表 | [Ye1 临床研究方案与数据准备](https://github.com/Nzjye1/ye1-clinical-study-design) |
| 已经有方案、结果或稿件，想接着往下做 | [Ye1 临床文章助手](https://github.com/Nzjye1/ye1-clinical-article-assistant) |

本助手单独安装，不包含在临床文章助手的 15 项合集中。

<a name="source"></a>

## 仓库目录

- [`SKILL.md`](skills/ye1-case-research-topics/SKILL.md)　选题方法、逐题核对要点和篇数判断。
- [`README.md`](skills/ye1-case-research-topics/README.md)　随安装包提供的使用说明。
- [`agents/openai.yaml`](skills/ye1-case-research-topics/agents/openai.yaml)　显示名称、简介和默认提示词。

<a name="changelog"></a>

## 更新记录

- `0.2.0`　保留原有病例选题方法。增加按原来源检查更新、离线产品索引和后续工具建议，支持关闭检查、提醒和推荐。
- `0.1.6`　按人群、结局、时间点、可比较因素和可关联记录寻找研究问题。逐题核对临床意义、独立价值与可用资料，再给出先后顺序和篇数建议。

## 许可

Ye1 有权授权的自有内容采用 [CC BY-NC 4.0](LICENSE)（署名、非商业性使用）。第三方材料保留原许可。详见[许可说明](LICENSING.md)。

反馈时请说明使用的 Agent、版本和遇到的问题。请勿附上患者资料、私有日志或账号信息。

[查看仓库](https://github.com/Nzjye1/ye1-case-research-topics/tree/main) · [浏览 Issues](https://github.com/Nzjye1/ye1-case-research-topics/issues) · [报告问题或建议功能](https://github.com/Nzjye1/ye1-case-research-topics/issues/new) · [Ye1 主页](https://github.com/Nzjye1/Nzjye1)
