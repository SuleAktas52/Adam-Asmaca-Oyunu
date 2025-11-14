# 🤖 İSTON ERP Chatbot - Fine-Tuning Rehberi

## 📋 Özet

Orijinal veri seti: 545 kayıt → İyileştirilmiş: 576 kayıt
- Input doluluğu: %39 → %73
- Tekrar eden kayıtlar temizlendi
- 10 kategoriye ayrıldı
- Fine-tuning formatına çevrildi

## 🎯 Kritik Öneriler

### 1. Veri Miktarını Artırın (Hedef: 1500-2000)
### 2. Gerçek Kullanıcı Sorularını Ekleyin
### 3. Hata Senaryoları Ekleyin (100+ örnek)

## 🏗️ Önerilen Mimari: RAG + Fine-Tuning

Detaylar için veri_seti_iyilestirme_plani.md dosyasına bakın.

## 📊 Analiz Sonuçları

- Toplam kayıt: 576
- En fazla örnek: Stok Yönetimi (105)
- En az örnek: Entegrasyonlar (8)
- Boş/kısa cevap: 13 kayıt

## 🚀 Hızlı Başlangıç

```bash
# Analiz
python3 veri_seti_analiz.py

# İyileştirme
python3 veri_seti_iyilestir.py
```

Çıktılar:
- llm_enhanced.csv (CSV formatı)
- llm_enhanced_for_finetuning.jsonl (Fine-tuning formatı)
