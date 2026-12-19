# AKDI-0 protokoli (koddan oldin qulflandi)

**Boshlanish:** 2026-11-30 14:31:13. **Qat'iy oxiri:** 18:31:13. Yakuniy run **17:45** gacha boshlanmasa, "tugallanmadi" deb yoziladi.
**Ruxsat:** egasi "Ha, boshla" dedi: lokal, $0, jami 4 soat, avval protokol. **Push va yangi paket yo'q.**
**Asos:** `AKDI_0_DIZAYN_2026-11-30.md` (SHA-256 `12f7daa4…961d4d02`). Farq bo'lsa, shu protokol ustun. Farqlar 11-bo'limda.

Kod yozish boshlanganidan keyin protokol matni o'zgarmaydi. Zarur o'zgarish `OZGARISHLAR.md` ga, unga aloqador rundan **oldin**, sana bilan yoziladi. Yakuniy natija ko'rilgach hech narsa o'zgartirilmaydi.

## 1. Savol
> Teng xarajatda **hozirgi asboblar ajrata olmagan graflardan yasalgan asboblar** keyin ochiladigan maqsadlarda kuchli raqiblardan kamida 5 foiz punkt yaxshiroqmi?

**Mening oldindan taxminim: yo'q yoki xulosa chiqmaydi.** Sababi 5-bo'limda. Bu taxmin natijani baholashga ta'sir qilmaydi.

## 2. Ma'lumot
- `networkx` graf atlasidan 1–7 nuqtali oddiy graflar olinadi (0 nuqtali graf chiqariladi). Kutilgan sonlar: 1, 2, 4, 11, 34, 156, 1044, jami 1252. Boshqacha chiqsa, run to'xtaydi.
- **Rivojlantirish (dev):** asboblar ≤5 nuqtali 52 ta grafda tanlanadi, 32 ta o'quv namunasi ham shu yerdan olinadi. Sinov 6 nuqtali 156 ta grafda o'tadi.
- **Yakuniy:** asboblar ≤6 nuqtali 208 ta grafda tanlanadi, o'quv namunalari ham shu yerdan olinadi. Sinov **7 nuqtali 1044 ta grafda** o'tadi.
- Dev kodi 7 nuqtali graflarning o'lchovi yoki maqsad javoblarini hisoblamaydi.

## 3. Maqsadlar (hammasi ha/yo'q)
**Dev:** bog'langan; ikki bo'lakli; sikl bor.

**Yakuniy:**
1. xromatik son ≥ 4
2. mustaqil to'plam soni ≥ 4
3. klik soni ≥ 4
4. eng katta moslashuv ≥ 3
5. avtomorfizmlar soni ≥ 4
6. planar
7. Hamilton sikli bor (≥3 nuqta)
8. uchburchak yo'q

**Zaxira, shu tartibda:** artikulyatsiya nuqtasi bor; bog'langan va diametri ≤ 2; barcha darajalar juft.

**Nazorat:** m > n(n−1)/4. Bu faqat n va m ga bog'liq.

**Sinf qoidasi:** kam uchraydigan sinf o'quv ro'yxatida kamida 5 ta va sinov ro'yxatida kamida 20 ta bo'lishi kerak. Bajarilmasa, yakuniy maqsad navbatdagi mos zaxira bilan almashtiriladi. Zaxira qolmasa, maqsad tashlanadi. Dev maqsadi ham shunday tashlanadi. Dev'da kamida 2 ta yoki yakuniy sinovda kamida 6 ta maqsad qolmasa, natija "tugallanmadi". Dastur buni **yakuniy bosqich boshida, usullar ishlashidan oldin** hal qiladi.

**Muhim cheklov:** maqsadlar asboblar qulflangandan keyin hisoblanadi, lekin ularni men bilaman. Bu tadqiqotchidan yashirin sinov emas.

## 4. O'lchov va xarajat
- O'lchov `hom(F, G)`. Barcha usullarga **n va m** tekin beriladi.
- Asboblar – 3 tadan nuqtali **bog'langan** graflar. Yuqori chegara dev'da 5 nuqta (kutilgan 29 ta), yakuniyda 6 nuqta (kutilgan 141 ta). K1 va K2 n va m ni takrorlagani uchun olinmaydi. Bog'lanmagan shakl bog'langan bo'laklarga ajratiladi: uning `hom` soni bo'laklar sonlarining ko'paytmasiga teng. Demak, butun shakl ajratsa, kamida bitta bo'lagi ham ajratadi.
- **Asboblar soni K = 8.**
- **Amal byudjeti B:** shu bosqichdagi barcha asboblarni barcha tanlash graflarida o'lchash narxining **25%** i.
- **Amallar hisobi:**
  - `hom`: qidiruv ko'rgan to'liq va qisman joylashlar soni;
  - k nuqta va e chiziqli manba grafning har bir bo'linishi: k + e;
  - k nuqtali bo'lakning kanonik shakli: k!·k(k−1)/2;
  - bitta ball hisobi: N, ya'ni tanlash graflari soni;
  - chiziqli qoldiq hisobi: N·(saqlangan asboblar + 2).
- Oddiy usullarga tayyor asboblar ro'yxati **tekin** beriladi. Bu raqiblar foydasiga qilingan.
- Keyingi amal byudjetga sig'masa, u bajarilmaydi va usul to'xtaydi. O'lchangan natija qayta ishlatilsa, o'lchov narxi ikkinchi marta olinmaydi.
- Tezlik uchun `hom` jadvali oldindan hisoblanadi, lekin usulga **so'ralgan o'lchovgina** ko'rinadi va to'liq narxi olinadi.
- Tanlangan asboblarni yakuniy sinovda ishlatish narxi va vaqt alohida yoziladi. Ular qarorga ta'sir qilmaydi.

## 5. AKDI-0
1. n, m va saqlangan asboblar natijasi bir xil graflar bitta guruhga tushadi. Moslik **aniq** yoki **taxminiy** bo'ladi. Taxminiy usulda n va m aniq, asbob natijasi esa `floor(log2(1+v))` ko'rinishida solishtiriladi.
2. Eng katta guruh olinadi. Tenglikda atlas raqami eng kichik graf bor guruh tanlanadi. Undan urug' bo'yicha tasodifiy juftlik (A, B) olinadi.
3. A va B ning ilmoqsiz birlashtirilgan shakllari yasaladi va bog'langan bo'laklarga ajratiladi. 3 nuqtadan kichik bo'laklar tashlanadi. Qolganlari (nuqta, chiziq, kanonik kod) tartibida sinaladi. Bir juftlikdan ko'pi bilan **5 ta**, shu raundda hali sinalmagan nomzod olinadi.
4. **Yodlashga qarshi sinov:** V – A va B dan tashqari tanlash graflari. Ball – V dagi hozir ajralmagan, F ajratadigan juftliklar soni. Juftlikdagi ikkala F qiymati ham V da **kamida 3 ta grafda** uchrashi kerak. Qiymatlar shu konfiguratsiyaning aniq yoki taxminiy usulida solishtiriladi.
5. Ball musbat va V dagi ajralmagan juftliklar sonining **θ qismidan** kam bo'lmasa, F saqlanadi va yangi raund boshlanadi.
6. Bir raundda ketma-ket 20 ta juftlikdan asbob topilmasa, egizak qolmasa, K to'lsa yoki B tugasa, usul **to'xtaydi**. Asboblar soni K dan kam qolishi mumkin. Egizaklar tugagach yangi graf yasash bu bosqichda sinalmaydi.

**Nega ustunlik kutmayman?** Egizakdan chiqqan kichik shakllar ham kichikdan kattaga sinaladi, demak, ro'yxat 3-raqibnikiga o'xshab ketishi mumkin. Farq asosan qaysi asboblar o'tkazib yuborilishida va yasash narxida bo'ladi.

## 6. Raqiblar va nazoratlar
"Kichikdan kattaga" – (nuqta, chiziq, kanonik kod) tartibi.

- **R1:** kichikdan kattaga birinchi K ta asbob.
- **R2:** urug' bo'yicha tasodifiy K ta asbob.
- **R3 (asosiy):** AKDI-0 ning aynan shu guruh, V, ball va saqlash qoidasi, lekin nomzodlar kichikdan kattaga olinadi. V uchun AKDI-0 ning juftlik tanlash qoidasi ishlatiladi. Har 5 nomzoddan keyin yangi juftlik olinadi. Raundda 20 ta juftlik yoki barcha nomzodlar tugasa, to'xtaydi.
- **R4:** byudjet yetguncha nomzodlar kichikdan kattaga o'lchanadi. Keyin eng ko'p yangi aniq juftlikni ajratadiganlari ketma-ket tanlanadi. Foydali nomzod qolmasa, K gacha kichikdan kattaga to'ldiriladi. Tanlash narxi uchun byudjetda K·(asboblar soni)·N amal zaxira qilinadi.
- **R5:** R4 kabi o'lchaydi. Keyin standartlashtirilgan log1p(hom) ning [1, log1p(n), log1p(m), saqlanganlar] orqali tushuntirilmagan qoldig'i eng katta asbobni ketma-ket tanlaydi. Zaxira: K·(asboblar soni)·N·(K+2).
- **R6:** kichikdan kattaga yuradi. log1p(hom) ning [1, log1p(n), log1p(m), saqlanganlar] bilan tushuntirilmagan ulushi **0.001 dan kichik** bo'lsa, asbob tashlanadi. Bu QuickSpec'ning o'zi emas.
- **R7:** faqat ID. O'quv grafi o'z ID belgisiga ega, yangi grafda barcha belgilar 0. n va m ham beriladi. **K va B chegarasi qo'llanmaydi**, faqat nazorat sifatida ishlatiladi.
- **R8:** faqat n va m.
- **R9:** 1 ta usul emas, qo'shimcha tekshiruv. Har bir usul 32 ta namunani o'z belgilaridan tanlaydi: birinchisi tasodifiy, keyingisi tanlanganlardan eng uzog'i. Standartlashtirish uchun tanlash ro'yxatidagi belgilar ishlatiladi, maqsad javoblari ishlatilmaydi. Tanlangan namunada faqat bitta sinf bo'lsa, doim shu sinf aytiladi.

**Sabab nazoratlari** (AKDI-0 sozlamasi bilan):
- **N1:** egizak juftlik o'rniga ikkita **tasodifiy** tanlash grafi olinadi. Nuqta soni egizaklarniki bilan bir xil bo'ladi. V dan shu ikki graf chiqariladi. Qolgan qoidalar o'zgarmaydi.
- **N2:** yodlashga qarshi sinov o'rniga F tanlangan (A, B) juftligini ajratsa, saqlanadi.
- **N3:** saqlangan asboblar keyingi guruhlashda **ishlatilmaydi**. Guruhlar faqat n va m bo'yicha tuziladi. Bitta asbob ikki marta saqlanmaydi.

## 7. Oddiy model
- Belgilar n, m va asbob natijalaridan tuziladi. Ikki variant bor: **log** (`log1p(n)`, `log1p(m)`, `log1p(hom)`) va **zichlik** (`n`, `2m/n²`, `hom/n^k`). R7 ning ID belgilari o'zgartirilmaydi.
- Belgilar 32 ta o'quv namunasi bo'yicha standartlashtiriladi. Bu namunalarda o'zgarmaydigan belgi tashlanadi.
- **Ridge:** ±1 javob, sinf vazni teng, erkin had jazolanmaydi, λ ∈ {0.1, 1, 10}. Chegara 0, 0 musbat sinf hisoblanadi.
- **k-NN:** k ∈ {1, 3}. Masofa teng bo'lsa, ro'yxatda oldin turgan o'quv namunasi olinadi.
- **Namunalar:** har bir urug' va maqsadda barcha usullar (R9 dan tashqari) **bir xil** 32 ta grafni oladi. Avval har sinfdan 2 ta, qolgan 28 tasi sinfga qaramay tasodifiy olinadi, takrorlanmaydi.
- Ko'rsatkich – **balanced accuracy**. Har bir urug'da maqsadlar bo'yicha o'rtacha olinadi, nazorat alohida hisoblanadi.

## 8. Dev va qulf
Dev urug'lari: **1000–1009**.
1. Belgi varianti × model bo'yicha 10 ta sozlamadan bittasi **faqat R1, R2, R4, R5, R6 va R8** ning dev o'rtachasi bo'yicha tanlanadi. AKDI-0 va R3 bu tanlovga kirmaydi.
2. AKDI-0 va R3 **alohida** sozlanadi: moslik {aniq, taxminiy} × θ {0, 0.1}. Har biri uchun eng yaxshi dev natijasi olinadi.
3. R1, R2, R4, R5 va R6 dan dev natijasi eng yaxshi bo'lgani **ikkinchi asosiy raqib** bo'ladi.
4. Tenglikda ro'yxatda birinchi turgani tanlanadi. Tartib: log, zichlik; ridge 0.1, 1, 10; 1-NN, 3-NN; aniq, taxminiy; θ 0, 0.1; R1 dan R6 gacha.

Natija `qulf.json` ga yoziladi. Unda protokol, kod va `OZGARISHLAR.md` (bo'lsa) hash'lari bo'ladi. Yakuniy run hash'lar mos kelsa va yakuniy natija fayli **hali bo'lmasa**, boshlanadi. Qulfdan keyin kod o'zgarmaydi.

## 9. Yakuniy qaror
Yakuniy urug'lar: **2000–2019**. Har bir urug'da AKDI-0 va raqib farqi hisoblanadi. 20 ta farqdan 10 000 marta qayta tanlab, 2.5% va 97.5% kvantillar olinadi (bootstrap urug'i **12345**). Qoidalar shu tartibda tekshiriladi:

1. **To'xtatildi va tekshiriladi:** nazorat maqsadida AKDI-0 R3 dan ham, ikkinchi raqibdan ham **≥ +5 punkt** yaxshi va ikkala quyi chegara > 0. Bu holda ustunlik haqida xulosa chiqarilmaydi.
2. **Qo'llab-quvvatlandi:** R3 va ikkinchi raqibga qarshi o'rtacha farq **≥ +5 punkt**, ikkala quyi chegara > 0. N1 ga qarshi quyi chegara ham > 0.
3. **Foydali ustunlik rad etildi:** R3 yoki ikkinchi raqib bilan farqning yuqori chegarasi **< +5 punkt**.
4. **Xulosa yo'q:** qolgan barcha holatlar.

Bundan tashqari, AKDI-0 − N1 farqining quyi chegarasi 0 dan katta bo'lmasa, **egizakdan yasashning foydasi ko'rsatilmadi** deb yoziladi. N2, N3, R7–R9, har bir maqsad, asboblar soni, xarajat va vaqt **hisobot uchun** beriladi, yakuniy qarorni o'zgartirmaydi.

**20 ta urug' nimani ko'rsatadi?** Graflar va maqsadlar o'zgarmaydi. Oraliq faqat namuna va tasodifiy tanlov farqini ko'rsatadi, boshqa graf yoki maqsadlarga natija qanday ko'chishini **ko'rsatmaydi**.

## 10. Avtomatik testlar (dev rundan oldin o'tishi shart)
- `hom`: K3→S = 0, K3→U = 6; K1,2→S = 12, K1,2→U = 12; K1,3→S = 30, K1,3→U = 24. Tasodifiy kichik graflarda oddiy to'liq sanash bilan ham solishtiriladi.
- Graflar va bog'langan asboblar soni; dev kodi 7 nuqtali graf ishlatmasligi.
- S va U ning to'ldiruvchi va chiziqli graf amallari dizayndagi devorni tasdiqlashi.
- U ning 15 ta bo'linishidan 4 tasi ilmoqsiz bo'lishi va 2 xil shakl (U, K3) berishi.
- **Egizak kaliti:** 1–6 nuqtali graflar ichida n va m teng, izomorf bo'lmagan **har bir** juftlikda A ning bog'langan bo'laklaridan kamida bittasi A va B ni ajratishi. A va B o'rni almashtirilib ham tekshiriladi.
- Nomzod, K va B chegaralari; narxi ikki marta olinmasligi; bir xil urug' bir xil natija berishi.
- Barcha usullar bir xil namunani olishi (R9 dan tashqari); balanced accuracy qo'lda hisoblangan misolga mosligi; maqsad funksiyalari ma'lum graflarda to'g'riligi.
- Qaror qoidasi sun'iy farqlarda barcha natijalarni to'g'ri ajratishi.

Test xatosi bo'lsa, u tuzatiladi va **barcha testlar** qaytadan o'tkaziladi. Ma'lum bo'lgan xato bilan yakuniy run boshlanmaydi. Yakuniy run texnik sababdan to'xtasa va natija ko'rsatkichlari ko'rinmagan bo'lsa, sabab yozilib, **faqat texnik xato** tuzatiladi. Natija ko'ringan bo'lsa, qayta run qilinmaydi va holat "tugallanmadi" deb yoziladi.

## 11. Dizayndan farqlar
- Ko'p sinfli maqsadlar o'rniga aniq chegarali ha/yo'q maqsadlar olindi.
- Dev'da kichikroq graflardan kattaroqqa o'tish tekshiriladi (≤5 dan 6 ga). Yakuniy sinovda ham xuddi shunday (≤6 dan 7 ga).
- Faqat bog'langan asboblar ishlatiladi.
- Saqlash qoidasi, K = 8, B = 25%, θ, taxminiy moslik va raqiblarning aniq formulalari belgilandi.
- **Qonun izlash** (dizayn 5.5) va yangi graflar yasash (5.6 ning bir qismi) **sinalmaydi**. Bu AKDI-0 ning to'liq tizimini emas, uning **asosiy mexanizmini** sinaydi.

## 12. Nimani isbotlamaydi?
Ijobiy natija ham yangi intellekt, AGI, ABI, yangilik yoki "avval imkonsiz" narsani isbotlamaydi. Bu faqat kichik graflar, shu maqsadlar, model va byudjet uchun natija. Salbiy natija butun AKDI yo'nalishini emas, **shu mexanizmning shu ko'rinishini** rad etadi. Qutqaruvchi variant qilinmaydi.
