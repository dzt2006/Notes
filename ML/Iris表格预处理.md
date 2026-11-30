<h2 align="center">第五阶段：表格预处理——缺失值与类别特征</h2>

##### 1. 本阶段的目标、范围和主要步骤

前面的 Iris 示例有一个明显特点：

```text
所有输入特征都是数值；
原始数据没有缺失值；
不需要处理类别文本。
```

真实表格通常不会这么干净，常见情况包括：

- 数值列里有缺失值；
- 类别列里有缺失值；
- 类别列是文本，例如城市、性别、产品类型；
- 有些列不适合直接进入模型，例如 ID；
- 训练数据和新数据的列名或顺序可能不一致。

本阶段的目标是写熟下面这套预处理流程：

```text
读取表格
   ↓
分出 X 和 y
   ↓
识别数值特征和类别特征
   ↓
数值特征：填补缺失值并标准化
   ↓
类别特征：填补缺失值并独热编码
   ↓
使用 ColumnTransformer 合并两组处理
   ↓
把预处理和模型放进同一条 Pipeline
   ↓
训练、交叉验证、测试评估
   ↓
保存模型并预测新数据
```

本阶段只使用一个逻辑回归分类模型，不再比较多个模型。重点不是模型本身，而是预处理代码。

---

##### 2. 本节使用的表格

为了同时包含缺失值、数值列和类别列，本节构造一个包含 20 行数据的小型表格。

##### 表格字段

| 列名 | 类型 | 是否作为特征 |
| --- | --- | --- |
| `age` | 数值 | 是 |
| `income` | 数值 | 是 |
| `city` | 类别 | 是 |
| `target` | 目标标签 | 不作为特征 |

表格含义可以理解为：

```text
age：年龄
income：收入
city：所在城市
target：分类目标，0 或 1
```

##### 构造表格

```python
import numpy as np
import pandas as pd

df = pd.DataFrame(
    {
        "age": [
            23, np.nan, 35, 45, 31, 29, np.nan, 38,
            41, 27, 33, 36, np.nan, 44, 26, 30,
            39, np.nan, 28, 34
        ],
        "income": [
            5200, np.nan, 8600, 12000, 7100, 6400, np.nan, 9800,
            10500, 5900, 7600, 8900, np.nan, 11800, 5700, 6800,
            9200, np.nan, 6100, 7500
        ],
        "city": [
            "北京", "上海", np.nan, "广州", "北京", "上海",
            "广州", np.nan, "北京", "上海", "广州", "北京",
            "上海", np.nan, "上海", "北京", "广州", "上海",
            np.nan, "北京"
        ],
        "target": [
            0, 1, 0, 1, 0, 1, 0, 1,
            0, 1, 0, 1, 0, 1, 0, 1,
            0, 1, 0, 1
        ]
    }
)
```

`np.nan` 表示缺失值。

##### 查看缺失情况

```python
print(df.isna().sum())
```

输出会显示每一列的缺失值数量。

本例中的 `age`、`income` 和 `city` 都存在缺失值，正好用于练习两类不同的填补方式。

##### 本节数据的定位

这张表只有 20 行，主要是为了练习预处理代码。

它的交叉验证得分和测试集结果不用于得出模型好坏的结论，本节的目标是写熟流程。

---

##### 3. 核心概念：为什么要区分数值特征和类别特征

##### 数值特征

本节中：

```text
age
income
```

是数值特征。

数值特征通常可以：

```text
填补缺失值
标准化
```

例如：

```text
年龄 23、35、44
收入 5200、8600、12000
```

这些数字可以直接进行数值计算。

##### 类别特征

本节中：

```text
city
```

是类别特征。

类别特征表示“属于哪一类”，例如：

```text
北京
上海
广州
```

这些文字本身没有大小顺序，不能像数值一样直接计算。

因此需要把类别转换成模型能使用的形式，本节使用独热编码。

---

##### 4. 核心概念：数值特征预处理

数值特征的完整处理是：

```text
缺失值填补 → 标准化
```

##### 缺失值填补

```python
SimpleImputer(strategy="median")
```

`SimpleImputer` 用来填补缺失值。

`strategy="median"` 表示使用这一列的中位数填补缺失值。

例如，如果 `age` 列中缺失了一些值，就先计算 `age` 列已有数值的中位数，再用这个中位数填入缺失位置。

##### 标准化

```python
StandardScaler()
```

`StandardScaler` 用来调整数值特征的尺度。

`age` 的数值范围可能是：

```text
20 到 50
```

而 `income` 的数值范围可能是：

```text
5000 到 12000
```

标准化后，两列会被转换到更适合当前模型的数值尺度。

##### 组合成数值预处理 Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)
```

这里的 `numeric_transformer` 表示一组专门处理数值列的流程。

---

##### 5. 核心概念：类别特征预处理

类别特征的完整处理是：

```text
缺失值填补 → 独热编码
```

##### 类别缺失值填补

```python
SimpleImputer(strategy="most_frequent")
```

`most_frequent` 表示使用这一列中出现次数最多的值填补缺失值。

例如，如果 `city` 列中 `北京` 出现次数最多，缺失的 `city` 就可能被填成 `北京`。

##### 独热编码

```python
OneHotEncoder(handle_unknown="ignore")
```

独热编码会把一个类别列变成多个 0/1 列。

例如：

```text
city = 北京
```

可以转换为：

```text
city_北京 = 1
city_上海 = 0
city_广州 = 0
```

如果：

```text
city = 上海
```

则可以转换为：

```text
city_北京 = 0
city_上海 = 1
city_广州 = 0
```

这样模型就可以使用数值形式的 0 和 1，而不是直接使用文字。

##### `handle_unknown="ignore"` 的作用

如果训练数据中只有：

```text
北京、上海、广州
```

而新数据中出现了：

```text
深圳
```

`handle_unknown="ignore"` 会让编码器忽略这个没见过的类别，而不是直接报错。

##### 组合成类别预处理 Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ]
)
```

`categorical_transformer` 表示一组专门处理类别列的流程。

---

##### 6. 关键步骤：识别数值列和类别列

##### 分出 X 和 y

```python
X = df.drop(columns=["target"])
y = df["target"]
```

`target` 是目标标签，不能作为输入特征。

##### 识别数值特征

```python
numeric_features = X.select_dtypes(include=["number"]).columns
```

这行代码会从 `X` 中选择数值类型的列。

本节得到：

```text
age
income
```

##### 识别类别特征

```python
categorical_features = X.select_dtypes(exclude=["number"]).columns
```

这行代码会从 `X` 中选择非数值类型的列。

本节得到：

```text
city
```

##### 查看识别结果

```python
print("数值特征：", numeric_features.tolist())
print("类别特征：", categorical_features.tolist())
```

预期输出类似：

```text
数值特征： ['age', 'income']
类别特征： ['city']
```

`tolist()` 只是把 pandas 的列名对象转换成普通列表，便于查看。

---

##### 7. 关键步骤：用 ColumnTransformer 合并两组处理

现在已经有了两套预处理流程：

```text
numeric_transformer：处理 age、income
categorical_transformer：处理 city
```

需要用 `ColumnTransformer` 把它们合并起来。

```python
from sklearn.compose import ColumnTransformer

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat", categorical_transformer, categorical_features)
    ]
)
```

##### 参数含义

| 参数 | 含义 |
| --- | --- |
| `transformers` | 预处理规则列表 |
| `"num"` | 数值预处理的名称 |
| `numeric_transformer` | 数值预处理流程 |
| `numeric_features` | 需要数值预处理的列 |
| `"cat"` | 类别预处理的名称 |
| `categorical_transformer` | 类别预处理流程 |
| `categorical_features` | 需要类别预处理的列 |

`ColumnTransformer` 的作用可以概括为：

```text
age、income → numeric_transformer
city → categorical_transformer
```

处理完成后，它会把两组结果合并成模型可以使用的特征。

---

##### 8. 关键步骤：把预处理和模型放进同一条 Pipeline

##### 建立完整模型 Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

model = Pipeline(
    steps=[
        ("preprocess", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000))
    ]
)
```

完整流程变成：

```text
X
   ↓
ColumnTransformer
   ↓
数值填补、数值标准化、类别填补、类别独热编码
   ↓
LogisticRegression
   ↓
预测 target
```

##### 为什么不直接手动处理整个 X

不推荐写成：

```text
先对全部 X 填补缺失值和编码
再划分训练集和测试集
```

这样做的风险是：

```text
预处理步骤可能提前使用测试数据中的信息
```

例如，中位数、众数和标准化参数如果在划分前计算，测试集的信息就会参与这些参数的计算。

正确做法是把预处理放进 `Pipeline`，然后每次训练时只从训练数据中学习这些参数。

---

##### 9. 关键步骤：划分数据并进行交叉验证

##### 划分训练集和测试集

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)
```

本节是分类任务，目标 `y` 是 0 和 1，因此保留：

```python
stratify=y
```

##### 在训练集上进行交叉验证

```python
from sklearn.model_selection import cross_val_score

cv_scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)

print("五次交叉验证得分：", cv_scores)
print("平均准确率：", cv_scores.mean())
print("标准差：", cv_scores.std())
```

交叉验证会多次执行下面这套流程：

```text
取一份训练数据
   ↓
学习缺失值填补参数
学习标准化参数
学习独热编码类别
   ↓
训练模型
   ↓
在验证数据上得分
```

因为预处理在 Pipeline 内，所以每一折都会重新从当前训练数据中学习预处理参数。

---

##### 10. 关键步骤：训练、评估、保存和预测新数据

##### 训练最终模型

```python
model.fit(X_train, y_train)
```

##### 预测测试集

```python
y_pred = model.predict(X_test)
```

##### 评估

```python
from sklearn.metrics import accuracy_score, classification_report

print("测试集准确率：", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))
```

##### 保存模型

```python
import joblib

joblib.dump(model, "mixed_table_model.joblib")
```

保存的是完整 Pipeline，包括：

```text
数值预处理
类别预处理
逻辑回归模型
```

##### 加载模型

```python
loaded_model = joblib.load("mixed_table_model.joblib")
```

##### 构造新数据

```python
new_row = pd.DataFrame(
    [[32, 8600, "上海"]],
    columns=X.columns
)
```

三个数值依次对应：

```text
age = 32
income = 8600
city = 上海
```

##### 预测新数据

```python
prediction = loaded_model.predict(new_row)

print("预测结果：", prediction[0])
```

如果新数据中的 `city` 是训练时没有见过的城市，`OneHotEncoder(handle_unknown="ignore")` 会忽略这个未知类别。

---

##### 11. 完整可运行代码

将下面代码保存为 `table_preprocessing.py`：

```python
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# 1. 构造包含数值、类别和缺失值的小型表格
df = pd.DataFrame(
    {
        "age": [
            23, np.nan, 35, 45, 31, 29, np.nan, 38,
            41, 27, 33, 36, np.nan, 44, 26, 30,
            39, np.nan, 28, 34
        ],
        "income": [
            5200, np.nan, 8600, 12000, 7100, 6400, np.nan, 9800,
            10500, 5900, 7600, 8900, np.nan, 11800, 5700, 6800,
            9200, np.nan, 6100, 7500
        ],
        "city": [
            "北京", "上海", np.nan, "广州", "北京", "上海",
            "广州", np.nan, "北京", "上海", "广州", "北京",
            "上海", np.nan, "上海", "北京", "广州", "上海",
            np.nan, "北京"
        ],
        "target": [
            0, 1, 0, 1, 0, 1, 0, 1,
            0, 1, 0, 1, 0, 1, 0, 1,
            0, 1, 0, 1
        ]
    }
)

# 2. 查看缺失值
print(df.isna().sum())

# 3. 分出特征和目标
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

# 5. 自动识别数值列和类别列
numeric_features = X.select_dtypes(include=["number"]).columns
categorical_features = X.select_dtypes(exclude=["number"]).columns

print("数值特征：", numeric_features.tolist())
print("类别特征：", categorical_features.tolist())

# 6. 建立数值预处理流程
numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)

# 7. 建立类别预处理流程
categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ]
)

# 8. 合并两组预处理
preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat", categorical_transformer, categorical_features)
    ]
)

# 9. 建立包含预处理和分类模型的完整 Pipeline
model = Pipeline(
    steps=[
        ("preprocess", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000))
    ]
)

# 10. 在训练集上进行交叉验证
cv_scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)

print("五次交叉验证得分：", cv_scores)
print("平均准确率：", cv_scores.mean())
print("标准差：", cv_scores.std())

# 11. 训练最终模型
model.fit(X_train, y_train)

# 12. 预测并评估测试集
y_pred = model.predict(X_test)

print("测试集准确率：", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# 13. 保存并重新加载完整 Pipeline
joblib.dump(model, "mixed_table_model.joblib")
loaded_model = joblib.load("mixed_table_model.joblib")

# 14. 构造新数据并预测
new_row = pd.DataFrame(
    [[32, 8600, "上海"]],
    columns=X.columns
)

prediction = loaded_model.predict(new_row)

print("预测结果：", prediction[0])
```

运行后依次检查：

1. 是否打印每列缺失值数量；
2. 是否正确识别出数值特征和类别特征；
3. 是否输出五次交叉验证得分；
4. 是否输出测试集准确率和分类报告；
5. 是否生成 `mixed_table_model.joblib`；
6. 新数据是否输出一个预测类别。

---

##### 12. 注意事项

##### 目标列缺失不能交给本节的 X 预处理器处理

本节的 Pipeline 只处理 `X`，不处理目标 `y`。

如果目标列也有缺失值，常见处理方式是先删除这些行：

```python
df = df.dropna(subset=["target"])
```

不要把目标缺失值也交给 `SimpleImputer` 自动填补后再训练，这会让部分“正确答案”变成人为制造的答案。

##### 不要先处理全部数据再划分

推荐顺序：

```text
划分训练集和测试集
   ↓
在 Pipeline 内学习预处理参数
```

不推荐：

```text
先用全部数据填补和编码
   ↓
再划分训练集和测试集
```

后者容易造成数据泄漏。

##### 新数据的列名和顺序要与训练时一致

正确写法：

```python
new_row = pd.DataFrame(
    [[32, 8600, "上海"]],
    columns=X.columns
)
```

不能随意交换列的顺序，例如把城市写成第一列。

##### ID 列不适合自动独热编码

如果表格里有：

```text
user_id
order_id
```

这类列通常不代表有意义的类别关系，应在建立 `X` 前删除。

不能因为它是文本或数字，就直接让它进入独热编码。

##### `handle_unknown="ignore"` 不是万能理由

它可以避免新类别直接报错，但训练后遇到大量从未见过的类别时，模型通常会缺少有效信息。

新数据中的类别仍然需要检查。

##### 数值列和类别列的填补策略不要机械照搬

本节使用：

```text
数值列：中位数
类别列：众数
```

真实项目中，填补方式可能需要根据数据含义和任务目标调整。

本节先把最常见的默认写法练熟。

##### 小数据集的得分不稳定

本节表格只有 20 行，因此交叉验证和测试集得分会有明显波动。

本节只关注代码流程是否正确，不比较模型好坏。

---

##### 13. 小结

本节完成了从纯数值 Iris 表格到混合类型表格的过渡。

核心流程是：

```text
X 中同时存在数值列和类别列
   ↓
select_dtypes 识别两类列
   ↓
数值列：中位数填补 + 标准化
   ↓
类别列：众数填补 + 独热编码
   ↓
ColumnTransformer 合并处理
   ↓
Pipeline 保存完整流程
   ↓
训练、交叉验证、测试评估
   ↓
保存模型并预测新数据
```

本节最重要的原则是：

```text
预处理必须放在 Pipeline 内；
训练时只从训练数据学习预处理参数；
测试集和新数据使用已经学到的参数；
目标列不能进入 X。
```

---

##### 14. 默写骨架与练习顺序

##### 本节需要重点默写的代码

识别列类型：

```python
numeric_features = X.select_dtypes(include=["number"]).columns
categorical_features = X.select_dtypes(exclude=["number"]).columns
```

两组预处理：

```python
numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ]
)
```

合并并建模：

```python
preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat", categorical_transformer, categorical_features)
    ]
)

model = Pipeline(
    steps=[
        ("preprocess", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000))
    ]
)
```

##### 建议按这个顺序练习

1. 原样运行完整代码，确认列类型识别正确。
2. 查看输出的缺失值数量，确认哪些列被填补。
3. 把新数据的城市改成 `深圳`，确认代码不会因为未见过的类别报错。
4. 尝试删除 `target` 缺失值的写法，并思考为什么它不放在 Pipeline 中。
5. 合上笔记，按照“识别列类型、建立两组处理、合并、建模、训练、评估、保存”的顺序尝试默写。

本节的掌握标准是：给一张包含数值列、类别列和缺失值的小表格，能够独立写出完整 Pipeline，并正确预测新数据。

---

