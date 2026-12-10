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

print(df.dtypes)
print("\n")


X = df.drop(columns=["target"])
y = df["target"]

X_train, X_test,y_train,y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# =======================================================================

numeric_features = X.select_dtypes(include=["number"]).columns

categorical_features = X.select_dtypes(exclude=["number"]).columns

print("数值特征：", numeric_features.tolist())
print("类别特征：", categorical_features.tolist())


# =======================================================================


numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler",StandardScaler())
    ]
)


categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot",OneHotEncoder(handle_unknown="ignore"))
    ]
)

# =======================================================================

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat",categorical_transformer,categorical_features)
    ]
)

# =======================================================================

model = Pipeline(
    steps=[
        ("preprocess",preprocessor),
        ("classifier", LogisticRegression(max_iter=1000))
    ]
)



# =======================================================================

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
print("\n")


# =======================================================================

model.fit(X_train,y_train)

y_pred = model.predict(X_test)

print("测试集准确率",accuracy_score(y_test,y_pred))
print(classification_report(y_test,y_pred))



# =======================================================================

joblib.dump(model, "mixed_table_model.joblib")
loaded_model = joblib.load("mixed_table_model.joblib")


new_row = pd.DataFrame(
    [[32, 8600, "上海"]],
    columns=X.columns
)

prediction = loaded_model.predict(new_row)

print("预测结果：", prediction[0])



