#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ERP Chatbot Veri Seti Analiz ve İyileştirme Aracı
Kullanım: python veri_seti_analiz.py
"""

import csv
import json
from collections import Counter, defaultdict
from typing import List, Dict, Tuple
import re

class DatasetAnalyzer:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.data = []
        self.statistics = {}

    def load_data(self):
        """CSV dosyasını yükle"""
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            self.data = list(reader)
        print(f"✓ {len(self.data)} satır yüklendi")

    def analyze_basic_stats(self):
        """Temel istatistikleri hesapla"""
        total = len(self.data)

        # Input alanı dolu olanlar
        filled_input = sum(1 for row in self.data if row['input'].strip())

        # Cevap uzunlukları
        response_lengths = [len(row['response'].split()) for row in self.data]
        avg_response_length = sum(response_lengths) / len(response_lengths)

        # Soru uzunlukları
        question_lengths = [len(row['instruction'].split()) for row in self.data]
        avg_question_length = sum(question_lengths) / len(question_lengths)

        self.statistics = {
            'total_samples': total,
            'filled_input_count': filled_input,
            'filled_input_percentage': (filled_input / total) * 100,
            'avg_response_length': avg_response_length,
            'avg_question_length': avg_question_length,
            'max_response_length': max(response_lengths),
            'min_response_length': min(response_lengths)
        }

        return self.statistics

    def find_duplicates(self) -> List[Tuple[int, int, float]]:
        """Benzer/tekrar eden kayıtları bul"""
        duplicates = []

        for i, row1 in enumerate(self.data):
            for j, row2 in enumerate(self.data[i+1:], start=i+1):
                # Basit benzerlik: kelime çakışması
                words1 = set(row1['instruction'].lower().split())
                words2 = set(row2['instruction'].lower().split())

                if len(words1) > 0 and len(words2) > 0:
                    similarity = len(words1 & words2) / len(words1 | words2)

                    if similarity > 0.7:  # %70 benzerlik
                        duplicates.append((i+2, j+2, similarity))  # +2 for header and 1-indexing

        return duplicates

    def categorize_data(self) -> Dict[str, int]:
        """Verileri kategorilere ayır (keyword-based)"""
        categories = {
            'SOT_Islemleri': ['sot', 'satınalma ön talebi', 'satınalma yönetimi'],
            'Stok_Yonetimi': ['stok', 'ambar', 'transfer', 'irsaliye', 'madde'],
            'Mali_Islemler': ['bütçe', 'mali', 'muhasebe', 'dönem', 'amortisman', 'fatura'],
            'Proje_Yonetimi': ['proje', 'ihale', 'imv', 'iskİ'],
            'Sistem_Ayarlari': ['kullanıcı', 'yetki', 'batch', 'job', 'aot', 'ctrl'],
            'Arac_Yonetimi': ['araç', 'tahsis', 'kilometre', 'plaka'],
            'Uretim_Surecleri': ['üretim', 'emri', 'malzeme çekme', 'santral', 'reçete'],
            'Entegrasyonlar': ['e-fatura', 'e-mutabakat', 'vpn', 'entegrasyon'],
            'Tanimlar': ['nedir', 'ne demektir', 'açılımı', 'tanımı']
        }

        category_counts = defaultdict(int)
        uncategorized = []

        for idx, row in enumerate(self.data, start=2):
            text = (row['instruction'] + ' ' + row['response']).lower()
            matched = False

            for category, keywords in categories.items():
                if any(keyword in text for keyword in keywords):
                    category_counts[category] += 1
                    matched = True
                    break

            if not matched:
                uncategorized.append((idx, row['instruction'][:50]))

        return dict(category_counts), uncategorized

    def identify_long_responses(self, threshold: int = 150) -> List[Tuple[int, int]]:
        """Çok uzun cevapları tespit et"""
        long_responses = []

        for idx, row in enumerate(self.data, start=2):
            word_count = len(row['response'].split())
            if word_count > threshold:
                long_responses.append((idx, word_count))

        return long_responses

    def find_empty_responses(self) -> List[int]:
        """Boş veya çok kısa cevapları bul"""
        empty_responses = []

        for idx, row in enumerate(self.data, start=2):
            response = row['response'].strip()
            if not response or len(response.split()) < 3:
                empty_responses.append(idx)

        return empty_responses

    def suggest_improvements(self):
        """İyileştirme önerileri sun"""
        stats = self.statistics

        suggestions = []

        # Input doluluğu
        if stats['filled_input_percentage'] < 50:
            suggestions.append(f"⚠️  KRITIK: Input alanı sadece %{stats['filled_input_percentage']:.1f} dolu. Hedef: %70+")

        # Veri miktarı
        if stats['total_samples'] < 1000:
            suggestions.append(f"⚠️  Veri miktarı az ({stats['total_samples']}). Hedef: 1500-2000 örnek")

        # Cevap uzunluğu
        if stats['avg_response_length'] > 100:
            suggestions.append(f"⚠️  Ortalama cevap çok uzun ({stats['avg_response_length']:.0f} kelime). Hedef: 30-80 kelime")

        # Kategorilere göre dağılım kontrolü
        categories, uncategorized = self.categorize_data()
        if uncategorized and len(uncategorized) > 50:
            suggestions.append(f"⚠️  {len(uncategorized)} kayıt kategorize edilemedi")

        if not suggestions:
            suggestions.append("✓ Veri seti genel olarak iyi durumda!")

        return suggestions

    def generate_report(self):
        """Detaylı rapor oluştur"""
        print("\n" + "="*80)
        print("📊 VERİ SETİ ANALİZ RAPORU")
        print("="*80)

        # Temel istatistikler
        stats = self.analyze_basic_stats()
        print("\n1️⃣  TEMEL İSTATİSTİKLER:")
        print(f"   • Toplam örnek sayısı: {stats['total_samples']}")
        print(f"   • Input dolu oranı: %{stats['filled_input_percentage']:.1f} ({stats['filled_input_count']}/{stats['total_samples']})")
        print(f"   • Ortalama soru uzunluğu: {stats['avg_question_length']:.1f} kelime")
        print(f"   • Ortalama cevap uzunluğu: {stats['avg_response_length']:.1f} kelime")
        print(f"   • En uzun cevap: {stats['max_response_length']} kelime")
        print(f"   • En kısa cevap: {stats['min_response_length']} kelime")

        # Kategori dağılımı
        categories, uncategorized = self.categorize_data()
        print("\n2️⃣  KATEGORİ DAĞILIMI:")
        for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / stats['total_samples']) * 100
            print(f"   • {category}: {count} (%{percentage:.1f})")

        if uncategorized:
            print(f"\n   ⚠️  Kategorize edilemeyen: {len(uncategorized)} kayıt")
            if len(uncategorized) <= 5:
                for idx, text in uncategorized:
                    print(f"      - Satır {idx}: {text}...")

        # Tekrar eden kayıtlar
        duplicates = self.find_duplicates()
        print(f"\n3️⃣  TEKRAR EDEN KAYITLAR:")
        print(f"   • Benzer kayıt çifti: {len(duplicates)}")
        if duplicates:
            print("   İlk 10 benzer çift:")
            for idx1, idx2, similarity in duplicates[:10]:
                print(f"      - Satır {idx1} ↔ Satır {idx2} (Benzerlik: %{similarity*100:.0f})")

        # Uzun cevaplar
        long_responses = self.identify_long_responses(150)
        print(f"\n4️⃣  ÇOK UZUN CEVAPLAR (>150 kelime):")
        print(f"   • Toplam: {len(long_responses)} kayıt")
        if long_responses:
            print("   İlk 10 uzun cevap:")
            for idx, word_count in long_responses[:10]:
                print(f"      - Satır {idx}: {word_count} kelime")

        # Boş cevaplar
        empty_responses = self.find_empty_responses()
        if empty_responses:
            print(f"\n5️⃣  BOŞ/ÇOK KISA CEVAPLAR:")
            print(f"   • Toplam: {len(empty_responses)} kayıt")
            print(f"   • Satırlar: {empty_responses[:20]}")

        # İyileştirme önerileri
        suggestions = self.suggest_improvements()
        print("\n6️⃣  İYİLEŞTİRME ÖNERİLERİ:")
        for suggestion in suggestions:
            print(f"   {suggestion}")

        print("\n" + "="*80)
        print("📋 SONUÇ: Fine-tuning için veri seti hazırlığı önerileri:")
        print("="*80)
        print("""
   1. ÖNCELİK 1 (Hemen yapılmalı):
      □ Tekrar eden {dup} kaydı birleştir/temizle
      □ Input alanını en az 300 satır için doldur
      □ {long} uzun cevabı böl (her biri 3-4 adıma)

   2. ÖNCELİK 2 (1 hafta içinde):
      □ Her kategori için minimum 100 örnek oluştur
      □ 50 adet hata senaryosu ekle
      □ 80 adet multi-turn conversation ekle

   3. ÖNCELİK 3 (Model seçimi):
      □ RAG (Retrieval Augmented Generation) sistemi kur
      □ Küçük bir modelle pilot yap (100 örnek)
      □ Claude/GPT-4 ile karşılaştırmalı test

   4. DEPLOYMENT:
      □ Test/validation split yap (70/15/15)
      □ Pilot kullanıcı grubuyla test et
      □ Feedback loop kur (👍/👎 butonları)
        """.format(dup=len(duplicates), long=len(long_responses)))

        print("💡 Model önerisi: RAG + Fine-tuned Llama-3-8B veya Mistral-7B")
        print("💡 Vector DB: Pinecone veya Qdrant (Türkçe embedding: sentence-transformers)")
        print("\n" + "="*80)

def main():
    """Ana fonksiyon"""
    csv_path = '/vercel/sandbox/uploads/llm.txt'

    print("🚀 ERP Chatbot Veri Seti Analizi Başlatılıyor...")

    analyzer = DatasetAnalyzer(csv_path)
    analyzer.load_data()
    analyzer.generate_report()

    # JSON export (opsiyonel)
    export_choice = input("\n📤 İstatistikleri JSON olarak export etmek ister misiniz? (e/h): ")
    if export_choice.lower() == 'e':
        stats = analyzer.analyze_basic_stats()
        categories, _ = analyzer.categorize_data()

        export_data = {
            'statistics': stats,
            'categories': categories,
            'duplicates_count': len(analyzer.find_duplicates()),
            'long_responses_count': len(analyzer.identify_long_responses()),
            'suggestions': analyzer.suggest_improvements()
        }

        with open('/vercel/sandbox/analiz_raporu.json', 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)

        print("✓ Rapor 'analiz_raporu.json' dosyasına kaydedildi")

if __name__ == "__main__":
    main()
