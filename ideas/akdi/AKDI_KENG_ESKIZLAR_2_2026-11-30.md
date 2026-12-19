# v6 dan keyingi eskizlar

To'rtta yordamchi xaritasi ko'rilgan va [Panek (2022)](https://journals.pan.pl//Content/122362/mainFile.pdf) o'qilgandan keyin, lekin **shu eskizlarga yaqin ishlarni qidirishdan oldin** yozildi. Ikkalasi ham qo'lda tekshiruvdan o'tmadi. Ular g'oya sifatida qulflanmadi, 3 ta g'oya hisobiga kirmaydi va tuzatilgan varianti yozilmaydi. Yangiligi da'vo qilinmaydi.

## E3. O'z bilimlaring orasidagi ziddiyatni hal qil
Bir savolga ikki yo'l bilan ikki xil javob chiqsa, kamida bittasi noto'g'ri. Buni maqsadsiz ham ko'rish mumkin. Qoida: har bir hisob birligiga eng ko'p ziddiyatni kamaytiradigan ishni boshla, ziddiyat qolmasa, to'xta.

**Nega o'tmaydi:**
- **5-to'siq:** tizim ishonchlarini o'chirib yoki juda noaniq qilib ham ziddiyatni yo'qotadi.
- **1-to'siq:** bilmaydigan, lekin ziddiyatsiz tizim hech narsani boshlamaydi.

## E4. Mustaqil ishlarda kerak bo'lgan bilimni o'rgan
**Qayerdan chiqdi:** v6 da foydasiz `j` faqat o'zini ko'paytirib, "foydali" ko'rinishi mumkin edi. Shuning uchun tizim **bilim bahosiga qaramasdan** `m` ta ish boshlaydi. Bilim `c` ulardan nechtasida kerak bo'lgani – `k_c`. Tizim `c` sababli tanlagan ishlar sanalmaydi.

> `(k_c / m) × w_c > a_c` bo'lsa, `c` ni o'rgan.

`a_c` – hozir o'rganishning to'liq narxi, `w_c` – bilim bo'lmagan holda kerak bo'lsa, to'lanadigan narx. Bahosiga qarab tanlangan bilim tasodifan yaxshi ko'rinishi mumkin, shuning uchun uni boshqa ishlarda qayta tekshirish kerak. Keyingi ishda avval ko'rilmagan ehtiyojlar soni uchun Good–Turing bahosi taxminan `f1/m`, bu yerda `f1` – aynan bitta ishda kerak bo'lgan bilimlar soni. U yangi ish boshlashning foydasini baholashga yordam berishi mumkin, lekin o'zi **to'liq to'xtash qoidasi emas**.

**Misol:** `a = 5`, `w = 20`. 10 ta mustaqil ish va tizim `J` sababli tanlagan 30 ta ish bor.

| Bilim | Mustaqil ishlarda kerak bo'lgan | Tizim tanlagan ishlarda kerak bo'lgan | Hammasini sanash | E4 |
|---|---:|---:|---|---|
| J | 0/10 | 30/30 | 30/40 × 20 = 15 → **o'rgan** | 0 → **qoldir** |
| T | 4/10 | 0/30 | 4/40 × 20 = 2 → **qoldir** | 0.4 × 20 = 8 → **o'rgan** |

**Nega o'tmaydi:**
- **6-to'siq:** aynan shu mustaqil ishlar bo'yicha o'rtacha narxni hisoblaydigan oddiy raqib (sample average approximation) ham **ayni tanlovni** qiladi.
- **3-to'siq:** kelajakdagi maqsad mustaqil ishlarga o'xshash, aniqrog'i ular bilan almashtiriladigan (exchangeable) bo'lishi kerak. Dastlabki ishlarni tanlash – yashirin prior.

**Foydali qismi:** tizim o'zi yaratgan ehtiyojni foyda dalili deb olmasligi kerak. Bu boshqa sohalarda ma'lum bo'lishi mumkin, men tekshirmaganman.

## Saboq
Bir xil maqsad va ma'lumotda **optimal** rejalaydigan raqibdan yaxshiroq tanlov bo'lmaydi. Farq uch joydan chiqadi:
1. **boshqa maqsad, prior yoki mezon** – nega u to'g'ri ekanini alohida asoslash kerak;
2. **boshqa ma'lumot** – raqibga ham shu ma'lumotni berish kerak;
3. **kamroq hisob** – teng resursdagi kuchli raqibga nisbatan isbot yoki tajriba kerak.

1 va 2 da farqning o'zi yangi mexanizm ekanini ko'rsatmaydi. **Teng resursdagi tezroq usul** yangi mexanizm bo'lishi mumkin, lekin qo'lda kichik misol buni ko'rsatmaydi. Bu umumiy imkonsizlik isboti emas. 6-to'siqda teng resurs sharti oldindan yozilgan, shuning uchun qoida o'zgarmaydi.
