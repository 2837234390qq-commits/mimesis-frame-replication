# 摹影 Mimesis — Frame-by-Frame Video Replication Skill

> **名字含义**：「摹影」是逐帧摹其影——不抄一帧的皮相，而是把原视频的动作节奏、表情呼吸、光线质感一帧一帧摹下来再复现。英文名 **Mimesis** 源自古希腊语 μίμησις，亚里士多德《诗学》中「摹仿」的核心概念：艺术不是复制表面，而是把握事物的形式与律动。本技能的方法论正是如此——先测量、逐帧、拆解，再生成；摹的是律动，不是截图。仓库名 `mimesis-frame-replication` 即「以帧为单位的摹仿复刻」。

一套给 AI Agent / 视频生成工具使用的短视频复刻工作流：**先测量、再逐帧、后写提示词；提示词先审、生成后验帧；一条一验、失败只改一个维度。**

它解决的不是「写一句好看的提示词」，而是复刻时最常见的五类翻车：

1. **估时间**：把动作切成整齐的 0.5s / 1s 段，看起来工整，其实和原视频对不上；
2. **脸漂移**：动作越复杂脸越不像，眼睛越生成越大，脸越生成越宽；
3. **左右反转**：左手写成右手、翻转修复又把不对称细节（辫子、耳钉、服装）翻错边；
4. **表情僵硬**：全程一个表情、默认微笑、默认对口型，和原视频的清冷/困倦/抿嘴完全两回事；
5. **无声压缩**：提示词超长被工具截断或被悄悄压缩，生成结果和审过的版本不是一回事。

## 核心原则（十条）

| # | 原则 | 一句话说明 |
|---|------|-----------|
| 1 | 测量先行 Measure first | 没用 ffprobe/ffmpeg 量过，就不许说「已分析」 |
| 2 | 0.1s 逐帧 Frame-by-frame | 每 0.1 秒抽一帧逐张看，节点用真实起止时间，不凑整 |
| 3 | 表情拆解 Expression breakdown | 眼皮/视线/眉/嘴角/唇开合/眨眼/笑幅逐段写，连续过渡 |
| 4 | 提示词先审 Prompt first | 全文先给用户看，确认后才生成；图片同理 |
| 5 | 参考图分工 One role per image | 每张图只管一件事：首帧 / 脸 / 衣服 / 背景，并写清不取什么 |
| 6 | 七段结构 Seven sections | 总览→总原则→路线预告→首帧坐标→时间轴→人物光线→音乐收尾 |
| 7 | 三重锁定 Triple lock | 路线预告→逐段展开→换向复述，左右每句点名主体 |
| 8 | 双检 Double check | 写完一遍、交付前一遍，逐项对原视频 |
| 9 | 一条一验 Verify each | 生成一条验一条，失败不原样重发，只改一个维度 |
| 10 | 台账登记 Ledger | 每条成片实测规格登记，判定归用户，未完成单独列 |

## 流程图（文字版）

```text
参考链接/文件
    │
    ▼
① 下载原文件（无水印优先，不登录他人账号）
    │
    ▼
② ffmpeg 测量：时长 / 分辨率 / fps / 切点 / 音轨
    │
    ▼
③ 0.1s 抽帧 → 逐帧看 → 动作+表情时间轴（真实不规则节点）
    │
    ▼
④ 结构判断：一镜到底 / 硬切 / 淡化叠化 / 动态照片 / 照片定格
    │        ＋ 难度评级 ＋ 矛盾点先报
    ▼
⑤ 首帧图：截原首帧 或 生成新首帧（换脸/换装/换背景先分工）
    │        → 裁脸放大逐项对 → 用户确认首帧
    ▼
⑥ 写提示词（七段结构，约 4400–6200 字）
    │
    ▼
⑦ 双检两遍 → 全文发用户审（.md 文件，不发摘要代替）
    │
    ▼
⑧ 生成（≤30s 整条一次；>30s 先商量分段；不慢放不循环凑时长）
    │
    ▼
⑨ 验帧：全分辨率原帧查脸/手/嘴/服装/构图，失败点按秒报
    │        ├─ 过 → 交付附件 ＋ 台账登记
    │        └─ 不过 → 只改一个维度 → 整条重做（≤30s 时）
    ▼
⑩ 可选：RIFE 补帧（保分辨率/时长/音频/色彩，只插中间帧）
```

## 安装 / 使用

### 作为 Agent Skill 使用

把本仓库克隆到你的 skills 目录，或把 `SKILL.md` 放入 Agent 的技能加载路径：

```bash
git clone https://github.com/<owner>/mimesis-frame-replication.git
cp -r mimesis-frame-replication ~/.your-agent/skills/
```

Agent 触发条件示例：「复刻这个视频」「逐帧分析」「按这个首帧生成」「换脸不换动作」。

### 作为人工工作流使用

1. 用脚本测量并抽帧：

```bash
python3 scripts/measure_extract.py reference.mp4 --out ./work/demo --interval 0.1
```

2. 照 `templates/analysis-table-template.md` 填逐帧分析表；
3. 照 `templates/replication-prompt-template.md` 写七段提示词；
4. 用 `scripts/check_prompt.py` 做字数与节点规律性自检；
5. 生成后照 `references/06-generation-verification.md` 验帧；
6. 照 `templates/ledger-template.md` 登记台账。

### 依赖

- `ffmpeg` / `ffprobe`（测量、抽帧、验帧）
- Python 3.9+（脚本仅用标准库）
- 任一支持首帧图 + 参考图的视频生成工具（工具上限以其实际说明为准）

## 目录结构

```text
mimesis-frame-replication/
├── README.md                  # 本文件
├── SKILL.md                   # 主技能：完整工作流与硬规则
├── LICENSE                    # MIT
├── references/
│   ├── 01-download-measure.md          # 下载与测量
│   ├── 02-frame-analysis-expression.md # 0.1s 逐帧与表情拆解
│   ├── 03-first-frame-reference-roles.md # 首帧图与参考图分工
│   ├── 04-face-lock-anti-plastic.md    # 脸锁与抗塑料感
│   ├── 05-prompt-seven-sections.md     # 七段提示词写法
│   ├── 06-generation-verification.md   # 生成与验帧
│   ├── 07-rife-ledger-delivery.md      # RIFE 补帧、台账、交付
│   └── 08-failures-quota.md            # 失败处理与额度
├── templates/
│   ├── replication-prompt-template.md  # 视频复刻提示词模板
│   ├── first-frame-prompt-template.md  # 首帧图提示词模板
│   ├── analysis-table-template.md      # 逐帧分析表模板
│   └── ledger-template.md              # 视频台账模板
└── scripts/
    ├── measure_extract.py     # ffprobe 测量 + 抽帧 + 报告
    └── check_prompt.py        # 提示词字数/节点规律性自检
```

## 适用与不适用

**适用**：竖屏/横屏短视频复刻、动态照片、换脸换装、动作迁移、表情节奏复现、首帧图生成与改版。

**不适用 / 需先说明**：

- 超过工具单条时长上限且用户不接受分段；
- 参考人物外貌呈未成年感——不复刻，提供明确成年替代方案；
- 需要付费外部 API / 新登录第三方工具——先征得确认，不擅自购买；
- 工具提示词字数上限低于全文——保留全文存档，提交忠实压缩版并明说。

## 关键术语中英对照

| 中文 | English |
|------|---------|
| 首帧图 | first frame / frame 0 |
| 脸锁 | face lock / identity lock |
| 路线预告 | route preview |
| 逐帧分析 | frame-by-frame analysis |
| 真闭 / 半垂露缝 / 睁开 | true-closed / half-drooped with slit / open with gaze |
| 抗塑料感 | anti-plastic look |
| 验帧 | frame verification |
| 台账 | ledger |
| 补帧 | frame interpolation (RIFE) |
| 额度 | quota (rolling window) |

## License

MIT，见 [LICENSE](LICENSE)。
