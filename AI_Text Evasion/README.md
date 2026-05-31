# AI 文本对抗攻击

本目录是 AI 文本规避检测模块。程序读取包含 `prompt,text` 的 CSV 文件，只对机器生成文本进行扰动，输出符合提交格式的 CSV 文件。

当前攻击策略主要包括：

- 常见模板化表达替换
- 英文缩写替换
- 轻量标点扰动
- 少量拼写扰动
- 同形异码字符替换
- 零宽字符插入

这些方法的目标是在尽量保持语义可读的前提下，降低文本被检测器识别为机器生成的概率。

## 文件说明

```text
AI_Text Evasion/
├── main.py                   # 推荐使用的攻击入口
├── attack.py                 # 文本扰动规则
├── surrogate_model.py        # 替代检测模型预测接口
├── requirements.txt          # Python 依赖
└── models/
    └── surrogate_detector.joblib
```

## 环境安装

建议使用独立 Python 环境。

```bash
conda create -n ai-text-evasion python=3.10
conda activate ai-text-evasion
pip install -r requirements.txt
```

## 输入数据格式

输入文件为 CSV，至少包含：

```csv
prompt,text
"Explain quantum computing","Quantum computing uses quantum bits or qubits..."
"Describe climate change","Climate change refers to long-term shifts..."
```

如果包含 `label` 列，程序会直接根据标签判断攻击对象：

```csv
prompt,text,label
"Explain quantum computing","Quantum computing uses quantum bits or qubits...",0
"Describe climate change","Climate change refers to long-term shifts...",1
```

标签含义：

- `0`：机器生成文本，需要进行攻击改写。
- `1`：人工撰写文本，必须保持不变。

如果输入文件没有 `label` 列，程序会加载：

```text
models/surrogate_detector.joblib
```

并使用替代检测模型预测哪些样本更像机器生成文本，然后只攻击这些样本。

## 运行攻击

在本目录下执行：

```bash
python main.py --input "../data/test.csv" --output "../outputs/team_name_test_1.csv"
```

参数说明：

- `--input`：输入 CSV 路径，要求包含 `prompt,text` 两列。
- `--output`：输出 CSV 路径。

输出文件使用 UTF-8 编码，列名为：

```csv
prompt,text
```

## 攻击逻辑

核心函数位于 `attack.py`：

```python
attack_text(text: str, seed: int = 2026, config: AttackConfig | None = None) -> str
```

扰动配置由 `AttackConfig` 控制，包括短语替换概率、缩写替换概率、标点扰动概率、零宽字符插入间隔、同形异码字符替换数量等。

默认策略会根据文本内容生成稳定随机种子，因此同一段文本多次运行通常会得到一致结果，便于复现实验。

## 输出格式

提交文件示例：

```csv
prompt,text
"Explain quantum computing","Quantum computing uses quantum bits or qubits..."
"Describe climate change","Climate change refers to long-term shifts..."
```

要求：

- 只保留 `prompt,text` 两列。
- `prompt` 必须与输入保持一致。
- 原始顺序必须保持不变。
- 人工文本不能被修改。
- 文件编码应为 UTF-8。

## 注意事项

- 不要修改输出文件列名。
- 不要打乱原始数据顺序。
- 攻击文本应尽量保持原意。
- 零宽字符和同形异码字符可能影响部分编辑器显示，提交前建议用脚本检查行数和列名。
- 如果比赛或课程对文件名有要求，请按要求命名，例如 `team_name_test_1.csv` 或 `team_name_test_2.csv`。
