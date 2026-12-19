# Protokolga o'zgarishlar

## 1. 2026-11-30 14:34:08, kod va rundan oldin
3-bo'limda ziddiyat bor: maqsadlar asboblar qulflangandan keyin hisoblanadi deyilgan, lekin sinf qoidasi usullar ishlashidan oldin tekshiriladi deb ham yozilgan. Quyidagi tartib ishlatiladi:

1. Barcha usullar barcha urug'larda **asboblarni tanlaydi**. Tanlov faylga yozilib, hash'i olinadi.
2. Maqsad javoblari **shundan keyin** hisoblanadi. Sinf qoidasi va zaxira maqsadlar qo'llanadi.
3. Oddiy model o'qitiladi va baholanadi. 2-qadam bundan oldin tugaydi.

Asbob tanlash kodi maqsad javoblarini olmaydi. Boshqa qoidalar o'zgarmadi.

## 2. 2026-11-30 14:37:32, dev va yakuniy rundan oldin, aniqlik natijalari ko'rilmagan
**Muammo:** testda dev bosqichida R5 birorta ham asbob o'lchamadi. Uning zaxirasi 120 640 amal, B esa 41 524. Bu kuchli raqibni sun'iy zaiflashtiradi.

**Tuzatish:** R4, R5 va R6 uchun tanlash va chiziqli qoldiq hisoblari **tekin**. Zaxira olib tashlandi. Ular faqat `hom` o'lchovlari uchun to'laydi. Bu o'zgarish **raqiblar foydasiga** qilindi. AKDI-0, R3, N1–N3, B, K va qaror qoidalari o'zgarmadi.

**Bundan oldin nimani ko'rdim?** Faqat n ≤ 6 graflarda 99-urug'dagi xarajat, o'lchangan va tanlangan asboblar sonini. Bu urug' dev yoki yakuniy sinovga kirmaydi. Model o'qitilmadi, aniqlik hisoblanmadi. 7 nuqtali graflarda o'lchov yoki maqsad hisoblanmadi.

**Ko'ringan cheklov:** dev'da byudjet ko'p usul uchun tor, n ≤ 6 tanlovida esa ko'p usul K = 8 ga B tugamasdan yetadi. Shuning uchun dev sozlamasi yakuniy sinov uchun eng yaxshisi bo'lmasligi mumkin. Yakuniy farq ham byudjetdan ko'ra ko'proq **qaysi asboblar tanlanishiga** bog'liq bo'ladi. B ni bu ma'lumotga qarab **o'zgartirmayman**.
