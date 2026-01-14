# -*- coding: utf-8 -*-
import re


video_id = "yazarlık"

transcript = """
Çevrenizde pek çok insan size şunu söylemiş olabilir.

Yazarlıkta öğrenilir miymiş canım?

İşte Allah vergisi, yetenek falan gibi laflar.

Şöyle düşünün ya da bundan sonra öyle birini duyarsanız şöyle diyebilirsiniz,

laf öğretmek gibi olmasın.

Şimdi bir belki 25 yıldır akademileri biliyoruz.

Sana takademilerini ve sana takademilerinde hep teknik öğretilir.

Burada da bir teknikten söz edeceğiz.

Bir teknik öğrenmekten söz edeceğiz.

İki yazarlığın öğretilemez olduğunu düşüne insanlar acaba öğrenen insanların.

Nereden öğrendilerini düşünüyorlar diye hep soruyorum.

Muhtanelen verebilecekleri yanıt kendi kendilerini öğrendikleri.

Öyleyse hemen şunu bir argüman olarak ekleyebiliriz.

Biri bir şey kendi kendini öğrenebiliyorsun.

Yani Orhan Pamuk ben yazar olacağım dediğinde.

Okuması değiştiği ise, kağıt kalemle ilişkisi, yazmayı ile ilişkisi değiştiği ise.

İşte ilk tabiyle ortaya çıkana kadar eskizer yazdıysa,

her eskisi de biraz daha iyi olduğunu hissettiyse.

Demek ki kendi kendine öğrenebildiyse mutlaka öğretilebilir bir şeyden söz ediyoruz.

Kendi başımıza öğrenme yolu geliştirmek elbette mümkündür.

Uzun meşakkatli ve hataya daha açıktır.

Ben eğitimcim artık herhalde 30 seneye yaklaşıyor 28 yıllık hocayım.

28 yıldır da yazarlık öğretiyor mu?

O yüzden sizden biraz da avantajı olabilirim.

Kendi başımıza öğrenmeye çalışırken sarf edeceğini,

siz zamanı daha verimli kullanmanızı sağlayabilirim diye evimi de diyorum.

Ama bu metod lefından, teorilefından korkmanızı istemiyorum.

Lütfen arkamıza yaslanın ve rahat rahat dinleyin beni.

Çünkü fark edeceksiniz ben iyiydersenlatırım.

Alışganlıkla benim kadar kim hocalık yapmış olsa iyiydersenlatır zaten.

O yüzden de ben size olabildiğince aklınızla kalacak şekilde tekrar tekrar.

Aynı yere başka biçimlerde dönerek aktaracağım.
"""

summary = """
Videonun amacı, yazarlığın öğrenilebilir bir sanat olduğunu vurgulamaktır. Konuşmacı, yazarlığın doğuştan gelen bir yetenek olmadığını, aksine teknik ve eğitimle geliştirilebileceğini savunmaktadır. 25 yıllık akademik deneyimine dayanarak, yazarlığın öğretilebileceğini ve kendi kendine öğrenmenin mümkün olduğunu, ancak eğitimle daha verimli ve hızlı bir şekilde öğrenilebileceğini belirtmektedir. Konuşmacı, 28 yıllık eğitimci deneyimiyle, yazarlık tekniklerini etkili bir şekilde aktarmayı amaçlamaktadır.
"""

def word_count(text):
    return len(re.findall(r"\b\w+\b", text.lower()))

def sentence_count(text):
    sentences = re.split(r"[.!?]\s*", text.strip())
    return len([s for s in sentences if s])

def coverage_score(transcript, summary):
    t_words = set(re.findall(r"\b\w+\b", transcript.lower()))
    s_words = set(re.findall(r"\b\w+\b", summary.lower()))

    if not s_words:
        return 0

    overlap = t_words.intersection(s_words)
    return round(len(overlap) / len(s_words), 2)


def coherence_score(summary):
    summary = summary.strip()
    sentences = re.split(r"[.!?]\s*", summary)
    sentences = [s for s in sentences if s]

    if not sentences:
        return 1

    ends_with_punctuation = bool(re.search(r"[.!?]$", summary))

    conjunctions = ["ve", "ile", "veya", "çünkü", "ama", "fakat", "lakin", "ise", "ki", "bir"]
    last_word = re.findall(r"\b\w+\b", summary)[-1].lower() if sentences else ""
    is_last_word_conjunction = last_word in conjunctions

    if not ends_with_punctuation or is_last_word_conjunction:
        return 1
    # -----------------------------------------------

    avg_len = sum(len(s.split()) for s in sentences) / len(sentences)

    if avg_len < 6:
        return 2
    elif avg_len < 10:
        return 3
    elif avg_len < 18:
        return 4
    else:
        return 5


transcript_length = word_count(transcript)
summary_length = word_count(summary)
compression_ratio = round(summary_length / transcript_length, 3)
important_sentence_count = sentence_count(summary)
coverage = coverage_score(transcript, summary)
coherence = coherence_score(summary)


print("video_id:", video_id)
print("transcript_length:", transcript_length)
print("summary_length:", summary_length)
print("compression_ratio:", compression_ratio)
print("important_sentence_count:", important_sentence_count)
print("coverage_score:", coverage)
print("coherence_score:", coherence)
