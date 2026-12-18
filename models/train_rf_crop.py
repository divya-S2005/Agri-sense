import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import os

df = pd.read_csv(os.path.join(os.path.dirname(__file__), "..", "data", "crop_dataset.csv"))
X = df[['ph','organic_carbon','sand_pct','clay_pct','mean_temp','total_rain_7d']]
y = df['crop']
X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2,random_state=42)
clf = RandomForestClassifier(n_estimators=200, random_state=42)
clf.fit(X_train,y_train)
print("Train acc:", clf.score(X_train,y_train))
print("Test acc:", clf.score(X_test,y_test))
joblib.dump(clf, os.path.join(os.path.dirname(__file__), "..", "models", "rf_crop_model.pkl"))
