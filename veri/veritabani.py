import sqlite3


class VeritabaniYoneticisi:
    def __init__(self):
        self.baglanti = sqlite3.connect("dongu.db")
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        self.tablolari_olustur()

    def tablolari_olustur(self):
        self.baglanti.executescript("""
            CREATE TABLE IF NOT EXISTS AtikTuru (
                id INTEGER PRIMARY KEY,
                ad TEXT UNIQUE NOT NULL,
                geri_donusume_uygun INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS AtikKaydi (
                id INTEGER PRIMARY KEY,
                tur_id INTEGER NOT NULL REFERENCES AtikTuru(id),
                miktar_gram INTEGER NOT NULL CHECK (miktar_gram > 0),
                kayit_tarihi TEXT NOT NULL,
                durum TEXT NOT NULL,
                teslim_tarihi TEXT,
                aciklama TEXT
            );
            CREATE TABLE IF NOT EXISTS AylikHedef (
                id INTEGER PRIMARY KEY,
                yil INTEGER NOT NULL,
                ay INTEGER NOT NULL,
                hedef_gram INTEGER NOT NULL CHECK (hedef_gram > 0),
                UNIQUE (yil, ay)
            );
        """)
        turler = [("Kağıt / karton", 1), ("Plastik", 1), ("Cam", 1),
                  ("Metal", 1), ("Organik", 0), ("Diğer", 0)]
        self.baglanti.executemany(
            "INSERT OR IGNORE INTO AtikTuru (ad, geri_donusume_uygun) "
            "VALUES (?, ?)", turler)
        sutunlar = [s[1] for s in
                    self.baglanti.execute("PRAGMA table_info(AtikKaydi)")]
        if "son_degisiklik" not in sutunlar:
            self.baglanti.execute(
                "ALTER TABLE AtikKaydi ADD COLUMN son_degisiklik TEXT")
        self.baglanti.executescript("""
            CREATE TRIGGER IF NOT EXISTS kayit_eklendi
            AFTER INSERT ON AtikKaydi
            BEGIN
                UPDATE AtikKaydi SET son_degisiklik =
                    strftime('%Y-%m-%d %H:%M:%f', 'now', 'localtime')
                WHERE id = NEW.id;
            END;
            CREATE TRIGGER IF NOT EXISTS kayit_degisti
            AFTER UPDATE OF tur_id, miktar_gram, kayit_tarihi, durum,
                            teslim_tarihi, aciklama ON AtikKaydi
            BEGIN
                UPDATE AtikKaydi SET son_degisiklik =
                    strftime('%Y-%m-%d %H:%M:%f', 'now', 'localtime')
                WHERE id = NEW.id;
            END;
        """)
        self.baglanti.commit()

    def uygun_mu(self, tur):
        satir = self.baglanti.execute(
            "SELECT geri_donusume_uygun FROM AtikTuru WHERE ad = ?",
            (tur,)).fetchone()
        return satir[0] == 1

    def kayit_ekle(self, kayit):
        kayit.dogrula()
        self.baglanti.execute(
            "INSERT INTO AtikKaydi (tur_id, miktar_gram, kayit_tarihi, "
            "durum, teslim_tarihi, aciklama) VALUES "
            "((SELECT id FROM AtikTuru WHERE ad = ?), ?, ?, ?, ?, ?)",
            (kayit.tur, kayit.miktar_gram, kayit.kayit_tarihi,
             kayit.durum, kayit.teslim_tarihi, kayit.aciklama))
        self.baglanti.commit()

    def kayitlari_getir(self):
        return self.baglanti.execute(
            "SELECT k.id, k.kayit_tarihi, t.ad, k.miktar_gram, "
            "k.durum, k.teslim_tarihi, k.aciklama "
            "FROM AtikKaydi k JOIN AtikTuru t ON k.tur_id = t.id "
            "ORDER BY k.kayit_tarihi DESC").fetchall()

    def kayit_sil(self, kayit_id):
        self.baglanti.execute("DELETE FROM AtikKaydi WHERE id = ?",
                              (kayit_id,))
        self.baglanti.commit()

    def teslim_et(self, kayit_id):
        sonuc = self.baglanti.execute(
            "UPDATE AtikKaydi SET durum = 'Teslim edildi', "
            "teslim_tarihi = date('now', 'localtime') "
            "WHERE id = ? AND durum = 'Biriktiriliyor'",
            (kayit_id,))
        self.baglanti.commit()
        return sonuc.rowcount

    def geri_al(self, kayit_id):
        self.baglanti.execute(
            "UPDATE AtikKaydi SET durum = 'Biriktiriliyor', "
            "teslim_tarihi = NULL "
            "WHERE id = ? AND durum = 'Teslim edildi'",
            (kayit_id,))
        self.baglanti.commit()

    def hedef_getir(self, yil, ay):
        satir = self.baglanti.execute(
            "SELECT hedef_gram FROM AylikHedef WHERE yil = ? AND ay = ?",
            (yil, ay)).fetchone()
        return satir[0] if satir else None

    def hedef_kaydet(self, yil, ay, hedef_gram):
        self.baglanti.execute(
            "INSERT INTO AylikHedef (yil, ay, hedef_gram) VALUES (?, ?, ?) "
            "ON CONFLICT (yil, ay) DO UPDATE SET hedef_gram = ?",
            (yil, ay, hedef_gram, hedef_gram))
        self.baglanti.commit()

    def kayit_guncelle(self, kayit_id, kayit):
        kayit.dogrula()
        self.baglanti.execute(
            "UPDATE AtikKaydi SET "
            "tur_id = (SELECT id FROM AtikTuru WHERE ad = ?), "
            "miktar_gram = ?, kayit_tarihi = ?, durum = ?, "
            "teslim_tarihi = ?, aciklama = ? WHERE id = ?",
            (kayit.tur, kayit.miktar_gram, kayit.kayit_tarihi,
             kayit.durum, kayit.teslim_tarihi, kayit.aciklama, kayit_id))
        self.baglanti.commit()

    def son_degisenler(self):
        return self.baglanti.execute(
            "SELECT k.id, k.kayit_tarihi, t.ad, k.miktar_gram, "
            "k.durum, k.teslim_tarihi, k.aciklama "
            "FROM AtikKaydi k JOIN AtikTuru t ON k.tur_id = t.id "
            "ORDER BY k.son_degisiklik DESC, k.id DESC LIMIT 5").fetchall()

if __name__ == "__main__":
    db = VeritabaniYoneticisi()
    for satir in db.baglanti.execute("SELECT * FROM AtikTuru"):
        print(satir)