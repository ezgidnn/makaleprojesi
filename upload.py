import pandas as pd

try:
    df = pd.read_csv("Analiz_Edilmis_son500.csv", sep=';', decimal=',')
except:
    df = pd.read_csv("Analiz_Edilmis_son500.csv", sep=',', decimal='.')

df['compression_ratio'] = pd.to_numeric(df['compression_ratio'], errors='coerce')
df['coherence_score'] = pd.to_numeric(df['coherence_score'], errors='coerce')
df['coverage_score'] = pd.to_numeric(df['coverage_score'], errors='coerce')


ideal = df[
    (df['compression_ratio'] >= 0.10) & (df['compression_ratio'] <= 0.20) &
    (df['coherence_score'] == 5) & (df['coverage_score'] == 1)
].head(50).copy()
ideal['label'] = 1

hatali = df[
    (df['compression_ratio'] > 0.40) | (df['coherence_score'] < 3)
].head(50).copy()
hatali['label'] = 0

sinirda = df[
    (df['compression_ratio'] >= 0.05) & (df['compression_ratio'] <= 0.10) &
    (df['coherence_score'] >= 4)
].head(50).copy()
sinirda['label'] = 1

hybrid_set = pd.concat([ideal, hatali, sinirda])

hybrid_set.to_csv("Hibrit_Secilmis_150.csv", index=False, sep=';', decimal=',')

print(f"✅ Başarıyla 150 karakteristik satır seçildi!")
print(f"İdeal: {len(ideal)} | Hatalı: {len(hatali)} | Sınırda: {len(sinirda)}")