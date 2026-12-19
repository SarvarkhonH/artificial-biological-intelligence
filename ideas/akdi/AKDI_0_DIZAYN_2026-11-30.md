# AKDI-0: topilgan natija, tizim dizayni va sinovi

**Sana:** 2026-11-30. **Holati:** qog'ozdagi dizayn va sinov loyihasi. Prototip kodi, tajriba va push yo'q. **Hech bir maqola to'liq o'qilmadi**, shuning uchun bu to'liq adabiyot tahlili emas, natijalar esa vaqtinchalik.

## 1. Qisqa xulosa
- **Yangi intellekt prinsipi hali topilmadi.** Uchta asosiy g'oyani tekshirdim. v1 va v2 yangi prinsip sifatida **rad etildi**. v3 ning umumiy qismlari ham ma'lum. U **faqat sinab ko'rishga arziydigan nomzod**.
- v3 da oldingi ishlarda hali topmagan tor qism bor: **hozirgi asboblar ajrata olmagan narsalardan yangi asboblar yasash va ularni keyingi kashfiyotda qayta ishlatish.** Bu cheklangan qidiruv natijasi. Topmaganim u yo'q degani emas.
- **Eng foydali xulosa:** tizim faolligini "farqlar qolmasin" degan qoidaga bog'lab bo'lmaydi. Har bir narsaga ID bersa ham farq qolmaydi, lekin umumiy bilim paydo bo'lmaydi. Shuning uchun AKDI-0 asboblarni **yangi narsalarda ishlashiga** qarab saqlaydi.
- **AKDI-0 – AI kabi keng bilimli tizim emas.** U graf muhitidagi kichik sinov. "Avval imkonsiz, endi mumkin" talabi **bajarilmagan**.

## 2. G'oyalar nima bo'ldi?

| G'oya | Harakat sababi | Natija | Eng yaqin ishlar |
|---|---|---|---|
| **v1-1 Tayanch** | Ko'p bilim tayangan, tekshirilmagan da'vo | **Yangi prinsip emas** | [CKP](https://arxiv.org/abs/2211.12301), [KGEval](https://arxiv.org/abs/1610.06912), de Kleer diagnostikasi (qidiruvda chiqqan havola 404 qaytardi, matni o'qilmagan) |
| **v1-2 Savollar bozori** | Boshqa savollarga yordam beradigan savol | **Tanlanmadi.** PowerPlay va curiosity'ga yaqin, to'liq tekshirilmadi | [PowerPlay](https://arxiv.org/abs/1112.5309), [Herrmann va boshqalar](https://arxiv.org/abs/2212.14374) |
| **v1-3 O'zini imtihon qilish** | Yashirib tiklash va zid dalil | **Tanlanmadi va alohida qidirilmadi** | Bu bo'yicha qidiruv qilinmagan |
| **v2 "Nega?"** | Tushuntirilmagan moslik | **Yangi prinsip emas** | [QuickSpec](https://www.cse.chalmers.se/~jomoa/papers/quickspec-JFP.pdf), [Griffiths, 7-bob](https://cocosci.princeton.edu/tom/papers/tomthesis.pdf), [Ramanujan Machine](https://arxiv.org/abs/1907.00205) |
| **v3 Asbob-bilim** | Hozirgi asboblar ajrata olmaydigan narsalar | **Yangiligi ko'rsatilmadi.** Tor qismi sinovga nomzod | [Chen va boshqalar](https://arxiv.org/abs/2111.13269), [test coevolution](https://www.cs.york.ac.uk/rts/docs/GECCO_2003/papers/2723/27230274.pdf), [homomorfizm bazisi](https://arxiv.org/abs/2402.08595) |

v2 va v3 oldingisining tuzatilgan varianti emas: ularning mexanizmi boshqa. v1 fayli shu bosqichdagi qidiruvdan oldin, v2 va v3 esa o'z mavzusidagi qidiruvdan oldin yozildi.

## 3. Muhim qo'lda natija: devor va kalit
### Devor
Ikki graf bor: **S** (yulduz K1,3) va **U** (K3∪K1). Tizim faqat nuqta va chiziq sonini o'lchaydi hamda **to'ldiruvchi** va **chiziqli graf** amallarini bajaradi.
- Ikkalasida 4 nuqta va 3 chiziq bor.
- To'ldiruvchi amali S ni U ga, U ni S ga aylantiradi.
- Chiziqli graf amali ikkalasini ham K3 ga aylantiradi.

Demak, bu amallar **istalgan tartibda va istalgancha** ishlatilsa ham, S va U ajralmaydi. Yangi o'lchov yasalmasa, ko'proq o'rganish bu farqni ochmaydi. Bu ma'lum bisimulation fikri.

### Kalit
`hom(F, G)` F ning G ga nechta homomorfizmi borligini sanaydi. `hom(K3, S) = 0`, `hom(K3, U) = 6`. K3 ni tashqaridan berish shart emas: u **U ning ikki nuqtasini birlashtirishdan** chiqadi. S ning o'zi ham ajratadi: `hom(K1,3, S) = 30`, `hom(K1,3, U) = 24`. K1,2 esa ajratmaydi, ikkalasida 12.

Umumiy isbot v3 faylida. A va B izomorf bo'lmagan, nuqta va chiziq sonlari teng chekli oddiy graflar bo'lsa, **A ning ilmoqsiz birlashtirilgan shakllaridan kamida bittasi ularni ajratadi** (A ning o'zi ham shular orasida). Bu Lovász isbotiga juda yaqin, yangi teorema deb aytmayman.

## 4. v3 ni rad etishga urinish

| Savol | Natija |
|---|---|
| Egizaklarni yo'qotish bilimni oshiradimi? | **Yo'q.** Har bir grafga ID bersak ham egizaklar yo'qoladi. Saqlash qoidasi o'zgartirildi |
| Egizakdan asbob yasash S/U da arzonmi? | **Ko'rsatilmadi.** n va m berilgan, shuning uchun K1 va K2 hech narsa qo'shmaydi. Kichikdan kattaga tartib K1,2 dan keyin K3 ni 2-o'lchovda topadi. U dan yasalgan eng kichik asbob K3 1-o'lchovda chiqadi, lekin uni yasash ham hisobga kiradi. Oddiy usul U ning 15 ta bo'linishini ko'radi. Ulardan 4 tasi ilmoqsiz va faqat 2 xil graf beradi: U va K3 |
| Homomorfizm o'lchovlari soni eng yaxshimi? | **Yo'q.** Chen va boshqalarning 8.2-teoremasiga ko'ra, javobga qarab tanlanadigan 3 ta son har qanday graf sinfini aniqlashga yetadi. Bu sonlarning hisob narxini tekshirmadim |
| Ajratuvchi testni saqlash yangimi? | **Yo'q.** QuickSpec topilgan qarshi misolni qaror daraxtiga qo'shib, keyin qayta ishlatadi |
| Farqlarga qarab test tanlash yangimi? | **Yo'q.** De Jong va Pollack testlarni ular ajratadigan farqlar bo'yicha baholaydi |
| Kelajak maqsadlarini bilmaslik muammosi hal bo'ldimi? | **Yo'q.** Maqsad faqat n va m ga bog'liq bo'lsa, yangi asboblar kerak emas. Bu X/Y cheklovining o'zi |
| Katta graflarda ishlaydimi? | **Noma'lum, xavfi katta.** 10 nuqtali grafning 115 975 ta bo'linishi bor. Homomorfizm sanash ham qimmat bo'lishi mumkin |

**Qolgan savol:** teng xarajatda egizaklardan yasalgan asboblar keyin e'lon qilinadigan maqsadlarda kuchli raqiblardan **foydaliroqmi?** Javobni tajriba ko'rsatadi.

## 5. Tizim qanday ishlaydi?
```text
Narsalar -> hozirgi asboblar bilan o'lchash -> egizaklar bormi?
   ha   -> egizakdan kichik asboblar yasash -> yangi narsalarda sinash
           -> umumiy foydasi bor: saqlash | yo'q: rad etish
   yo'q -> yangi narsalar yasash yoki qonun izlash
Har qadamda: kutilgan foyda narxdan kichik bo'lsa, to'xtash
```

1. **Harakat:** tashqi vazifa yo'q. Ishni hozirgi asboblar ajrata olmaydigan narsalar boshlaydi. Bu qoidani **odam beradi**.
2. **Qaror:** tizim kichikroq va arzonroq asboblarni oldin sinaydi.
3. **O'rganish:** u asbob yasash uchun ishlatilmagan **rivojlantirish graflarida** asbobni sinaydi. Foydasi yetarli bo'lsa, saqlaydi. Yakuniy sinov graflari bu yerda **ishlatilmaydi**.
4. **Yodlashga qarshi sinov:** asbob hozirgi asboblar ajratmagan **yangi juftliklarni** qancha ajratishi va natijasi qancha turli grafda takrorlanishi o'lchanadi. Har bir grafga boshqa qiymat beradigan asbob ortiqcha ball olmaydi. Aniq formula protokolda **natijalardan oldin** belgilanadi.
5. **Qonun:** bitta o'lchovni boshqalari orqali aniq hisoblash mumkin bo'lsa, tizim bu qonunni qarshi misol bilan sinaydi. Misollarning to'g'ri chiqishi isbot emas.
6. **O'sish:** saqlangan asbob keyingi izlanishda ishlatiladi. Egizaklar qolmasa, tizim yangi graflar yasaydi. 0-bosqichda graflar ro'yxati tayyor bo'ladi, **bu qadam sinalmaydi**.

**O'zini saqlash:** qoidada tizimni o'chirishga qarshilik qilish uchun mukofot yo'q. Tizim cheklangan jarayon sifatida ishga tushiriladi. Bu umumiy xavfsizlik isboti emas. **LLM, tayyor model va insonga xos ehtiyojlar ishlatilmaydi.**

**Odam beradi:** graflar, boshlang'ich o'lchovlar, `hom`, birlashtirish amali, narx va saqlash qoidasi. **Tizim tanlaydi yoki yasaydi:** qaysi grafdan qaysi asbobni yasash, qaysi birini saqlash va qonun nomzodlarini. Bu **B yo'li** va 3-muammo bilan qisman kesishadi.

## 6. Qanday qilib bilimga boy bo'ladi?
Bular taxminiy yo'nalishlar, hozir sinalmaydi. Har biri alohida ruxsat talab qiladi.

1. **Kichik graflar:** asosiy g'oyani arzon rad etish yoki qo'llab-quvvatlash.
2. **Katta tuzilmalar:** dasturlar yoki algebraik tuzilmalar. Ularga mos o'lchovni alohida topish kerak.
3. **Ochiq bilim bazalari:** ma'lumot "kim–qaysi bog'lanish–kim" shaklida saqlanadi. Ma'lumotlar bazasidagi konjunktiv so'rovni tuzilmalar orasidagi homomorfizm sifatida ko'rish mumkin (xotiradan, manba o'qilmagan). Shuning uchun ikki o'xshash obyektdan **ularni ajratadigan so'rov** yasash mumkin bo'lishi mumkin. Query-by-example va referring expression ishlari yaqin bo'lishi mumkin, **ular tekshirilmagan**.

AI kabi bilimga boylikni faktlar soni emas, **bu bilim yangi maqsadlarda qancha foyda berishi** ko'rsatadi.

## 7. Hal qiluvchi sinov (loyiha, tasdiqlangan protokol emas)
**Ma'lumot:** 1–7 nuqtali, o'zaro izomorf bo'lmagan oddiy graflar, jami **1 252 ta**. 1–6 nuqtali **208 ta** graf kashfiyot va rivojlantirish uchun, 7 nuqtali **1 044 ta** graf faqat yakuniy sinov uchun. Sonlar dasturda qayta tekshiriladi.

**Maqsadlar:** har bir usul asboblarini tanlab, **ularni qulflagandan keyin** maqsadlar ochiladi. Ro'yxat protokolda oldindan yoziladi, lekin usullarga berilmaydi. Menga ham ma'lum bo'lgani uchun bu **tadqiqotchidan mustaqil yashirin sinov emas**.
- **Rivojlantirish maqsadlari:** bog'langanlik, ikki bo'laklilik va sikl borligi. Barcha sozlash shu maqsadlar va 1–6 nuqtali graflarda qilinadi.
- **Yakuniy maqsadlar:** xromatik son, mustaqil to'plam soni, klik soni, moslashuv soni, avtomorfizmlar soni (guruhlangan), planarlik, Hamilton sikli va eng qisqa sikl uzunligi. Ta'riflari va guruhlari protokolda qat'iy belgilanadi.
- **Nazorat maqsadi:** chiziqlar soni berilgan chegaradan oshadimi? n va m berilgan, shuning uchun AKDI-0 **ustun chiqmasligi kerak**.

**Baholash:** barcha usullar bir xil 1–6 nuqtali graflardan **32 ta namuna** va bir xil oddiy modelni oladi, so'ng 7 nuqtali graflarda sinaladi. Maqsad sinflari namuna va sinovda yetarli bo'lmasa, maqsadni almashtirish qoidasi protokolda oldindan yoziladi. Asosiy ko'rsatkich – yakuniy maqsadlar bo'yicha **o'rtacha balanced accuracy**. Nazorat alohida hisoblanadi.

**Teng sharoit:** asboblar soni va xotira chegarasi bir xil bo'ladi. Asbob yasash, birlashtirish, izomorfizm tekshiruvi va `hom` hisobi umumiy amal byudjetiga kiradi. Vaqt ham yoziladi. Har bir usul n va m ni oladi.

### Raqiblar
1. **Kichikdan kattaga:** kichik graf asboblari tartib bilan sinaladi.
2. **Tasodifiy graf asboblari.**
3. **Bir xil saqlash qoidasi + oddiy nomzodlar:** AKDI-0 ning saqlash qoidasi, lekin asboblar kichikdan kattaga tartibda olinadi. **Asosiy taqqoslash shu.** U egizakdan yasash qismining foydasini ajratadi.
4. **Test tanlovchi:** oddiy nomzodlardan eng ko'p yangi juftlikni ajratadiganini tanlaydi.
5. **Axborotga qarab tanlash:** rivojlantirish graflarida takrori kam, xilma-xil o'lchovlarni tanlaydi.
6. **QuickSpec'ga o'xshash usul:** kichikdan kattaga yuradi, boshqa o'lchovlardan aniq chiqadiganlarini tashlaydi. Bu QuickSpec'ning o'zi emas.
7. **Faqat ID:** egizaklarni yo'qotadi, lekin umumiy bilim bermasligi kerak.
8. **Faqat n va m.**
9. **Faol o'rganish tekshiruvi:** asosiy natijadan alohida sinaladi. Barcha usullar bir xil miqdorda, lekin **o'zi tanlagan** namunalarni oladi.

3-raqibni ham, 1-, 2-, 4-, 5- va 6-raqiblar orasida **rivojlantirish natijasi eng yaxshi** bo'lganini ham yengish kerak. Yakuniy natijani ko'rib, raqib tanlanmaydi.

### Sabab tekshiruvlari
- Asboblar egizaklardan emas, shunday o'lchamdagi **tasodifiy kashfiyot graflaridan** birlashtiriladi.
- Yodlashga qarshi sinov olib tashlanadi.
- Saqlangan asboblar keyingi qadamlarda **qayta ishlatilmaydi**.

Egizak o'rniga tasodifiy graf olinganda natija yomonlashmasa, **asosiy g'oya qo'llab-quvvatlanmaydi**. Qolgan ikkitasi ham alohida hisobot qilinadi.

### Urug'lar va qaror
- **10 ta** rivojlantirish urug'i va **20 ta** yakuniy urug' oldindan qulflanadi. Urug' graflar tartibini, namunalarni va tasodifiy tanlovlarni belgilaydi.
- Har bir urug' uchun AKDI-0 va raqib farqi hisoblanadi. 20 ta farqdan 95% oraliq bootstrap bilan olinadi.
- **Qo'llab-quvvatlandi:** ikkala asosiy raqibga qarshi o'rtacha farq kamida **+5 foiz punkt** va oraliqning quyi chegarasi 0 dan katta. Tasodifiy graf nazoratiga qarshi ham oraliqning quyi chegarasi 0 dan katta bo'lishi kerak.
- **Foydali ustunlik rad etildi:** asosiy raqiblardan birida farq oralig'ining **yuqori** chegarasi +5 punktdan past.
- **Xulosa yo'q:** qolgan barcha natijalar.
- Nazorat maqsadida AKDI-0 ikkala asosiy raqibdan kamida 5 punkt yaxshi va ikkala quyi chegara 0 dan katta bo'lsa, natija to'xtatilib, ma'lumot sizib chiqqani yoki xarajat tengsizligi tekshiriladi.

**Bu natija nimani ko'rsatmaydi?** Maqsadlar soni kam va ularni odam tanlagan. Ijobiy natija faqat shu graflar, maqsadlar, model va byudjet uchun amal qiladi. U yangi intellekt, AGI, ABI yoki bosh masala yechilganini isbotlamaydi.

## 8. Qurilma va to'xtash qoidalari
- Qurilma: Ryzen 7 4800H va 16 GB RAM. GPU kerak emas deb taxmin qilinadi. **Tezlik, xotira va 4 soatga sig'ishi o'lchanmagan.**
- Taklif: lokal, **$0, jami 4 soat**. Avval protokol yoziladi, keyin kod va avtomatik testlar, undan keyin run. Vaqtga protokol yozish ham kiradi.
- S/U hisoblari (0, 6, 12, 12, 30, 24), graflar soni va ma'lumot ajratilishi avtomatik tekshiriladi. Xato chiqsa, yakuniy run boshlanmaydi.
- Ko'pi bilan 2 ta og'ir jarayon ishlaydi. Boshqa sessiyaga oldin xabar beriladi.
- Vaqt tugasa, ish to'xtaydi va **"tugallanmadi"** deb yoziladi. Natijadan keyin qutqaruvchi variant, chegara yoki maqsad qo'shilmaydi.
- Push va pulli xizmat yo'q. Keng bilim bazalari bu sinovga kirmaydi. Yangi paket kerak bo'lsa, alohida so'rayman.

## 9. Manbalar qanday o'qildi?
"Qisman" faqat ajratib olingan matnning ayrim joylarini o'qiganimni bildiradi. Rasmlar ko'rilmadi.

- **CKP:** annotatsiya, kirish, modelning boshi va ochiq savollarning bir qismi. [Keyingi ish](https://arxiv.org/abs/2309.05638): faqat qidiruv xulosasi va kalit so'zlar.
- **KGEval:** kalit so'zli qatorlar. **de Kleer:** faqat qidiruv xulosasi.
- **PowerPlay:** annotatsiya, mundarija va boshi. **Herrmann va boshqalar:** boshi. U ham o'zi savol va tajriba yaratadi.
- **[Minimo](https://arxiv.org/abs/2407.00695):** boshi, cheklovlari va kalit so'zli qatorlar. Mualliflar 2024-yilda o'sib boradigan bilim va foydalilikni keyingi ish deb ko'rsatgan.
- **[UseFor](https://neurips.cc/virtual/2025/131119):** **faqat annotatsiya.** U foydali teoremalarni Minimo sikliga qo'shadi, shuning uchun bu bo'shliqni qisman yopishi mumkin.
- **[Learning to Discover Interesting Mathematics](https://neurips.cc/virtual/2026/156588):** **faqat annotatsiya.** 27B model bilan o'sib boradigan matematik kutubxona yaratadi. Keng matematika yo'nalishida kuchli raqib.
- **[Fermat](https://arxiv.org/abs/2511.14778):** boshi va kalit so'zli qatorlar. EvoAbstract usuli LLM ishlatadi.
- **[Bengio va Malkin](https://arxiv.org/abs/2403.04571):** foydalilik bo'limi va kalit so'zli qatorlar. Teoremaning foydasini bilimni ixchamlashtirish bilan bog'laydi.
- **[QuickSpec](https://www.cse.chalmers.se/~jomoa/papers/quickspec-JFP.pdf):** qaror daraxti bo'limi, qisqartirish bo'limining boshi va kalit so'zli qatorlar. [Umumiy sharh](https://arxiv.org/abs/2109.03721): boshi.
- **[Griffiths dissertatsiyasi](https://cocosci.princeton.edu/tom/papers/tomthesis.pdf):** 7-bobdan bir parcha va tasodiflarga oid ayrim qatorlar.
- **Ramanujan Machine:** PDF to'liq yuklanmadi, matni o'qilmadi. Faqat qidiruv xulosasi.
- **[Alien Coding](https://arxiv.org/abs/2301.11479):** annotatsiya, kirish qismi va kalit so'zli qatorlar. Tayyor LLM'siz, tasodifiy dasturlardan boshlaydi va neyron tarjima modelini o'zi o'rgatadi. Mualliflar 78 000 dan ortiq OEIS ketma-ketligi uchun dastur topganini yozadi. **Bilimga boy va LLM'siz tizim uchun kuchli raqib**, lekin maqsad ketma-ketliklari oldindan berilgan.
- **[Chen va boshqalar](https://arxiv.org/abs/2111.13269):** annotatsiya, kirishning boshi va 8.2-teoremaga oid qatorlar. Isboti o'qilmadi.
- **[De Jong va Pollack](https://www.cs.york.ac.uk/rts/docs/GECCO_2003/papers/2723/27230274.pdf):** boshi va farqlarga oid qatorlar. **[Homomorfizm bazisi](https://arxiv.org/abs/2402.08595):** faqat qidiruv xulosasi. [2511.03068](https://arxiv.org/abs/2511.03068) ham graf asboblarini tanlash masalasiga yaqin, u ham faqat qidiruv xulosasida ko'rildi. **Yangilik haqida gapirishdan oldin uni to'liq o'qish kerak.**
- **L\*:** [2014-yilgi ishning](https://proceedings.mlr.press/v34/isberner14a.html) faqat qidiruv xulosasi ko'rildi. U ham bir xil ko'ringan holatlarni yangi test bilan ajratadi. Lovász, bisimulation, PSR, test cover, dissimilarity representation, Yoneda va konjunktiv so'rovlar **xotiradan yozildi**.
- **Kutubxona o'rganish:** [LILO](https://arxiv.org/abs/2310.19791) va [Stitch](https://arxiv.org/abs/2211.16605) faqat qidiruv xulosasida ko'rildi. Ular umumiy qismlarni kutubxonaga yig'adi, LILO esa LLM ham ishlatadi.

