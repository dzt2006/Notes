<h2 align="center">Iris 第三阶段：逻辑回归与随机森林模型比较</h2>

##### 1. 本节的学习目标

上一阶段已经学习：

- 使用 `cross_val_score` 在训练集上进行交叉验证；
- 查看每次得分、平均得分和标准差；
- 交叉验证结束后训练最终模型；
- 使用 `joblib` 保存和加载模型。

本节仍然使用 Iris，只增加一个模型比较流程：

1. 建立逻辑回归和随机森林两个模型；
2. 让它们使用相同的训练集、交叉验证折数和评价指标；
3. 根据训练集交叉验证的平均分选择模型；
4. 使用选中的模型训练最终模型；
5. 最后才使用测试集进行评估；
6. 保存选中的完整 Pipeline。

本节不涉及复杂的数学推导，重点是写熟模型比较代码。

---

##### 2. 核心概念：本节比较哪两个模型

##### 逻辑回归

```python
LogisticRegression(max_iter=1000)
```

逻辑回归是上一阶段使用的分类模型，本节继续将它作为线性模型基线。

它通常与 `StandardScaler` 放在同一条 Pipeline 中：

```python
make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)
```

##### 随机森林分类器

```python
RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)
```

随机森林是本节新增的分类模型，它通过组合多棵决策树完成分类。

当前只需要认识三个参数：

| 参数 | 含义 |
| --- | --- |
| `n_estimators=100` | 建立并使用 100 棵树 |
| `random_state=42` | 固定随机性，方便复现结果 |
| `n_jobs=-1` | 允许使用所有可用的处理器核心 |

随机森林不依赖特征标准化，因此本节可以这样建立 Pipeline：

```python
make_pipeline(
    RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)
```

这里保留 `make_pipeline`，是为了让两个模型都采用统一的 Pipeline 结构，方便后面的循环代码。

##### 本节的比较原则

两个模型必须使用相同的：

```text
训练集 X_train、y_train
交叉验证折数 cv=5
评价指标 scoring="accuracy"
```

不能让一个模型使用准确率、另一个模型使用其他指标，然后直接比较两个数字。

---

##### 3. 关键步骤：本节的完整流程

```text
读取数据并整理成表格
   ↓
分出 X 和 y
   ↓
划分训练集与测试集
   ↓
分别建立逻辑回归和随机森林 Pipeline
   ↓
把两个模型放进字典
   ↓
循环进行相同的交叉验证
   ↓
保存每个模型的平均交叉验证得分
   ↓
选择平均得分最高的模型名称
   ↓
取出对应的 Pipeline 并训练最终模型
   ↓
使用测试集进行最终评估
   ↓
保存选中的模型
```

测试集不参与前面的模型选择。

---

##### 4. 准备数据与两个模型

##### 导入工具

```python
import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
```

与上一阶段相比，新增的是：

```python
from sklearn.ensemble import RandomForestClassifier
```

##### 读取并划分数据

```python
iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)
df["target"] = iris.target

X = df.drop(columns=["target"])
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)
```

这段代码与上一阶段相同：

- `X`：四个花朵特征；
- `y`：花朵类别；
- `X_train、y_train`：训练集，也用于本节的交叉验证；
- `X_test、y_test`：测试集，留到模型确定后使用。

##### 建立逻辑回归 Pipeline

```python
logistic_model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)
```

变量名 `logistic_model` 表示逻辑回归模型流水线。

##### 建立随机森林 Pipeline

```python
forest_model = make_pipeline(
    RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)
```

变量名 `forest_model` 表示随机森林模型流水线。

##### 把两个模型放进字典

```python
models = {
    "逻辑回归": logistic_model,
    "随机森林": forest_model
}
```

这个字典保存两组对应关系：

| 字典的键 | 字典的值 |
| --- | --- |
| `逻辑回归` | `logistic_model` |
| `随机森林` | `forest_model` |

键是模型名称，值是对应的 Pipeline。

---

##### 5. 循环比较两个模型

##### 先建立保存结果的字典

```python
cv_results = {}
```

`cv_results` 先是一个空字典，后面用来保存：

```text
模型名称 → 平均交叉验证得分
```

##### 编写循环

```python
for name, current_model in models.items():
    ...
```

`...` 这里表示循环体，下一小节会补全具体代码。

这行代码每次从 `models` 中同时取出：

- `name`：模型名称；
- `current_model`：当前要验证的 Pipeline。

循环会先处理逻辑回归，再处理随机森林。

##### 在循环中进行交叉验证

```python
for name, current_model in models.items():
    scores = cross_val_score(
        current_model,
        X_train,
        y_train,
        cv=5,
        scoring="accuracy"
    )

    print("模型：", name)
    print("五次得分：", scores)
    print("平均得分：", scores.mean())
    print("标准差：", scores.std())
```

两个模型使用完全相同的：

```text
X_train、y_train、cv=5、scoring="accuracy"
```

`current_model` 会依次替换成两个不同的 Pipeline，因此不需要把交叉验证代码复制两遍。

##### 保存平均分

```python
cv_results[name] = scores.mean()
```

这行代码把当前模型的名称和平均分保存到 `cv_results` 中。

循环结束后，字典结构类似：

```text
逻辑回归 → 平均得分 1
随机森林 → 平均得分 2
```

这里只把平均分保存下来，是因为下一步主要使用平均分选择模型。五次得分和标准差已经在循环中打印出来，方便一起查看。

---

##### 6. 选择交叉验证平均分最高的模型

##### 选择模型名称

```python
best_name = max(
    cv_results,
    key=cv_results.get
)
```

这句代码需要分成三部分理解：

| 部分 | 含义 |
| --- | --- |
| `cv_results` | 要检查的字典 |
| `key=cv_results.get` | 按照字典中每个名称对应的平均分进行比较 |
| `best_name` | 保存平均分最高的模型名称 |

`max` 返回的是字典的键，也就是模型名称，不是模型本身。

##### 打印选择结果

```python
print("选中的模型：", best_name)
```

##### 取出对应的 Pipeline

```python
best_model = models[best_name]
```

如果 `best_name` 是：

```text
随机森林
```

那么：

```python
models[best_name]
```

就会取出 `forest_model`。

如果逻辑回归的平均分更高，则会取出 `logistic_model`。

此时取出的 Pipeline 还需要调用 `fit`，才能成为最终训练好的模型。

---

##### 7. 训练最终模型并使用测试集评估

##### 训练选中的模型

```python
best_model.fit(X_train, y_train)
```

这里使用完整的训练集训练最终模型。

前面的 `cross_val_score` 只负责计算验证得分，不会把当前 `best_model` 训练成最终模型。

##### 预测测试集

```python
y_pred = best_model.predict(X_test)
```

##### 计算测试集准确率

```python
print(
    "测试集准确率：",
    accuracy_score(y_test, y_pred)
)
```

##### 输出分类报告

```python
print(
    classification_report(
        y_test,
        y_pred,
        target_names=iris.target_names
    )
)
```

到这里才使用测试集，因为模型已经根据训练集交叉验证结果确定。

如果反复查看哪个模型在测试集上得分更高，再根据测试集结果修改选择，测试集就参与了模型选择。

---

##### 8. 保存选中的模型并预测新数据

##### 保存模型

```python
joblib.dump(best_model, "iris_best_model.joblib")
```

保存的是经过 `fit` 训练后的完整 Pipeline，其中包括对应的预处理步骤和分类模型。

##### 加载模型

```python
loaded_model = joblib.load("iris_best_model.joblib")
```

##### 构造新数据并预测

```python
new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)

prediction = loaded_model.predict(new_flower)

print(
    "预测类别：",
    iris.target_names[prediction[0]]
)
```

新数据的四个特征仍然依次表示：

```text
花萼长度、花萼宽度、花瓣长度、花瓣宽度
```

保存和加载时只使用自己生成或来自可信来源的模型文件。

---

##### 9. 完整可运行代码

将下面代码保存为 `iris_compare_models.py`：

```python
import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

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

# 4. 建立逻辑回归 Pipeline
logistic_model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

# 5. 建立随机森林 Pipeline
forest_model = make_pipeline(
    RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)

# 6. 把两个模型放进同一个字典
models = {
    "逻辑回归": logistic_model,
    "随机森林": forest_model
}

# 7. 使用相同的训练集和设置进行交叉验证
cv_results = {}

for name, current_model in models.items():
    scores = cross_val_score(
        current_model,
        X_train,
        y_train,
        cv=5,
        scoring="accuracy"
    )

    cv_results[name] = scores.mean()

    print("模型：", name)
    print("五次得分：", scores)
    print("平均得分：", scores.mean())
    print("标准差：", scores.std())

# 8. 选择平均交叉验证得分最高的模型名称
best_name = max(
    cv_results,
    key=cv_results.get
)

print("选中的模型：", best_name)

# 9. 取出对应的 Pipeline 并训练最终模型
best_model = models[best_name]
best_model.fit(X_train, y_train)

# 10. 使用测试集进行最终评估
y_pred = best_model.predict(X_test)

print(
    "测试集准确率：",
    accuracy_score(y_test, y_pred)
)

print(
    classification_report(
        y_test,
        y_pred,
        target_names=iris.target_names
    )
)

# 11. 保存并重新加载选中的模型
joblib.dump(best_model, "iris_best_model.joblib")
loaded_model = joblib.load("iris_best_model.joblib")

# 12. 使用加载后的模型预测新数据
new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)

prediction = loaded_model.predict(new_flower)

print(
    "预测类别：",
    iris.target_names[prediction[0]]
)
```

运行后依次检查：

1. 是否分别输出两个模型的五次交叉验证得分；
2. 是否输出两个模型的平均分和标准差；
3. 是否输出选中的模型名称；
4. 是否输出最终测试集准确率和分类报告；
5. 是否生成 `iris_best_model.joblib`；
6. 是否输出新样本的预测类别。

具体哪个模型被选中，以本机交叉验证结果为准，不需要提前假定随机森林一定更好。

---

##### 10. 注意事项

##### 不要用测试集选择模型

本节的顺序是：

```text
训练集交叉验证 → 选择模型 → 训练最终模型 → 测试集评估
```

不要改成：

```text
反复比较测试集得分 → 选择模型
```

后者会让测试集参与选择，最终测试分数就更像用于选择模型的分数，而不是独立评估结果。

##### 两个模型的比较条件要一致

以下内容必须保持一致：

```python
X_train, y_train
cv=5
scoring="accuracy"
```

如果使用不同的数据、折数或指标，平均分就不能直接按本节的方式比较。

##### 平均分和标准差要一起看

```python
print("平均得分：", scores.mean())
print("标准差：", scores.std())
```

平均分用于概括整体表现，标准差用于观察得分波动。

平均分很高但波动很大，或者两个模型平均分非常接近，都不应该只凭一个很小的差距下结论。

##### 逻辑回归有标准化，随机森林没有，并不是比较条件不公平

```text
逻辑回归：StandardScaler → LogisticRegression
随机森林：RandomForestClassifier
```

标准化是逻辑回归 Pipeline 的处理步骤，随机森林不依赖特征标准化。

两者仍然使用相同的训练数据和交叉验证设置。

##### `cross_val_score` 不会完成最终训练

循环中的交叉验证用于计算得分。

选好模型后仍然要写：

```python
best_model = models[best_name]
best_model.fit(X_train, y_train)
```

##### `max` 返回的是名称，不是模型

```python
best_name = max(cv_results, key=cv_results.get)
```

这里得到的是模型名称。

后面还需要：

```python
best_model = models[best_name]
```

才能取出对应的 Pipeline。

##### 不要根据 Iris 得出所有数据上的结论

本节是在 Iris 上练习模型比较代码。

不同数据集上，两个模型的表现可能不同。本节的代码流程可以复用，但不能直接照搬“Iris 上哪个模型更好”的结论。

---

##### 11. 小结

本节完成了从单模型训练到两个模型比较的扩展。

核心过程可以概括为：

```text
两个模型放进字典
   ↓
循环进行相同的交叉验证
   ↓
保存平均分
   ↓
max 选出名称
   ↓
根据名称取出 Pipeline
   ↓
fit 训练最终模型
   ↓
测试集评估
   ↓
保存模型
```

本节新增代码的重点：

| 代码 | 作用 |
| --- | --- |
| `models.items()` | 同时取出模型名称和对应 Pipeline |
| `cv_results[name] = scores.mean()` | 保存当前模型的平均分 |
| `max(cv_results, key=cv_results.get)` | 找到平均分最高的模型名称 |
| `models[best_name]` | 根据名称取出 Pipeline |
| `best_model.fit(...)` | 训练最终选中的模型 |

---

##### 12. 默写骨架与练习顺序

##### 重点默写的模型比较代码

```python
models = {
    "逻辑回归": logistic_model,
    "随机森林": forest_model
}

cv_results = {}

for name, current_model in models.items():
    scores = cross_val_score(
        current_model,
        X_train,
        y_train,
        cv=5,
        scoring="accuracy"
    )
    cv_results[name] = scores.mean()

best_name = max(cv_results, key=cv_results.get)
best_model = models[best_name]

best_model.fit(X_train, y_train)
y_pred = best_model.predict(X_test)
```

##### 建议按这个顺序练习

1. 原样运行完整代码，确认两个模型都输出交叉验证结果。
2. 检查 `best_name` 是否来自 `cv_results`，而不是来自测试集。
3. 检查 `best_model` 是否在选中后执行了 `fit`。
4. 修改新花朵的四个数值，观察预测结果。
5. 合上笔记，按照“建立字典、循环验证、选择名称、取出模型、训练评估”的顺序尝试默写。

本节的掌握标准是：能够独立写出两个模型使用相同条件进行交叉验证的代码，并说清测试集为什么必须留到模型确定之后使用。

---

