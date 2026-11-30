<h2 align="center">Iris 第二阶段：交叉验证与模型保存</h2>

##### 1. 下一阶段的学习方向

上一阶段已经完成：

- 读取 Iris 数据并整理成表格；
- 分出特征 `X` 和目标 `y`；
- 划分训练集与测试集；
- 使用 `Pipeline` 建立模型；
- 使用 `fit` 训练；
- 使用 `predict` 预测；
- 使用准确率评估模型。

本阶段仍然使用 Iris，不增加新的数据集，只学习两项新代码：

1. 使用交叉验证检查模型在训练集上的得分是否稳定；
2. 使用 `joblib` 保存模型，再重新加载模型进行预测。

完成本阶段后，再学习模型比较和回归代码。当前先把这一条流程写熟。

---

##### 2. 本阶段的整体流程

本阶段的代码顺序如下：

```text
读取数据
   ↓
分出 X 和 y
   ↓
划分训练集与测试集
   ↓
建立模型 Pipeline
   ↓
在训练集上进行交叉验证
   ↓
使用完整训练集训练最终模型
   ↓
在测试集上进行评估
   ↓
保存模型
   ↓
加载模型并预测新数据
```

与上一阶段相比，新增的是：

```text
交叉验证
保存模型
加载模型
```

其他代码仍然沿用上一阶段的写法。

---

##### 3. 第一部分：准备数据和模型

##### 导入工具

```python
import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
```

新增的导入只有两项：

| 代码 | 作用 |
| --- | --- |
| `import joblib` | 保存和加载训练好的模型 |
| `cross_val_score` | 在训练集上进行交叉验证并返回每次的得分 |

其他导入与上一阶段相同。

##### 读取并整理数据

```python
iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)
df["target"] = iris.target

X = df.drop(columns=["target"])
y = df["target"]
```

这段代码与上一阶段相同：

- `df`：包含四个特征和一个目标列的完整表格；
- `X`：四个输入特征；
- `y`：每朵花对应的目标标签。

##### 划分训练集和测试集

```python
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)
```

这里仍然将 80% 的数据作为训练集，20% 的数据作为测试集。

后面的交叉验证只使用：

```python
X_train, y_train
```

测试集继续留到最终评估时使用。

##### 建立模型

```python
model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)
```

`model` 仍然是一条包含标准化和逻辑回归的流水线。

此时只建立了模型结构，还没有调用 `fit` 完成最终训练。

---

##### 4. 第二部分：为什么要进行交叉验证

上一阶段只使用一次训练集和测试集划分，然后得到一个测试集准确率。

交叉验证会把训练集再分成若干份，让模型多次使用不同的数据组合进行训练和验证。

本教程设置为五次，每次都会得到一个准确率：

```text
训练集中的数据
   ↓
第 1 次训练和验证 → 得分 1
第 2 次训练和验证 → 得分 2
第 3 次训练和验证 → 得分 3
第 4 次训练和验证 → 得分 4
第 5 次训练和验证 → 得分 5
   ↓
查看五个得分、平均得分和标准差
```

交叉验证在代码中的主要作用，是观察模型在不同训练与验证组合下的表现，而不是只看一次划分的结果。

---

##### 5. 编写交叉验证代码

##### 完整的一句代码

```python
cv_scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)
```

##### 五个参数分别是什么

| 参数 | 本教程中的含义 |
| --- | --- |
| `model` | 需要验证的完整 Pipeline |
| `X_train` | 训练集的输入特征 |
| `y_train` | 训练集的真实标签 |
| `cv=5` | 进行五折交叉验证，返回五个得分 |
| `scoring="accuracy"` | 使用准确率作为评价指标 |

这里传入的是完整的 `model`，而不是单独传入 `LogisticRegression`。这样每次训练和验证时，标准化也会包含在 Pipeline 中。

##### 查看每次的得分

```python
print("五次交叉验证得分：", cv_scores)
```

`cv_scores` 中保存五个数字，每个数字都是一次验证得到的准确率。

##### 查看平均得分

```python
print("平均准确率：", cv_scores.mean())
```

`mean()` 会计算五个得分的平均值，用来概括这次交叉验证的整体表现。

##### 查看得分标准差

```python
print("准确率标准差：", cv_scores.std())
```

`std()` 用来观察五个得分的波动程度。

在本例中可以先这样理解：

- 平均准确率：五次验证的平均表现；
- 标准差较小：五次得分的波动较小；
- 标准差较大：五次得分的波动较大。

平均得分和标准差需要结合查看，不能只根据其中一个数字判断模型好坏。

---

##### 6. 交叉验证后还要训练最终模型

`cross_val_score` 返回的是验证得分，不会替我们完成最后的最终训练。

因此，交叉验证结束后仍然要写：

```python
model.fit(X_train, y_train)
```

这行代码会使用完整的 `X_train` 和 `y_train` 训练最终模型。

##### 在测试集上评估

```python
y_pred = model.predict(X_test)

print(
    "测试集准确率：",
    accuracy_score(y_test, y_pred)
)
```

这里仍然使用上一阶段的代码：

- `predict`：预测测试集；
- `accuracy_score`：比较真实答案和预测答案。

##### 两种准确率不要混淆

```text
交叉验证平均准确率：来自训练集内部的五次验证
测试集准确率：来自最后保留的测试集
```

它们来自不同的数据使用过程，数值不一定相同。

---

##### 7. 第三部分：保存模型

##### 保存完整 Pipeline

```python
joblib.dump(model, "iris_model.joblib")
```

这行代码包含三个部分：

| 部分 | 含义 |
| --- | --- |
| `joblib.dump` | 执行保存操作 |
| `model` | 要保存的完整 Pipeline |
| `"iris_model.joblib"` | 保存后的文件名 |

运行后，当前工作目录中会出现：

```text
iris_model.joblib
```

保存的是整个 `model`，其中包括：

```text
标准化步骤
LogisticRegression 分类模型
训练后得到的参数
```

不要只保存其中的分类器而遗漏标准化步骤。

##### 重新加载模型

```python
loaded_model = joblib.load("iris_model.joblib")
```

这行代码读取 `iris_model.joblib`，并把加载后的模型赋值给 `loaded_model`。

此时有两个变量：

- `model`：当前程序中训练出来的模型；
- `loaded_model`：从文件中重新加载的模型。

##### 保存文件的位置

如果保存和加载时都使用：

```python
"iris_model.joblib"
```

程序会到当前工作目录中寻找文件。

如果出现：

```text
FileNotFoundError: iris_model.joblib
```

需要检查文件是否在当前工作目录，或者改用正确的完整路径。

只加载自己生成或来自可信来源的模型文件。

---

##### 8. 检查加载后的模型能否预测

##### 构造新数据

```python
new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)
```

四个数字依次表示：

```text
花萼长度、花萼宽度、花瓣长度、花瓣宽度
```

`columns=X.columns` 用于保持列名和顺序一致。

##### 分别使用两个模型预测

```python
original_prediction = model.predict(new_flower)
loaded_prediction = loaded_model.predict(new_flower)

print("原模型预测：", original_prediction)
print("加载模型预测：", loaded_prediction)
```

正常情况下，两次输出应该相同，因为加载后的模型保留了训练后的参数。

##### 输出类别名称

```python
print(
    "预测类别：",
    iris.target_names[loaded_prediction[0]]
)
```

`loaded_prediction[0]` 取出第一个预测数字，`iris.target_names[...]` 将数字转换成类别名称。

---

##### 9. 单独编写预测脚本

保存模型的一个重要作用，是下次不必重新训练。

重新启动 Python 后，原来的 `model` 变量会消失，但 `iris_model.joblib` 文件仍然保留。

新建一个名为 `predict_iris.py` 的文件，写入：

```python
import pandas as pd
import joblib

# 加载已经训练好的完整 Pipeline
loaded_model = joblib.load("iris_model.joblib")

# 列名和顺序必须与训练时一致
feature_names = [
    "sepal length (cm)",
    "sepal width (cm)",
    "petal length (cm)",
    "petal width (cm)"
]

# Iris 中 0、1、2 对应的类别顺序
class_names = [
    "setosa",
    "versicolor",
    "virginica"
]

new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=feature_names
)

prediction = loaded_model.predict(new_flower)

print("预测数字：", prediction[0])
print("预测类别：", class_names[prediction[0]])
```

这段脚本不再需要：

```text
读取 Iris 数据集
划分训练集和测试集
交叉验证
训练模型
```

它只负责：

```text
加载模型 → 构造新数据 → 预测 → 输出结果
```

`feature_names` 必须按照训练时的顺序书写。新数据的四个数值也要与这四列一一对应。

---

##### 10. 第四部分：完整训练与保存代码

将下面的代码保存为 `iris_train_save.py`：

```python
import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# 1. 读取数据并整理成表格
iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)
df["target"] = iris.target

# 2. 分出特征 X 和目标 y
X = df.drop(columns=["target"])
y = df["target"]

# 3. 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# 4. 建立模型流水线
model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

# 5. 只在训练集上进行五折交叉验证
cv_scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)

print("五次交叉验证得分：", cv_scores)
print("平均准确率：", cv_scores.mean())
print("准确率标准差：", cv_scores.std())

# 6. 使用完整训练集训练最终模型
model.fit(X_train, y_train)

# 7. 在测试集上评估最终模型
y_pred = model.predict(X_test)

print(
    "测试集准确率：",
    accuracy_score(y_test, y_pred)
)

# 8. 保存完整 Pipeline
joblib.dump(model, "iris_model.joblib")

# 9. 重新加载模型
loaded_model = joblib.load("iris_model.joblib")

# 10. 构造一朵新花的数据
new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)

# 11. 分别使用原模型和加载后的模型预测
original_prediction = model.predict(new_flower)
loaded_prediction = loaded_model.predict(new_flower)

print("原模型预测：", original_prediction)
print("加载模型预测：", loaded_prediction)
print(
    "预测类别：",
    iris.target_names[loaded_prediction[0]]
)
```

运行后依次检查：

1. 是否输出五个交叉验证得分；
2. 是否输出平均准确率和标准差；
3. 是否输出测试集准确率；
4. 当前目录是否生成 `iris_model.joblib`；
5. 原模型与加载模型的预测是否一致。

具体得分以本机实际运行结果为准。

---

##### 11. 本阶段容易写错的地方

##### 把测试集放进交叉验证

本教程不要这样写：

```python
cross_val_score(model, X_test, y_test, cv=5)
```

应当使用训练集：

```python
cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)
```

测试集继续留给最终评估。

##### 交叉验证后忘记训练

只有下面这句还不够：

```python
cv_scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)
```

后面仍然需要：

```python
model.fit(X_train, y_train)
```

否则最终模型没有使用完整训练集完成训练。

##### 保存时只写文件名

错误写法：

```python
joblib.dump("iris_model.joblib")
```

正确写法需要同时提供模型和文件名：

```python
joblib.dump(model, "iris_model.joblib")
```

##### 加载后直接使用原模型变量

重新启动 Python 后，原来的 `model` 变量不再存在。

应当重新赋值：

```python
loaded_model = joblib.load("iris_model.joblib")
prediction = loaded_model.predict(new_flower)
```

##### 新数据的列顺序不一致

训练时的列顺序是：

```text
sepal length (cm)
sepal width (cm)
petal length (cm)
petal width (cm)
```

预测时也要保持相同顺序，不能随意交换花萼和花瓣特征。

---

##### 12. 默写骨架与练习顺序

##### 本阶段需要重点默写的三段代码

交叉验证：

```python
cv_scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)
```

训练最终模型并评估：

```python
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print(accuracy_score(y_test, y_pred))
```

保存和加载：

```python
joblib.dump(model, "iris_model.joblib")
loaded_model = joblib.load("iris_model.joblib")
```

##### 用一句话记住每段代码

| 代码 | 记忆提示 |
| --- | --- |
| `cross_val_score(...)` | 在训练集上验证多次 |
| `model.fit(...)` | 用完整训练集训练最终模型 |
| `joblib.dump(...)` | 把模型写入文件 |
| `joblib.load(...)` | 从文件读取模型 |
| `loaded_model.predict(...)` | 使用加载后的模型预测 |

##### 建议按这个顺序练习

1. 原样运行完整代码，确认生成 `iris_model.joblib`。
2. 修改 `cv=5` 为 `cv=3`，观察得分数量变化，再改回 `cv=5`。
3. 修改新花朵的四个数值，观察预测结果。
4. 关闭当前 Python 环境，单独运行 `predict_iris.py`。
5. 合上教程，按照“交叉验证、最终训练、测试评估、保存加载”的顺序尝试默写。

本阶段的掌握标准是：能够说清每段新增代码的作用，并能独立写出从交叉验证到保存、加载和预测的完整流程。

---

