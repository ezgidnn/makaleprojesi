const video = document.getElementById("video");
const videoSource = document.getElementById("videoSource");
const transcriptDiv = document.getElementById("transcript");
const summaryDiv = document.getElementById("summary");
const loadButton = document.getElementById("loadButton");
const videoSelector = document.getElementById("videoSelector");

async function loadTranscript() {
    const selectedFile = videoSelector.value;
    
    if (!selectedFile) {
        alert("Lütfen bir video seçin!");
        return;
    }
    
    // 1. Videoyu Değiştir ve yükle
    videoSource.src = `/static/videos/${selectedFile}`;
    video.load(); 

    // Arayüzü temizle ve yükleniyor durumuna getir
    summaryDiv.innerHTML = '<p class="loading">⏳ Video analiz ediliyor, lütfen bekleyin...</p>';
    transcriptDiv.innerHTML = '<p class="loading">🔄 Analiz başlatıldı (Bu işlem videonun uzunluğuna göre zaman alabilir)...</p>';
    loadButton.disabled = true;
    loadButton.textContent = "⏳ İşleniyor...";

    try {
        // 2. Backend'e İstek At
        const response = await fetch("/transcribe_video", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ filename: selectedFile })
        });

        if (!response.ok) throw new Error("Backend hatası!");

        const data = await response.json();

        // 3. Özeti Yazdır
        summaryDiv.innerHTML = data.summary || "Özet bulunamadı.";

        // 4. Transkripti Yazdır
        transcriptDiv.innerHTML = "";
        
        data.segments.forEach(seg => {
            const p = document.createElement("p");
            p.textContent = seg.text;
            p.dataset.start = seg.start;
            p.dataset.end = seg.end;

            // Tıklayınca videoyu o zamana götür
            p.addEventListener("click", () => {
                video.currentTime = seg.start;
                video.play();
            });

            transcriptDiv.appendChild(p);
        });

        // Video yüklendikten sonra oynat
        video.play();

    } catch (error) {
        console.error("Hata:", error);
        summaryDiv.innerHTML = '<p style="color: #e74c3c;">❌ Hata oluştu. Lütfen tekrar deneyin.</p>';
        transcriptDiv.innerHTML = '<p style="color: #e74c3c;">❌ Transkript yüklenemedi. Backend bağlantısını kontrol edin.</p>';
    } finally {
        loadButton.disabled = false;
        loadButton.textContent = "🚀 Analizi Başlat";
    }
}

// Vurgulama ve Otomatik Kaydırma
function highlightAtTime(time) {
    const paragraphs = transcriptDiv.querySelectorAll("p");
    let foundActive = false;
    
    paragraphs.forEach(p => {
        const start = parseFloat(p.dataset.start);
        const end = parseFloat(p.dataset.end);

        if (time >= start && time <= end && !foundActive) {
            if (!p.classList.contains("highlight")) {
                p.classList.add("highlight");
                p.scrollIntoView({ behavior: "smooth", block: "center" });
            }
            foundActive = true;
        } else {
            p.classList.remove("highlight");
        }
    });
}

video.addEventListener("timeupdate", () => {
    highlightAtTime(video.currentTime);
});

loadButton.addEventListener("click", loadTranscript);

// Enter tuşu ile de başlatabilme
videoSelector.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
        loadTranscript();
    }
});