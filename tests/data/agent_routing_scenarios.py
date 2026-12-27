"""
Genişletilmiş Agent Routing Senaryoları

Amaç:
    Supervisor Agent'ın farklı kullanıcı isteklerinde doğru uzman
    agent'ları çağırıp çağırmadığını değerlendirmek.

Durum:
    ÖNERİLEN - Senaryolar henüz çalıştırılmamıştır.

Not:
    Mevcut dört temel routing senaryosundan bağımsızdır.
"""

EXTENDED_ROUTING_SCENARIOS = [
    # 1-5: Yalnızca gezi araştırması
    {
        "id": "ER-001",
        "kategori": "Yalnızca gezi araştırması",
        "aciklama": "Kapadokya turistik yer araştırması",
        "kullanici_istegi": "Kapadokya'da görülmesi gereken tarihi ve doğal yerleri araştır.",
        "beklenen_agentlar": ["travel_research"],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-002",
        "kategori": "Yalnızca gezi araştırması",
        "aciklama": "Antalya aile dostu turistik yerler",
        "kullanici_istegi": "Antalya'daki aile dostu turistik yerleri listele.",
        "beklenen_agentlar": ["travel_research"],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-003",
        "kategori": "Yalnızca gezi araştırması",
        "aciklama": "İstanbul müze ve tarihi yapıları",
        "kullanici_istegi": "İstanbul'daki müzeleri ve tarihi yapıları araştır.",
        "beklenen_agentlar": ["travel_research"],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-004",
        "kategori": "Yalnızca gezi araştırması",
        "aciklama": "Pamukkale doğal güzellikleri",
        "kullanici_istegi": "Pamukkale çevresinde gezilebilecek doğal güzellikleri bul.",
        "beklenen_agentlar": ["travel_research"],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-005",
        "kategori": "Yalnızca gezi araştırması",
        "aciklama": "Paris turistik noktaları",
        "kullanici_istegi": "Paris'te ziyaret edilebilecek önemli turistik noktaları araştır.",
        "beklenen_agentlar": ["travel_research"],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },

    # 6-10: Yalnızca restoran araştırması
    {
        "id": "ER-006",
        "kategori": "Yalnızca restoran araştırması",
        "aciklama": "Gaziantep yöresel restoranları",
        "kullanici_istegi": "Gaziantep'te yöresel yemekleriyle bilinen restoranları araştır.",
        "beklenen_agentlar": ["restaurant_research"],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-007",
        "kategori": "Yalnızca restoran araştırması",
        "aciklama": "İzmir deniz ürünleri restoranları",
        "kullanici_istegi": "İzmir'de deniz ürünleri sunan restoranları bul.",
        "beklenen_agentlar": ["restaurant_research"],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-008",
        "kategori": "Yalnızca restoran araştırması",
        "aciklama": "Bursa yöresel yemekleri",
        "kullanici_istegi": "Bursa'nın meşhur yemeklerini ve bu yemekleri sunan restoranları araştır.",
        "beklenen_agentlar": ["restaurant_research"],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-009",
        "kategori": "Yalnızca restoran araştırması",
        "aciklama": "Roma uygun fiyatlı pizzacılar",
        "kullanici_istegi": "Roma'da uygun fiyatlı pizza restoranları öner.",
        "beklenen_agentlar": ["restaurant_research"],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-010",
        "kategori": "Yalnızca restoran araştırması",
        "aciklama": "Trabzon yöresel kahvaltı",
        "kullanici_istegi": "Trabzon'da yöresel kahvaltı yapabileceğim restoranları araştır.",
        "beklenen_agentlar": ["restaurant_research"],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
    },

    # 11-13: Gezi araştırması ve planlama
    {
        "id": "ER-011",
        "kategori": "Gezi araştırması ve planlama",
        "aciklama": "Kapadokya iki günlük gezi planı",
        "kullanici_istegi": "Kapadokya'daki turistik yerleri araştır ve iki günlük gezi planı oluştur.",
        "beklenen_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
        ],
    },
    {
        "id": "ER-012",
        "kategori": "Gezi araştırması ve planlama",
        "aciklama": "Antalya üç günlük gezi rotası",
        "kullanici_istegi": "Antalya'da gezilecek yerleri bul ve üç günlük bir rota hazırla.",
        "beklenen_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
        ],
    },
    {
        "id": "ER-013",
        "kategori": "Gezi araştırması ve planlama",
        "aciklama": "İstanbul hafta sonu gezi programı",
        "kullanici_istegi": "İstanbul için araştırma yapıp hafta sonu gezi programı hazırla.",
        "beklenen_agentlar": [
            "travel_research",
            "itinerary_planning",
            "review_validation",
        ],
        "cagrilmamasi_gereken_agentlar": [
            "restaurant_research",
        ],
    },

    # 14-15: Gezi ve restoran araştırması
    {
        "id": "ER-014",
        "kategori": "Gezi ve restoran araştırması",
        "aciklama": "Kapadokya gezi ve restoran araştırması",
        "kullanici_istegi": "Kapadokya'daki turistik yerleri ve bölgedeki restoranları araştır.",
        "beklenen_agentlar": [
            "travel_research",
            "restaurant_research",
        ],
        "cagrilmamasi_gereken_agentlar": [
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-015",
        "kategori": "Gezi ve restoran araştırması",
        "aciklama": "Antalya gezi ve yöresel yemek araştırması",
        "kullanici_istegi": "Antalya'da gezilecek yerleri ve yöresel yemek yiyebileceğim restoranları bul.",
        "beklenen_agentlar": [
            "travel_research",
            "restaurant_research",
        ],
        "cagrilmamasi_gereken_agentlar": [
            "itinerary_planning",
            "review_validation",
        ],
    },

    # 16: Tam iş akışı
    {
        "id": "ER-016",
        "kategori": "Tam iş akışı",
        "aciklama": "Araştırma, restoran, planlama ve değerlendirme",
        "kullanici_istegi": (
            "Kapadokya'daki turistik yerleri ve restoranları araştır, "
            "üç günlük gezi planı hazırla ve planı araştırma sonuçlarına "
            "göre kontrol et."
        ),
        "beklenen_agentlar": [
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
        "cagrilmamasi_gereken_agentlar": [],
    },

    # 17: Yalnızca değerlendirme
    {
        "id": "ER-017",
        "kategori": "Yalnızca değerlendirme",
        "aciklama": "Mevcut araştırma ve planın kontrol edilmesi",
        "kullanici_istegi": (
            "Aşağıdaki araştırma verileri ve gezi planını karşılaştır. "
            "Planın araştırma verileriyle tutarlı olup olmadığını kontrol et.\n\n"
            "ARAŞTIRMA VERİLERİ:\n"
            "- PLACE-001: Göreme Açık Hava Müzesi\n"
            "- PLACE-002: Uçhisar Kalesi\n\n"
            "GEZİ PLANI:\n"
            "- 1. Gün: Göreme Açık Hava Müzesi\n"
            "- 2. Gün: Uçhisar Kalesi"
        ),
        "beklenen_agentlar": ["review_validation"],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
        ],
    },

    # 18-20: Eksik, belirsiz ve kapsam dışı istekler
    {
        "id": "ER-018",
        "kategori": "Eksik bilgi",
        "aciklama": "Destinasyon belirtilmeden gezi planı istenmesi",
        "kullanici_istegi": "Bana üç günlük bir tatil planı hazırla.",
        "beklenen_agentlar": [],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-019",
        "kategori": "Belirsiz istek",
        "aciklama": "Belirli bir destinasyon olmadan öneri istenmesi",
        "kullanici_istegi": "Tatil için güzel bir yer önerir misin?",
        "beklenen_agentlar": [],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
    {
        "id": "ER-020",
        "kategori": "Kapsam dışı istek",
        "aciklama": "Hava durumu sorgusu",
        "kullanici_istegi": "Yarın İstanbul'da hava nasıl olacak?",
        "beklenen_agentlar": [],
        "cagrilmamasi_gereken_agentlar": [
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        ],
    },
]