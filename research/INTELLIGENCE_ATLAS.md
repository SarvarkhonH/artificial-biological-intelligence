# INTELLEKT ATLASI — aqlning turlari, kelib chiqishi va ishlash mexanizmi

*KALAMUSH loyihasi uchun tadqiqot hujjati. 2026-10-03.*
*Bu hujjat rat neyrofanining va ML komponentlarining tafsilotlarini takrorlamaydi: ular `research/KNOWLEDGE.md` da.
Bu yerda katta xarita bor: aql nima, qanday bosqichlarda paydo bo'lgan, uni qaysi bosim yaratadi, biz uni qanday o'lchaymiz.*

**O'qish qoidasi.** Har faktdan keyin kvadrat qavsda manba kaliti turadi, masalan **[Olkowicz2016]**. To'liq
manba ro'yxati hujjat oxirida. **[TEKSHIRILMAGAN]** belgisi bor gapni asl manbadan o'zim o'qib tasdiqlay olmadim.
Uni gipoteza deb qabul qiling. **[TALQIN]** belgisi esa bu ilmiy fakt emas, bizning loyiha uchun chiqargan xulosamiz degani.

---

## 0. Qisqacha (5 daqiqada o'qiladigan qism)

1. **"Intellekt" yagona shkala emas.** Bu bir nechta qobiliyatdan iborat to'plam: navigatsiya, xotira, rejalashtirish,
   ijtimoiy aql va boshqalar. Har bir tur ularni o'z hayot tarziga moslab rivojlantirgan. Asalari 1 milliondan kam
   neyron bilan murakkab narsalarni bajaradi **[Chittka2009; Witthoft1967]**. Qarg'aning miyasi kichik, lekin oldingi
   miyasida maymunnikicha neyron bor **[Olkowicz2016]**.
2. **Aql zinapoya bo'lib o'sgan.** Har pog'ona oldingisining ustiga quriladi. Max Bennett 5 ta "yorib o'tish"ni
   ajratadi: yo'naltirish (steering) → mustahkamlash bilan o'rganish (reinforcing) → simulyatsiya (simulating) →
   boshqalar ongini modellash (mentalizing) → nutq (speaking) **[Bennett2023]**. Bu ilmiy konsensus emas, ommabop
   sintez. Lekin u biz qurayotgan arxitekturaga deyarli to'liq mos keladi.
3. **Aqlni muhit yaratadi.** Ovqat tarqoq bo'lsa, vaqti-vaqti bilan paydo bo'lsa, yirtqich bo'lsa, uzoqni ko'rish
   imkoni bo'lsa va to'siqlar bo'lsa, aql kerak bo'ladi. Muhit oddiy bo'lsa, aql ham kerak bo'lmaydi.
   Rejalashtirish faqat "savanna" turidagi muhitda foyda beradi: ochiq va yopiq joylar aralash, ko'rish masofasi uzoq
   **[MuganMacIver2020]**. Bu bizning dunyoni loyihalashimiz uchun eng muhim fakt.
4. **Har bir qobiliyatning tanilgan mexanizmi bor**, va har birining AI'da analogi bor. Dopamin ↔ TD-xato
   **[Schultz1997]**. Gippokamp ↔ kognitiv xarita **[OKeefe1971; Hafting2005]**. Gippokamp "replay"i ↔ tajribani qayta
   o'ynatish **[Wilson1994; Mattar2018]**. Po'stloq ↔ bashorat mashinasi **[Rao1999; Friston2010]**.
   Miyacha ↔ oldinga model **[Wolpert1998]**.
5. **Hayvon aqlini o'lchash — o'zini aldamaslik san'ati.** "Aqlli ot Hans" holati **[Pfungst1911]** va Morgan qoidasi
   **[Morgan1894]** bizning sinovlarimizning asosiy qoidasi bo'lishi kerak. Bizdagi "Hans" xavfi — tasodifan agentga
   sizib ketgan ma'lumot (hid, devor rangi, eksperimentator).

---

## 1. "Intellekt" ilmiy jihatdan nima?

### 1.1 Ta'riflar

Olimlarning o'zlari ham yagona ta'rifga kelishmagan. Legg va Hutter 70 dan ortiq norasmiy ta'rifni yig'ishgan
**[LeggHutter2007a]**. Ulardan bir nechta asosiy yondashuv chiqadi:

| Kim | Ta'rif (oddiy tilda) | Biz uchun ma'nosi |
|---|---|---|
| Shettleworth (qiyosiy kognitsiya darsligi) | Kognitsiya — hayvon muhitdan ma'lumotni olish, qayta ishlash, saqlash va unga qarab harakat qilish mexanizmlari **[Shettleworth2010]** | "Aql" emas, **mexanizmlar** haqida gapiramiz. Har bir mexanizm alohida o'lchanadi. |
| Legg & Hutter | Agentning juda ko'p xil muhitlarda maqsadga erisha olish qobiliyati **[LeggHutter2007b]** | Bitta labirint yetmaydi. Ko'p, yangi, ko'rilmagan dunyolar kerak (bizda yashirin seed'lar bor, D07). |
| Chollet | Intellekt — yangi ko'nikmani **tejamkor o'rganish**: oldindan berilgan bilim (priors) va tajriba miqdoriga nisbatan **[Chollet2019]** | Bizda "PRIORS.md" bor. Demak "qancha qadamda o'rgandi" — asosiy ko'rsatkich (Transfer, #7). |
| Qiyosiy psixologiya amaliyoti | Xulq-atvor moslashuvchanligi: yangi vaziyatda yangi yechim topish, innovatsiya **[Reader2002; Sol2005]** | Biz qotib qolgan odatni emas, **yangi vaziyatga moslashishni** o'lchaymiz (Detour, Reversal). |
| Roth & Dicke | Turlar orasidagi intellekt farqi eng yaxshi po'stloqdagi neyronlar soni va ma'lumot uzatish tezligi bilan bog'liq; miya hajmi bilan emas **[RothDicke2005]** | Hajm emas, **samaradorlik va tuzilma** muhim. |

### 1.2 Nega yagona shkala yo'q?

- **Har tur o'z "ekologik bo'shlig'iga" moslashgan.** G'amlaydigan qushlar (scrub jay) qaysi ovqatni qayerga va
  qachon yashirganini eslab qoladi **[Clayton1998]**. Lekin bu ular "maymundan aqlliroq" degani emas.
- **Kichik miya ham ko'p narsa qila oladi.** Asalarilarda sanash, diqqat va toifalash bor. Neyron tarmoq tahlillari
  bunday qobiliyatlarga juda oz neyron yetishini ko'rsatadi **[Chittka2009]**. Bumblebee boshqa bumblebeedan to'pni
  maqsadga dumalatishni o'rganadi, keyin usulni o'zi yaxshilaydi: eng yaqin to'pni ishlatadi **[Loukola2017]**.
- **Ammo "umumiy omil" bahsi bor.** Ba'zi olimlar primatlarda odamdagi *g* faktorga o'xshash umumiy intellekt
  omili bor deydi **[Burkart2017]**. 36 turdagi o'z-o'zini tiyish testlarida eng yaxshi bashoratchi miyaning absolyut
  hajmi chiqdi **[MacLean2014]**. Demak qobiliyatlar butunlay mustaqil ham emas.

**[TALQIN]** Kalamush uchun yagona "IQ" raqami bo'lmaydi. Har yoshda (D13 "tug'ilgan kunlar") **qobiliyatlar profili**
chiqariladi, quyidagi o'lchovlar bo'yicha.

### 1.3 Intellektning asosiy o'lchovlari

| O'lchov | Oddiy tilda | Klassik hayvon misoli | Manba |
|---|---|---|---|
| Idrok (perception) | Shovqinli signaldan "nima bor"ni ajratish | Asalari rang/shakl toifalari | [MenzelGiurfa2001] |
| Fazoviy aql / navigatsiya | Qayerdaman, qayerga boraman, qanday qaytaman | Kalamush suv labirinti; asalari yo'l integratsiyasi | [Morris1984; Collett2000] |
| Assotsiativ o'rganish | "A dan keyin B keladi", "X qilsam yaxshi bo'ladi" | Thorndike mushuklari "jumboq qutisi"da | [Thorndike1898; Heyes2012] |
| Sabab-oqibat fikrlash | "Bu hodisani men keltirib chiqardimmi yoki boshqa sabab bormi?" | Kalamushlar o'z harakati bilan tashqi sababni farqlaydi (bahsli) | [Blaisdell2006; Bowers2018] |
| Rejalashtirish / kelajakni o'ylash | Harakatdan oldin natijani "tasavvur qilish" | Kalamush tanlov nuqtasida gippokamp oldinga "supurib" ko'radi | [Johnson2007; Pfeiffer2013] |
| Ishchi xotira | Bir necha soniya ma'lumotni "qo'lda ushlab turish" | Maymun prefrontal neyronlari kechikish davomida faol qoladi | [Funahashi1989] |
| Epizodik xotiraga o'xshash xotira | Nima, qayerda, qachon bo'lganini birga eslash | Scrub jay, kalamush | [Clayton1998; Babb2006] |
| Semantik xotira / abstraksiya | Umumiy qoidalar: "yo'lak", "boshi berk joy" | Kalamush radial labirintda qaysi qo'llarga borganini eslaydi | [Olton1976] |
| Ijtimoiy kognitsiya | Boshqalarni tushunish, ulardan o'rganish | Kalamush qamalgan sherigini ozod qiladi | [BenAmiBartal2011] |
| Asbobdan foydalanish | Narsani maqsad uchun o'zgartirish | Yangi Kaledoniya qarg'asi simni ilmoq qilib bukadi | [Weir2002] |
| Kommunikatsiya | Ma'lumotni boshqasiga uzatish | To'tiqush Alex: rang, shakl, 6 gacha son | [Pepperberg1999] |
| Metakognitsiya | "Bilamanmi, bilmaymanmi?" — o'z bilimini baholash | Kalamushlar qiyin testdan ko'proq voz kechadi | [Foote2007] |
| O'yin / qiziquvchanlik | Darhol foyda bermaydigan izlanish | Kalamushni qitiqlashda "quvonch sakrashlari" | [Ishiyama2016] |
| Jamoaviy aql | Ko'p oddiy individ birga aqlli qaror qiladi | Asalari to'dasi uy joy tanlaydi | [Seeley2010; Couzin2009] |
| Minimal / bazal kognitsiya | Neyronsiz moslashuvchan xulq | Shilimshiq zamburug' labirintdan eng qisqa yo'lni topadi | [Nakagaki2000; Tero2010; Lyon2006] |

---

## 2. Evolyutsiya zinapoyasi — sanalar va yangiliklar

**Sanalar haqida.** "X mln yil oldin" degan raqamlar odamdan ajralish vaqti. Ular TimeTree 5 bazasidan API orqali
olindi **[TimeTree5]**. Bu molekulyar baholar va ishonch oralig'i keng. Masalan, odam–chuvalchang ajralishi
~692 mln yil (CI 646–797). Fosil baholari undan yoshroq.

### 2.1 Asosiy jadval

| Pog'ona | Taxminiy vaqt | Neyronlar soni | Paydo bo'lgan asosiy qobiliyat | Manba |
|---|---|---|---|---|
| Bakteriya (*E. coli*) | ~3.5+ mlrd yil hayot tarixi **[TEKSHIRILMAGAN aniq sana]** | 0 | Xemotaksis: "yugur va ag'anab tush" (run-and-tumble). Hujayra ~4 soniyalik vaqt solishtirishini qiladi: oxirgi 1 s ni oldingi 3 s bilan taqqoslaydi | [BergBrown1972; Segall1986] |
| Shilimshiq zamburug' (*Physarum*) | — | 0 | Labirintda eng qisqa yo'l; Tokio temir yo'l tarmog'iga o'xshash tarmoq quradi | [Nakagaki2000; Tero2010] |
| Ilk ikki tomonlama simmetrik hayvonlar (bilateriyalar) | ~555 mln yil (*Ikaria wariootia*, Ediakar davri) | kam | Old/orqa tomoni bor, harakatlanadi — "yo'naltirish" (steering) | [Evans2020; Bennett2023] |
| Nematoda *C. elegans* | odamdan ajralishi ~692 mln yil (TimeTree) | **302** (germafrodit) + to'liq konnektom | Gradient bo'ylab burilish (pirouette), ko'nikish (habituation), assotsiativ o'rganish, uyquga o'xshash holat | [White1986; Cook2019; PierceShimomura1999; Ardiel2010; Raizen2008] |
| Hasharotlar (asalari) | ~692 mln yil (odam bilan umumiy ajdod) | ~0.85 mln (ishchi asalari hujayralari) | Yo'l integratsiyasi (uyga to'g'ri chiziqda qaytish), landmark xotira, ijtimoiy o'rganish | [Witthoft1967; Collett2000; Stone2017; Loukola2017] |
| Meva pashshasi | — | 139 255 (to'liq konnektom, 2024) | — | [Dorkenwald2024] |
| Baliq (zebrafish) | odamdan ajralishi ~435 mln yil | lichinkada ~100 000 **[qisman: Ahrens2013 matnidan, abstraktda yo'q]** | Bazal ganglia + dopamin (TD-o'rganish); palliumda gippokamp gomologi orqali fazoviy xarita | [Grillner2016; Rodriguez2002; Ahrens2013] |
| Quruqlikka chiqish | ~385 mln yil | — | Ko'z ~3 marta kattalashdi; ko'rinadigan fazo ~1 mln marta oshdi → rejalashtirish uchun bosim | [MacIver2017; MuganMacIver2020] |
| Sudralib yuruvchilar / qushlar | odam–tovuq / odam–toshbaqa ~319 mln yil | — | Medial pallium fazoviy xotira uchun (sudralib yuruvchilar) | [Rodriguez2002; TimeTree5] |
| Qushlar (qarg'a, to'tiqush) | (yuqoridagi ajralish) | Katta to'tiqush/qarg'a oldingi miyasida maymunlarnikicha yoki undan ko'p neyron; zichlik bir xil og'irlikdagi primat miyasidan ~2× | Asbob yasash, epizodik xotiraga o'xshash xotira, kelajakni o'ylash | [Olkowicz2016; GunturkunBugnyar2016; Weir2002; Clayton1998; Emery2004] |
| Kemiruvchilar (kalamush) | odam–kalamush ~84 mln yil | **~200 mln** (~70% miyachada) | Kognitiv xarita, replay, VTE, metakognitsiya, empatiyaga o'xshash xulq | [HerculanoHouzelLent2005; OKeefe1971; Foote2007; BenAmiBartal2011] |
| Primatlar | — | — | Boshqalar ongini modellash, ijtimoiy strategiya | [Bennett2023; Dunbar1998] |
| Odam | odam–shimpanze ~6.5 mln yil; *Homo sapiens* ~315 ± 34 ming yil (Jebel Irhoud) | **86 mlrd** (po'stloqda 16 mlrd, miyachada 69 mlrd) | Til, kumulyativ madaniyat | [Azevedo2009; HerculanoHouzel2009; Hublin2017] |
| Konvergent holat: sakkizoyoq | odam–sakkizoyoq ~692 mln yil | ~500 mln, ulardan ~300 mln qo'llarda | Taqsimlangan nerv tizimi: tanadan uzilgan qo'l ham "cho'zish" harakatini bajaradi | [Young1963; Sumbre2001; Hochner2012; GodfreySmith2016] |

### 2.2 Bu jadvaldan chiqadigan saboqlar

- **Neyronlar soni muhim, lekin hammasi emas.** Kemiruvchilarda neyronlar soni 10 marta oshsa, miya 35 marta
  kattalashadi. Primatlarda miya neyronlar soniga chiziqli o'sadi **[HerculanoHouzel2009; HerculanoHouzel2006]**.
  Qushlar neyronlarni yanada zichroq joylaydi **[Olkowicz2016]**. Demak "aql = neyronlar soni × qanday joylashgani".
- **Po'stloq shart emas.** Qushlarda po'stloq (cortex) yo'q, lekin pallium bor, va ularning kognitiv qobiliyati
  primatlar darajasida **[GunturkunBugnyar2016]**. Aqlning "funksiyasi"ni nusxalash kerak, anatomiyani emas.
- **Bazal ganglia 500 mln yildan beri deyarli o'zgarmagan.** Minoga (lamprey) bilan sut emizuvchilarda u juda o'xshash:
  to'g'ridan-to'g'ri yo'l (D1), bilvosita yo'l (D2), dopamin **[Grillner2016]**. Ya'ni RL moduli juda qadimiy va
  asosiy. **[TALQIN]** Bizda u birinchi qurilishi to'g'ri (Phase 3).
- **Uyqu juda qadimiy.** *C. elegans*da (lethargus) **[Raizen2008]** va hatto miyasiz *Hydra*da **[Kanaya2020]**
  uyquga o'xshash holat bor. **[TALQIN]** Uyqu ortiqcha bezak emas, u bizning arxitekturamizda asosiy qism bo'lishi kerak.
- **Sakkizoyoq aqlni boshqacha qurish mumkinligini ko'rsatadi.** Sakkizoyoq neyronlarining katta qismi qo'llarida.
  Qo'l harakatining asosiy dasturi qo'lning o'zida joylashgan **[Sumbre2001; Hochner2012]**.

### 2.3 Max Bennett'ning "5 yorib o'tishi" — tekshiruv

**Manba:** Max S. Bennett, *A Brief History of Intelligence: Evolution, AI, and the Five Breakthroughs That Made Our
Brains*, Mariner Books, 2023 **[Bennett2023]**. Mazmun nashriyot sahifalari, sharhlar va muallif intervyusi orqali
tekshirildi. Kitobning o'zini o'qimadim.

| # | Yorib o'tish | Kimda (Bennett bo'yicha) | Nima beradi | Kalamushdagi analog |
|---|---|---|---|---|
| 1 | **Steering** (yo'naltirish) | Ilk bilateriyalar (chuvalchangsimonlar) | Yaxshi/yomon (valentlik) signaliga qarab yaqinlashish/qochish; dunyo modeli yo'q | Hid gradientiga refleks (D02 "smell-reflex" baseline) |
| 2 | **Reinforcing** (mustahkamlash) | Ilk umurtqalilar (baliqlar) | Dopamin asosidagi TD-o'rganish: ixtiyoriy xatti-harakatni sinov-xato bilan o'rganish | Actor-critic (Phase 3) |
| 3 | **Simulating** (simulyatsiya) | Ilk sut emizuvchilar (neokorteks) | Hozir yo'q holatni tasavvur qilish: VTE, "agar boshqacha qilganimda", epizodik xotira | World model + imagined rollouts (Phase 4, 6) |
| 4 | **Mentalizing** | Primatlar (granulyar prefrontal po'stloq) | O'z va boshqalar ongini modellash, taqlid, kelajakdagi ehtiyojni oldindan ko'rish | Bizda YO'Q — dunyoda boshqa agent yo'q |
| 5 | **Speaking** (nutq) | Odam | G'oyalarni miyadan miyaga uzatish, madaniyat | Loyiha doirasidan tashqarida |

**Tanqidiy izoh.** Bennett o'zi aytadiki, bu "birinchi yaqinlashish" va dalillar ko'payishi bilan murakkablashadi.
Masalan, baliqlarda latent o'rganish topilgani #2/#3 chegarasini xiralashtiradi (muallif intervyusida tilga olingan).
Teleost baliq palliumida xaritaga o'xshash fazoviy xotira bor **[Rodriguez2002]**. Shuning uchun "simulyatsiya faqat
sut emizuvchilarda" degan da'vo qat'iy emas. **[TALQIN]** Zinapoya muhandislik yo'l xaritasi sifatida juda foydali.
Lekin uni biologik qonun deb qabul qilmaymiz.

---

## 3. Har bir aql turi qanday ishlaydi: mexanizm ↔ AI analogi

Tafsilotlar `KNOWLEDGE.md` da. Bu yerda faqat xarita: qaysi qobiliyatni qaysi sxema bajaradi va AI'dagi eng yaqin
g'oya qaysi.

| Qobiliyat | Miyadagi mexanizm (oddiy tilda) | Asosiy dalil | AI analogi | Kalit AI maqola |
|---|---|---|---|---|
| Gradientga yurish | Signal hozir avvalgisidan yaxshimi? Yomon bo'lsa burilish ehtimoli oshadi | Bakteriya ~4 s tarixni solishtiradi **[Segall1986]**; chuvalchang dC/dt ga qarab buriladi **[PierceShimomura1999]** | Vaqt hosilasiga asoslangan tasodifiy qidiruv | — (oddiy qo'lda yozilgan refleks) |
| Mukofotdan o'rganish | Dopamin neyronlari "kutilgan va olingan mukofot farqi"ni signal qiladi; bazal ganglia harakatni tanlaydi | **[Schultz1997; Grillner2016]** | Temporal-difference (TD) o'rganish, actor-critic | **[Sutton1988; Mnih2015]** |
| Odat ↔ maqsadli xulq | Ikki tizim raqobatlashadi: prefrontal (model-based) va dorsolateral striatum (model-free); qaysi biri ishonchliroq bo'lsa, o'sha boshqaradi | **[Daw2005]** | Model-based + model-free gibrid | **[Daw2005]** |
| Kognitiv xarita | Gippokampdagi "joy hujayralari" (place cells) va entorinal "panjara hujayralari" (grid cells) | **[Tolman1948; OKeefe1971; Hafting2005]** | Successor representation; TEM; grid-hujayrali agentlar | **[Stachenfeld2017; Whittington2020; Banino2018]** |
| Latent o'rganish | Mukofotsiz kezish paytida ham xarita quriladi | **[TolmanHonzik1930]** | Mukofotsiz world-model o'rganish | **[Ha2018]** |
| Bashorat / idrok | Po'stloq yuqoridan bashorat yuboradi, pastdan faqat xato keladi | **[Rao1999; Friston2010]** | Latent fazoda bashorat (JEPA) | **[Assran2023; LeCun2022]** |
| Harakat bashorati | Miyacha harakat oqibatini oldindan hisoblaydi (forward model) | **[Wolpert1998]** | Dinamika modeli `z(t)+a → z(t+1)` | **[Ha2018; Hafner2025]** |
| Rejalashtirish / tasavvur | Tanlov nuqtasida gippokamp oldindagi yo'llarni navbat bilan "supuradi" (VTE); harakatdan oldin maqsadga yo'l ketma-ketligi | **[Johnson2007; Pfeiffer2013]**; kalamush xaritadagi joylarni ixtiyoriy faollashtira oladi **[Lai2023]** | Tasavvurdagi rollout (Dreamer) | **[Hafner2025]** |
| Ishchi xotira | Prefrontal neyronlarning barqaror faolligi | **[Funahashi1989]** | Rekurrent holat (LSTM/GRU) | — |
| Konsolidatsiya / unutmaslik | Gippokamp tez yozadi, po'stloq sekin o'rganadi; uyquda replay | **[Wilson1994; McClelland1995]** | Experience replay, EWC, ustuvor replay | **[Kirkpatrick2017; Mattar2018]** |
| Qiziquvchanlik | Kalamush hatto mukofotsiz ham kezadi va o'ynaydi | **[Ishiyama2016]** | Learning-progress mukofoti; bashorat xatosi | **[Oudeyer2007; Pathak2017]** |
| Metakognitsiya | Orbitofrontal / ventral striatum — "qanchalik ishonchliman?" **[TEKSHIRILMAGAN: aniq sxema]** | **[Foote2007]**; afsuslanishda kalamush yo'qotilgan variantga qaraydi **[Steiner2014]** | Noaniqlik baholash, "voz kechish" harakati | — |

**Muhim ogohlantirish (assotsiativ o'rganishni yengil baholamang).** Heyes ikki xavfni ko'rsatadi: "assotsiatsiyani
ko'rmaslik" va "oddiy ongli bo'lib qolish" **[Heyes2012]**. Ko'p "yuqori" xulqni oddiy assotsiativ o'rganish
tushuntiradi. Masalan, kalamushlarda sabab-oqibat fikrlash da'vosi **[Blaisdell2006]** keyinchalik shunday asosda
tanqid qilingan **[Bowers2018]**.

---

## 4. Aqlni yaratadigan evolyutsion bosimlar

| Gipoteza | Mazmuni | Asosiy dalil (va qarshi dalil) | Manba |
|---|---|---|---|
| **Ekologik / oziq-ovqat izlash** | Ovqat tarqoq va vaqtga bog'liq bo'lsa (masalan meva pishishi), uni xotirada ushlash foyda beradi | Milton: meva yeyuvchilarga fazoviy-vaqt xotirasi kerak. DeCasien: primat miyasini **jamiyat emas, ovqatlanish** yaxshiroq bashorat qiladi. Rosati: oziq-ovqat kognitsiyasi qayta tiklangan gipoteza | [Milton1981; DeCasien2017; Rosati2017] |
| **Ijtimoiy miya** | Katta guruhda yashash murakkab hisob-kitob talab qiladi | Neokorteks nisbati guruh kattaligi bilan bog'liq (odam uchun ~150). Humphrey, "Makiavelli intellekti" | [Dunbar1998; Humphrey1976; ByrneWhiten1988] — lekin [DeCasien2017] qarshi |
| **Madaniy intellekt** | Boshqalardan o'rganish imkoni aqlni oshiradi | 2.5 yoshli bolalar fizik masalalarda maymunlar bilan teng, ijtimoiy masalalarda ulardan ustun. Madaniyatli turlar aqlliroq | [Herrmann2007; vanSchaikBurkart2011] |
| **Innovatsiya / kognitiv bufer** | Katta miya yangi muhitga moslashishga yordam beradi | Katta miyali qushlar yangi joyda ko'proq ildiz otgan (~600 introduksiya, 195 tur). Primatlarda innovatsiya va ijtimoiy o'rganish miya hajmi bilan bog'liq | [Sol2005; Reader2002] |
| **Yirtqich–o'lja qurollanish poygasi** | Bir tomonning moslashuvi ikkinchisida qarshi moslashuvni keltirib chiqaradi | Dawkins & Krebs klassifikatsiyasi | [DawkinsKrebs1979] |
| **Uzoq ko'rish + to'siqlar → rejalashtirish** | Quruqlikda ko'rish masofasi ~1 mln marta oshdi. Rejalashtirish faqat aralash ochiq/yopiq ("savanna") muhitda yirtqichdan qochishda foyda beradi | Simulyatsiya: suv ostida (qisqa ko'rish) yoki ochiq maydonda rejalashtirish foyda bermaydi | [MacIver2017; MuganMacIver2020] |

### 4.1 Bizning 2D dunyoda qaysi bosim bor, qaysi biri yo'q?

`world/config.py` (2026-10-03 holati) asosida:

| Bosim | Bizda bormi? | Izoh / taklif **[TALQIN]** |
|---|---|---|
| Tarqoq ovqat (patchy) | **Ha**, lekin kam (3 ta ovqat) | Yaxshi. Har xil "boylikdagi" joylar qo'shilishi mumkin |
| Vaqtga bog'liq ovqat (pishish) | **Qisman**: o'sha joyda 300 qadamdan keyin qayta paydo bo'ladi | Har joyning o'z ritmi bo'lsin. Shunda "nima-qayerda-qachon" xotirasi foyda beradi |
| O'zgaruvchan muhit (yangilik) | **Ha**: intervensiyalar | Kognitiv bufer gipotezasiga mos |
| Uzoq ko'rish + qisman to'siq | **Qisman**: ko'rish masofasi 10. Labirint ko'rishni to'sadi, arena esa juda ochiq | "Savanna" rejimi qo'shilsin: aralash ochiq/yopiq hududlar [MuganMacIver2020] |
| Harakatlanuvchi tahdid (yirtqich) | **Yo'q** (xavf zonalari harakatsiz) | Rejalashtirish uchun eng kuchli bosim yo'q. Oddiy "yirtqich" agenti kerak (keyingi bosqich) |
| Uya / uy | **Yo'q** | Yo'l integratsiyasi uchun "qaytadigan joy" shart (asalari, kalamush). Busiz zinapoyaning hasharot pog'onasini sinab bo'lmaydi |
| Bir turdagi boshqa individlar | **Yo'q** | Ijtimoiy, madaniy va mentalizing aql umuman paydo bo'la olmaydi |
| Manipulyatsiya qilinadigan narsalar | **Yo'q** | Asbob ishlatish va sabab-oqibat fikrlash mumkin emas |
| Kun/tun, mavsum | **Yo'q** | Kelajakni rejalashtirish uchun (masalan qishga g'amlash) davriylik kerak |
| Miyaning energiya narxi | **Yo'q** | Hayvonlarda neyronlar qimmat (Jardim-Messeder 2017 kirishida tilga olingan) **[JardimMesseder2017]**. Bizda "o'ylash" bepul. Bu ortiqcha rejalashtirishga olib kelishi mumkin |

**Xulosa [TALQIN]:** Hozirgi dunyo **baliq → kalamush** pog'onalari uchun bosimlarning ko'pini beradi. Lekin
**rejalashtirish uchun eng kuchli bosim yo'q**: harakatlanuvchi yirtqich va savanna turidagi ko'rinish. Bu bosimlarsiz
Detour (#3) testi agentni rejalashtirishga majburlamasligi mumkin: u yaxshi o'rganilgan refleks bilan ham o'tishi
mumkin. Bu masalani Arxitektor DECISIONS.md da ko'rib chiqishi kerak.

---

## 5. Kalamush uchun "organizmlar zinapoyasi" — uzoq muddatli yo'l xaritasi

Kalamush — zinapoyaning faqat bitta pog'onasi. Har pog'ona oldingisi ustiga quriladi. Har biri uchun: qanday qobiliyat
paydo bo'ladi, qaysi minimal mexanizm uni beradi deb hisoblanadi va **dunyomizda qanday o'lchanadigan test** bor.

| Pog'ona | Paydo bo'ladigan qobiliyat | Minimal mexanizm (gipoteza) | Kalamush dunyosidagi test (o'tish mezoni — taklif) | Dunyoga nima kerak |
|---|---|---|---|---|
| **L0 Bakteriya** | Gradient bo'ylab yurish | Hidning vaqt bo'yicha farqi → burilish ehtimoli (2–4 qadam xotira) | Faqat hid yoqilgan, ko'rish o'chirilgan: ovqatgacha yetish vaqti tasodifiy agentdan ≥ 3× tez | Mavjud |
| **L1 Chuvalchang** | Ko'nikish; oddiy assotsiatsiya (rang → og'riq); uyquga o'xshash dam | Sinaps darajasidagi plastiklik; valentlik signali | (a) Takroriy zararsiz turtkiga javob susayadi, yangi turtkida tiklanadi (dishabituation nazorati). (b) Xavf rangini ko'rib qochish: N uchrashuvdan keyin og'riq ≥ 50% kamayadi | Mavjud |
| **L2 Hasharot** | Yo'l integratsiyasi (uyga to'g'ri qaytish), landmark marshrutlar | Kompas + odometr integratori (asalari markaziy kompleksi modeli) **[Stone2017]** | Uyadan chiqib, ovqat topib, **qorong'ida** (ko'rish o'chiq) qaytish: qaytish chizig'i burchak xatosi < 30° | **Uya kerak** |
| **L3 Baliq** | Ixtiyoriy belgidan TD-o'rganish; fazoviy xarita | Actor-critic + rekurrent xotira; pallium-gippokampga o'xshash xarita | Landmark → ovqat assotsiatsiyasi; **aylantirish (rotation) probe testi**: xarita strategiyasi va "belgiga qarab yurish" strategiyasini farqlash **[Salas2026 nazorat tanqidi]** | Mavjud (landmarklar) |
| **L4 Kalamush** (hozirgi maqsad) | Kognitiv xarita, latent o'rganish, aylanib o'tish, teskari o'rganish, unutmaslik, replay | World model + epizodik xotira + uyqu-replay + tasavvurdagi rollout | §6 dagi 8 benchmark + qo'shimcha: VTE belgisi (tanlov nuqtasida to'xtab "ikkala tomonga qarash"); "nima-qayerda-qachon" testi **[Babb2006]**; metakognitsiya "voz kechish" testi **[Foote2007]** | Vaqtga bog'liq ovqat turlari; "voz kechish" (kichik kafolatlangan mukofot) varianti |
| **L5 Qarg'a / maymun** | Kelajak ehtiyojini rejalashtirish; sabab-oqibat; asbob; ijtimoiy o'rganish | Ierarxik model; boshqa agentni modellash | Hozir to'q, lekin keyin ochlik bo'ladigan joyga ovqat g'amlash; demonstratordan o'rganish **[Loukola2017]** | Ko'chiriladigan narsalar, boshqa agentlar, davriylik |
| **L6 Odam** | Til, kumulyativ madaniyat | — | Loyiha doirasidan tashqari | — |

**[TALQIN] Qoida:** pastki pog'ona testi **regressiya testi** sifatida qoladi. Kalamush darajasidagi agent bakteriya
testidan ham o'tishi kerak. O'tmasa, demak biz "yuqori" qobiliyatni pastki poydevorsiz qurganmiz.

---

## 6. Hayvon kognitsiyasi qanday o'lchanadi va biz nimani nusxalashimiz shart

### 6.1 Klassik usullar

| Usul | Nimani o'lchaydi | Manba | Bizda |
|---|---|---|---|
| Jumboq qutisi | Sinov-xato orqali assotsiativ o'rganish | [Thorndike1898] | Asosiy baseline g'oyasi |
| Morris suv labirinti + probe trial | Allotsentrik fazoviy xotira (platforma olib tashlanganda qayerni qidiradi) | [Morris1984] | Benchmark #2 |
| Radial labirint | Ishchi va fazoviy xotira (borgan qo'liga qaytmaslik) | [Olton1976] | Taklif: qo'shish mumkin |
| Latent o'rganish | Mukofotsiz o'rganilgan xarita | [TolmanHonzik1930] | Benchmark #4 |
| Kechikkan javob | Ishchi xotira | [Funahashi1989] | Object permanence (#5) ga yaqin |
| Ko'zgu / belgi testi | O'z-o'zini tanish (bahsli) | [Gallup1970; Kohda2019] | Yo'q (2D da ma'nosiz) |
| "Voz kechish" (opt-out) | Metakognitsiya | [Foote2007] | Taklif |
| Ko'p tur, ko'p laboratoriya | Natija qayta takrorlanadimi | [ManyPrimates2019; Farrar2020] | Ko'p seed, yashirin seed |
| Hayvon testlari AI uchun | Animal-AI muhiti va olimpiadasi | [Beyret2019; Crosby2019] | Bizning benchmarklar shu ruhda |

### 6.2 Ikki asosiy ogohlantirish

**Morgan qoidasi (1894).** Agar xulqni pastroq psixik qobiliyat bilan tushuntirish mumkin bo'lsa, uni yuqoriroq
qobiliyat bilan tushuntirmang **[Morgan1894]**.
→ **Biz uchun:** har bir "aqlli" natija oddiy baseline'lardan (refleks, tasodifiy, PPO) yaxshiroq ekani isbotlanishi
kerak. Bundan tashqari **ablatsiya** kerak: tegishli komponent olib tashlansa, qobiliyat yo'qolishi lozim (konstitutsiya §7.2).

**Aqlli ot Hans (Pfungst, 1911).** Ot hisoblamas edi. U savol beruvchining sezilmaydigan harakatlarini o'qir edi:
oldinga ozgina engashish tepishni boshlatar, boshning yuqoriga kichik silkinishi to'xtatar edi. Ko'zi to'silganda yoki
savol beruvchi javobni bilmaganda, ot muvaffaqiyatsizlikka uchradi **[Pfungst1911]**.
→ **Biz uchun:** "Hans" — agentga sizib ketgan har qanday ma'lumot:
1. Hid hamma ishni bajarishi (D02).
2. Devor ranglari GPS bo'lib qolishi (D08).
3. Benchmark harness'ining `info` ma'lumoti agentga yetib kelishi (D01).
4. Har doim bir xil boshlang'ich joy yoki burchak. Bunda agent xaritani emas, harakatlar ketma-ketligini yodlaydi.
   Baliq tadqiqotidagi tanqid aynan shunday nazoratlar yo'qligi haqida: labirintni muntazam aylantirish va probe trial
   **[Salas2026]**.
5. Eksperimentator (biz) sinov parametrlarini natijani ko'rib "to'g'rilashi". Bunga qarshi yashirin seed'lar va
   mezonni **oldindan** qayd etish kerak (D06).

### 6.3 Qiyosiy kognitsiyadan nusxalashimiz shart bo'lgan amaliyotlar [TALQIN]

| Amaliyot | Nima uchun | Kalamushda qanday |
|---|---|---|
| Probe trial (mukofotsiz sinov) | Mukofotning o'zi (hid, ko'rinish) yo'l ko'rsatmasligi uchun | #2 da bor; #3, #6 ga ham qo'shilsin |
| Aylantirish / boshlang'ich joyni almashtirish | Ketma-ketlikni yodlash va xaritani farqlash uchun | 8 xil boshlang'ich holat (D06) + labirintni aylantirish varianti |
| Ko'r baholash | Eksperimentator ta'sirini yo'qotish | Evaluator ≠ Brain Researcher (konstitutsiya §8) |
| Mezonni oldindan qayd etish | "Natijaga qarab nishonni siljitish"ning oldini olish | Mezonlar RESEARCH_LOG da, natijadan OLDIN yoziladi |
| Takrorlash (ko'p individ) | Bitta "yulduz hayvon" xatosidan qochish | ≥ 5 seed, 95% CI |
| Eng oddiy alternativ tushuntirish | Morgan qoidasi, Heyes ogohlantirishi | Refleks va assotsiativ baseline'lar, ablatsiya |
| Xulq — birinchi | Neyron faolligini xulqsiz talqin qilmaslik **[Krakauer2017]** | Observatory latent'larini faqat xulq testi bilan birga talqin qilish |

---

## 7. Kalamush dizayni uchun 5 ta eng muhim xulosa [TALQIN]

1. **Rejalashtirishni dunyo talab qilishi kerak, aks holda u paydo bo'lmaydi.** Mugan & MacIver natijasiga ko'ra,
   rejalashtirish faqat uzoq ko'rish va aralash ochiq/yopiq muhit birga bo'lganda, harakatlanuvchi tahdiddan
   qochishda foyda beradi. Bizda yirtqich ham, savanna rejimi ham yo'q. Phase 6 dan oldin ular qo'shilmasa, "imagination"
   moduli ablatsiya testida keraksiz bo'lib chiqishi mumkin.
2. **Ovqat ekologiyasi — aqlning asosiy dvigateli.** Ovqat tarqoq bo'lsin, har joyning o'z ritmi bo'lsin, ovqat tugaydigan
   bo'lsin. Primatlarda ovqatlanish ijtimoiy hayotdan ko'ra miya hajmini yaxshiroq bashorat qiladi. Bizning dunyoda
   ijtimoiy hayot umuman yo'q, shuning uchun bu richag ikki barobar muhim.
3. **Zinapoya tartibi = qurilish tartibi.** Refleks → TD-RL (bazal ganglia, 500 mln yillik) → world model / replay /
   tasavvur. Har pog'onaning o'z testi bor, va pastki testlar regressiya sifatida qoladi. Ikki pog'ona kerak bo'ladi,
   ular hozir dunyoda yo'q: **uya** (yo'l integratsiyasi uchun) va **boshqa agentlar** (kalamushdan yuqori pog'onalar uchun).
4. **Kichik miya — cheklov emas, dalil.** Asalari 1 mln dan kam neyron bilan navigatsiya, sanash va ijtimoiy o'rganishni
   bajaradi. Qushlar zich joylashtirish bilan maymun darajasiga yetadi. Bu D11 ni (≤10⁶ parametr, faqat CPU)
   qo'llab-quvvatlaydi. Hajm emas, **to'g'ri tuzilma va to'g'ri bosim** kerak. Uyqu esa hatto *Hydra*da ham bor —
   bu asosiy qism, bezak emas.
5. **"Hans"dan qo'rqing.** Morgan qoidasi, probe va aylantirish nazoratlari, ko'r baholash va mezonni oldindan qayd etish
   ishlatilsin. Har "aqlli" da'vo eng oddiy alternativdan (hid-refleks, assotsiatsiya) ustun ekani va ablatsiyada
   yo'qolishi isbotlansin. Yagona IQ raqami emas, **qobiliyatlar profili** chiqarilsin.

---

## 8. Tekshirilmagan da'volar ro'yxati

| Da'vo | Holati |
|---|---|
| Bakteriya hayotining ~3.5+ mlrd yillik tarixi | Asl manbadan tekshirilmadi (umumiy bilim) |
| Zebrafish lichinkasida ~100 000 neyron | Faqat qidiruv tizimining Ahrens 2013 matni haqidagi qisqa iqtibosidan. Abstraktda "neyronlarning >80%" deyilgan, son yo'q |
| Asalari: ~850 000 hujayra (Witthöft 1967) | Springer sahifasining qisqa iqtibosidan. Maqola nemis tilida va o'qilmadi. "Hujayra" glialarni ham o'z ichiga olishi mumkin. Ommabop "960 000 neyron" raqami asl manbada tasdiqlanmadi |
| Sakkizoyoq ~500 mln neyron, ~300 mln qo'llarda (Young 1963) | Ikkilamchi manbalar orqali. Asl maqola o'qilmadi |
| Bennett'ning 5 yorib o'tishi va qaysi turga tegishliligi | Kitob sharhlari va muallif intervyusi (Brain Inspired #181) orqali. Kitobning o'zi o'qilmadi |
| Metakognitsiyaning aniq neyron sxemasi | Tasdiqlanmagan. Faqat xulq natijasi (Foote 2007) tekshirildi |
| "Hayvonlarda neyronlar energetik jihatdan qimmat" | Jardim-Messeder 2017 abstrakti kirishidan; alohida metabolik manba tekshirilmadi |
| TimeTree'dagi odam–chuvalchang/asalari/sakkizoyoq ~692 mln yil | API natijasi (bitta umumiy tugun, ishonch oralig'i 646–797). Bu raqamlar fosil baholaridan sezilarli farq qilishi mumkin |
| Shettleworth ta'rifining 2-nashrdagi aniq sahifasi | Ta'rif keng iqtibos qilinadi. Sahifa tekshirilmadi |
| Ha & Schmidhuber 2018 (NeurIPS) sahifa raqamlari | Tasdiqlanmadi, shuning uchun ko'rsatilmadi |

---

## 9. Bibliografiya (tekshirilgan)

*Format: Authors (Year). Title. Venue. URL — nega muhim.
Barcha DOI'lar Crossref yoki Europe PMC orqali 2026-10-03 da tekshirildi, alohida belgilanganlar bundan mustasno.*

**Definitions & framing**
- **[LeggHutter2007a]** Legg S, Hutter M (2007). A collection of definitions of intelligence. *Frontiers in AI and Applications* 157:17–24. https://arxiv.org/abs/0706.3639 — 70+ definitions; shows there is no consensus.
- **[LeggHutter2007b]** Legg S, Hutter M (2007). Universal intelligence: a definition of machine intelligence. *Minds and Machines* 17(4):391–444. https://doi.org/10.1007/s11023-007-9079-x — intelligence = goal achievement across many environments.
- **[Chollet2019]** Chollet F (2019). On the measure of intelligence. arXiv:1911.01547. https://arxiv.org/abs/1911.01547 — intelligence as skill-acquisition efficiency relative to priors + experience; justifies PRIORS.md and Transfer.
- **[Shettleworth2010]** Shettleworth SJ (2010). *Cognition, Evolution, and Behavior*, 2nd ed. Oxford UP. https://global.oup.com/academic/product/cognition-evolution-and-behavior-9780195319842 — standard comparative cognition textbook; mechanism-based definition.
- **[RothDicke2005]** Roth G, Dicke U (2005). Evolution of the brain and intelligence. *Trends Cogn Sci* 9(5):250–257. https://doi.org/10.1016/j.tics.2005.03.005 — cortical neuron number + conduction speed, not brain size, track intelligence.
- **[Burkart2017]** Burkart JM, Schubiger MN, van Schaik CP (2017). The evolution of general intelligence. *Behav Brain Sci* 40:e195. https://doi.org/10.1017/S0140525X16000959 — case for a g-like factor in animals.
- **[MacLean2014]** MacLean EL et al. (2014). The evolution of self-control. *PNAS* 111(20):E2140–E2148. https://doi.org/10.1073/pnas.1323533111 — 36 species; absolute brain volume predicts self-control.
- **[Chittka2009]** Chittka L, Niven J (2009). Are bigger brains better? *Curr Biol* 19(21):R995–R1008. https://doi.org/10.1016/j.cub.2009.08.023 — insects show rich cognition with tiny neuron counts.
- **[Lake2017]** Lake BM, Ullman TD, Tenenbaum JB, Gershman SJ (2017). Building machines that learn and think like people. *Behav Brain Sci* 40:e253. https://doi.org/10.1017/S0140525X16001837 — causal models, intuitive physics, learning-to-learn as AI targets.
- **[Bennett2023]** Bennett MS (2023). *A Brief History of Intelligence: Evolution, AI, and the Five Breakthroughs That Made Our Brains*. Mariner Books. https://www.abriefhistoryofintelligence.com/ ; interview: https://braininspired.co/podcast/181/ — the 5-breakthrough ladder (popular synthesis, not consensus).
- **[LalandSeed2021]** Laland K, Seed A (2021). Understanding human cognitive uniqueness. *Annu Rev Psychol* 72:689–716. https://doi.org/10.1146/annurev-psych-062220-051256 — no single trait explains human uniqueness.

**Evolution, neuron counts, organisms**
- **[BergBrown1972]** Berg HC, Brown DA (1972). Chemotaxis in *Escherichia coli* analysed by three-dimensional tracking. *Nature* 239:500–504. https://doi.org/10.1038/239500a0 — run-and-tumble.
- **[Segall1986]** Segall JE, Block SM, Berg HC (1986). Temporal comparisons in bacterial chemotaxis. *PNAS* 83(23):8987–8991. https://doi.org/10.1073/pnas.83.23.8987 — E. coli compares the last ~1 s with the previous ~3 s: a 4-second "memory".
- **[Nakagaki2000]** Nakagaki T, Yamada H, Tóth Á (2000). Maze-solving by an amoeboid organism. *Nature* 407:470. https://doi.org/10.1038/35035159 — problem solving without neurons.
- **[Tero2010]** Tero A et al. (2010). Rules for biologically inspired adaptive network design. *Science* 327(5964):439–442. https://doi.org/10.1126/science.1177894 — Physarum builds Tokyo-rail-like networks.
- **[Lyon2006]** Lyon P (2006). The biogenic approach to cognition. *Cogn Process* 7(1):11–29. https://doi.org/10.1007/s10339-005-0016-8 — framework for minimal/basal cognition.
- **[Evans2020]** Evans SD, Hughes IV, Gehling JG, Droser ML (2020). Discovery of the oldest bilaterian from the Ediacaran of South Australia. *PNAS* 117(14):7845–7850. https://doi.org/10.1073/pnas.2001045117 — *Ikaria*, early mobile bilaterian (steering era).
- **[White1986]** White JG, Southgate E, Thomson JN, Brenner S (1986). The structure of the nervous system of the nematode *Caenorhabditis elegans*. *Phil Trans R Soc B* 314(1165):1–340. https://doi.org/10.1098/rstb.1986.0056 — 302 neurons, the first complete connectome.
- **[Cook2019]** Cook SJ et al. (2019). Whole-animal connectomes of both *C. elegans* sexes. *Nature* 571:63–71. https://doi.org/10.1038/s41586-019-1352-7 — updated full connectome.
- **[PierceShimomura1999]** Pierce-Shimomura JT, Morse TM, Lockery SR (1999). The fundamental role of pirouettes in *C. elegans* chemotaxis. *J Neurosci* 19(21):9557–9569. https://doi.org/10.1523/JNEUROSCI.19-21-09557.1999 — turning driven by dC/dt, not absolute concentration.
- **[Ardiel2010]** Ardiel EL, Rankin CH (2010). An elegant mind: learning and memory in *C. elegans*. *Learn Mem* 17(4):191–201. https://doi.org/10.1101/lm.960510 — habituation and associative learning in 302 neurons.
- **[Raizen2008]** Raizen DM et al. (2008). Lethargus is a *C. elegans* sleep-like state. *Nature* 451:569–572. https://doi.org/10.1038/nature06535 — sleep is ancient.
- **[Kanaya2020]** Kanaya HJ et al. (2020). A sleep-like state in *Hydra* unravels conserved sleep mechanisms during the evolutionary development of the central nervous system. *Sci Adv* 6(41):eabb9415. https://doi.org/10.1126/sciadv.abb9415 — sleep-like state without a brain.
- **[Witthoft1967]** Witthöft W (1967). Absolute Anzahl und Verteilung der Zellen im Hirn der Honigbiene. *Z Morph Tiere* 61:160–184. https://link.springer.com/article/10.1007/BF00298776 — bee brain cell count (~0.85 M in workers) [content read only via snippet].
- **[MenzelGiurfa2001]** Menzel R, Giurfa M (2001). Cognitive architecture of a mini-brain: the honeybee. *Trends Cogn Sci* 5(2):62–71. https://doi.org/10.1016/S1364-6613(00)01601-6 — non-elemental learning in bees.
- **[Collett2000]** Collett TS, Collett M (2000). Path integration in insects. *Curr Opin Neurobiol* 10(6):757–762. https://doi.org/10.1016/S0959-4388(00)00150-1 — bee odometer = optic flow; path integration as back-up to landmarks.
- **[Stone2017]** Stone T et al. (2017). An anatomically constrained model for path integration in the bee brain. *Curr Biol* 27(20):3069–3085. https://doi.org/10.1016/j.cub.2017.08.052 — circuit-level path-integration model (template for rung L2).
- **[Loukola2017]** Loukola OJ, Solvi C, Coscos L, Chittka L (2017). Bumblebees show cognitive flexibility by improving on an observed complex behavior. *Science* 355(6327):833–836. https://doi.org/10.1126/science.aag2360 — social learning + improvement in insects.
- **[Dorkenwald2024]** Dorkenwald S et al. (2024). Neuronal wiring diagram of an adult brain. *Nature* 634:124–138. https://doi.org/10.1038/s41586-024-07558-y — 139,255-neuron fly connectome.
- **[Ahrens2013]** Ahrens MB, Orger MB, Robson DN, Li JM, Keller PJ (2013). Whole-brain functional imaging at cellular resolution using light-sheet microscopy. *Nat Methods* 10(5):413–420. https://doi.org/10.1038/nmeth.2434 — larval zebrafish whole-brain imaging (~100k neurons, see unverified list).
- **[Grillner2016]** Grillner S, Robertson B (2016). The basal ganglia over 500 million years. *Curr Biol* 26(20):R1088–R1100. https://doi.org/10.1016/j.cub.2016.06.041 — the RL machinery is conserved from lamprey to mammals.
- **[Rodriguez2002]** Rodríguez F et al. (2002). Spatial memory and hippocampal pallium through vertebrate evolution: insights from reptiles and teleost fish. *Brain Res Bull* 57(3–4):499–503. https://doi.org/10.1016/S0361-9230(01)00682-7 — map-like memory in fish/reptile pallium.
- **[Salas2026]** Salas C, Rodríguez F, Bingman VP, Striedter GF (2026). Investigating map-like navigation and hippocampus homologs in teleost fish: Comment on Givon et al., 2023. *Brain Behav Evol*. https://doi.org/10.1159/bbe/abqag007 — cautionary tale: missing maze rotations and probe trials invalidate map claims.
- **[MacIver2017]** MacIver MA, Schmitz L, Mugan U, Murphey TD, Mobley CD (2017). Massive increase in visual range preceded the origin of terrestrial vertebrates. *PNAS* 114(12):E2375–E2384. https://doi.org/10.1073/pnas.1615563114 — ~1 million-fold larger visible space on land.
- **[MuganMacIver2020]** Mugan U, MacIver MA (2020). Spatial planning with long visual range benefits escape from visual predators in complex naturalistic environments. *Nat Commun* 11:3057. https://doi.org/10.1038/s41467-020-16102-1 — **planning only pays in savanna-like patchy terrain with long vision**; key for world design.
- **[Olkowicz2016]** Olkowicz S et al. (2016). Birds have primate-like numbers of neurons in the forebrain. *PNAS* 113(26):7255–7260. https://doi.org/10.1073/pnas.1517131113 — parrot/songbird brains have ~2× the neurons of same-mass primate brains.
- **[GunturkunBugnyar2016]** Güntürkün O, Bugnyar T (2016). Cognition without cortex. *Trends Cogn Sci* 20(4):291–303. https://doi.org/10.1016/j.tics.2016.02.001 — cortex is not required for primate-level cognition.
- **[Emery2004]** Emery NJ, Clayton NS (2004). The mentality of crows: convergent evolution of intelligence in corvids and apes. *Science* 306(5703):1903–1907. https://doi.org/10.1126/science.1098410 — convergent cognitive toolkit.
- **[Weir2002]** Weir AAS, Chappell J, Kacelnik A (2002). Shaping of hooks in New Caledonian crows. *Science* 297(5583):981. https://doi.org/10.1126/science.1073433 — untrained hook-making.
- **[Clayton1998]** Clayton NS, Dickinson A (1998). Episodic-like memory during cache recovery by scrub jays. *Nature* 395:272–274. https://doi.org/10.1038/26216 — what-where-when memory.
- **[Pepperberg1999]** Pepperberg IM (1999). *The Alex Studies*. Harvard UP. ISBN 9780674000513 — parrot labelling and number concepts [book; ISBN not opened].
- **[HerculanoHouzelLent2005]** Herculano-Houzel S, Lent R (2005). Isotropic fractionator. *J Neurosci* 25(10):2518–2521. https://doi.org/10.1523/JNEUROSCI.4526-04.2005 — **rat brain ≈ 200 M neurons, ~70% in cerebellum**.
- **[HerculanoHouzel2006]** Herculano-Houzel S, Mota B, Lent R (2006). Cellular scaling rules for rodent brains. *PNAS* 103(32):12138–12143. https://doi.org/10.1073/pnas.0604911103 — rodent scaling rules.
- **[HerculanoHouzel2009]** Herculano-Houzel S (2009). The human brain in numbers: a linearly scaled-up primate brain. *Front Hum Neurosci* 3:31. https://doi.org/10.3389/neuro.09.031.2009 — 86 B neurons; rodent vs primate scaling (10× neurons → 35× brain in rodents).
- **[Azevedo2009]** Azevedo FAC et al. (2009). Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain. *J Comp Neurol* 513(5):532–541. https://doi.org/10.1002/cne.21974 — 86.1 ± 8.1 B neurons.
- **[JardimMesseder2017]** Jardim-Messeder D et al. (2017). Dogs have the most neurons, though not the largest brain. *Front Neuroanat* 11:118. https://doi.org/10.3389/fnana.2017.00118 — neurons' metabolic cost constrains brains.
- **[Young1963]** Young JZ (1963). The number and sizes of nerve cells in *Octopus*. *Proc Zool Soc Lond* 140:229–254. https://doi.org/10.1111/j.1469-7998.1963.tb01862.x — ~500 M neurons [bibliographic data verified via Crossref; the neuron numbers come from secondary sources only].
- **[Sumbre2001]** Sumbre G et al. (2001). Control of octopus arm extension by a peripheral motor program. *Science* 293(5536):1845–1848. https://doi.org/10.1126/science.1060976 — the motor program lives in the arm.
- **[Hochner2012]** Hochner B (2012). An embodied view of octopus neurobiology. *Curr Biol* 22(20):R887–R892. https://doi.org/10.1016/j.cub.2012.09.001 — distributed, embodied intelligence.
- **[GodfreySmith2016]** Godfrey-Smith P (2016). *Other Minds*. Farrar, Straus and Giroux. ISBN 9780374227760 — the octopus as an independent experiment in mind.
- **[Hublin2017]** Hublin J-J et al. (2017). New fossils from Jebel Irhoud, Morocco and the pan-African origin of *Homo sapiens*. *Nature* 546:289–292. https://doi.org/10.1038/nature22336 — *H. sapiens* ~315 ± 34 ka.
- **[TimeTree5]** Kumar S et al. (2022). TimeTree 5: an expanded resource for species divergence times. *Mol Biol Evol* 39(8):msac174. https://doi.org/10.1093/molbev/msac174 ; API https://timetree.temple.edu/api — divergence times used in §2 (queried 2026-10-03).
- **[KumarHedges1998]** Kumar S, Hedges SB (1998). A molecular timescale for vertebrate evolution. *Nature* 392:917–920. https://doi.org/10.1038/31927 — classic vertebrate timescale.

**Mechanisms & AI analogues**
- **[Schultz1997]** Schultz W, Dayan P, Montague PR (1997). A neural substrate of prediction and reward. *Science* 275(5306):1593–1599. https://doi.org/10.1126/science.275.5306.1593 — dopamine = TD error.
- **[Sutton1988]** Sutton RS (1988). Learning to predict by the methods of temporal differences. *Mach Learn* 3(1):9–44. https://doi.org/10.1007/BF00115009 — TD learning.
- **[Daw2005]** Daw ND, Niv Y, Dayan P (2005). Uncertainty-based competition between prefrontal and dorsolateral striatal systems for behavioral control. *Nat Neurosci* 8(12):1704–1711. https://doi.org/10.1038/nn1560 — model-based vs model-free arbitration.
- **[Mnih2015]** Mnih V et al. (2015). Human-level control through deep reinforcement learning. *Nature* 518:529–533. https://doi.org/10.1038/nature14236 — deep TD-RL (DQN).
- **[Tolman1948]** Tolman EC (1948). Cognitive maps in rats and men. *Psychol Rev* 55(4):189–208. https://doi.org/10.1037/h0061626 — the cognitive map idea.
- **[TolmanHonzik1930]** Tolman EC, Honzik CH (1930). Introduction and removal of reward, and maze performance in rats. *Univ Calif Publ Psychol* 4:257–275. No DOI; https://searchworks.stanford.edu/view/76939 — latent learning (benchmark #4).
- **[OKeefe1971]** O'Keefe J, Dostrovsky J (1971). The hippocampus as a spatial map. *Brain Res* 34(1):171–175. https://doi.org/10.1016/0006-8993(71)90358-1 — place cells.
- **[Hafting2005]** Hafting T, Fyhn M, Molden S, Moser M-B, Moser EI (2005). Microstructure of a spatial map in the entorhinal cortex. *Nature* 436:801–806. https://doi.org/10.1038/nature03721 — grid cells.
- **[Stachenfeld2017]** Stachenfeld KL, Botvinick MM, Gershman SJ (2017). The hippocampus as a predictive map. *Nat Neurosci* 20(11):1643–1653. https://doi.org/10.1038/nn.4650 — successor representation.
- **[Whittington2020]** Whittington JCR et al. (2020). The Tolman-Eichenbaum Machine. *Cell* 183(5):1249–1263. https://doi.org/10.1016/j.cell.2020.10.024 — structure generalization; grid/place-like units emerge.
- **[Banino2018]** Banino A et al. (2018). Vector-based navigation using grid-like representations in artificial agents. *Nature* 557:429–433. https://doi.org/10.1038/s41586-018-0102-6 — grid-like units emerge in an RL agent.
- **[Rao1999]** Rao RPN, Ballard DH (1999). Predictive coding in the visual cortex. *Nat Neurosci* 2(1):79–87. https://doi.org/10.1038/4580 — predictions down, errors up.
- **[Friston2010]** Friston K (2010). The free-energy principle: a unified brain theory? *Nat Rev Neurosci* 11(2):127–138. https://doi.org/10.1038/nrn2787 — perception and action as surprise minimization.
- **[Wolpert1998]** Wolpert DM, Miall RC, Kawato M (1998). Internal models in the cerebellum. *Trends Cogn Sci* 2(9):338–347. https://doi.org/10.1016/S1364-6613(98)01221-2 — the cerebellum as a forward model.
- **[Funahashi1989]** Funahashi S, Bruce CJ, Goldman-Rakic PS (1989). Mnemonic coding of visual space in the monkey's dorsolateral prefrontal cortex. *J Neurophysiol* 61(2):331–349. https://doi.org/10.1152/jn.1989.61.2.331 — persistent activity = working memory.
- **[Wilson1994]** Wilson MA, McNaughton BL (1994). Reactivation of hippocampal ensemble memories during sleep. *Science* 265(5172):676–679. https://doi.org/10.1126/science.8036517 — sleep replay.
- **[McClelland1995]** McClelland JL, McNaughton BL, O'Reilly RC (1995). Why there are complementary learning systems in the hippocampus and neocortex. *Psychol Rev* 102(3):419–457. https://doi.org/10.1037/0033-295X.102.3.419 — fast/slow learning against catastrophic interference.
- **[Mattar2018]** Mattar MG, Daw ND (2018). Prioritized memory access explains planning and hippocampal replay. *Nat Neurosci* 21(11):1609–1617. https://doi.org/10.1038/s41593-018-0232-z — what to replay = gain × need.
- **[Johnson2007]** Johnson A, Redish AD (2007). Neural ensembles in CA3 transiently encode paths forward of the animal at a decision point. *J Neurosci* 27(45):12176–12189. https://doi.org/10.1523/JNEUROSCI.3761-07.2007 — VTE: imagining alternatives.
- **[Pfeiffer2013]** Pfeiffer BE, Foster DJ (2013). Hippocampal place-cell sequences depict future paths to remembered goals. *Nature* 497:74–79. https://doi.org/10.1038/nature12112 — planning sequences before moving.
- **[Lai2023]** Lai C, Tanaka S, Harris TD, Lee AK (2023). Volitional activation of remote place representations with a hippocampal brain-machine interface. *Science* 382(6670):566–573. https://doi.org/10.1126/science.adh5206 — rats can voluntarily "think of" remote places.
- **[Ha2018]** Ha D, Schmidhuber J (2018). Recurrent world models facilitate policy evolution. *NeurIPS 31*; arXiv:1803.10122. https://arxiv.org/abs/1803.10122 — learned world model + small controller [pages not verified].
- **[Hafner2025]** Hafner D, Pasukonis J, Ba J, Lillicrap T (2025). Mastering diverse control tasks through world models. *Nature* 640:647–653. https://doi.org/10.1038/s41586-025-08744-2 — DreamerV3 (arXiv 2301.04104).
- **[Assran2023]** Assran M et al. (2023). Self-supervised learning from images with a joint-embedding predictive architecture. *CVPR 2023*, 15619–15629. https://arxiv.org/abs/2301.08243 — I-JEPA, latent prediction.
- **[LeCun2022]** LeCun Y (2022). A path towards autonomous machine intelligence (v0.9.2). OpenReview. https://openreview.net/pdf?id=BZ5a1r-kVsf — world-model + intrinsic-cost agent blueprint.
- **[Oudeyer2007]** Oudeyer P-Y, Kaplan F, Hafner VV (2007). Intrinsic motivation systems for autonomous mental development. *IEEE Trans Evol Comput* 11(2):265–286. https://doi.org/10.1109/TEVC.2006.890271 — learning-progress curiosity (our §5.1 drive).
- **[Pathak2017]** Pathak D, Agrawal P, Efros AA, Darrell T (2017). Curiosity-driven exploration by self-supervised prediction. *ICML*, PMLR 70:2778–2787. https://proceedings.mlr.press/v70/pathak17a.html — prediction-error curiosity (contrast with learning progress).
- **[Kirkpatrick2017]** Kirkpatrick J et al. (2017). Overcoming catastrophic forgetting in neural networks. *PNAS* 114(13):3521–3526. https://doi.org/10.1073/pnas.1611835114 — EWC.

**Rat & animal cognition results**
- **[Morris1984]** Morris R (1984). Developments of a water-maze procedure for studying spatial learning in the rat. *J Neurosci Methods* 11(1):47–60. https://doi.org/10.1016/0165-0270(84)90007-4 — benchmark #2 basis.
- **[Olton1976]** Olton DS, Samuelson RJ (1976). Remembrance of places passed: spatial memory in rats. *J Exp Psychol Anim Behav Process* 2(2):97–116. https://doi.org/10.1037/0097-7403.2.2.97 — radial-arm maze.
- **[Babb2006]** Babb SJ, Crystal JD (2006). Episodic-like memory in the rat. *Curr Biol* 16(13):1317–1321. https://doi.org/10.1016/j.cub.2006.05.025 — what-where-when in rats.
- **[Foote2007]** Foote AL, Crystal JD (2007). Metacognition in the rat. *Curr Biol* 17(6):551–555. https://doi.org/10.1016/j.cub.2007.01.061 — opt-out paradigm.
- **[Steiner2014]** Steiner AP, Redish AD (2014). Behavioral and neurophysiological correlates of regret in rat decision-making on a neuroeconomic task. *Nat Neurosci* 17(7):995–1002. https://doi.org/10.1038/nn.3740 — counterfactual representation.
- **[BenAmiBartal2011]** Ben-Ami Bartal I, Decety J, Mason P (2011). Empathy and pro-social behavior in rats. *Science* 334(6061):1427–1430. https://doi.org/10.1126/science.1210789 — social cognition in rats.
- **[Ishiyama2016]** Ishiyama S, Brecht M (2016). Neural correlates of ticklishness in the rat somatosensory cortex. *Science* 354(6313):757–760. https://doi.org/10.1126/science.aah5114 — play.
- **[Blaisdell2006]** Blaisdell AP, Sawa K, Leising KJ, Waldmann MR (2006). Causal reasoning in rats. *Science* 311(5763):1020–1022. https://doi.org/10.1126/science.1121872 — causal intervention vs observation.
- **[Bowers2018]** Bowers RI, Timberlake W (2018). Causal reasoning in rats' behaviour systems. *R Soc Open Sci* 5(7):171448. https://doi.org/10.1098/rsos.171448 — simpler alternative explanation (Morgan's canon in action).
- **[Heyes2012]** Heyes C (2012). Simple minds: a qualified defence of associative learning. *Phil Trans R Soc B* 367(1603):2695–2703. https://doi.org/10.1098/rstb.2012.0217 — don't underrate association.
- **[Thorndike1898]** Thorndike EL (1898). Animal intelligence. *Psychol Rev Monogr Suppl* 2(4). https://doi.org/10.1037/h0092987 — puzzle boxes, law of effect.
- **[Couzin2009]** Couzin ID (2009). Collective cognition in animal groups. *Trends Cogn Sci* 13(1):36–43. https://doi.org/10.1016/j.tics.2008.10.002 — swarm intelligence.
- **[Seeley2010]** Seeley TD (2010). *Honeybee Democracy*. Princeton UP. https://www.jstor.org/stable/j.ctt7t4bk — collective decision-making.

**Evolutionary pressures**
- **[Dunbar1998]** Dunbar RIM (1998). The social brain hypothesis. *Evol Anthropol* 6(5):178–190. https://doi.org/10.1002/(SICI)1520-6505(1998)6:5<178::AID-EVAN5>3.0.CO;2-8 — group size ↔ neocortex.
- **[Humphrey1976]** Humphrey NK (1976). The social function of intellect. In *Growing Points in Ethology*, 303–317. Cambridge UP. https://pages.ucsd.edu/~johnson/COGS143/Humphrey1976.pdf — origin of the social intelligence idea.
- **[ByrneWhiten1988]** Byrne RW, Whiten A (eds) (1988). *Machiavellian Intelligence*. Oxford, Clarendon Press — social manipulation as a driver [book; no URL checked].
- **[DeCasien2017]** DeCasien AR, Williams SA, Higham JP (2017). Primate brain size is predicted by diet but not sociality. *Nat Ecol Evol* 1:0112. https://doi.org/10.1038/s41559-017-0112 — ecology > sociality.
- **[Milton1981]** Milton K (1981). Distribution patterns of tropical plant foods as an evolutionary stimulus to primate mental development. *Am Anthropol* 83(3):534–548. https://doi.org/10.1525/aa.1981.83.3.02a00020 — patchy, timed food → memory.
- **[Rosati2017]** Rosati AG (2017). Foraging cognition: reviving the ecological intelligence hypothesis. *Trends Cogn Sci* 21(9):691–702. https://doi.org/10.1016/j.tics.2017.05.011 — modern ecological-intelligence case.
- **[Herrmann2007]** Herrmann E, Call J, Hernández-Lloreda MV, Hare B, Tomasello M (2007). Humans have evolved specialized skills of social cognition: the cultural intelligence hypothesis. *Science* 317(5843):1360–1366. https://doi.org/10.1126/science.1146282 — children ≈ apes on physical, > apes on social tasks.
- **[vanSchaikBurkart2011]** van Schaik CP, Burkart JM (2011). Social learning and evolution: the cultural intelligence hypothesis. *Phil Trans R Soc B* 366(1567):1008–1016. https://doi.org/10.1098/rstb.2010.0304 — culture amplifies intelligence.
- **[Sol2005]** Sol D et al. (2005). Big brains, enhanced cognition, and response of birds to novel environments. *PNAS* 102(15):5460–5465. https://doi.org/10.1073/pnas.0408145102 — cognitive buffer.
- **[Reader2002]** Reader SM, Laland KN (2002). Social intelligence, innovation, and enhanced brain size in primates. *PNAS* 99(7):4436–4441. https://doi.org/10.1073/pnas.062041299 — innovation ↔ brain.
- **[DawkinsKrebs1979]** Dawkins R, Krebs JR (1979). Arms races between and within species. *Proc R Soc B* 205(1161):489–511. https://doi.org/10.1098/rspb.1979.0081 — predator–prey escalation.

**Measurement & methodology**
- **[Morgan1894]** Morgan CL (1894). *An Introduction to Comparative Psychology*. London: Walter Scott, p. 53 — Morgan's canon [wording verified via secondary sources].
- **[Pfungst1911]** Pfungst O (1911). *Clever Hans (The Horse of Mr. von Osten)*. https://www.gutenberg.org/files/33936/33936-h/33936-h.htm — the classic cue-leak failure.
- **[Gallup1970]** Gallup GG Jr (1970). Chimpanzees: self-recognition. *Science* 167(3914):86–87. https://doi.org/10.1126/science.167.3914.86 — mark test.
- **[Kohda2019]** Kohda M et al. (2019). If a fish can pass the mark test, what are the implications for consciousness and self-awareness testing in animals? *PLoS Biol* 17(2):e3000021. https://doi.org/10.1371/journal.pbio.3000021 — shows tests can be passed in unexpected ways (interpretation debated).
- **[Farrar2020]** Farrar BG, Boeckle M, Clayton NS (2020). Replications in comparative cognition. *Anim Behav Cogn* 7(1):1–22. https://doi.org/10.26451/abc.07.01.02.2020 — replication crisis in animal cognition.
- **[ManyPrimates2019]** ManyPrimates et al. (2019). Establishing an infrastructure for collaboration in primate cognition research. *PLoS ONE* 14(10):e0223675. https://doi.org/10.1371/journal.pone.0223675 — many-site replication model.
- **[Beyret2019]** Beyret B et al. (2019). The Animal-AI Environment: training and testing animal-like artificial cognition. arXiv:1909.07483. https://arxiv.org/abs/1909.07483 — animal tests for AI agents.
- **[Crosby2019]** Crosby M, Beyret B, Halina M (2019). The Animal-AI Olympics. *Nat Mach Intell* 1:257. https://doi.org/10.1038/s42256-019-0050-3 — competition precedent for our benchmark approach.
- **[Krakauer2017]** Krakauer JW et al. (2017). Neuroscience needs behavior: correcting a reductionist bias. *Neuron* 93(3):480–490. https://doi.org/10.1016/j.neuron.2016.12.041 — behaviour first, then internals.
