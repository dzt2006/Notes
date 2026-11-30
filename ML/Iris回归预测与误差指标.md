<h2 align="center">Iris 第四阶段：回归预测与误差指标</h2>

##### 1. 本节的学习目标

前面的章节都在预测离散类别，例如判断一朵花属于哪一种鸢尾花。

本节改为预测一个连续数值：

> 根据花萼长度、花萼宽度和花瓣宽度，预测这朵花的花瓣长度。

这类任务称为回归。

本节只学习四项新内容：

1. 从数值表格中取出连续目标；
2. 建立 Ridge 和随机森林回归模型；
3. 使用 MAE、RMSE 和 R² 评估预测结果；
4. 在训练集上使用带负号的交叉验证得分选择模型。

模型保存、测试集评估和 Pipeline 的基本写法不再重复展开。

---

##### 2. 核心概念：分类与回归有什么不同

##### 分类预测类别

```text
输入：花朵的四个特征
输出：setosa、versicolor 或 virginica
```

分类模型输出离散标签，上一节使用的是：

```python
LogisticRegression
RandomForestClassifier
```

##### 回归预测数值

```text
输入：花萼长度、花萼宽度、花瓣宽度
输出：花瓣长度，例如 1.4 厘米
```

回归模型输出连续数值，本节使用的是：

```python
Ridge
RandomForestRegressor
```

##### 本节为什么还可以使用 Iris

Iris 的四个特征本身都是连续数值。

把其中的“花瓣长度”取出来作为目标 `y`，剩下的三列作为特征 `X`，就可以构造一个回归任务。

```text
X：花萼长度、花萼宽度、花瓣宽度
y：花瓣长度
```

注意，本节不使用 `iris.target`，因为其中保存的是三种花的分类标签，不是要预测的花瓣长度。

---

##### 3. 核心概念：Ridge 与随机森林回归

##### Ridge 回归

```python
Ridge(alpha=1.0)
```

Ridge 是一种线性回归模型，适合作为本节的线性模型基线。

当前只需要认识：

```text
alpha=1.0：控制正则化强度的参数
```

Ridge 通常与 `StandardScaler` 放在同一条 Pipeline 中：

```python
make_pipeline(
    StandardScaler(),
    Ridge(alpha=1.0)
)
```

##### 随机森林回归

```python
RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)
```

`RandomForestRegressor` 与前面的 `RandomForestClassifier` 名称相近，但任务不同：

| 模型 | 输出 |
| --- | --- |
| `RandomForestClassifier` | 离散类别 |
| `RandomForestRegressor` | 连续数值 |

随机森林回归不依赖特征标准化，因此本节写成：

```python
make_pipeline(
    RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)
```

---

##### 4. 核心概念：MAE、RMSE 和 R²

##### MAE：平均绝对误差

```python
mean_absolute_error(y_test, y_pred)
```

MAE 表示预测值与真实值之间的平均绝对偏差。

如果目标单位是厘米，MAE 的单位也是厘米。

```text
MAE 越小 → 平均绝对偏差越小
```

##### RMSE：均方根误差

本节先用下面的代码计算 MSE，再取平方根得到 RMSE：

```python
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
```

RMSE 的单位也与目标相同。

它对较大的误差惩罚更明显，因此可以与 MAE 一起查看：

```text
RMSE 越小 → 预测误差整体越小
RMSE 明显大于 MAE → 可能存在一些较大的误差
```

##### R²：回归拟合程度指标

```python
r2_score(y_test, y_pred)
```

R² 用于衡量预测值对真实值的拟合程度：

```text
R² 越接近 1 → 通常表示拟合越好
```

R² 不是分类准确率，不能直接理解为“预测正确的百分比”。在测试集上，R² 也可能为负数。

---

##### 5. 关键步骤：准备回归数据

##### 导入工具

```python
import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
```

##### 读取四个数值特征

```python
iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)
```

这里没有加入：

```python
df["target"] = iris.target
```

因为本节的目标是花瓣长度，而不是原来的分类标签。

##### 指定连续目标

```python
target_name = "petal length (cm)"

y = df[target_name]
X = df.drop(columns=[target_name])
```

变量含义如下：

| 变量 | 内容 |
| --- | --- |
| `target_name` | 要预测的列名，即花瓣长度 |
| `y` | 连续的花瓣长度数值 |
| `X` | 花萼长度、花萼宽度、花瓣宽度三列特征 |

`drop(columns=[target_name])` 很重要，它把目标列从 `X` 中删除，避免模型直接看到答案。

##### 划分训练集和测试集

```python
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)
```

这里没有写：

```python
stratify=y
```

因为 `stratify` 主要用于分类标签的比例划分，而本节的 `y` 是连续数值。

---

##### 6. 关键步骤：建立两个回归 Pipeline

##### 建立 Ridge Pipeline

```python
ridge_model = make_pipeline(
    StandardScaler(),
    Ridge(alpha=1.0)
)
```

##### 建立随机森林回归 Pipeline

```python
forest_model = make_pipeline(
    RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)
```

##### 放进同一个字典

```python
models = {
    "Ridge": ridge_model,
    "随机森林回归": forest_model
}
```

后面的循环结构与上一节相同，但评价指标需要换成回归指标。

---

##### 7. 关键步骤：使用回归指标进行交叉验证

##### 为什么得分前面有负号

本节使用：

```python
scoring="neg_root_mean_squared_error"
```

它的含义是：

```text
负的 RMSE
```

`cross_val_score` 的惯例是得分越高越好，而 RMSE 是越小越好。因此，它返回负的 RMSE，让数值比较仍然遵循“越高越好”。

例如：

```text
交叉验证得分 -0.20 → RMSE 为 0.20
交叉验证得分 -0.30 → RMSE 为 0.30
```

其中第一个模型的 RMSE 更小。

##### 编写循环

```python
cv_results = {}

for name, current_model in models.items():
    scores = cross_val_score(
        current_model,
        X_train,
        y_train,
        cv=5,
        scoring="neg_root_mean_squared_error"
    )

    cv_results[name] = scores.mean()

    rmse_scores = -scores

    print("模型：", name)
    print("五次 RMSE：", rmse_scores)
    print("平均 RMSE：", rmse_scores.mean())
    print("RMSE 标准差：", rmse_scores.std())
```

##### 逐句理解新增代码

```python
scores
```

保存五次交叉验证得到的负 RMSE。

```python
rmse_scores = -scores
```

把五个负数变成正数，方便按通常的 RMSE 阅读。

```python
cv_results[name] = scores.mean()
```

保存当前模型的平均负 RMSE，供下一步选择模型。

这里仍然保存带负号的得分，是为了继续使用“越大越好”的选择方式。

---

##### 8. 关键步骤：选择并训练最终模型

##### 选择模型名称

```python
best_name = max(
    cv_results,
    key=cv_results.get
)
```

这里比较的是平均负 RMSE：

```text
-0.20 大于 -0.30
```

所以 `max` 选出的 `-0.20`，对应更小的正 RMSE `0.20`。

##### 打印选择结果

```python
print("选中的模型：", best_name)
print(
    "训练集交叉验证平均 RMSE：",
    -cv_results[best_name]
)
```

这里加上负号，是为了把保存的负得分转换回正 RMSE 显示。

##### 取出并训练模型

```python
best_model = models[best_name]
best_model.fit(X_train, y_train)
```

交叉验证只负责比较，最终模型仍然需要使用完整训练集进行训练。

---

##### 9. 关键步骤：在测试集上计算三个指标

##### 预测连续数值

```python
y_pred = best_model.predict(X_test)
```

这里的 `y_pred` 不再是类别标签，而是预测的花瓣长度。

##### 计算 MAE

```python
mae = mean_absolute_error(y_test, y_pred)
```

##### 计算 MSE 和 RMSE

```python
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
```

MSE 的单位是目标的平方，而 RMSE 与目标单位相同，因此本节主要通过 RMSE 解释误差大小。

##### 计算 R²

```python
r2 = r2_score(y_test, y_pred)
```

##### 输出结果

```python
print("MAE：", mae)
print("MSE：", mse)
print("RMSE：", rmse)
print("R²：", r2)
```

阅读结果时需要结合目标的单位：

```text
如果花瓣长度使用厘米，MAE 和 RMSE 也使用厘米
```

不能把这些数值当作分类准确率，也不能与上一节的 accuracy 直接比较。

---

##### 10. 保存模型并预测新的花瓣长度

##### 保存最终模型

```python
joblib.dump(best_model, "iris_regression.joblib")
```

##### 重新加载

```python
loaded_model = joblib.load("iris_regression.joblib")
```

##### 构造新数据

```python
new_flower = pd.DataFrame(
    [[5.1, 3.5, 0.2]],
    columns=X.columns
)
```

这次只有三个数字，因为目标列“花瓣长度”已经从 `X` 中删除。

三个数字依次表示：

```text
花萼长度、花萼宽度、花瓣宽度
```

##### 输出连续预测值

```python
prediction = loaded_model.predict(new_flower)

print("预测花瓣长度：", prediction[0])
```

这里不再使用：

```python
iris.target_names
```

因为输出是一个数值，不需要转换成类别名称。

---

##### 11. 完整可运行代码

将下面代码保存为 `iris_regression.py`：

```python
import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# 1. 读取 Iris 的四个数值特征
iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)

# 2. 把花瓣长度作为连续目标
target_name = "petal length (cm)"

y = df[target_name]
X = df.drop(columns=[target_name])

# 3. 划分训练集和测试集，不使用 stratify
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# 4. 建立 Ridge 回归 Pipeline
ridge_model = make_pipeline(
    StandardScaler(),
    Ridge(alpha=1.0)
)

# 5. 建立随机森林回归 Pipeline
forest_model = make_pipeline(
    RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)

# 6. 把两个模型放进字典
models = {
    "Ridge": ridge_model,
    "随机森林回归": forest_model
}

# 7. 在训练集上进行交叉验证
cv_results = {}

for name, current_model in models.items():
    scores = cross_val_score(
        current_model,
        X_train,
        y_train,
        cv=5,
        scoring="neg_root_mean_squared_error"
    )

    cv_results[name] = scores.mean()

    rmse_scores = -scores

    print("模型：", name)
    print("五次 RMSE：", rmse_scores)
    print("平均 RMSE：", rmse_scores.mean())
    print("RMSE 标准差：", rmse_scores.std())

# 8. 根据平均负 RMSE 选择模型
best_name = max(
    cv_results,
    key=cv_results.get
)

print("选中的模型：", best_name)
print(
    "训练集交叉验证平均 RMSE：",
    -cv_results[best_name]
)

# 9. 训练最终模型
best_model = models[best_name]
best_model.fit(X_train, y_train)

# 10. 在测试集上预测并计算回归指标
y_pred = best_model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
r2 = r2_score(y_test, y_pred)

print("MAE：", mae)
print("MSE：", mse)
print("RMSE：", rmse)
print("R²：", r2)

# 11. 保存并重新加载最终模型
joblib.dump(best_model, "iris_regression.joblib")
loaded_model = joblib.load("iris_regression.joblib")

# 12. 预测新样本的花瓣长度
new_flower = pd.DataFrame(
    [[5.1, 3.5, 0.2]],
    columns=X.columns
)

prediction = loaded_model.predict(new_flower)

print("预测花瓣长度：", prediction[0])
```

运行后依次检查：

1. `X` 是否只有三列，`y` 是否为连续数值；
2. 两个模型是否都输出五次 RMSE；
3. 是否输出选中的模型和交叉验证平均 RMSE；
4. 是否输出测试集 MAE、MSE、RMSE 和 R²；
5. 是否生成 `iris_regression.joblib`；
6. 新样本是否输出一个连续数值，而不是类别名称。

具体数值以本机实际运行结果为准，不需要提前假定哪个模型一定更好。

---

##### 12. 注意事项

##### 不要把 `iris.target` 当作本节的回归目标

```python
iris.target
```

保存的是分类标签。

本节的目标来自：

```python
target_name = "petal length (cm)"
y = df[target_name]
```

##### 不要把目标列留在 X 中

正确写法：

```python
X = df.drop(columns=[target_name])
y = df[target_name]
```

如果目标列仍在 `X` 中，模型可以直接利用答案，评估结果会失去意义。

##### 回归数据不要照搬分类的 `stratify=y`

分类中常用：

```python
stratify=y
```

本节的 `y` 是连续数值，因此删除这个参数。

##### 不要混淆负得分与正 RMSE

交叉验证返回：

```python
scores
```

其中是负 RMSE。

打印通常含义的 RMSE 时：

```python
rmse_scores = -scores
```

显示最终平均 RMSE 时：

```python
-cv_results[best_name]
```

选择模型时仍然比较原始负得分：

```python
best_name = max(cv_results, key=cv_results.get)
```

##### 不要混淆 MSE 与 RMSE

```python
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
```

`mean_squared_error` 直接返回的是 MSE，不是 RMSE。

##### 不要只看 R²

MAE 和 RMSE 能直接反映与目标同单位的误差大小。

R² 用于补充衡量拟合程度，不能代替误差指标，也不能当作分类准确率。

##### 不要直接用分类指标评估本节模型

本节不使用：

```python
accuracy_score
classification_report
```

因为预测结果是连续数值，不存在分类意义上的“预测标签正确比例”。

---

##### 13. 小结

本节从分类转到回归，完成了四个关键变化：

| 项目 | 分类章节 | 本节回归 |
| --- | --- | --- |
| 目标 | 离散类别 | 连续花瓣长度 |
| 模型 | 分类模型 | `Ridge`、`RandomForestRegressor` |
| 测试集指标 | accuracy 等 | MAE、RMSE、R² |
| 新样本输出 | 类别名称或标签 | 连续数值 |

核心代码过程：

```text
取出连续目标
   ↓
从 X 中删除目标列
   ↓
划分训练集与测试集
   ↓
建立两个回归 Pipeline
   ↓
使用 neg_root_mean_squared_error 进行交叉验证
   ↓
按平均负 RMSE 选择模型
   ↓
训练最终模型
   ↓
计算 MAE、RMSE 和 R²
   ↓
保存并预测新样本
```

---

##### 14. 默写骨架与练习顺序

##### 本节需要重点默写的代码

准备回归数据：

```python
target_name = "petal length (cm)"

y = df[target_name]
X = df.drop(columns=[target_name])
```

交叉验证：

```python
scores = cross_val_score(
    current_model,
    X_train,
    y_train,
    cv=5,
    scoring="neg_root_mean_squared_error"
)

rmse_scores = -scores
```

测试集指标：

```python
mae = mean_absolute_error(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
r2 = r2_score(y_test, y_pred)
```

##### 建议按这个顺序练习

1. 原样运行完整代码，确认 `X` 是三列、`y` 是连续数值。
2. 检查交叉验证输出中的负得分是否已经转换为正 RMSE 显示。
3. 分别修改新样本的三个特征，观察预测花瓣长度如何变化。
4. 不看笔记，尝试写出 MAE、RMSE 和 R² 的计算代码。
5. 对照完整流程，检查自己是否在划分数据前删除了目标列。

本节的掌握标准是：能够独立构造一个连续目标，完成两个回归模型的训练集交叉验证，并正确输出 MAE、RMSE 和 R²。

---

