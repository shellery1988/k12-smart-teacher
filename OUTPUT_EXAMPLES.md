# 输出文件示例

练习生成脚本支持 `.md`、`.json`、`.docx` 三种输出。推荐优先使用 `.md`，最稳定、最容易打印。

## 1. 命令示例

```bash
python3 scripts/generate_paper.py \
  --subject 物理 \
  --topic 浮力 \
  --student 小明 \
  --grade 初二 \
  --output 小明-浮力练习.md
```

生成成功后会看到：

```text
练习已生成：小明-浮力练习.md
```

## 2. Markdown 输出长什么样

```markdown
# 小明的物理练习

- 年级：初二
- 知识点：浮力
- 学段：初中
- 适用范围：通用练习

> 先回顾讲解，再完成练习；遇到不会的题，先写出想到的步骤。

## 基础巩固 ⭐

1. 【方向判断】把乒乓球压在静止的水中，水对球产生的浮力方向是什么？

2. 【公式计算】物体在水中排开 200 cm³ 的水。水的密度为 1000 kg/m³，g 取 10 N/kg。求浮力。
   - 提示：先把立方厘米换算成立方米。

……

## 参考答案与评分要点

### 基础巩固
1. 竖直向上。
2. 2 N。排水体积为 0.0002 m³，浮力等于 1000 × 10 × 0.0002 N。
```

打印给学生时，使用 `--student-copy` 隐去答案、提示和讲解图。语文阅读卷会在题目前附阅读材料。Markdown 和 JSON 的图片保存在输出文件旁边的目录，分享时请一起发送。Word 的图片已嵌在文档里。

## 3. JSON 输出适合什么

如果要接入其他系统或二次排版，可以输出 `.json`：

```bash
python3 scripts/generate_paper.py \
  --subject 英语 \
  --topic 现在完成时 \
  --student 小美 \
  --grade 初二 \
  --output present-perfect.json
```

JSON 会包含这些字段：

```json
{
  "subject": "英语",
  "topic": "现在完成时",
  "student": "小美",
  "grade": "初二",
  "stage": "初中",
  "alignment": {"kind": "general", "grade_number": 8, "term": null},
  "questions": {
    "basic": [],
    "improve": [],
    "challenge": []
  },
  "practice_kind": "outline",
  "usage_note": "这是备课提纲，有些题需要补入题干、材料或评分要点后才能给学生作答。"
}
```

现成试卷的 `practice_kind` 为 `worksheet`，有阅读材料时会另外输出 `material`。

## 4. Word 输出和降级

如果输出路径是 `.docx`：

```bash
python3 scripts/generate_paper.py \
  --subject 语文 \
  --topic 阅读理解 \
  --student 小雨 \
  --grade 五年级 \
  --output 小雨-阅读理解.docx
```

可能出现两种情况：

| 情况 | 结果 |
|------|------|
| 已安装 `python-docx` | 生成 `小雨-阅读理解.docx` |
| 未安装 `python-docx` | 自动生成 `小雨-阅读理解.md`，并提示安装依赖 |

降级提示示例：

```text
提示：Word 依赖不可用，已自动生成 Markdown 文件：小雨-阅读理解.md
```

## 5. 文件选择建议

| 目标 | 推荐格式 |
|------|----------|
| 直接打印给孩子做 | `.md` |
| 给家长预览、复制到文档 | `.md` |
| 接入系统或二次开发 | `.json` |
| 需要正式排版文档 | `.docx` |
