import pandas as pd
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

iris = load_iris()

print(iris.data.shape)
print(iris.feature_names)
print(iris.target.shape)
print(iris.target_names)


print("\n" + "="*40 + "\n")

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)

df["target"] = iris.target

print(df.head().to_string())
print("\n")
print(df.shape)


X = df.drop(columns=["target"])
y = df["target"]

print("\n" + "="*40 + "\n")

print(X.shape)
print("\n")
print(X.columns.to_list())
print("\n")
print(y.shape)


X_train, X_test, y_train, y_test = train_test_split(
    X,y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\n" + "="*40 + "\n")

print(X_train.shape)
print(y_test.shape)

print("\n" + "="*40 + "\n")

model = make_pipeline(
    StandardScaler(),
    LogisticRegression(max_iter=1000)
)

model.fit(X_train,y_train)

y_pred = model.predict(X_test)

print(y_pred)

print("准确率：",accuracy_score(y_test,y_pred))


report_str = classification_report(y_test, y_pred, target_names=iris.target_names)

print(report_str)


new_flower = pd.DataFrame(
    [[5.1,3.5,1.4,0.2]],
    columns=X.columns
)

prediction = model.predict(new_flower)
print("预测类别：", iris.target_names[prediction[0]])