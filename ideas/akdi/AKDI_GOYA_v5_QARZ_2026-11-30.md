# Qarz (v5): shu g'oya bo'yicha qidirishdan oldin

**Sana:** 2026-11-30. Bu v4 ning tuzatilgan varianti emas: til aralashmasi va kelajak maqsadlari taxmini yo'q. **Yangiligi tekshirilmagan.** Kod va hisob skripti yo'q. Bu matn keyin o'zgartirilmaydi. Yozishdan oldin Alien Coding, Prospective Compression, Leike–Hutter, Gupta va Müller ishlarining ajratib olingan matnini o'qiganman (rasmlarsiz, ayrim formula belgilari tushib qolgan).

## Savol
Kelajakda nima kerakligini bilmasdan, tizim qaysi tushunchani o'rganishni qanday tanlaydi?

## Prinsip
> **Kelajakni taxmin qilma. Biror tushuncha yo'qligi uchun to'lagan ortiqcha narxing uni o'rganish narxiga yetganda, uni o'rgan.**

1. Tizim dunyodan kelgan ma'lumotni tushuntiradi yoki oldindan aytadi. Har bir ishning narxi bor (bit yoki amal).
2. Har bir nomzod tushuncha `c` uchun **qarz** yuritiladi: `D(c)` = `c` bo'lganida tejaladigan narxlar yig'indisi.
3. Keyingi ish bilan qarz `c` ni o'rganish narxi `p(c)` ga yetsa, tizim `c` ni shu ishdan **oldin** o'rganadi.
4. O'rganilgan tushuncha boshqa nomzodlarning qarzi va narxini o'zgartirishi mumkin.

**Shovqin:** hech bir nomzod sof shovqin narxini tizimli ravishda kamaytirmasa, unga qarz yig'ilmaydi. Nomzodlar juda ko'p bo'lsa, tasodifiy mosliklar soxta qarz berishi mumkin.

## Kafolat (bitta tushuncha, qo'lda)
Farazlar: bitta nomzod bor va u boshidan ma'lum; tejash va o'rganish narxi bir xil birlikda; tejashlar manfiy emas; o'rganilgach barcha keyingi tejash olinadi; saqlash va qarzni hisoblash tekin.

Faqat ortiqcha narxni sanaymiz. Hammasini oldindan bilgan eng yaxshi yechim `OPT = min(jami tejash, p)` to'laydi.
- O'rganmasa: to'lagani jami tejashga teng va u `p` dan kichik. Nisbat 1.
- O'rgansa: avval `p` dan kam, keyin `p` to'laydi. Jami `2p` dan kam, `OPT = p`.

Demak, narx `OPT` ning **2 baravaridan oshmaydi**, kelajak qanday bo'lishidan qat'i nazar. Bu ma'lum "ijara yoki sotib olish" (ski rental) hisobi, **yangi teorema emas**. Ko'p va bir-biriga bog'liq tushunchalar uchun bu kafolat **ko'rsatilmagan**.

## Oldindan ko'rinib turgan xavflar
1. **Ski rental va JIT-kompilyatorlar** ko'p ishlatilgan narsaga chegara bo'yicha mablag' sarflaydi. Bu ayni qoida bo'lishi mumkin.
2. **Online MDL (eng katta xavf):** MDL ham tushunchani "tejagan bitlari uning o'z uzunligidan oshsa" qo'shadi. Narxlar bitda bo'lsa, ikki qoida bir xil bo'lib chiqishi mumkin.
3. **Ko'p tushunchalar:** online facility location va online set cover bunga yaqin bo'lishi mumkin. Ularni xotiradan yozdim.
4. **O'zi harakat qilish yo'q:** qarz faqat bajarilayotgan ishdan yig'iladi. Tizim **qaysi ishni boshlashni** hal qilmaydi. Shu hal qilinmasa, g'oya AKDI 1-muammosining to'liq javobi emas.
5. **Nomzodlarni kim beradi?** Qarzni hisoblash uchun nomzod oldindan bo'lishi yoki tarixdan tiklanishi kerak. Bu narx katta bo'lishi mumkin.

## Koddan oldingi qat'iy sinov
Raqiblarda bir xil nomzodlar, tarix, narxlar va resurs bor.
1. **Online MDL / retrospektiv siqish** (uzunlik jarimasi bilan, har qadamda).
2. **Ski rental / JIT chegarasi.**
3. **Online facility location yoki set cover** (ko'p tushuncha uchun).
4. **Kelajakni modellashtiradigan usul** (Prospective). Bunda faqat boshqacha qaror yetarli emas, chunki u boshqa taxmin ishlatadi.

**1, 2 yoki 3-raqib nomlari almashtirilgan holda ayni qoida bo'lsa, v5 yangi prinsip sifatida to'xtaydi va kod taklif qilinmaydi.** Qaysi ishni boshlashni tanlash hal qilinmasa ham, u AKDI 1-muammosi yechimi deb atalmaydi. Qutqaruvchi variant qilinmaydi.
