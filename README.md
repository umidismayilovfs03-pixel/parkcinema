# Park Cinema — demo sayt

Flask ilə yazılmış kinoteatr saytı (dərs/demo layihəsi). Üç dildə işləyir: Azərbaycan, İngilis, Rus.

## Səhifələr

| Ünvan | Səhifə |
|---|---|
| `/` | Ana səhifə, filmlər |
| `/cinemas` | Kinoteatrlar |
| `/faq` | Tez-tez verilən suallar |
| `/contact` | Əlaqə |
| `/promotions` | Aksiyalar |
| `/film/1` … `/film/4` | Film haqqında, seanslar, premyeraya geri sayım |
| `/film/<id>/seats` | Oturacaq seçimi və sifariş |
| `/my-tickets` | Biletlərim (yalnız giriş edənlər üçün) |
| `/guide` | Bələdçi: istifadə qaydası və sayt necə işləyir |
| `/admin` | Admin paneli (yalnız adminlər üçün) |
| `/sign` | Giriş / qeydiyyat |
| `/logout` | Hesabdan çıxış |

## İşə salmaq

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Sonra brauzerdə açın: http://localhost:5003

## Necə işləyir

- **Tərcümələr** `app.py` faylındakı `TRANSLATIONS` lüğətindədir. Yeni mətn əlavə etmək üçün açarı hər üç dilə yazın, HTML-də isə `{{ t.acar }}` və `data-i18n="acar"` istifadə edin.
- **İstifadəçilər** `database.db` (SQLite) faylında saxlanılır. Şifrələr açıq yox, hash şəklində yazılır.
- Qeydiyyatda telefon `+994XXXXXXXXX` formatına salınır, giriş telefon və ya e-maillə olur.
- "Şifrəni unutdum" yalnız mesaj göstərir: real e-mail xidməti qoşulmayıb.
- **Filmlər, kinoteatrlar, aksiyalar və FAQ** bazada saxlanılır və **admin panelindən** (Məzmun tabları) əlavə edilir, redaktə olunur, silinir. Başlanğıc məzmun `seed.py`-dədir — baza boş olanda oradan yazılır.
- Admin formunun sahələri `app.py`-dəki `CONTENT` siyahısından avtomatik qurulur.
- **Seans saatları və qiymətlər** `app.py`-dəki `SHOW_TIMES`, `PRICE_STANDARD`, `PRICE_VIP` dəyişənlərindədir.
- **Treyler** əlavə etmək üçün admin panelində filmin "YouTube video ID" sahəsini doldurun.
- Admin panelindən yüklənən şəkillər `static/media/` qovluğuna yazılır.
- Sifarişlər `orders`, əlaqə formundan gələn mesajlar `messages` cədvəlində saxlanılır. Ödəniş demo-dur, real pul çəkilmir.

## Admin təyin etmək

Əvvəlcə saytda qeydiyyatdan keçin, sonra layihə qovluğunda:

```powershell
python -m flask --app app make-admin example@gmail.com
```

Admin paneli: http://localhost:5003/admin. Admin başqa istifadəçiləri panelin özündən admin edə bilər.

## Hostinqə qoymaq

`Procfile` gunicorn üçün hazırdır. Serverdə mütləq `SECRET_KEY` mühit dəyişənini təyin edin, əks halda hər yenidən başlamada istifadəçilər hesabdan çıxmış olur:

```powershell
$env:SECRET_KEY = "uzun-və-təsadüfi-bir-sətir"
```
# parkcinema
