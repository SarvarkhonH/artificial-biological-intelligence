# Til farqi (v4): shu g'oya bo'yicha qidirishdan oldin

**Sana:** 2026-11-30. Bu v1–v3 ning tuzatilgan varianti emas. Uni yozishdan oldin Alien Coding matnini to'liq o'qidim (rasmlarsiz). Avvalgi ishlarning ayrim qismlarini ham ko'rganman. **Yangiligi tekshirilmagan.** Kod va hisob skripti yo'q. Bu matn keyin o'zgartirilmaydi.

## Savol
Alien Coding ketma-ketliklar ro'yxatini tayyor oladi va nimani o'rganishni tanlamaydi. Ro'yxat bo'lmasa, **tizim nimani o'rganishi kerak?**

## 1. Bitta til yetarli emas (qo'lda hisob)
Faraz qilaylik:
- `K_men(x)` – x ni mening tilimda yozadigan eng qisqa dastur uzunligi (bitda).
- x ni keyin noldan qidirish narxi taxminan `2^K_men(x)`. Oldindan saqlangan bo'lsa, deyarli tekin.
- Keyin x kerak bo'lish ehtimoli `P(x)`, taxminan `2^-K_maqsad(x)`. Bu – x ning maqsadlar tilidagi soddaligi.

Demak, x ni oldindan o'rganishning taxminiy foydasi:

> **`P(x) × narx(x) ≈ 2^(K_men(x) − K_maqsad(x))`**

Maqsadlar tili meniki bilan bir xil bo'lsa, natija har bir x uchun **taxminan 1**. Sodda narsa ko'proq kerak bo'ladi, lekin uni keyin topish ham arzon. Bu ikki ta'sir bir-birini yo'q qiladi. **Shunday farazda soddalikning o'zi nimani o'rganishni tanlab bermaydi.** Saqlash va hozirgi qidiruv narxi bu hisobga kirmaydi.

## 2. Prinsip
> **Menga qimmat, lekin boshqa tillarda sodda narsani o'rgan.**

Tizimni harakatga keltiradigan narsa – tillar orasidagi **soddalik farqi**. Omon qolish yoki mukofot shart emas.

1. Tizim bir nechta mustaqil dasturlash tiliga ega. Ularning boshlang'ich amallari har xil.
2. Har bir til kichik dasturlar yaratadi. Bir xil natija bergan dasturlar solishtiriladi. Cheklangan qidiruvda `K` ning faqat **yuqori chegarasi** topiladi.
3. Tizim boshqa tillarda qisqa, o'z tilida esa uzun narsani tanlaydi.
4. U shu narsani o'z tilida topadi yoki boshqa tildan tarjima qiladi, tekshiradi va yangi tushuncha sifatida **o'z tiliga qo'shadi**.
5. Endi u va undan yasalgan narsalar arzonlashadi. Farqlar qayta hisoblanadi.
6. Kutilgan foyda narxdan oshmasa, tizim **to'xtaydi**.

Tushuncha qo'shilishi 3-muammo bilan kesishadi, bu **B yo'li**.

## 3. Farqli qaror: qo'lda misol
Uchta til bor, vazni teng. A – mening tilim. Sonlar – eng qisqa dastur uzunligi.

| Narsa | A (men) | B | C |
|---|---:|---:|---:|
| x | 3 | 12 | 11 |
| y | 4 | 5 | 4 |

- **Faqat A da eng sodda narsani tanlaydigan tizim** x ni oladi (3 < 4).
- **Kerak bo'lish ehtimoli** uchta tilning o'rtachasi bilan:
  - x: (1/8 + 1/4096 + 1/2048)/3 ≈ **0.0419**
  - y: (1/16 + 1/32 + 1/16)/3 ≈ **0.0521**
- **Foyda = ehtimol × A dagi qidiruv narxi:**
  - x: 0.0419 × 8 ≈ **0.335**
  - y: 0.0521 × 16 ≈ **0.833**

**Til farqi y ni tanlaydi.** x asosan mening tilimdagi qulay amal tufayli sodda bo'lishi mumkin, y esa uchala tilda ham sodda. Faqat A ga qaralsa, ikkalasining foydasi ham 1 bo'ladi: (1/8)×8 va (1/16)×16.

## 4. Oldindan ko'rinib turgan eng katta xavf
Tillar ehtimollarining aralashmasi ham **bitta yangi ehtimollik modeli**. Shu aralashmani biladigan Bayes rejalashtiruvchisi ayni hisobni qiladi. Maks–min qoida ishlatilsa, u ham mos "eng yomon" taqsimot uchun Bayes yechimi bo'lishi mumkin. Shuning uchun g'oya yangi tanlov qoidasidan ko'ra **yangi boshlang'ich taxmin** bo'lib chiqishi mumkin.

**Tillarni kim tanlaydi?** Odam tanlasa, u maqsadlar haqidagi taxminni ham kiritadi. X/Y cheklovi yo'qolmaydi, u **til tanlashga ko'chadi**.

## 5. Boshqa xavflar
1. **Eskilik:** Solomonoff ehtimoli, Levin qidiruvi, mashinaga bog'liq bo'lmagan algoritmik ehtimol, universal taxminlarning tilga bog'liqligi, DreamCoder/Stitch, PowerPlay va compression progress yaqin bo'lishi mumkin. Alien Coding'dan tashqari bularni xotiradan yozdim yoki qisman ko'rganman.
2. **K hisoblanmaydi:** faqat topilgan qisqa dasturni bilamiz. Katta K farqi yomon qidiruv natijasi bo'lishi mumkin.
3. **Tillar mustaqil bo'lmasligi mumkin:** ularni bir odam yasasa, ular bir xil xatoni takrorlashi mumkin.
4. **Juda qimmat:** har bir tilda qidirish kerak. Bu narx ham foydadan ayirilishi kerak.
5. **Cheksiz yig'indi:** 1-bo'lim foydalari cheksiz ko'p narsa bo'yicha yig'ilmaydi. Hisob cheklangan nomzodlar va resurs uchun.

## 6. Koddan oldingi qat'iy sinov
Har bir raqib til farqini hisoblay oladigan bir xil ma'lumot, dastur natijalari va resursga ega.

1. **Alien Coding:** nimani o'rganishni tanlaydimi? Boshqacha qaror bo'lishi yetarli emas, chunki unga maqsadlar berilgan.
2. **Eng soddasini tanlaydigan yoki PowerPlay'ga o'xshash usul:** farqli misol bormi?
3. **Kutubxona o'rganish:** o'z yechimlaridagi takrorlanishni tanlash boshqacha qaror beradimi?
4. **Asosiy raqib – xuddi shu til aralashmasi bilan P(x) × narx(x) ni hisoblaydigan usul.** Cheklangan hisobda **aniq, boshqacha va foydaliroq** qaror bo'lishi kerak.

**4-raqib doim bir xil qaror qilsa yoki farq faqat boshqa taxmin hisobiga bo'lsa, v4 yangi prinsip sifatida to'xtaydi va kod taklif qilinmaydi.** Eng yaqin ishda ayni g'oya bo'lsa ham shunday. Qutqaruvchi variant qilinmaydi.
