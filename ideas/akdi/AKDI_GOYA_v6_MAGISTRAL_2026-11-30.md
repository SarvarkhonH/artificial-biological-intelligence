# Magistral (v6): shu g'oya bo'yicha qidirishdan oldin

**Sana:** 2026-11-30. Bu keng izlanishdagi 1-g'oya. Yozishdan oldin yordamchilarning to'rtta xaritasini ko'rdim, ularda tilga olingan ishlarning ko'pini o'qimaganman. Iqtisoddagi **fon Neyman o'sish modeli** va **magistral (turnpike) teoremasini** xotiradan bilaman, g'oya shulardan olingan. v1–v5, E1 va E2 ning tuzatilgan varianti emas. **Yangiligi tekshirilmagan.** Kod va hisob skripti yo'q. Bu matn keyin o'zgartirilmaydi.

## Prinsip
> **Maqsad noma'lum va undan oldin vaqt ko'p bo'lsa, o'rganish qobiliyatini eng tez o'stiradigan ishlar to'plamini tanla. Maqsadga o'tishni keyinga qoldir.**

1. Har bir ish (faoliyat) ayrim zaxiralarni sarflab, boshqalarini hosil qiladi. Zaxira – ko'nikma, vosita yoki hisob quvvati.
2. Tizim o'z tajribasidan bu kirish va chiqishlarni baholaydi.
3. Bir-birini tezlashtiradigan ishlar ichidan umumiy o'sish koeffitsienti `α` eng kattasini topadi.
4. **Boshlash:** shu to'plamdagi ishlar.
5. **E'tiborsiz qoldirish:** eng yaxshi aralashmaga kirmaydigan ishlar.
6. **To'xtash:** tanlash va o'lchash narxi bilan ham `α ≤ 1` bo'lsa yoki maqsad kelsa.

Qiymat manbai – o'rganish qobiliyatining o'sishi. Omon qolish istagi va maqsadlar ro'yxati kerak emas. Lekin **qaysi zaxiralar hisobga olinishi** berilgan.

## Qo'lda misol
`x` – umumiy qobiliyat. Faoliyatlar chiziqli, har biri 1 davr oladi. Sarflanmagan zaxira saqlanadi. Boshida 1 `x` bor. Uchta bo'sh davrdan keyin maqsad ma'lum bo'ladi va yana bitta davr beriladi. Bo'sh davrlarning boshqa foydasi yo'q.

| Faoliyat | Natija |
|---|---|
| C | 1 `x` → 1.5 `x` |
| D1 | 1 `x` → 3 `y1` (1-maqsad uchun) |
| D2 | 1 `x` → 2 `y2` (2-maqsad uchun) |

- **Magistral** uch marta C ni bajaradi: `x = 1.5³ = 3.375`. Keyin maqsadga qarab **10.125 `y1`** yoki **6.75 `y2`** oladi.
- **Eng ehtimoliy maqsadga darhol tayyorlanish** (masalan, D1): 3 `y1`. 2-maqsad kelsa, 0 `y2`.

Bu misolda C dan boshlash **ikkala maqsadda ham yaxshiroq**, ularning ehtimoli kerak emas. C har davrda zaxirani oshiradi, D1 va D2 esa keyin ham mumkin. Modelda narxga sarflangan `x` ham kirgan. Faoliyatlarni o'lchash va tanlash narxi kirmagan.

## Ehtimoliy kuch
Magistral teoremasi men eslaganimdek qo'llansa, mos shartlarda uzoq muddatli optimal yo'llar turli yakuniy maqsadlarda ham ko'p vaqt bir xil o'sish yo'liga yaqin yuradi. Demak, har bir maqsad uchun alohida reja tuzish o'rniga **bitta o'sish hisobi** yetishi mumkin. Aniq shartlarni **o'qib tekshirish kerak**.

## Oldindan ko'rinib turgan xavflar
1. **Behuda o'sish:** `1 x → 1 j` va `1 j → 2 j` bo'lsin, `j` hech bir maqsadga yaramasin. Uning o'sishi 2 > 1.5, shuning uchun qoida `j` ni tanlab, **ikkala maqsadda ham 0** olishi mumkin. Buni taqiqlash uchun "o'sadigan zaxira maqsadlarga ulanadi" degan shart kerak. Bu esa maqsadlar sinfi haqidagi ma'lumot.
2. **Qayta nomlash:** tovar o'rniga ko'nikma qo'yilgan fon Neyman modeli yoki iqtisoddagi inson kapitali modeli bo'lib chiqishi mumkin.
3. **Istalgan bitta maqsad yetishi mumkin:** teorema kuchli bo'lsa, tasodifiy bitta maqsad tanlab, uzoq rejalaydigan raqib ham shu yo'lga chiqadi. Unda bitta o'sish hisobi ustunlik bermaydi.
4. **Bilim tovar emas:** u ishlatilganda kamaymaydi, ko'pincha bir marta o'rganiladi va foydasi kamayib boradi. Chiziqli, cheksiz o'sish modeli noto'g'ri bo'lishi mumkin.
5. **Noma'lum texnologiya:** kirish va chiqishlarni o'rganish narxi katta bo'lishi mumkin.
6. **Kutish:** hisob quvvatini keyin ham sarflash mumkin, kechikish zararsiz va o'sish vaqti cheklanmagan bo'lsa, kutish yana yomonroq bo'lmasligi mumkin. Ustunlik bo'sh yoki qaytmas vaqtdan keladi.

## Koddan oldingi qat'iy sinov
1. **Fon Neyman va turnpike:** aniq qoida va shartlar.
2. **Horvitz:** bo'sh vaqtdagi oldindan hisoblash va umumiy qismlar.
3. **Uzoq rejalaydigan raqib:** tasodifiy **bitta** maqsad, bir xil model va resurs.
4. **O'rganishni o'rganish, resurs to'plash yoki "power-seeking" va empowerment:** ayni qoida bormi?

**To'xtatish:**
- qoida 1, 2 yoki 4 dagi ma'lum qoidaning boshqa nomi bo'lsa – 2-to'siq;
- 1-xavfdagi behuda o'sish yo'q qilinmasa – 5-to'siq; uni yo'q qilish uchun raqibga berilmagan maqsad ma'lumoti kerak bo'lsa – 3-to'siq;
- 3-raqib teng resursda ayni qarorga kelsa – 6-to'siq.

Bittasi ham v6 ni **yangi prinsip sifatida** to'xtatadi. Qutqaruvchi variant qilinmaydi. Magistral teoremasining AKDI uchun foydali bo'lishi alohida savol, bu yangilik emas.
