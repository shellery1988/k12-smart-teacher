# K12 Smart Teacher - 智能老师辅导系统

[![Skill](https://img.shields.io/badge/Skill-k12--smart--teacher-blue)](https://skillhub.cn)
[![Version](https://img.shields.io/badge/Version-1.2.0-brightgreen)](https://skillhub.cn)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-WorkBuddy%20%7C%20OpenClaw%20%7C%20ClaudeCode-orange)](https://skillhub.cn)

> K12 智能老师辅导系统，支持作业批改、错因诊断、分步提示、独立新题和延时复测。覆盖小学、初中、高中的九科辅导，每科内置 4 个高频主题。

---

## 先看这里：核心规则

快速使用请先看 [QUICKSTART.md](QUICKSTART.md)，输出文件样例看 [OUTPUT_EXAMPLES.md](OUTPUT_EXAMPLES.md)，排障看 [FAQ.md](FAQ.md)，完整教学规则再看 [SKILL.md](SKILL.md)。

1. **看作答，再判断错因。** 引用学生写出的关键步骤，证据不足时用短问题核实。
2. **按卡点给提示。** 学生尝试后再推进，按需要补充图示、例题或视频。
3. **换题验证。** 用一道未讲过的题检验独立作答，必要时约定延时复测。
4. **按可确认的题目批改。** 题图或教材信息缺失时，只询问影响结论的内容。

---

## ✨ 核心功能

| 功能 | 描述 |
|------|------|
| 📋 **作业批改** | 自动识别试题并批改，生成详细分析报告 |
| 🎯 **错题分析** | 智能识别薄弱知识点，提供错因分析 |
| 🎨 **可视化讲解** | 用线段图、受力图或表格解释关键关系 |
| 📺 **视频推荐** | 按需找适合当前学段的国内平台视频 |
| 📝 **梯度练习** | 部分主题有可直接作答的试卷，其余主题提供备课提纲 |
| 📊 **学习报告** | 经同意在本地记录作答证据，按知识点汇总独立新题与复测 |
| 🤖 **学科与年级识别** | 优先用已提供的信息，关键内容不明确时询问 |
| 📄 **练习文件** | 支持Markdown/JSON；安装 python-docx 后支持Word |

---

## 📚 支持范围

### 学段覆盖
- ✅ 小学（一年级至六年级）
- ✅ 初中（初一至初三）
- ✅ 高中（高一至高三）

### 学科覆盖与当前能力

| 学科 | 内置均衡主题 |
|------|--------------|
| 语文 | 阅读理解、病句修改、古诗词鉴赏、作文提纲 |
| 数学 | 最大公因数、分数应用题、一次函数、二次函数 |
| 英语 | 现在完成时、一般过去时、阅读理解、被动语态 |
| 物理 | 浮力、欧姆定律、牛顿第二定律、光的反射 |
| 化学 | 化学方程式、酸碱盐、质量守恒定律、溶液浓度 |
| 生物 | 细胞结构、遗传规律、生态系统、人体消化 |
| 历史 | 辛亥革命、工业革命、抗日战争、秦朝统一 |
| 地理 | 气候类型、经纬网、人口迁移、河流地貌 |
| 政治 | 公民权利、法治观念、经济生活、责任担当 |

> 想要更贴合教材，请补充：年级、教材版本、章节名、错题照片或原题文字。

---

## 🗣️ 怎么开口使用

可以直接这样说：

```text
孩子五年级，数学最大公因数总错。请先讲明白，再出8题以内练习，最后给答案。
```

```text
这张作业帮我批改。先根据我写的步骤找一个最值得讲的错题，再给我一道新题自己做。
```

```text
生成一份初二物理“浮力”的练习。如果Word生成不了，就给我可打印的Markdown版。
```

---

## ⚠️ 能力边界

- 作业照片识别依赖图片清晰度；看不清时会请你补图或输入题目。
- Word文件依赖 `python-docx`；缺少依赖时会自动降级生成Markdown，不会直接中断。
- 现成试卷覆盖小学五至六年级最大公因数、六年级分数应用题、八至九年级浮力和小学三年级至高中语文阅读理解。其余主题由脚本生成备课提纲，发给学生前需补齐题干、材料和答案或评分点。
- 可按人教版六年级上册「分数除法」选题。题目为原创练习，教材对应关系依据教育部发布的章节资料。其他教材与单元可结合用户提供的目录或原题定制。[教材章节依据](https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/A06/202304/W020230420309231498801.pdf#page=92)
- 作业识别与互动讲解由宿主 AI 执行。命令行脚本负责生成文件和汇总已记录的学习证据。

---

## 🚀 快速安装

### SkillHub 安装（推荐）

在支持 SkillHub 的 AI 工具中执行：
```
安装技能：k12-smart-teacher
```

### 手动安装

```bash
# WorkBuddy
git clone https://github.com/shellery1988/k12-smart-teacher.git ~/.workbuddy/skills/k12-smart-teacher

# OpenClaw
git clone https://github.com/shellery1988/k12-smart-teacher.git ~/.openclaw/skills/k12-smart-teacher

# ClaudeCode
git clone https://github.com/shellery1988/k12-smart-teacher.git ~/.claudecode/skills/k12-smart-teacher

# 安装依赖（首次使用，自动安装）
cd k12-smart-teacher && python3 scripts/quick_setup.py
```

---

## 🎯 核心理念

> **理解优先于练习！**

**确认作答 → 定位卡点 → 分步提示 → 独立新题 → 延时复测**

[教学案例](references/tutoring_examples.md) 展示了同一道数学题的不同错因，以及如何检验学生是否掌握。

---

## 📁 文件结构

```
k12-smart-teacher/
├── SKILL.md                    # 核心技能指令文档
├── QUICKSTART.md               # 快速索引：触发话术、均衡主题、常见问题
├── OUTPUT_EXAMPLES.md          # 输出文件示例：Markdown/JSON/Word降级
├── FAQ.md                      # 常见问题与排障
├── README.md                   # 项目说明（本文件）
├── LICENSE                     # MIT 许可证
├── scripts/
│   ├── generate_paper.py       # 试卷生成脚本
│   ├── learning_record.py      # 本地学习证据和报告
│   ├── setup_dependencies.sh   # 依赖安装脚本(Bash)
│   └── quick_setup.py          # 快速安装脚本(Python)
├── references/
│   ├── math_knowledge.md       # 数学知识点库
│   ├── balanced_topic_bank.json # 九大学科均衡主题题库索引
│   ├── curated_papers.json      # 年级、教材、完整题目和教学图索引
│   ├── subject_identification.md  # 学科识别指南
│   └── video_resources.md      # 视频资源推荐指南
└── assets/diagrams/            # 分数、彩带和浮力的题图与讲解图
```

---

## 🧪 直接生成练习文件

```bash
python3 scripts/generate_paper.py \
  --subject 数学 \
  --topic 分数应用题 \
  --grade 六年级上册 \
  --textbook 人教版 \
  --unit 分数除法 \
  --student-copy \
  --output 练习/分数应用题.docx
```

查看内置专项/推荐主题：

```bash
python3 scripts/generate_paper.py --list-examples
```

支持输出：
- `.docx`：安装 `python-docx` 后生成Word
- `.md`：可打印Markdown，依赖最少
- `.json`：方便其他工具继续处理

如果 `.docx` 依赖不可用，脚本会自动生成同名 `.md` 文件，并给出中文提示。

学生卷使用 `--student-copy` 隐去答案、提示和讲解图。省略该参数可生成带答案或评分要点的家长、教师版。Word 嵌入图形，分享 Markdown 或 JSON 时请同时发送相邻的图片目录。完整文件示例见 [OUTPUT_EXAMPLES.md](OUTPUT_EXAMPLES.md)。

从 SkillHub 安装时，生成器会读取并校验 GitHub 上的公开教学图。图片不可用时，试卷保留图示的文字说明。

---

## 🛠️ 依赖说明

首次使用前可执行依赖检查和安装：

- **Python**：pillow, requests, python-docx, openpyxl
- **Node.js**：docx
- **系统（可选）**：tesseract（OCR），imagemagick

```bash
python3 scripts/quick_setup.py
```

---

## ❓ 常见问题

更完整的问题处理见 [FAQ.md](FAQ.md)。

**Q：生成Word失败怎么办？**  
A：脚本会自动降级生成Markdown。需要Word时，先运行 `python3 scripts/quick_setup.py` 安装依赖。

**Q：视频推荐打不开怎么办？**  
A：优先推荐国内平台。若搜索失败，会提供B站可复制关键词，方便手动查找。

---

## 📄 许可证

本项目采用 [MIT 许可证](LICENSE)

---

## 👤 联系方式

- 📧 **邮箱**：shelleryliu@163.com
- 💬 **微信**：Shellery_Liu
- 🔗 **GitHub**：https://github.com/shellery1988/k12-smart-teacher
- 🔗 **GitCode**：https://gitcode.com/shellery1988/k12-smart-teacher

项目更新同时发布到 GitHub 和 GitCode。维护同步步骤见 [GitCode 上传指南](GITCODE_UPLOAD_GUIDE.md#维护已有仓库)。

---

**Made with ❤️ for K12 Education**
