<h2 align="center">Iris 第一阶段：分类入门与模型训练</h2>

## 1. 这段代码要完成什么

本教程只完成一件事：**根据一朵鸢尾花的四个数值特征，预测它属于哪一种鸢尾花。**

输入是四个特征：

1. 花萼长度（sepal length）
2. 花萼宽度（sepal width）
3. 花瓣长度（petal length）
4. 花瓣宽度（petal width）

输出是三种类别之一：

| 数字标签 | 类别名称       | 中文名称   |
| ---- | ---------- | ------ |
| 0    | setosa     | 山鸢尾    |
| 1    | versicolor | 变色鸢尾   |
| 2    | virginica  | 维吉尼亚鸢尾 |

这是一条典型的**监督学习分类**流程：训练数据中既有特征，也有正确答案，模型学习两者之间的关系，再预测新数据的类别。

---

## 2. 先认识 Iris 数据集

Iris 是 `sklearn` 自带的经典练习数据集，不需要下载 CSV 文件。

数据集共有：

- 150 行数据，也就是 150 朵花；
- 4 个输入特征；
- 1 个目标列；
- 3 个类别，每个类别各 50 朵花；
- 原始数据没有缺失值。

本教程最终会得到下面的数据关系：

```text
X：150 行 × 4 列，保存四个花朵特征
y：150 个数字标签，保存每朵花的真实类别
```

训练集和测试集划分后：

```text
训练集：120 朵花，用来训练模型
测试集：30 朵花，用来检查模型效果
```

---

## 3. 整体代码流程

先把整个过程看成八个动作：

```text
导入工具
   ↓
读取数据
   ↓
整理成表格
   ↓
分出 X 和 y
   ↓
划分训练集与测试集
   ↓
建立模型并训练
   ↓
预测测试集并评估
   ↓
预测一朵新花
```

后续写其他机器学习代码时，通常仍然沿用这个顺序。

---

## 4. 第一步：导入需要的工具

```python
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
```

### 每一行分别有什么作用

| 代码                      | 作用                            |
| ----------------------- | ----------------------------- |
| `import pandas as pd`   | 导入 pandas，并简写为 `pd`，用于构造和操作表格 |
| `load_iris`             | 加载 sklearn 自带的 Iris 数据集       |
| `train_test_split`      | 把数据划分为训练集和测试集                 |
| `make_pipeline`         | 把标准化和模型连接成一条处理流水线             |
| `StandardScaler`        | 对输入特征进行标准化                    |
| `LogisticRegression`    | 本次使用的分类模型                     |
| `accuracy_score`        | 计算分类准确率                       |
| `classification_report` | 输出更详细的分类评价结果                  |

### `as pd` 是什么意思

```python
import pandas as pd
```

它表示导入 pandas，并用更短的名字 `pd` 代替它。因此后面可以写：

```python
pd.DataFrame(...)
```

而不用每次写：

```python
pandas.DataFrame(...)
```

### 导入代码需要背吗

不需要逐个硬背。初学时先知道每个工具负责什么，实际编程时可以复制导入部分。真正需要熟悉的是后面的数据处理顺序，以及 `fit` 和 `predict`。

---

## 5. 第二步：读取 Iris 数据

```python
iris = load_iris()
```

这行代码把数据加载到变量 `iris` 中。后面主要使用它的四个属性：

| 属性                   | 内容            |
| -------------------- | ------------- |
| `iris.data`          | 150 朵花的四个特征   |
| `iris.feature_names` | 四个特征列的名称      |
| `iris.target`        | 150 朵花的真实数字标签 |
| `iris.target_names`  | 三个数字标签对应的类别名称 |

可以添加下面的代码观察它们：

```python
print(iris.data.shape)
print(iris.feature_names)
print(iris.target.shape)
print(iris.target_names)
```

预期会看到类似信息：

```text
(150, 4)
['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)']
(150,)
['setosa' 'versicolor' 'virginica']
```

其中 `(150, 4)` 表示 150 行、4 列；`(150,)` 表示有 150 个目标标签。

---

## 6. 第三步：整理成 pandas 表格

```python
df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)

df["target"] = iris.target
```

### 第一句：创建特征表格

```python
df = pd.DataFrame(iris.data, columns=iris.feature_names)
```

它做了两件事：

1. 使用 `iris.data` 中的数值作为表格内容；
2. 使用 `iris.feature_names` 作为四列的列名。

`df` 是 DataFrame 的常用变量名，可以理解为一张带有行号和列名的表格。

### 第二句：加入正确答案

```python
df["target"] = iris.target
```

这行代码新增名为 `target` 的一列，保存每朵花的真实类别。

此时表格有五行四列特征加一列目标，总共是 **150 行、5 列**。

### 查看表格

```python
print(df.head())
print(df.shape)
```

- `head()`：默认查看前 5 行；
- `shape`：查看表格的行数和列数。

表格开头类似：

```text
   sepal length (cm)  sepal width (cm)  petal length (cm)  petal width (cm)  target
0                5.1               3.5                1.4               0.2       0
1                4.9               3.0                1.4               0.2       0
2                4.7               3.2                1.3               0.2       0
3                4.6               3.1                1.5               0.2       0
4                5.0               3.6                1.4               0.2       0
```

---

## 7. 第四步：分出特征 X 和目标 y

```python
X = df.drop(columns=["target"])
y = df["target"]
```

### 为什么要把它们分开

模型需要明确区分两类信息：

- `X`：允许模型看到的输入信息；
- `y`：希望模型学会预测的正确答案。

在本例中：

```text
X = 花萼长度、花萼宽度、花瓣长度、花瓣宽度
y = 鸢尾花类别
```

### `drop` 做了什么

```python
X = df.drop(columns=["target"])
```

它表示去掉 `target` 列，把剩余四列交给 `X`。

这里的 `drop` 默认返回一个新表格，不会把原来的 `df` 改掉。因此，`df` 中仍然保留 `target` 列。

### `y` 是什么

```python
y = df["target"]
```

它单独取出目标列，得到一个包含 150 个数字标签的 Series。

可以检查：

```python
print(X.shape)
print(y.shape)
print(X.columns)
```

分别应表示：

- `X` 有 150 行、4 列；
- `y` 有 150 个标签；
- `X` 的列名是四个花朵特征。

---

## 8. 第五步：划分训练集和测试集

```python
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)
```

### 为什么需要训练集和测试集

训练集用于让模型学习；测试集不参与训练，用来模拟模型面对新数据时的表现。

如果只检查模型在训练数据上的表现，就无法判断它是不是仅仅记住了训练答案。

### 左边四个变量分别是什么

| 变量        | 含义         |
| --------- | ---------- |
| `X_train` | 训练集的四个输入特征 |
| `X_test`  | 测试集的四个输入特征 |
| `y_train` | 训练集的真实类别   |
| `y_test`  | 测试集的真实类别   |

训练时使用：

```python
X_train, y_train
```

评估时使用：

```python
X_test, y_test
```

注意左右顺序不能随意调换：`train_test_split` 会按照 `X_train、X_test、y_train、y_test` 的顺序返回结果。

### 三个参数分别是什么

#### `test_size=0.2`

表示把 20% 的数据作为测试集，剩余 80% 作为训练集。

Iris 一共有 150 条数据，因此：

```text
训练集：150 × 80% = 120 条
测试集：150 × 20% = 30 条
```

#### `random_state=42`

划分过程带有随机性。设置 `random_state` 后，每次运行都会得到相同的划分结果，方便练习和复现。

数字 `42` 没有特殊含义，改成其他整数也可以；重要的是在需要复现实验时保持它不变。

#### `stratify=y`

表示分层抽样，让训练集和测试集尽量保持相同的类别比例。

Iris 有三种花，每种各占三分之一。使用 `stratify=y` 后，训练集和测试集中的类别比例也会比较均衡。

### 查看划分结果

```python
print(X_train.shape)
print(X_test.shape)
```

结果应分别体现 120 条训练数据和 30 条测试数据，每条数据仍有 4 个特征。

---

## 9. 第六步：建立模型流水线

```python
model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)
```

可以把 `model` 想象成一条流水线：

```text
输入四个特征
    ↓
StandardScaler 标准化
    ↓
LogisticRegression 分类
    ↓
输出预测类别
```

### 什么是 `make_pipeline`

`make_pipeline` 会把多个步骤按顺序连接起来。

以后调用：

```python
model.fit(...)
```

流水线会先处理数据，再训练模型。

以后调用：

```python
model.predict(...)
```

流水线会先用相同规则处理新数据，再输出预测结果。

这样就不用手动分别调用标准化和分类模型。

### `StandardScaler()` 是做什么的

不同特征的数值范围和波动程度可能不同。标准化会把特征转换到更适合当前模型处理的数值尺度。

这里只需要记住：

```text
StandardScaler：处理数值尺度
LogisticRegression：完成分类
```

目前不需要推导标准化公式。

### `LogisticRegression(max_iter=1000)` 是什么

虽然名称中有“Regression”，但 `LogisticRegression` 在 sklearn 中是常用的**分类模型**。

`max_iter=1000` 表示允许模型进行较多的迭代计算，给模型足够机会完成训练。它可以减少因默认迭代次数不足而出现的收敛警告。

---

## 10. 第七步：训练模型

```python
model.fit(X_train, y_train)
```

这是整段代码中最重要的命令之一。

它可以读成：

> 使用训练集中的输入 `X_train` 和正确答案 `y_train`，训练 `model`。

执行 `fit` 后，流水线会：

1. 根据训练集学习标准化所需的参数；
2. 使用处理后的训练数据训练逻辑回归模型；
3. 把训练好的状态保存在 `model` 中。

### 为什么传入两个参数

- 第一个参数 `X_train`：模型看到的特征；
- 第二个参数 `y_train`：这些特征对应的真实答案。

测试集不能放在这里，因为测试集要留到最后评估。

固定记忆：

```python
模型.fit(训练特征, 训练答案)
```

---

## 11. 第八步：预测测试集

```python
y_pred = model.predict(X_test)
```

这行代码表示：让训练好的模型读取测试集特征，并给出预测类别。

- 输入：`X_test`，30 行、4 列；
- 输出：`y_pred`，30 个预测标签。

`y_pred` 中的每个数字对应一朵测试花的预测类别。

可以查看：

```python
print(y_pred)
```

可能看到由 `0、1、2` 组成的数组。

注意：

```text
y_test：测试集的真实答案
y_pred：模型对测试集的预测答案
```

固定记忆：

```python
预测结果 = 模型.predict(需要预测的特征)
```

---

## 12. 第九步：评估预测结果

### 计算准确率

```python
print("准确率：", accuracy_score(y_test, y_pred))
```

`accuracy_score` 会比较真实答案和预测答案：

```text
准确率 = 预测正确的数量 ÷ 测试样本总数量
```

例如，30 朵测试花中预测正确 27 朵：

```text
准确率 = 27 ÷ 30 = 0.9
```

也就是 90%。

这里两个参数的顺序是：

```python
accuracy_score(真实答案, 预测答案)
```

### 输出分类报告

```python
print(
    classification_report(
        y_test,
        y_pred,
        target_names=iris.target_names
    )
)
```

`target_names=iris.target_names` 会让报告显示类别名称，而不只是显示 `0、1、2`。

报告中常见字段的含义：

| 字段             | 当前只需掌握的含义                 |
| -------------- | ------------------------- |
| `precision`    | 被预测为某一类的样本中，有多少确实属于该类     |
| `recall`       | 某一类的真实样本中，有多少被成功找出来       |
| `f1-score`     | 综合 precision 和 recall 的指标 |
| `support`      | 每个类别在测试集中的真实样本数量          |
| `accuracy`     | 全部测试样本的整体准确率              |
| `macro avg`    | 对各指标直接按类别做简单平均            |
| `weighted avg` | 按各类别样本数量加权平均              |

第一次练习时，先看懂 `accuracy` 和 `support` 即可，其他指标后续再逐步熟悉。

---

## 13. 第十步：预测一朵新花

### 构造一行新数据

```python
new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)
```

四个数字的顺序必须与训练数据一致：

| 数值  | 对应特征 |
| --- | ---- |
| 5.1 | 花萼长度 |
| 3.5 | 花萼宽度 |
| 1.4 | 花瓣长度 |
| 0.2 | 花瓣宽度 |

### 为什么使用两层中括号

```python
[[5.1, 3.5, 1.4, 0.2]]
```

外层中括号表示整张表，内层中括号表示表中的一行。因此这里构造的是：

```text
1 行 × 4 列
```

如果只写一层中括号，pandas 对数据结构的理解可能不同，不利于明确表达“一行四列”。

### 为什么写 `columns=X.columns`

```python
columns=X.columns
```

它会直接复用训练数据的四个列名和顺序，避免新数据列名不一致或顺序写错。

### 进行预测

```python
prediction = model.predict(new_flower)
```

`predict` 返回的是一个数组。即使只预测一朵花，结果形式也类似：

```python
[0]
```

因此需要：

```python
prediction[0]
```

取出数组中的第一个预测结果。

### 把数字转换成花名

```python
print("预测类别：", iris.target_names[prediction[0]])
```

假设：

```python
prediction[0] == 0
```

那么：

```python
iris.target_names[0]
```

就会得到：

```text
setosa
```

整句代码的作用就是：取出预测数字，再找到对应的类别名称并打印。

---

## 14. 完整可运行代码

```python
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# 1. 读取数据
iris = load_iris()

# 2. 整理成表格，并加入目标列
df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)
df["target"] = iris.target

# 查看数据基本情况
print("数据形状：", df.shape)
print(df.head())

# 3. 分出特征 X 和目标 y
X = df.drop(columns=["target"])
y = df["target"]

# 4. 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("训练集形状：", X_train.shape)
print("测试集形状：", X_test.shape)

# 5. 建立模型流水线
model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

# 6. 训练模型
model.fit(X_train, y_train)

# 7. 预测测试集
y_pred = model.predict(X_test)

# 8. 评估模型
print("准确率：", accuracy_score(y_test, y_pred))
print(
    classification_report(
        y_test,
        y_pred,
        target_names=iris.target_names
    )
)

# 9. 构造一朵新花的数据
new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)

# 10. 预测新花并显示类别名称
prediction = model.predict(new_flower)
print("预测类别：", iris.target_names[prediction[0]])
```

运行后应看到：

1. 数据形状和前五行；
2. 训练集、测试集形状；
3. 测试集准确率；
4. 每个类别的分类报告；
5. 新样本的预测类别名称。

具体评分以本机实际运行输出为准，不需要死记准确率的数字。
