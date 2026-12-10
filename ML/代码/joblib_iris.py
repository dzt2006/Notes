import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)

df["target"] = iris.target

X = df.drop(columns=["target"])
y = df["target"]


X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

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



model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print(y_pred)

print("测试集准确率：", accuracy_score(y_test, y_pred) )

joblib.dump(model, "iris_model.joblib")


loaded_model = joblib.load("iris_model.joblib")

new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2],  # setosa
     [6.0, 2.9, 4.5, 1.5],  # versicolor
     [6.7, 3.0, 5.2, 2.3]],  # virginica
    columns=X.columns
)

original_prediction = model.predict(new_flower)
loaded_prediction = loaded_model.predict(new_flower)


print("原模型预测：", original_prediction)
print("加载模型预测：", loaded_prediction)

prediction = loaded_model.predict(new_flower)
print("预测类别：", [iris.target_names[p] for p in prediction])

