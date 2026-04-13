# Capability Miner: 从 Claude 记忆中提炼能力画像

> 设计日期: 2026-04-12
> 状态: 设计阶段

---

## 一、核心理念

**简历不该是"写"出来的，而是从真实工作痕迹中"长"出来的。**

Claude 的项目记忆系统已经在持续记录你做了什么、怎么做的、为什么这样做。这些是比任何手写简历都更真实的能力证据。Capability Miner 的工作就是把这些散落的证据提炼成结构化的能力画像。

---

## 二、数据源

### 第一层：Claude 项目记忆（已有，立刻可用）

```
~/.claude/projects/*/memory/*.md
```

当前可用数据：

| 项目 | 记忆文件数 | 能提炼的能力 |
|------|-----------|------------|
| speakeasy | 4 | 记忆系统架构、FSRS、多模型工厂、TDD（159 tests） |
| rag-customer-service | 3 | RAG 架构、文档解析、Docker 跨平台 |
| ai-job-matcher | 4 | Playwright 爬虫、反检测、ChromaDB、批量 embedding |
| ai-handbook | 3 | RAG 分块策略、RAGAS 评估、模拟面试系统设计 |
| learn-audio | 5 | 音频处理、ANC、HTML 工程化重构 |
| xhs-leads | 2 | 移动端自动化、adb、平台风控规避 |
| auto-resume-bot | 2 | Electron 桌面开发、JD 表格功能 |
| think-agent | 3 | Agent Memory 调研深度、ATDF 分析框架 |
| pis | 3 | 职业转型策略、AI 客服系统设计 |
| xhs_ai_publisher | 0 | (从 git 提取) |
| bob-ai-lab | 0 | (从 git 提取) |

**总计: ~40 个记忆文件，覆盖 13 个项目**

### 第二层：Git 提交历史（已有，需扫描）

```
~/workspace/*/  (git log --oneline)
```

commit messages 能补充记忆没覆盖的能力信号：
- 技术动作类型（feat/fix/refactor/test/docs）
- 活跃度和专注度（commit 频率、项目切换模式）
- 技术栈实际使用证据

### 第三层：代码本身（未来，按需深入）

- 文件类型分布 → 语言能力
- 依赖文件（requirements.txt, package.json）→ 框架经验
- 测试覆盖率 → 工程质量意识

### 第四层：面试记录（已有，高价值）

```
~/workspace/pis/面试记录/  (录音转写 + 复盘)
```

面试中的回答是能力的直接证据——你如何解释技术决策、如何应对压力问题。

---

## 三、输出：结构化能力画像

### 3.1 能力画像数据模型

```json
{
  "meta": {
    "generated_at": "2026-04-12T10:00:00",
    "data_sources": ["claude_memory", "git_history"],
    "project_count": 13,
    "memory_file_count": 40,
    "commit_count": 200
  },

  "identity": {
    "title": "AI 应用工程师",
    "tagline": "用工程能力交付 AI 产品，用业务理解找到真实落地场景",
    "years_experience": 7,
    "current_focus": "Agent Memory & Context Engineering"
  },

  "skills": [
    {
      "name": "记忆系统设计",
      "category": "ai_engineering",
      "level": "advanced",
      "confidence": 0.9,
      "evidence": [
        {
          "project": "speakeasy",
          "detail": "三层记忆架构（user_profile + user_facts + grammar_cards），FSRS 调度，159 条测试全过",
          "source": "speakeasy/memory/project_memory_v03.md",
          "date": "2026-03-18"
        }
      ],
      "decisions": [
        {
          "what": "否决 mem0，选择自研三层架构",
          "why": "五原则评估（当前版本驱动、栈内优先、价值比例）三项红灯",
          "source": "speakeasy/memory/feedback_tech_evaluation.md"
        }
      ],
      "trend": "growing",
      "trend_signal": "从 Speakeasy 记忆系统 → Agent Memory 调研 → think-agent 战略规划，方向收敛"
    },
    {
      "name": "RAG 系统",
      "category": "ai_engineering",
      "level": "intermediate_to_advanced",
      "confidence": 0.85,
      "evidence": [
        {
          "project": "rag-customer-service",
          "detail": "多模态 RAG 客服系统，文档解析（MinerU）、reranking、阈值调优",
          "source": "rag-customer-service git history"
        },
        {
          "project": "ai-job-matcher",
          "detail": "JD 知识库 RAG 检索 + Gap 分析，ChromaDB + SiliconFlow embedding",
          "source": "ai-job-matcher/memory/project_overview.md"
        },
        {
          "project": "ai-handbook",
          "detail": "RAG 分块策略方法论、RAGAS 评估框架",
          "source": "ai-handbook/memory/project_rag_chunking_strategy.md"
        }
      ],
      "trend": "stable_mature"
    }
  ],

  "decisions": [
    {
      "title": "五原则技术评估法",
      "context": "Speakeasy V0.3 记忆系统选型",
      "decision": "否决 mem0，用 text+time 检索替代向量检索",
      "rationale": "用户数/对话量极少阶段，复杂度不值得。升级触发条件：user_facts 500+ 条",
      "what_it_reveals": "务实、成本敏感、有明确的升级触发条件而非过度设计"
    },
    {
      "title": "选免费 embedding 方案",
      "context": "ai-job-matcher embedding 选型",
      "decision": "SiliconFlow BAAI/bge-large-zh-v1.5（免费）而非付费方案",
      "rationale": "MVP 阶段成本优先，中文优化够用",
      "what_it_reveals": "MVP 思维，在约束下做最优选择"
    }
  ],

  "growth_trajectory": {
    "phases": [
      { "period": "2016-2020", "role": "后端研发", "focus": "Java/SaaS/微服务" },
      { "period": "2020-2023", "role": "研发组长", "focus": "IT 数字化/系统集成/云计算" },
      { "period": "2023-2025", "role": "售前经理", "focus": "ToB 销售 + AI 自发实践" },
      { "period": "2025-now", "role": "AI 应用开发者", "focus": "RAG/Agent/Memory 系统" }
    ],
    "current_momentum": "高密度独立 AI 项目输出，正从 RAG 工程向 Agent Memory 方向收敛",
    "thirty_day_activity": [
      "2026-04-11: Agent Memory 方向深度调研（think-agent）",
      "2026-03-25: 制造业 AI JD 新增到知识库",
      "2026-03-18: Speakeasy V0.3 三层记忆系统完整交付",
      "2026-03-18: boss_scraper.py 867行 反检测爬虫完成",
      "2026-03-17: ai-job-matcher MVP Gap 分析首次跑通"
    ]
  },

  "work_style": {
    "patterns": [
      "多思维视角分析（深度/辩证/发散），不急于写代码",
      "要求多轮验证，不接受一次通过",
      "重视技术决策有理由，'有取舍依据，非堆砌技术'",
      "MVP 优先，成本敏感，务实不过度设计"
    ],
    "source": "feedback_code_style.md, feedback_tech_evaluation.md"
  }
}
```

### 3.2 可读能力报告（Markdown）

从 JSON 生成，格式参考后续 Skill 实现。核心区别于传统简历：
- 每条能力声称都有**证据链**（项目 → 记忆文件 → commit）
- 有**技术决策**展示思考深度，而不只是"会用 X"
- 有**成长趋势**，不是静态快照
- 有**工作风格**，让招聘方判断文化适配

---

## 四、Skill 设计：capability-miner

### 4.1 Skill 元信息

```yaml
name: capability-miner
description: >-
  扫描 Claude 项目记忆和 Git 历史，自动提炼结构化能力画像。
  触发："提炼能力"、"生成画像"、"能力分析"、"mine capabilities"
argument-hint: "[--format profile|resume|gap] [--jd <path>]"
level: 3
triggers:
  - "提炼能力"
  - "能力画像"
  - "能力分析"
  - "mine capabilities"
  - "generate profile"
next-skill: career:match
handoff: output/capability_profile.json
```

### 4.2 执行流程

```
Phase 1: 数据采集（并行）
├── Task A: 扫描所有 Claude 项目记忆
│   └── ~/.claude/projects/*/memory/*.md
├── Task B: 扫描所有 Git 提交历史
│   └── ~/workspace/*/ (git log --oneline -30)
└── Task C: 扫描项目依赖文件
    └── requirements.txt, package.json 等

Phase 2: 能力提炼（LLM 驱动）
├── 将原始数据分类：技术能力 / 工程决策 / 成长轨迹 / 工作风格
├── 交叉验证：记忆声称 ↔ git 证据 ↔ 代码实物
└── 生成结构化 JSON 画像

Phase 3: 输出生成（按 format 参数）
├── profile: 完整能力画像（JSON + Markdown）
├── resume:  针对特定 JD 的动态简历（需 --jd 参数）
└── gap:     能力画像 vs JD 的差距分析（复用 ai-job-matcher）
```

### 4.3 三种输出模式

**模式 1: `--format profile`（默认）**

输出完整能力画像，保存到 `output/capability_profile.json` + `output/capability_profile.md`

**模式 2: `--format resume --jd <path>`**

基于能力画像 + 目标 JD，自动生成定制简历。
与传统简历的区别：每条经历都带证据链，按 JD 要求自动排序和强调。

**模式 3: `--format gap --jd <path>`**

替代现有 `analyzer.py` 的手写简历输入。
用能力画像（而非手写简历）和 JD 做 Gap 分析——更准确，因为 Claude 比你自己更清楚你会什么。

### 4.4 与现有 ai-job-matcher 的集成

```
现有流程:
  手写简历 → analyzer.py → Gap 报告

升级后:
  Claude 记忆 → capability-miner → 能力画像
                                      ↓
                              analyzer.py (升级版)
                                      ↓
                                  Gap 报告（更准确）
                                      ↓
                              动态简历（自动生成）
```

---

## 五、未来演进：从工具到协议

### Phase 0: 本地 Skill（现在 → 1 个月）

```
你一个人用，解决自己的问题
├── capability-miner skill
├── 输出: 本地 JSON + Markdown
└── 价值: 比手写简历更准确的能力画像
```

**交付物**: 一个 Claude Code skill，扫描记忆生成画像
**验证标准**: 生成的画像是否比现有简历更准确地反映你的真实能力

### Phase 1: 开源工具（1-3 个月）

```
其他 Claude Code 用户也能用
├── 发布到 GitHub，支持任意 Claude Code 用户
├── 能力画像标准化格式（Capability Profile Schema）
├── 支持导出为多种格式（Markdown / JSON / PDF）
└── 价值: 开源声誉 + 生态贡献
```

**关键动作**:
- 定义能力画像的 JSON Schema（这就是未来"技能协议"的雏形）
- 发布到 ai-skills 仓库
- 写博客: "Claude 比我更了解我的技能树"

**与 action-plan 对齐**: 这就是你的开源资产，比 RAG Freshness Auditor 更有传播力

### Phase 2: 候选人动态页（3-6 个月）

```
招聘方可以看到你的活画像
├── 静态站点生成器（能力画像 → GitHub Pages）
├── 动态更新：每次 Claude 记忆变化 → 重新生成 → 自动部署
├── 隐私控制：你选择哪些能力/项目对外可见
└── 可嵌入链接：Boss直聘/LinkedIn 简介里放一个链接
```

**候选人看到的**:
```
bob798.github.io/profile
├── 能力雷达图（自动生成）
├── 最近动态时间线
├── 技术决策案例（展示思考深度）
├── 成长轨迹可视化
└── "基于 13 个真实项目、200+ commits、40 份工程记忆自动生成"
```

**招聘方看到的价值**:
- 不是候选人自吹的，是从真实工作中自动提炼的
- 有证据链可验证（点击任何技能 → 看到具体项目和 commit）
- 有时间维度（这个人在进步还是停滞？）
- 有决策风格（这个人怎么做技术选型？）

### Phase 3: 双向匹配协议（6-12 个月）

```
招聘方也用同样的格式描述需求
├── Team Capability Profile: 团队现有能力 + 缺口
├── 匹配引擎: 候选人画像 ↔ 团队画像 的结构化 diff
├── 双向透明: 候选人也能看到团队的"能力画像"
└── 协议层: 开放的 Capability Profile Schema
```

**这是你 think-agent 研究里"中立 Skill Registry"的落地**:
- 不是 Boss直聘定义技能标签，而是一个开放标准
- 候选人和招聘方用同一套语言描述能力
- 匹配不再依赖关键词，而是结构化 diff

### Phase 4: Agent-to-Agent 协商（12+ 个月）

```
候选人 Agent 和招聘方 Agent 直接对话
├── Candidate Agent: 基于你的能力画像，代表你筛选和初步沟通
├── Recruiter Agent: 基于团队画像，主动寻找匹配候选人
├── 协商协议: MCP-style 的能力交换协议
├── 信任层: 能力声称的可验证性（commit 链路）
└── 隐私层: 候选人控制暴露粒度
```

**对应 think-agent 研究的趋势**:
- "从人找服务到 Agent 间协商" → 候选人 Agent 和招聘方 Agent 协商
- "协议标准化是真正门槛" → Capability Profile Schema 就是这个协议
- "信任与授权边界" → 基于真实工作证据的可验证能力声称

---

## 六、为什么这条路比 RAG Freshness Auditor 更好

| 维度 | RAG Freshness Auditor | Capability Miner |
|------|----------------------|-----------------|
| 你是用户吗 | 间接（你的 JD 库会过期） | 直接（你就是第一个用户） |
| 数据优势 | 需要别人的 RAG 库 | 你自己的 Claude 记忆就是数据 |
| 传播力 | "扫描 RAG 知识库" | "Claude 比你更了解你自己" |
| 生态位 | RAG 工具链（正在被降级为原语） | Agent Memory 应用层（新战场） |
| 天花板 | 知识库质量工具 | 个人数字孪生 → 招聘协议层 |
| 博客素材 | "我做了个 RAG 扫描器" | "未来简历会从 AI 记忆中自动生成" |

**最关键的区别**: Capability Miner 的演进路径直接通向你 action-plan 的终极目标——Agent Memory & Context Engineering 专家。每一个 Phase 都在积累这个方向的真实经验。

---

## 七、现在就能做的第一步

### Step 1: 写 capability-miner skill（本周）

一个 SKILL.md 文件，指导 Claude:
1. 扫描所有 `~/.claude/projects/*/memory/*.md`
2. 扫描所有 `~/workspace/*/` 的 git log
3. 用 LLM 提炼出结构化能力画像
4. 输出 JSON + Markdown 到 `output/`

### Step 2: 用自己做测试（本周）

运行 skill，对比生成的画像和现有简历。
问自己: 哪个更准确？哪些能力是简历上没写但 Claude 知道的？

### Step 3: 接入 ai-job-matcher（下周）

用生成的画像替代手写简历，跑 Gap 分析。
对比: 基于画像的 Gap 分析 vs 基于手写简历的 Gap 分析，哪个更精准？

### Step 4: 写博客（两周内）

标题: "我让 Claude 给我写简历——它比我自己更了解我的技能树"
内容: 展示画像生成过程、与手写简历对比、未来愿景
