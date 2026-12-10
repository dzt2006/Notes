import pandas as pd
import joblib
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)

df["target"] = iris.target

X = df.drop(columns=["target"])
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(
    X,y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

logistic_model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

forest_model = make_pipeline(
    RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)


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

    print("模型：", name)
    print("五次得分：", scores)
    print("平均得分：", scores.mean())
    print("标准差：", scores.std())
    print("\n")

    cv_results[name] = scores.mean()


best_name = max(
    cv_results,
    key=cv_results.get
)

print("选中的模型：", best_name)

best_model = models[best_name]

best_model.fit(X_train,y_train)

y_pred = best_model.predict(X_test)

print("测试集准确率：", accuracy_score(y_test, y_pred))

joblib.dump(best_model,"iris_best_model.joblib")

loaded_model = joblib.load("iris_best_model.joblib")

new_flower = pd.DataFrame(
    [[5.1, 3.5, 1.4, 0.2]],
    columns=X.columns
)

prediction = loaded_model.predict(new_flower)

print("预测类别：", iris.target_names[prediction[0]])

