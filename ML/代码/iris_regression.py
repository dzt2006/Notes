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

from ML.iris_compare_models import best_name, loaded_model

iris = load_iris()

df = pd.DataFrame(
    iris.data,
    columns=iris.feature_names
)

target_name = "petal length (cm)"

y = df[target_name]
X = df.drop(columns=[target_name])

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42
)


ridge_model = make_pipeline(
    StandardScaler(),
    Ridge(alpha=1.0)
)

forest_model = make_pipeline(
    RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
)

models = {
    "Ridge": ridge_model,
    "随机森林回归": forest_model
}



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

    rmse_score = -scores

    print("模型：", name)
    print("五次 RMSE ：", rmse_score)
    print("平均 RMSE ：", rmse_score.mean())
    print("RMSE 标准差 ：", rmse_score.std())
    print("\n")

best_name = max(
    cv_results,
    key=cv_results.get
)

print("选中的模型：", best_name)
print("训练集交叉验证平均 RMSE：", -cv_results[best_name])

best_model = models[best_name]

best_model.fit(X_train,y_train)
y_pred = best_model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)

mse = mean_squared_error(y_test,y_pred)

rmse = mse ** 0.5

r2 = r2_score(y_test, y_pred)


print("MAE：", mae)
print("MSE：", mse)
print("RMSE：", rmse)
print("R²：", r2)
print("\n")


joblib.dump(best_model,"iris_regression.joblib")
loaded_model = joblib.load("iris_regression.joblib")

new_flower = pd.DataFrame(
    [[5.1, 3.5, 0.2]],
    columns=X.columns
)

prediction = loaded_model.predict(new_flower)
print("预测花瓣长度：", prediction[0])