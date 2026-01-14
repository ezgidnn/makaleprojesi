import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score

df = pd.read_csv(r"C:\Users\ezgiy\OneDrive\Masaüstü\zaman_senkron_transkript\backend\data\transkript_ozet_excel_tablosu_son_hal.csv", sep=';', decimal=',')

cols_to_fix = ["compression_ratio", "coverage_score", "coherence_score"]
for col in cols_to_fix:
    if df[col].dtype == 'object':
        df[col] = df[col].str.replace(',', '.').astype(float)
df.columns = df.columns.str.strip()
df = df.fillna(0)


df['balance_score'] = (df['coverage_score'] ** 2) * df['coherence_score']

feature_cols = ["summary_length", "compression_ratio", "important_sentence_count", "coverage_score", "coherence_score",
                "balance_score"]
X = df[feature_cols]
y = df["label"]

# Veriyi bölme (Karşılaştırmanın adil olması için random_state sabit)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3. MODELLERİN TANIMLANMASI
models = {
    "Logistic Regression (Baseline)": LogisticRegression(max_iter=1000),
    "SVM (Mesafe Tabanlı)": SVC(kernel='rbf', probability=True),
    "Gradient Boosting (XGBoost Benzeri)": GradientBoostingClassifier(n_estimators=100, random_state=42),
    "Önerilen Random Forest": RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
}

print("====================================================")
print("AKADEMİK PERFORMANS RAPORU (MODEL BAZLI)")
print("====================================================")

for name, model in models.items():
    print(f"\n>>>> MODEL: {name}")

   
    cv_scores = cross_val_score(model, X, y, cv=5)

    # Eğitim ve Tahmin
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print("Treatment 1 (Gerçek):", y_test.tolist())
    print("Treatment 2 (Tahmin):", y_pred.tolist())


    print(classification_report(y_test, y_pred, zero_division=0))
    print(f"Test Doğruluğu: %{accuracy_score(y_test, y_pred) * 100:.1f}")
    print(f"5-Fold CV Ortalaması: %{np.mean(cv_scores) * 100:.1f} (Varyans: ±{np.std(cv_scores):.3f})")


    if name == "Önerilen Random Forest":
        print("\n--- 16 Özellik Önem Sıralaması (Feature Importance) ---")
        feature_importance = pd.DataFrame({'feature': X.columns, 'importance': model.feature_importances_})
        print(feature_importance.sort_values(by='importance', ascending=False))

        print("\n--- Hata Analizi (Modelin Yanıldığı Örnekler) ---")
        test_results = X_test.copy()
        test_results['Gercek_Label'] = y_test
        test_results['Tahmin_Label'] = y_pred
        hatalar = test_results[test_results['Gercek_Label'] != test_results['Tahmin_Label']]
        if hatalar.empty:
            print("Model bu test setinde hata yapmadı.")
        else:
            print(hatalar)
    print("-" * 50)