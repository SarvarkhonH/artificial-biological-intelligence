# AKDI-0 natijasi (2026-11-30)

## Hukm
**Oldindan yozilgan qoida bo'yicha: "foydali ustunlik rad etildi".** Egizaklardan asbob yasash foydasi ham **ko'rsatilmadi**. Bu hukm qulflangan shu sozlamaga tegishli. Shu ko'rinishdagi AKDI-0 ustida ish **to'xtaydi**. Qutqaruvchi variant qilinmaydi.

**Muhim cheklov: asosiy taqqoslash usullarni ajrata olmadi.** AKDI-0, R3, R1 va R6 20 ta urug'ning hammasida **bir xil 8 ta asbobni** tanladi. 3–4 nuqtali bog'langan asboblar aynan 8 ta, men ham K = 8 olganman. Shuning uchun asosiy farqlar aniq 0, oraliqlar [0, 0] chiqdi. Bu **aniq o'lchangan tenglik emas, asboblar ro'yxati bir xilligining natijasi**. Bu sinov usullar boshqa asboblarni tanlaydigan sharoitda nima bo'lishini **ko'rsatmaydi**. Bu mening loyihalash xatoim. Uni dev'dan oldin, n ≤ 6 graflarda ko'p usul 8 ta asbobga yetganini ko'rganimda payqashim kerak edi. Men asboblar soni va xarajatini ko'rdim, lekin usullar tanlagan ro'yxatlarni solishtirmadim.

## Asosiy sonlar (20 urug', 8 yakuniy maqsad, 7 nuqtali 1044 graf)
Farq = AKDI-0 − boshqa usul, foiz punktda. Oraliq faqat namuna va tasodifiy tanlov farqini ko'rsatadi.

| Usul | Balanced accuracy | AKDI-0 farqi [95% oraliq] | Tanlash sarfi, B ning % i |
|---|---:|---:|---:|
| **AKDI-0** | **77.74%** | – | 11.04% |
| **R3** (bir xil qoida, oddiy tartib) | 77.74% | 0.00 [0.00; 0.00] | 3.72% |
| **R1** (kichikdan kattaga, ikkinchi asosiy raqib) | 77.74% | 0.00 [0.00; 0.00] | 3.68% |
| R2 (tasodifiy) | 73.70% | +4.03 [+2.76; +5.28] | 20.29% |
| R4 (farqlarga qarab) | **78.17%** | **−0.44 [−0.86; −0.04]** | 97.81% |
| R5 (qoldiq ma'lumotga qarab) | 76.59% | +1.15 [+0.46; +1.88] | 97.81% |
| R6 (ortiqchasini tashlash) | 77.74% | 0.00 [0.00; 0.00] | 3.68% |
| N1 (tasodifiy graflardan asbob) | 77.68% | +0.05 [−0.49; +0.63] | 11.74% |
| N2 (umumiylik sinovisiz) | 77.36% | +0.37 [−0.30; +1.09] | 54.10% |
| N3 (asboblarni guruhlashda qayta ishlatmasdan) | 77.44% | +0.30 [−0.27; +0.84] | 12.61% |
| R7 (faqat ID) | 55.13% | +22.60 [+20.82; +24.41] | – |
| R8 (faqat n va m) | 68.03% | +9.70 [+8.25; +11.10] | – |

R2, R4–R8, N2 va N3 natijalari qaror qoidasiga kirmadi.

## Nimani o'rgandik?
1. **AKDI-0 shu sinovda R1 tanlagan asboblarni topdi, lekin tanlashga 3 baravar ko'p sarfladi** (11.04% va 3.68%). Sabab yuqorida: 8 ta eng kichik asbob.
2. **Egizaklardan yasash qo'shimcha foyda bermadi (shu sinovda).** N1 20 ta urug'dan 17 tasida boshqa asboblarni tanladi, shuning uchun bu taqqoslash **usullarni haqiqatan ajratdi**. Farq +0.05 punkt, oraliq [−0.49; +0.63]. Egizakdan yasash +5 punktga yaqin foyda berganiga dalil yo'q.
3. **Umumiylik sinovi va qayta ishlatish foydasi ham aniq ko'rinmadi:** N2 va N3 oraliqlari 0 ni o'z ichiga oladi. Bu ularning foydasiz ekanini isbotlamaydi.
4. **ID bilim bermadi.** R7 hech qanday graf asbobisiz 55.13%, n va m ning o'zi esa 68.03% oldi. Bu "farqlar qolmasin" yomon maqsad degan xulosaga mos, lekin ID belgilarining oddiy modelga ta'siri ham bor. Shuning uchun bu umumiy isbot emas.
5. **Graf o'lchovlari foydali:** AKDI-0 n va m dan 9.70 punkt yaxshi. Lekin oddiy R1 ham xuddi shunday natija berdi, demak bu **AKDI g'oyasining foydasi emas**.
6. **R4 AKDI-0 dan 0.44 punkt yaxshi**, lekin tanlashga qariyb 9 baravar ko'p sarfladi. R5 AKDI-0 dan 1.15 punkt past.

**Nazorat maqsadi:** AKDI-0, R3 va R1 farqi 0. Ma'lumot sizishi belgisi chiqmadi, lekin asboblar bir xil bo'lgani uchun bu tekshiruv ham kuchsiz.

**Faol namuna tanlash (R9):** AKDI-0, R1, R3 va R6 74.08%, R4 73.59%, N1 72.85%. Bu ma'lumot uchun.

## Tizim nima qila oladi va nima qila olmaydi?
U kichik graflarda o'zi tanlagan o'lchovlardan foydalanadi. **U o'zidan yangi intellekt yaratmadi va bilimga boy tizim emas.** Bu kichik graflardagi boshlang'ich sinov, ABI yoki AGI haqida xulosa bermaydi. Yangi graf yasash va qonun izlash sinalmadi. "Avval imkonsiz, endi mumkin" sharti **bajarilmagan**.

## Tekshiruv va protokoldan chetlanishlar
- Boshlanish 14:31:13, protokol qulfi **14:33:34**. Kod undan keyin yozildi. Dev 14:37:44 da, yakuniy run 14:37:52 da boshlandi va bir marta bajarildi (yakuniy run 8.3 soniya). Natijadan keyin qayta run qilinmadi.
- Ikkita o'zgarish dev'dan **oldin** `OZGARISHLAR.md` ga yozildi:
  1. Protokoldagi ziddiyat tuzatildi: asboblar tanlanib, yozib qo'yilgandan keyin maqsadlar hisoblanadi.
  2. R4–R6 tanlash hisobi tekin qilindi, chunki R5 dev'da birorta asbob o'lchay olmagan edi. Undan oldin 99-urug'da n ≤ 6 graflardagi **xarajat va asboblar sonini ko'rdim**, aniqlikni ko'rmadim. Bu o'zgarish **raqiblar foydasiga** edi.
- Birinchi test runida 27 tadan 26 tasi o'tdi. 1 ta xato tuzatilgach, **27 tasi ham o'tdi**. `test_final_guard` yakuniy natija yo'qligini tekshiradi, shuning uchun testlar endi qayta ishga tushirilsa, u yiqiladi.
- **Egizak kaliti:** 1–6 nuqtali graflarda tekshirilgan **2680 ta tartiblangan juftlikning hammasida** ishladi. Umumiy isbotning o'zi v3 faylida. Bu ma'lum Lovász teoremasiga yaqin, yangi teorema emas.
- Yakuniy rundan keyin `run.hashes()` qulfdagi barcha hash'larga mos chiqdi.
- **Kichik noaniqlik:** yasalgan shakllarning 3 nuqtadan kichik bo'laklari sarfda hisoblanmadi. Protokolda har bir bo'lakning kanonik shakli hisoblanadi deb yozilgan. Bir nuqtali bo'lakning narxi 0, ikki nuqtalisiniki 2 amal, shuning uchun AKDI-0 sarfi biroz kam ko'rsatilgan. Uning asboblari R1 niki bilan bir xil, shuning uchun bu hukmni o'zgartirmaydi.
- **Kamchilik:** dev byudjeti yakuniy sinovdagidan qattiqroq edi. Dev'da ko'p usul byudjetga yetdi, yakuniyda esa AKDI-0 uning 11% ini ishlatdi. Shu sababli dev'da tanlangan sozlama yakuniy sinovga mos kelmagan bo'lishi mumkin. Bu ham `OZGARISHLAR.md` da oldindan yozilgan.
- **Maqsadlar yashirin emas edi:** ularni men tanladim va ular faqat kod ichida tanlovdan keyin hisoblandi.

### Fayl hash'lari (SHA-256)
| Fayl | Hash |
|---|---|
| `PROTOKOL.md` | `2e8450ba…146f1619` |
| `OZGARISHLAR.md` | `906237d9…dac43a9e9` |
| `core.py` | `a60365d9…d3c10627` |
| `goals.py` | `f4ecbeb4…be3aec869` |
| `evaluate.py` | `69360905…22e0c758` |
| `run.py` | `17e1614e…6d80b1` |
| `test_akdi0.py` | `db955d74…511e5160` |
| `qulf.json` | `49372b12…babb0a74d` |
| `final_tanlov.json` | `0401b1f1…5726a` |
| `final_natija.json` | `7a622765…09b5ce` |

## Keyingi darslar
- Keyingi protokolda asosiy sinovdan oldin **usullar haqiqatan boshqa asboblar tanlashi tekshiriladi**. Bu yakuniy sinov ma'lumotisiz qilinadi. Ular bir xil bo'lsa, sinov ishga tushirilmaydi.
- Kichik graflar bu g'oyani baholash uchun juda sodda bo'lishi mumkin: 3–6 nuqtali nomzodlar bor-yo'g'i 141 ta. Boy muhit kerak bo'lsa, bu **boshqa mexanizm va alohida qaror** bilan bo'ladi, AKDI-0 ni qutqarish uchun emas.
- Egasining talabi (o'zi harakat qiladigan, bilimga boy va o'zi o'rganadigan tizim) **o'zgarmadi**. Bu natija uni hal qilmadi.
