# AI 文本检测与对抗攻击

本仓库包含两个子项目，用于完成 AI 生成文本检测与文本对抗规避任务：

- `AI_Text Detection`：AI 文本检测模块，读取 `prompt,text` 格式的数据，输出符合提交格式的 Excel 预测文件。
- `AI_Text Evasion`：AI 文本攻击模块，对机器生成文本进行轻量扰动，生成用于规避检测器的 CSV 文件。

## 项目结构

```text
.
├── AI_Text Detection/
│   ├── main.py
│   ├── train.py
│   ├── model.py
│   ├── evaluate.py
│   ├── prediction.py
│   ├── requirements.txt
│   └── models/
│       └── surrogate_detector.joblib
│
└── AI_Text Evasion/
    ├── main.py
    ├── attack.py
    ├── surrogate_model.py
    ├── requirements.txt
    └── models/
        └── surrogate_detector.joblib
```

## 环境准备

建议使用 Python 3.8 或更高版本。

```bash
conda create -n ai-text python=3.10
conda activate ai-text
```

检测模块依赖：

```bash
cd "AI_Text Detection"
pip install -r requirements.txt
```

攻击模块依赖：

```bash
cd "AI_Text Evasion"
pip install -r requirements.txt
```

如果同时运行两个模块，也可以分别安装两个目录下的依赖。

## 数据格式

输入数据通常为 CSV 文件，至少包含以下两列：

```csv
prompt,text
"Explain quantum computing","Quantum computing uses quantum bits..."
```

如果数据中包含 `label` 列：

- `0` 表示机器生成文本。
- `1` 表示人工撰写文本。

攻击模块会优先使用 `label` 列，只修改 `label=0` 的文本；如果没有 `label` 列，则使用替代检测模型判断哪些文本需要攻击。

## 快速运行

### 1. 运行检测

```bash
cd "AI_Text Detection"
python main.py --input "../data/test.csv" --output "../outputs/team_name.xlsx"
```

输出文件为 Excel，包含：

- `predictions` 工作表：`prompt,text_prediction`
- `time` 工作表：`Data Volume,Time`

### 2. 运行攻击

```bash
cd "AI_Text Evasion"
python main.py --input "../data/test.csv" --output "../outputs/team_name_test_1.csv"
```

输出文件为 UTF-8 编码 CSV，包含：

```csv
prompt,text
```

## 注意事项

- 不要修改提交文件中的列名。
- 不要打乱原始数据顺序。
- 检测任务中，`text_prediction` 表示文本更像人工撰写的概率或标签。
- 攻击任务中，应尽量保持原文语义不变，只对机器生成文本做扰动。
- 若用于课程或比赛提交，请以官方最新要求为准调整文件名和提交格式。
