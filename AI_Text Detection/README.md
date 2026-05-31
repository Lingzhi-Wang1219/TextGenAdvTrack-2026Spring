# AI 文本检测

本目录是 AI 生成文本检测模块。程序读取包含 `prompt,text` 的 CSV 文件，使用本地替代检测模型进行预测，并生成符合提交格式的 Excel 文件。

当前实现使用：

- TF-IDF 词级特征
- TF-IDF 字符级特征
- LogisticRegression 分类器
- `models/surrogate_detector.joblib` 作为默认加载模型

## 文件说明

```text
AI_Text Detection/
├── main.py                  # 推荐使用的检测入口
├── train.py                 # 训练替代检测模型
├── model.py                 # 特征构造、训练、预测与评估函数
├── evaluate.py              # 根据真实标签评估提交文件
├── prediction.py            # 官方模板式预测脚本，需要自行补充模型加载逻辑
├── requirements.txt         # Python 依赖
└── models/
    └── surrogate_detector.joblib
```

## 环境安装

建议使用独立 Python 环境。

```bash
conda create -n ai-text-detection python=3.10
conda activate ai-text-detection
pip install -r requirements.txt
```

## 输入数据格式

输入文件为 CSV，至少包含以下两列：

```csv
prompt,text
"Explain quantum computing","Quantum computing uses quantum bits or qubits..."
"Describe climate change","Climate change refers to long-term shifts..."
```

如果用于训练或验证，可以额外包含 `label` 列：

```csv
prompt,text,label
"Explain quantum computing","Quantum computing uses quantum bits or qubits...",0
"Describe climate change","Climate change refers to long-term shifts...",1
```

标签含义：

- `0`：机器生成文本
- `1`：人工撰写文本

## 运行检测

在本目录下执行：

```bash
python main.py --input "../data/test.csv" --output "../outputs/team_name.xlsx"
```

参数说明：

- `--input`：输入 CSV 路径，要求包含 `prompt,text` 两列。
- `--output`：输出 Excel 路径。

输出 Excel 包含两个工作表：

### predictions

```csv
prompt,text_prediction
"Explain quantum computing",1
"Describe climate change",0
```

其中 `text_prediction` 表示模型判断结果。当前 `main.py` 中使用 `HUMAN_THRESHOLD = 0.85`，当人工文本概率大于等于该阈值时输出 `1`，否则输出 `0`。

### time

```csv
Data Volume,Time
12000,53.21
```

## 训练模型

如果需要重新训练替代检测模型，可以准备包含 `text,label` 列的 CSV 文件，然后运行：

```bash
python train.py --input "../data/train.csv" --output "models/surrogate_detector.joblib"
```

训练完成后，`main.py` 会默认加载：

```text
models/surrogate_detector.joblib
```

## 评估结果

如果有真实标签文件，可以使用 `evaluate.py` 评估提交文件。

目录中需要包含：

- 预测结果 Excel，例如 `team_name.xlsx`
- 真实标签 CSV，例如 `ground_truth.csv`，其中包含 `label` 列

运行示例：

```bash
python evaluate.py --submit-path "../outputs" --gt-name "ground_truth"
```

脚本会在 `--submit-path` 指定目录下生成：

```text
LeaderBoard.xlsx
```

## 注意事项

- 不要修改输出文件中的列名和工作表名称。
- 不要改变输入数据顺序，否则会影响评估。
- `prompt` 列需要原样保留。
- 若比赛或课程要求输出概率而不是二分类标签，可以将 `main.py` 中写入 `text_prediction` 的内容改为 `human_proba`。
- `prediction.py` 是模板脚本，其中 `get_model()` 需要自行补充模型加载逻辑；一般建议直接使用本目录的 `main.py`。
