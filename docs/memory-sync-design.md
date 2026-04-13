# memory-sync 设计：Claude 记忆同步到私有仓库

> 设计日期: 2026-04-12

---

## 核心问题

Claude 记忆存在 `~/.claude/projects/*/memory/*.md`，纯本地文件。
- 换电脑 → 全丢
- 磁盘坏了 → 全丢
- 无版本控制 → 无法看到认知如何演变
- 无法跨机器同步

---

## 同步什么

### 同步（知识资产）

| 来源 | 路径 | 为什么同步 |
|------|------|----------|
| 项目记忆 | `~/.claude/projects/*/memory/*.md` | 核心知识资产，跨 session 累积 |
| 全局指令 | `~/.claude/CLAUDE.md` | 工作方式的沉淀 |
| 项目指令 | `~/.claude/projects/*/CLAUDE.md` | 项目级知识 |
| OMC 计划 | `*/.omc/plans/*.md` | 决策记录 |
| OMC 笔记 | `*/.omc/notepad.md` | 工作笔记 |

### 不同步（运行时状态 / 敏感信息）

| 来源 | 路径 | 为什么不同步 |
|------|------|------------|
| 会话历史 | `~/.claude/projects/*/history.jsonl` | 太大、含敏感对话、运行时产物 |
| 会话状态 | `~/.claude/projects/*/sessions/` | 临时状态，session 结束就无用 |
| 认证信息 | `~/.claude/.credentials`, `*.auth.json` | 安全敏感 |
| 插件配置 | `~/.claude/plugins/` | 可从 settings.json 重建 |
| 备份文件 | `~/.claude/backups/` | 自动备份，不需要 git 再备 |
| settings.json | `~/.claude/settings.json` | 含插件路径等机器相关信息 |

---

## 同步到哪里

**私有 Git 仓库**：`~/workspace/claude-memory-vault/`（或用户自定义路径）

目录结构：

```
claude-memory-vault/
├── global/
│   └── CLAUDE.md                          # 全局指令
├── projects/
│   ├── speakeasy/
│   │   ├── memory/
│   │   │   ├── MEMORY.md
│   │   │   ├── project_memory_v03.md
│   │   │   └── feedback_tech_evaluation.md
│   │   ├── CLAUDE.md                      # 项目指令
│   │   └── plans/
│   │       └── *.md
│   ├── ai-job-matcher/
│   │   ├── memory/
│   │   │   ├── MEMORY.md
│   │   │   └── ...
│   │   └── plans/
│   │       └── *.md
│   └── ...
└── .privacy-rules.yml                     # 隐私过滤规则
```

**关键设计决策**：
- 路径从 `-Users-bob-workspace-speakeasy` 映射为可读的 `speakeasy/`
- 项目名从路径 hash 中自动提取最后一段
- 私有仓库 push 到 GitHub Private repo 或 GitLab

---

## 什么时候同步

### 方案对比

| 触发时机 | 优点 | 缺点 | 推荐 |
|---------|------|------|------|
| Stop hook（每次会话结束） | 最及时，不丢数据 | 频繁，可能拖慢退出 | **推荐** |
| Cron（每小时/每天） | 不影响会话体验 | 可能丢最近的改动 | 作为兜底 |
| 手动触发（/memory-sync） | 用户完全控制 | 容易忘 | 作为补充 |
| 文件监听（fswatch） | 实时 | 复杂，耗资源 | 不推荐 |

### 推荐方案：Stop hook + 每日 cron 兜底

```
主通道：Stop hook
├── 会话结束时扫描记忆文件变化
├── 有变化 → copy + commit + push
├── 无变化 → 静默跳过
└── 超时保护：5 秒内必须完成（异步 push）

兜底：每日 cron（23:59）
├── 全量扫描，确保没遗漏
└── 处理 Stop hook 失败的情况
```

---

## 同步流程

```
Stop hook 触发
    │
    ├── 1. 扫描 ~/.claude/projects/*/memory/*.md
    │      对比上次同步的文件哈希（存在 vault/.sync-state.json）
    │
    ├── 2. 有变化的文件 → 隐私过滤器（见下文）
    │      过滤后的文件 copy 到 vault/projects/{name}/memory/
    │
    ├── 3. 同步 CLAUDE.md 文件
    │      ~/.claude/CLAUDE.md → vault/global/CLAUDE.md
    │      ~/.claude/projects/*/CLAUDE.md → vault/projects/{name}/CLAUDE.md
    │
    ├── 4. 同步 .omc/plans/
    │      */.omc/plans/*.md → vault/projects/{name}/plans/
    │
    ├── 5. git add + commit（自动生成 message）
    │      "sync: 3 memory files updated (speakeasy, ai-job-matcher)"
    │
    └── 6. git push（异步，不阻塞退出）
```

---

## 状态追踪

`vault/.sync-state.json`：

```json
{
  "last_sync": "2026-04-12T22:00:00+08:00",
  "files": {
    "speakeasy/memory/MEMORY.md": {
      "hash": "sha256:abc123",
      "synced_at": "2026-04-12T22:00:00+08:00"
    }
  },
  "stats": {
    "total_syncs": 42,
    "total_files": 40,
    "last_push": "2026-04-12T22:00:00+08:00"
  }
}
```

---

## 路径映射规则

从 Claude 内部路径 hash 到可读项目名：

```
输入: -Users-bob-workspace-speakeasy
规则: 取最后一个 `-` 分隔的有意义段
输出: speakeasy

输入: -Users-bob-workspace-ai-job-matcher
规则: 同上
输出: ai-job-matcher

输入: -Users-bob-Library-Mobile-Documents-iCloud-md-obsidian-Documents-daily
规则: 特殊路径，取最后有意义段
输出: obsidian-daily
```

映射表存储在 `vault/.path-mapping.json`，首次同步时自动生成，可手动修正。
