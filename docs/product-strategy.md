# 产品策略：claude-memory-vault + capability-miner

> 2026-04-13

---

## 竞品格局

```
                      只做 sync          sync + 智能化
                    ┌──────────────┬──────────────────┐
    单工具          │ claude-brain │                    │
    (Claude Code)   │ claude-sync  │   ← 我们在这里     │
                    │              │   (sync + extract)  │
                    ├──────────────┼──────────────────┤
    多工具          │ memoir.sh    │                    │
    (Claude+Cursor  │ ai-setup     │   ← 未来可扩展     │
     +Copilot...)   │ apc-cli      │                    │
                    └──────────────┴──────────────────┘
```

**所有竞品都在左列（只做 sync）。右列（sync + 智能化）是空白。**

## 差异化定位

不做"又一个 Claude 记忆同步工具"。做**从 AI 记忆中提炼能力画像的工具**，sync 只是基础设施。

```
竞品的故事：                    我们的故事：
"同步你的 Claude 记忆"          "Claude 比你更了解你的技能树"

用户想的：                      用户想的：
"哦，又一个 dotfiles 管理器"     "等等，这能自动帮我写简历？"
```

### 一句话定位

> **claude-memory-vault**: 从 AI 工作记忆中自动提炼你的能力画像。
> 不只是备份 — 是让 AI 替你总结你会什么。

### 对比竞品的核心优势

| 维度 | claude-brain | memoir.sh | 我们 |
|------|-------------|-----------|------|
| 基础功能 | git sync | 多工具 sync + 加密 | git sync |
| 智能化 | LLM 语义合并（去重） | 无 | **能力提炼 + 画像生成** |
| 输出物 | 同步后的记忆文件 | 同步后的记忆文件 | **结构化能力画像 (JSON/MD)** |
| 对用户的价值 | 不丢记忆 | 不丢记忆 | **不丢记忆 + 自动建简历** |
| 隐私 | 明文 git | E2E 加密 | 分级过滤（L0/L1/L2） |

---

## 产品架构

```
Layer 0: sync-memory.sh (已完成)
  └── 基础设施：Claude 记忆 → 私有 git 仓库
      已有：Stop hook 自动同步，54 文件入库

Layer 1: capability-miner (SKILL.md 已完成)
  └── 智能层：记忆 + git history → 结构化能力画像
      已有：SKILL.md 设计，首次画像已生成

Layer 2: profile page (未来)
  └── 展示层：能力画像 → 静态页面 / GitHub Pages
      计划：HTML 生成器 + 自动部署

Layer 3: match engine (未来)
  └── 匹配层：能力画像 vs JD → Gap 分析 / 定制简历
      计划：替代 ai-job-matcher 的手写简历输入
```

---

## 发布策略

### Phase 1: 占坑 + 种子用户（本周）

**动作：**
1. 把 claude-memory-vault 从"私有备份仓库"升级为"开源工具仓库"
   - 新建公开仓库：`bob798/claude-memory-vault`（工具代码）
   - 原始记忆保留在私有仓库（重命名为 `my-claude-memories`）
2. README 写好产品故事
3. 发到这些地方：

| 渠道 | 内容 | 预期效果 |
|------|------|---------|
| **GitHub** | 公开仓库 + README + SKILL.md | SEO 种子、被搜索到 |
| **Claude Code Discord** | "I built a tool that mines capabilities from your Claude memories" | 精准用户群 |
| **r/ClaudeAI** | 帖子 + demo 截图 | Reddit 长尾流量 |
| **X/Twitter** | Thread: "Claude knows your skills better than you do" | 传播力最强 |

### Phase 2: 博客引爆（两周内）

**核心博客**："我让 Claude 给我写简历——它比我自己更了解我的技能树"

结构：
```
Hook:  "我有 13 个项目、200+ commits、40 份工程记忆。
        Claude 从中提炼出的能力画像，比我手写的简历准确 3 倍。"

Problem: 手写简历的 3 个根本问题
  1. 你不记得自己做过什么（认知偏差）
  2. 你不知道什么值得写（价值判断偏差）
  3. 你写的和你做的不一致（自述 vs 证据）

Solution: 从 AI 工作记忆中自动提炼
  - 展示 capability-miner 的运行结果
  - 对比手写简历 vs 自动画像
  - 展示"简历上没写但 Claude 知道的 7 个能力"

Why now: Claude Code 的记忆系统让这成为可能
  - 记忆是结构化的（Markdown + YAML frontmatter）
  - 记忆是持续积累的（每次会话自动更新）
  - 记忆是有证据链的（指向具体 commit）

Call to action:
  - Star 仓库
  - 试试在你的 Claude 记忆上跑
  - 分享你的画像截图
```

发布到：
- bob-ai-lab（你的技术博客）
- 掘金 / V2EX（中文开发者社区）
- dev.to / Medium（英文开发者社区）
- HN（如果博客质量够好）

### Phase 3: 产品化（1-2 月）

```
从 "shell 脚本 + SKILL.md" 升级为 "可安装的 CLI 工具"

npx claude-memory-vault init      # 初始化 vault
npx claude-memory-vault sync      # 手动同步
npx claude-memory-vault mine      # 提炼能力画像
npx claude-memory-vault profile   # 生成个人页面
```

可以用 Node.js CLI（npm 发布）或 Python CLI（pip 发布）。

---

## README 大纲

```markdown
# claude-memory-vault

> Claude knows your skills better than you do.
> Mine your AI work memories into a structured capability profile.

## What it does

1. **Syncs** your Claude Code memories to a private git vault (auto on session end)
2. **Mines** capabilities from memories + git history (evidence-based, not self-reported)
3. **Generates** structured capability profiles (JSON + Markdown)

## Why

Your Claude Code memories contain 10x more capability evidence than your resume.
This tool extracts it.

| Your Resume | Claude's Memory |
|------------|----------------|
| "Familiar with RAG" | "Built RAG system with 179 tests, hybrid retrieval, 3-tier confidence routing" |
| "Python developer" | "FastAPI + async SQLAlchemy, SSE streaming, multi-provider LLM factory" |
| "Team player" | "Rejected mem0 using 5-principle evaluation, defined upgrade triggers" |

## Quick Start

1. `git clone ... && cd claude-memory-vault`
2. `bash sync-memory.sh` (first sync)
3. Register as Stop hook (auto-sync on every session end)
4. Run capability-miner skill to generate your profile

## Privacy

- All data stays local (your machine + your private git repo)
- L0/L1/L2 privacy classification
- .privacy-rules.yml for custom redaction
- No data sent to any server
```

---

## 命名思考

| 名称 | 优点 | 缺点 |
|------|------|------|
| claude-memory-vault | 直观，说明做什么 | 限定在 Claude |
| ai-memory-miner | 强调"挖掘"价值 | 通用但模糊 |
| skillprint | 品牌感强，"技能指纹" | 不直观 |
| devmemory | 简洁 | 太通用 |
| **claude-skillprint** | Claude + 技能指纹 | 限定在 Claude 但有品牌力 |

建议：工具仓库叫 `claude-memory-vault`（工具名），能力画像输出叫 `skillprint`（品牌名）。
