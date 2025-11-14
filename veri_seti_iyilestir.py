#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Veri Seti İyileştirme ve Augmentation Aracı
"""

import csv
import json
import random
from typing import List, Dict

class DatasetEnhancer:
    def __init__(self, input_csv: str):
        self.input_csv = input_csv
        self.data = []
        self.enhanced_data = []

    def load_data(self):
        """Veriyi yükle"""
        with open(self.input_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            self.data = list(reader)
        print(f"✓ {len(self.data)} kayıt yüklendi")

    def remove_duplicates(self):
        """Birebir aynı kayıtları kaldır"""
        seen = set()
        unique_data = []

        for row in self.data:
            key = (row['instruction'].strip(), row['response'].strip())
            if key not in seen:
                seen.add(key)
                unique_data.append(row)

        removed = len(self.data) - len(unique_data)
        self.data = unique_data
        print(f"✓ {removed} tekrar eden kayıt temizlendi")

    def fill_empty_inputs(self):
        """Boş input alanlarını otomatik doldur"""
        context_keywords = {
            'sot': 'SOT işlemi yapıyorum',
            'stok': 'Stok işlemi yapacağım',
            'proje': 'Proje üzerinde çalışıyorum',
            'mali': 'Mali işlem yapıyorum',
            'bütçe': 'Bütçe işlemi yapacağım',
            'araç': 'Araç tahsis işlemi yapıyorum',
            'ambar': 'Ambar işlemi yapacağım',
            'fatura': 'Fatura işlemi yapıyorum',
            'nedir': '',  # Tanım soruları context gerektirmez
            'nasıl': 'İşlem adımlarını öğrenmek istiyorum'
        }

        filled_count = 0
        for row in self.data:
            if not row['input'].strip():
                text = row['instruction'].lower()
                for keyword, context in context_keywords.items():
                    if keyword in text:
                        row['input'] = context
                        filled_count += 1
                        break

        print(f"✓ {filled_count} input alanı otomatik dolduruldu")

    def create_paraphrases(self, num_variations: int = 2):
        """Her soru için paraphrase'ler oluştur"""
        question_templates = {
            'nasıl yapılır': [
                'nasıl gerçekleştirilir',
                'adımları nelerdir',
                'işlem süreci nasıldır',
                'nasıl uygulanır'
            ],
            'nedir': [
                'ne demektir',
                'tanımı nedir',
                'açıklaması nedir',
                'anlamı nedir'
            ],
            'nerede bulunur': [
                'nerede yer alır',
                'hangi bölümde bulunur',
                'nereden erişilir',
                'nereye gidilir'
            ],
            'ne zaman': [
                'hangi durumda',
                'hangi koşulda',
                'ne şartlarda'
            ]
        }

        paraphrased = []
        for row in self.data[:50]:  # İlk 50 kayıt için örnek
            instruction = row['instruction']

            for pattern, variations in question_templates.items():
                if pattern in instruction.lower():
                    for variation in variations[:num_variations]:
                        new_row = row.copy()
                        new_row['instruction'] = instruction.lower().replace(pattern, variation)
                        paraphrased.append(new_row)
                    break

        self.enhanced_data.extend(paraphrased)
        print(f"✓ {len(paraphrased)} paraphrase örneği oluşturuldu")

    def add_error_scenarios(self):
        """Hata senaryoları ekle"""
        error_examples = [
            {
                'instruction': 'SOT açarken "Bütçe yetersiz" hatası aldım, ne yapmalıyım?',
                'input': 'Normal alım tipi seçtim',
                'response': 'Bütçe Onay Belgeleri menüsünden ilgili bütçeyi kontrol edin. Bütçe tükenmişse yeni bütçe talebi oluşturmanız gerekir.',
                'category': 'SOT_Islemleri'
            },
            {
                'instruction': 'Stok transfer ederken "Yetki yetersiz" uyarısı alıyorum',
                'input': 'Ambarlar arası transfer yapıyorum',
                'response': 'Satınalma Yönetimi > Kurulum > Tesis-Ambarcı Eşleştirme ekranından transfer yetkisi olup olmadığını kontrol edin.',
                'category': 'Stok_Yonetimi'
            },
            {
                'instruction': 'İrsaliye silemiyorum, butona tıklayamıyorum',
                'input': 'Satış siparişi türündeki irsaliye faturalaşmış',
                'response': 'Faturalanmış satış siparişi irsaliyeleri iptal edilemez. İptal butonu inaktif durumda olur.',
                'category': 'Stok_Yonetimi'
            },
            {
                'instruction': 'Mali dönem kapatılamıyor hata veriyor',
                'input': 'Muhasebe Dönemleri ekranındayım',
                'response': 'MaliTakvim kullanıcı grubuna üye olup olmadığınızı kontrol edin. Bu yetki olmadan dönem kapatamazsınız.',
                'category': 'Mali_Islemler'
            },
            {
                'instruction': 'Proje kopyalama işlemi yarıda kesildi',
                'input': 'Yaklaşık 1 saat sonra bağlantım koptu',
                'response': 'Proje kopyalama işlemini terminal sunucu üzerinden yapmanız önerilir. Bağlantı koparsa bile arka planda devam eder.',
                'category': 'Proje_Yonetimi'
            }
        ]

        self.enhanced_data.extend(error_examples)
        print(f"✓ {len(error_examples)} hata senaryosu eklendi")

    def add_comparison_questions(self):
        """Karşılaştırmalı sorular ekle"""
        comparisons = [
            {
                'instruction': 'Transfer emri ile stok transfer günlüğü arasındaki fark nedir?',
                'input': 'İki yöntem arasında seçim yapacağım',
                'response': 'Transfer emri tesisler arası fiziksel taşıma içindir ve irsaliyeli yapılır. Stok transfer günlüğü ise irsaliyesiz, sadece sistem üzerinden yapılan transferlerdir.',
                'category': 'Stok_Yonetimi'
            },
            {
                'instruction': 'Ambardan talep ile stoklardan talep arasındaki fark?',
                'input': 'SOT açıyorum, talep tipi seçeceğim',
                'response': 'Ambardan talep: Ürün ambardan karşılanır. Stoklardan talep: Ürün henüz stokta yoktur, tedarik edilecektir.',
                'category': 'SOT_Islemleri'
            },
            {
                'instruction': 'AOT ile Tablolar ekranı arasında ne fark var?',
                'input': 'Sistem geliştirme yapacağım',
                'response': 'AOT (Application Object Tree) geliştiriciler için kod, class, form düzenleme ortamıdır. Tablolar ekranı ise veri görüntüleme ve düzenleme içindir.',
                'category': 'Sistem_Ayarlari'
            }
        ]

        self.enhanced_data.extend(comparisons)
        print(f"✓ {len(comparisons)} karşılaştırma sorusu eklendi")

    def add_multi_turn_conversations(self):
        """Çoklu tur konuşmalar ekle"""
        conversations = [
            [
                {
                    'instruction': 'SOT nedir?',
                    'input': '',
                    'response': 'Satınalma Ön Talebi kısaltmasıdır. Ambardan ürün çıkışı için kullanılan talep formudur.',
                    'category': 'SOT_Islemleri'
                },
                {
                    'instruction': 'Nasıl açılır?',
                    'input': 'SOT açmak istiyorum',
                    'response': 'Satınalma Yönetimi modülünden Ortak > Satınalma Ön Talepleri (Tümü) > Yeni butonuna basarak açılır.',
                    'category': 'SOT_Islemleri'
                },
                {
                    'instruction': 'Hangi alanlar doldurulmalı?',
                    'input': 'SOT formu açıldı',
                    'response': 'Talep türü (Malzeme talebi), Talep tipi (Ambardan talep), Talep edilen departman (Satınalma) alanları doldurulmalıdır.',
                    'category': 'SOT_Islemleri'
                }
            ],
            [
                {
                    'instruction': 'Proje nasıl kopyalanır?',
                    'input': '',
                    'response': 'Proje Yönetimi ve Muhasebe > Tüm Projeler > Proje seç > Proje kopyala seçeneğinden kopyalanır.',
                    'category': 'Proje_Yonetimi'
                },
                {
                    'instruction': 'Ne kadar sürer?',
                    'input': 'Proje kopyalama başlattım',
                    'response': 'Yaklaşık 1.5-2 saat sürer. Bu süre boyunca başka işlem yapmamanız önerilir.',
                    'category': 'Proje_Yonetimi'
                },
                {
                    'instruction': 'Bağlantım koparsa ne olur?',
                    'input': 'Endişeleniyorum',
                    'response': 'Terminal sunucu üzerinden işlem yaparsanız bağlantı koparsa bile arka planda devam eder.',
                    'category': 'Proje_Yonetimi'
                }
            ]
        ]

        for conversation in conversations:
            self.enhanced_data.extend(conversation)

        print(f"✓ {len(conversations)} multi-turn konuşma eklendi")

    def categorize_all(self):
        """Tüm kayıtlara kategori ekle"""
        categories = {
            'sot|satınalma ön talebi': 'SOT_Islemleri',
            'stok|ambar|transfer|irsaliye': 'Stok_Yonetimi',
            'bütçe|mali|muhasebe|dönem|amortisman': 'Mali_Islemler',
            'proje|ihale': 'Proje_Yonetimi',
            'kullanıcı|yetki|batch|job|aot': 'Sistem_Ayarlari',
            'araç|tahsis|kilometre': 'Arac_Yonetimi',
            'üretim|emri|malzeme çekme|santral': 'Uretim_Surecleri',
            'e-fatura|e-mutabakat|vpn': 'Entegrasyonlar',
            'nedir|ne demektir|açılımı': 'Tanimlar'
        }

        for row in self.data + self.enhanced_data:
            if 'category' not in row or not row['category']:
                text = (row['instruction'] + ' ' + row['response']).lower()
                for keywords, category in categories.items():
                    if any(kw in text for kw in keywords.split('|')):
                        row['category'] = category
                        break
                else:
                    row['category'] = 'Genel'

        print("✓ Tüm kayıtlar kategorize edildi")

    def export_enhanced_dataset(self, output_path: str):
        """İyileştirilmiş veri setini export et"""
        combined = self.data + self.enhanced_data

        # CSV export
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            fieldnames = ['instruction', 'input', 'response', 'category']
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()

            # Sadece gerekli alanları yaz
            for row in combined:
                filtered_row = {k: row.get(k, '') for k in fieldnames}
                writer.writerow(filtered_row)

        print(f"\n✓ İyileştirilmiş veri seti '{output_path}' dosyasına kaydedildi")
        print(f"✓ Toplam kayıt sayısı: {len(combined)}")

        # JSON export (fine-tuning için)
        json_output = output_path.replace('.csv', '_for_finetuning.jsonl')
        with open(json_output, 'w', encoding='utf-8') as f:
            for row in combined:
                json_entry = {
                    'messages': [
                        {'role': 'system', 'content': 'Sen İSTON A.Ş. ERP sistemi (Axapta) konusunda uzman bir asistansın. Kullanıcılara net, kısa ve doğru cevaplar veriyorsun.'},
                        {'role': 'user', 'content': f"{row['instruction']}\n{row['input']}" if row['input'] else row['instruction']},
                        {'role': 'assistant', 'content': row['response']}
                    ]
                }
                f.write(json.dumps(json_entry, ensure_ascii=False) + '\n')

        print(f"✓ Fine-tuning formatı '{json_output}' dosyasına kaydedildi")

        # İstatistikler
        category_counts = {}
        for row in combined:
            cat = row.get('category', 'Genel')
            category_counts[cat] = category_counts.get(cat, 0) + 1

        print("\n📊 Kategori Dağılımı:")
        for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"   • {cat}: {count}")

    def run_full_enhancement(self):
        """Tüm iyileştirme adımlarını çalıştır"""
        print("\n🚀 Veri Seti İyileştirme Başlatılıyor...\n")

        self.load_data()
        self.remove_duplicates()
        self.fill_empty_inputs()
        self.create_paraphrases()
        self.add_error_scenarios()
        self.add_comparison_questions()
        self.add_multi_turn_conversations()
        self.categorize_all()
        self.export_enhanced_dataset('/vercel/sandbox/llm_enhanced.csv')

        print("\n✅ Veri seti iyileştirme tamamlandı!")

def main():
    enhancer = DatasetEnhancer('/vercel/sandbox/uploads/llm.txt')
    enhancer.run_full_enhancement()

if __name__ == "__main__":
    main()
