import os
import numpy as np
import pandas as pd
from sklearn2c import LinearRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from matplotlib import pyplot as plt
from Data.paths import TEMPERATURE_DATA_PATH
from Models.paths import REGRESSION_MODEL_DIR, REGRESSION_EXPORT_DIR

df = pd.read_csv(TEMPERATURE_DATA_PATH)
y = df["Room_Temp"][::4]
prev_values_count = 5

X = pd.DataFrame()
for i in range(prev_values_count, 0, -1):
    X["t-" + str(i)] = y.shift(i)

X = X[prev_values_count:]
y = y[prev_values_count:]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

linear_model = LinearRegressor()
model_save_path = os.path.join(REGRESSION_MODEL_DIR, "temperature_pred_linreg.joblib")
linear_model.train(X_train.to_numpy(), y_train.to_numpy(), model_save_path)

y_train_predicted = linear_model.predict(X_train.to_numpy())
y_test_predict = linear_model.predict(X_test.to_numpy())

fig, ax = plt.subplots(1, 1)
ax.plot(y_test.to_numpy(), label="Actual values")
ax.plot(y_test_predict, label="Predicted values")
plt.legend()
plt.show()

mae_train = mean_absolute_error(y_train, y_train_predicted)
mae_test = mean_absolute_error(y_test, y_test_predict)

print(f"Training set MAE: {mae_train}\n")
print(f"Test set MAE: {mae_test}")

export_path = os.path.join(REGRESSION_EXPORT_DIR, "linear_reg_config")
linear_model.export(export_path)
print(f"\nModel exported to: {export_path}.c and {export_path}.h")
