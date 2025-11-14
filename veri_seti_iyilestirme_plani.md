# Veri Seti İyileştirme Planı

## 1. Kategorizasyon (Öncelik: Yüksek)

### Önerilen Kategoriler:
- **SOT_Islemleri** (Satın alma ön talepleri)
- **Stok_Yonetimi** (Stok giriş/çıkış, transfer)
- **Mali_Islemler** (Bütçe, dönem kapama, amortisman)
- **Proje_Yonetimi** (Proje kopyalama, irsaliye)
- **Sistem_Ayarlari** (Kullanıcı yetkileri, batch, job)
- **Arac_Yonetimi** (Araç tahsis, iade)
- **Uretim_Surecleri** (Üretim emirleri, malzeme çekme)
- **Entegrasyonlar** (E-fatura, E-mutabakat, VPN)
- **Tanimlar** (Terimler, kısaltmalar)

## 2. Veri Temizleme Adımları

### A. Tekrar Eden Kayıtları Birleştir
```
Örnek: Satır 2, 15, 98 → Tek bir comprehensive entry
```

### B. Input Alanını Doldur
```
ÖNCE:
instruction: "Ambardan karşıla butonuna bastıktan sonra ne yapılır?"
input: ""

SONRA:
instruction: "Ambardan karşıla butonuna bastıktan sonra ne yapılır?"
input: "SOT işlemi yapıyorum, miktar girişi tamamlandı"
```

### C. Uzun Cevapları Böl
```
UZUN CEVAP (satır 98):
"CTRL + D tuşu ile AOT ortamına giriş yapılır. Data Dictionary sekmesinden..."

→ 5-6 KISA ADIM:
1. Q: "İrsaliye eşleştirme için hangi ortama girilir?" A: "CTRL + D ile AOT"
2. Q: "AOT'de hangi tabloya gidilir?" A: "Data Dictionary > Tables > CustPackingSlipTrans"
...
```

## 3. Veri Augmentation Teknikleri

### A. Synonym Replacement
```python
# Aynı anlama gelen farklı sorular
"nasıl yapılır?" → "nasıl gerçekleştirilir?", "adımları nelerdir?", "süreci nasıldır?"
"nedir?" → "ne demektir?", "tanımı nedir?", "açıklaması nedir?"
```

### B. Contextual Variations
```python
# Farklı bağlamlar ekle
Base: "SOT açmak için hangi modüle girilir?"

Variations:
+ "Acil bir malzeme talebi için SOT açmam gerekiyor, hangi modüle girilir?"
+ "İlk kez SOT açacağım, hangi modülden başlamalıyım?"
+ "Satınalma işlemi için SOT açmak istiyorum, nereye gidilir?"
```

### C. Error Correction Pairs
```python
# Yaygın hataları düzelt
Q: "SOT'ta talep tipi 'stoklardan talep' seçilir mi?"
Context: "BT ambarından çıkış yapacağım"
A: "Hayır, talep tipi 'ambardan talep' seçilmelidir, 'stoklardan talep' değil."
```

## 4. Yeni Veri Tipleri Ekle

### A. Hata Mesajları ve Çözümleri
```
Q: "'Bütçe yetersiz' hatası aldım, ne yapmalıyım?"
A: "Bütçe Onay Belgeleri'nden ilgili bütçeyi kontrol edin ve gerekirse bütçe artırımı talep edin."
```

### B. Karşılaştırmalı Sorular
```
Q: "Transfer emri ile stok transfer günlüğü arasındaki fark nedir?"
A: "Transfer emri tesisler arası irsaliyeli taşıma, stok transfer günlüğü ise irsaliyesiz sistem transferidir."
```

### C. Öneri İsteyen Sorular
```
Q: "Hangi durumlarda 'ambardan talep' seçilir?"
A: "Ürünler ambardan karşılanacaksa ve stok mevcutsa 'ambardan talep' seçilir."
```

## 5. Kalite Metrikleri

### Hedef Rakamlar:
- **Toplam örnek:** 1500-2000 (şu an 545)
- **Kategori başına minimum:** 80-100 örnek
- **Input dolu oranı:** %70+
- **Ortalama cevap uzunluğu:** 30-80 kelime
- **Multi-turn conversation oranı:** %15-20

### Veri Dağılımı:
```
Basic (tanımlar, kısaltmalar): 30%
Intermediate (tek adımlı işlemler): 40%
Advanced (karmaşık süreçler): 30%
```

## 6. Fine-Tuning Model Önerileri

### Model Seçimi:
1. **Açık kaynak Türkçe modeller:**
   - `google/gemma-2-9b-it` (Türkçe desteği iyi)
   - `mistralai/Mistral-7B-Instruct-v0.3`
   - `meta-llama/Llama-3-8B-Instruct` (Türkçe fine-tuning gerekli)

2. **API tabanlı:**
   - OpenAI GPT-4-turbo (fine-tuning mümkün)
   - Anthropic Claude (prompt engineering + RAG önerilir)

### Önerilen Yaklaşım:
**RAG (Retrieval Augmented Generation) + Fine-tuning Hybrid:**

```
[Kullanıcı Sorusu]
        ↓
[Vector DB'den ilgili dokümanları getir]
        ↓
[Fine-tuned model ile cevap üret]
        ↓
[Güven skoru + kaynak referansı ekle]
```

## 7. Uygulama Önerileri

### A. Veri Versiyonlama
```
v1.0: Mevcut 545 örnek (baseline)
v1.1: Temizlenmiş + kategorize edilmiş
v1.2: Augmented (1200 örnek)
v1.3: Multi-turn + error handling (1800 örnek)
```

### B. Test/Validation Split
```
Train: 70% (1260 örnek)
Validation: 15% (270 örnek)
Test: 15% (270 örnek)

+ Her kategoriden dengeli dağılım
+ Edge case'leri test setinde tutun
```

### C. Evaluation Metrikleri
```python
metrics = {
    "accuracy": "Doğru modül/adım önerme oranı",
    "completeness": "Eksik adım bırakmama oranı",
    "safety": "Yanlış/zararlı öneri vermeme",
    "Turkish_quality": "Dilbilgisi ve akıcılık",
    "response_time": "< 3 saniye"
}
```

## 8. Deployment Stratejisi

### Aşamalı Rollout:
1. **Pilot (2 hafta):** BT departmanında test
2. **Beta (1 ay):** Mali İşler + Satınalma
3. **Production:** Tüm kullanıcılar

### Feedback Loop:
```
[Kullanıcı sorusu] → [Chatbot cevabı] → [👍/👎 feedback]
                                              ↓
                                    [Düzeltme + retrain]
```

## 9. Kritik İyileştirmeler (Hemen Yapılmalı)

### 🔴 Öncelik 1: Veri Kalitesi
- [ ] Tekrar eden 50+ satırı birleştir
- [ ] Input alanını en az 300 satır için doldur
- [ ] Çok uzun cevapları (>150 kelime) böl

### 🟡 Öncelik 2: Veri Miktarı
- [ ] Her kategori için minimum 100 örnek oluştur
- [ ] Error handling örnekleri ekle (50 adet)
- [ ] Multi-turn conversation ekle (80 adet)

### 🟢 Öncelik 3: Model Optimizasyonu
- [ ] RAG sistemi kur (vector DB: Pinecone/Qdrant)
- [ ] Fine-tuning pilot yap (100 örnek)
- [ ] A/B test planı hazırla

## 10. Örnek İyileştirilmiş Veri Formatı

```json
{
  "instruction": "BT ambarından SOT çıkışı için hangi ambar kodu kullanılır?",
  "input": "Bilgi İşlem departmanı için malzeme çıkışı yapacağım",
  "response": "Ambar kodu 22 (Bilgi İşlem Ambarı) seçilmelidir. Tesis koduna göre bu ambarı seçtiğinizden emin olun.",
  "category": "SOT_Islemleri",
  "complexity": "basic",
  "keywords": ["ambar", "22", "bilgi işlem", "SOT"],
  "related_processes": ["SOT_acma", "ambar_secimi"],
  "source": "line_8",
  "version": "1.1"
}
```
