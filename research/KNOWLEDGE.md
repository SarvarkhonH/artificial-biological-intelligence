# KALAMUSH — ILMIY BILIM BAZASI

*2026-10-03. Ega uchun: haqiqiy kalamush miyasi, bugungi AI ilmi, bizning 8 testning ilmiy asosi, tuzoqlar va
o'qish yo'li. Tarixiy va evolyutsion katta xarita alohida hujjatda: [`INTELLIGENCE_ATLAS.md`](INTELLIGENCE_ATLAS.md).
Bu yerda u takrorlanmaydi.*

**Belgilar.** Kvadrat qavsdagi kalit (masalan **[Dohare2024]**) — [`REFERENCES.md`](REFERENCES.md) dagi manba. U yerda
har birining havolasi bor va ular tekshirilgan. **[TEKSHIRILMAGAN]** — asl manbadan tasdiqlay olmadim, gipoteza deb
o'qing. **[TAXMINIY]** — raqam grafikdan ko'z bilan o'qilgan yoki bitta manba baholagan.

---

## 0. Qisqacha (10 qator)

1. Kalamush miyasida taxminan **200 million neyron** bor, og'irligi ~1,8 g **[HerculanoHouzel2005]**. Bizning ~10⁶
   parametrli "miya" undan ancha kichik. Demak, biz miyani emas, uning **ishlash tamoyillarini** nusxalaymiz.
2. Kalamush "GPS"ni o'zi quradi: joy hujayralari, panjara hujayralari va bosh-yo'nalish hujayralari. Bular Nobel
   mukofoti olgan kashfiyotlar **[OKeefe1971; Hafting2005; Taube1990; Nobel2014]**.
3. Uyquda va dam olishda gippokamp kunduzgi yo'llarni **qayta o'ynatadi** (replay). Bu jarayonni sun'iy to'xtatsa,
   xotira buziladi **[Wilson1994; Girardeau2009]**. Demak, "uyqu" fazasini qo'shish to'g'ri qaror.
4. Dopamin "kutilgandan yaxshi yoki yomon" signalini beradi. Bu RL'dagi TD-xatoning o'zi **[Schultz1997]**.
5. **Eng katta xavf — unutish emas, "qotib qolish".** Uzoq yashaydigan neyron tarmoq vaqt o'tishi bilan yangi narsani
   o'rgana olmay qoladi (plasticity loss). Oddiy Adam bu jihatdan "halokatli" **[Dohare2024]**. Bu bizning bitta umr
   g'oyamizga to'g'ridan-to'g'ri tahdid.
6. Bitta umr, batch'siz, replay'siz o'rganish 2024 yilgacha deyarli ishlamas edi. Buni ishlatadigan aniq retsept
   endi bor: **Stream-X** **[Elsayed2024stream]**.
7. Tolman'ning "aylanib o'tish" (detour) testini **replay** yechadi. Oddiy "bashorat xaritasi" (SR-TD) uni yecha
   olmaydi, replay qo'shilgan SR-Dyna esa yechadi **[Russek2017]**. Uyqu va rejalashtirish bitta mexanizm ekan.
8. Hozirgi AI agentlari hayvon testlarida yomon ishlaydi. Animal-AI'da aylanib o'tish va obyekt doimiyligi
   darajalaridan **0% AI** o'tgan, bolalar esa o'tgan **[Voudouris2022]**. Memory Maze'da Dreamer 5,6 ball oldi,
   odam 67,7 **[Pasukonis2022]**.
9. Ba'zi klassik natijalar biz o'ylagandan zaifroq. Tolman'ning "quyosh nurlari" yorliq tajribasi yomon takrorlanadi
   **[Duvelle2026]**. Kalamushda obyekt doimiyligi bo'yicha Piaget-uslubidagi tadqiqot topilmadi.
10. Asosiy xulosa: konstitutsiya §5 to'g'ri yo'nalishda. Lekin unga beshta o'zgartirish kerak (§6 ga qarang): plastiklikni
    saqlash, epistemik qiziqish, bashorat xaritasi (SR) va replay, gain×need ustuvorligi, va benchmark mezonlarini
    real kalamush raqamlariga moslash.

---

## 1. Haqiqiy kalamush: biz nimani takrorlashimiz kerak

### 1.1 Miya o'lchami

| Ko'rsatkich | Qiymat | Manba |
|---|---|---|
| Butun miyadagi neyronlar | ~200 million | **[HerculanoHouzel2005]** |
| Po'stloqdagi neyronlar | ~31 million | **[HerculanoHouzel2005]** |
| Miyachadagi neyronlar | ~139 million | **[HerculanoHouzel2005]** |
| Miya og'irligi | ~1,8 g | **[HerculanoHouzel2005]** |
| Sinapslar soni | **birlamchi manba topilmadi.** Ko'p uchraydigan "10¹¹–10¹²" — faqat baho | **[TEKSHIRILMAGAN]** |

Muhim eslatma: neyronlarning ~70% miyachada joylashgan. Miyacha harakatni nozik boshqaradi. Bizning 5 ta diskret
harakatimiz uchun bunga ehtiyoj yo'q. Navigatsiya va xotira uchun muhim qism — gippokamp va entorinal po'stloq.

### 1.2 Navigatsiya hujayralari ("ichki GPS")

| Hujayra | Nima qiladi | Kashfiyot | Biz uchun ma'nosi |
|---|---|---|---|
| **Place cell** (joy hujayrasi, gippokamp) | Kalamush ma'lum joyda turganda yonadi | O'Keefe & Dostrovsky 1971 **[OKeefe1971]** | Latent holat "qayerdaman?" savoliga javob berishi kerak |
| **Grid cell** (panjara hujayrasi, entorinal po'stloq) | Butun maydonni olti burchakli panjara shaklida qoplaydi | Hafting, Moser va b. 2005 **[Hafting2005]** | Joy o'zgarishini metrik o'lchaydi (path integration) |
| **Head-direction cell** (bosh-yo'nalish hujayrasi) | Bosh qaysi tomonga qaraganini kodlaydi, xuddi kompas kabi | Taube, Muller, Ranck 1990 **[Taube1990]** | Efference copy + burilishlarni yig'ish |

O'Keefe va Moser'lar shu kashfiyotlar uchun 2014 yilda Nobel mukofotini olgan **[Nobel2014]**. Bu hujayralarning
"nima uchun" kerakligini bitta nazariya tushuntiradi: miya **kognitiv xarita** quradi **[Tolman1948; Behrens2018]**.
Bu xarita faqat makon uchun emas, har qanday tuzilma uchun ishlatiladi.

### 1.3 Replay va uyqu

- **Wilson & McNaughton 1994**: kunduz birga yongan joy hujayralari keyingi uyquda ham birga yonadi **[Wilson1994]**.
- **Foster & Wilson 2006**: hayvon dam olayotganda yo'lni **teskari tartibda** o'ynatadi. Bu mukofotni orqaga qarab
  tarqatishga o'xshaydi, ya'ni TD-o'rganishning biologik shakli **[Foster2006]**.
- **Pfeiffer & Foster 2013**: hayvon harakatlanishdan oldin, maqsadga olib boradigan **kelajakdagi yo'llarni**
  o'ynatadi. Demak, replay rejalashtirish uchun ham ishlatiladi **[Pfeiffer2013]**.
- **Girardeau va b. 2009**: uyquda sharp-wave ripple'larni (SWR) tanlab to'xtatish fazoviy xotirani buzadi. Bu
  replay'ning **sababiy** rolini ko'rsatuvchi asosiy dalil **[Girardeau2009]**.
- Umumiy sharhlar: **[Buzsaki2015; JooFrank2018]**. SWR ikki vazifani bajaradi: hozirgi qaror uchun xotirani olib
  chiqish (uyg'oq holatda) va mustahkamlash (uyquda).

### 1.4 Dopamin = bashorat xatosi

Schultz, Dayan, Montague 1997: dopamin neyronlari kutilmagan mukofotga yonadi. Mukofot oldindan bashorat qilingan
bo'lsa, ular signalga yonadi. Kutilgan mukofot kelmasa, faolligi pasayadi. Bu aynan TD-xato **[Schultz1997]**.
*Eslatma: bu yozuvlar maymunlardan olingan, kalamushdan emas.* Yangiroq natijalar: har bir dopamin neyroni turli
vaqt ufqiga sozlangan **[Masset2025]** va qiymatni taqsimot sifatida kodlaydi **[Dabney2020]**.

### 1.5 Kalamush bizning 8 testda nimaga erishadi (haqiqiy raqamlar)

| # | Test | Real kalamush natijasi | Manba |
|---|---|---|---|
| 1 | Omon qolish | Raqamli standart yo'q. Hayvon ochlikdan o'lmaydi, test laboratoriya testi emas | — |
| 2 | Morris suv labirinti | Kuniga 4 urinish, 5–6 kunda (20–24 urinish) natija barqarorlashadi. Urinish chegarasi 2 daqiqa, probe testi 30 soniya. Gippokamp shikastlansa, o'rganish buziladi | **[Vorhees2006; Morris1981; Morris1982]** |
| 2b | "O'rganishni o'rganish" | O'rgatilgan kalamush yangi platforma joyini **1–2 urinishda** o'rganadi (place learning-set). Shunga o'xshash tajriba: matching-to-place | **[Whishaw1985; SteeleMorris1999]** |
| 3 | Aylanib o'tish (detour) | Tolman & Honzik 1930: uch yo'lli labirintda to'siq qo'yilganda yangi yo'lni tanlash. 1946 yilgi "quyosh nurlari" (sunburst) tajribasi **yomon takrorlanadi**: 47 tajribadan faqat **17%** ida yorliq tasodifdan yuqori chiqqan | **[Tolman1948; Duvelle2026]** |
| 4 | Latent o'rganish | Tolman & Honzik 1930: 11-kungacha ovqatsiz yurgan guruhga ovqat berilgach, xatolar **darhol** keskin kamaygan va doim mukofot olgan guruhga yetib olgan | **[TolmanHonzik1930; Tolman1948]** |
| 5 | Obyekt doimiyligi | **Kalamushda Piaget-uslubidagi nashr qilingan tadqiqot topilmadi.** Bizning #5 testimiz kalamush uchun hujjatlashtirilgan qobiliyatdan **ko'proq** narsani talab qiladi | **[TEKSHIRILMAGAN: topilmadi]** |
| 6 | Ketma-ket qaytarish (serial reversal) | Mezongacha xatolar soni: 1-qaytarishda ~28–30, 2-sida ~18–20, 3-sida ~15–17. Bu "o'rganishni o'rganish"ning dalili. Mexanizmi Mackintosh va b. 1968 da muhokama qilingan | **[Castane2010 — TAXMINIY, grafikdan]** |
| 7 | Ko'chirish (transfer) | Place learning-set: yangi joyni 1–2 urinishda o'rganish (yuqoridagi 2b qatoriga qarang) | **[Whishaw1985]** |
| 8 | Unutmaslik | Kalamushdagi A→B→C→A tajribasi bo'yicha aniq raqam topilmadi. Nazariy asosi — CLS nazariyasi | **[McClelland1995]** |

**Biz uchun xulosa:** #2 mezonini "20–24 urinishda barqarorlashadi" ko'rinishida kalamushga bog'lash mumkin. #6
uchun 1→3-qaytarishda xatolar taxminan **40–45%** ga kamayishi real kalamush darajasi. #5 ni "kalamush darajasi" deb
emas, "kalamushdan yuqori qo'shimcha" deb belgilash halol bo'ladi.

---

## 2. Hisoblash ilmining hozirgi holati (organizm komponentlari bo'yicha)

### 2.1 Qiziqish (curiosity)

| Usul | G'oya | Kuchli tomoni | Zaif tomoni |
|---|---|---|---|
| Schmidhuber 1991/2010 | Mukofot = modelning **yaxshilanishi** (kompressiya progressi) | Nazariy jihatdan to'g'ri | Amalda o'lchash qiyin **[Schmidhuber2010]** |
| Oudeyer IAC 2007 | Tajriba fazosini hududlarga bo'lish, har hududda xatoning kamayishini (learning progress) o'lchash | Shovqinga chidamli | Hududlarga bo'lish qo'lda qilinadi **[Oudeyer2007; Gottlieb2013]** |
| ICM (Pathak 2017) | Teskari model orqali faqat agent ta'sir qiladigan xususiyatlarda bashorat xatosi | Ba'zi chalg'ituvchilarni olib tashlaydi | Noisy-TV muammosi qoladi **[Pathak2017]** |
| RND (Burda 2018) | Tasodifiy tarmoqni distillyatsiya qilish xatosi | Oddiy, deterministik shovqinga chidamli | Stoxastik shovqinda ishlamaydi **[Burda2018rnd]** |
| Disagreement / Plan2Explore | Modellar ansamblining **kelishmovchiligi** = epistemik noaniqlik. Kelajakdagi yangilikni xayolda rejalashtiradi | Qaytarilmas (aleatorik) shovqin kelishmovchilik bermaydi | Ansambl uchun qo'shimcha hisob kerak **[Sekar2020]** |

Burda va b. 2018 ning katta tadqiqoti: oddiy bashorat-xatosi qiziqishli agent ekranidagi "televizor"ga tikilib qoladi.
Bu **noisy-TV** muammosining eksperimental isboti **[Burda2018large]**. Konstitutsiyadagi "learning progress" tanlovi
ilmiy jihatdan to'g'ri. Lekin uni amalda o'lchashning eng ishonchli yo'li — ansambl kelishmovchiligi bilan birga ishlatish.

### 2.2 Latent world model

- **DreamerV3** — tasvirlardan latent model o'rganadi va unda "xayol qilib" o'zini o'rgatadi. 150+ vazifada bitta
  sozlama bilan ishlaydi. Minecraft'da inson ma'lumotisiz olmos topgan birinchi algoritm **[Hafner2023; Hafner2025]**.
  Lekin u **rekonstruksiya** (tasvirni qayta tiklash) qiladi va replay buferiga tayanadi. Bu bitta umrdagi onlayn
  rejimga to'g'ridan-to'g'ri mos kelmaydi.
- **TD-MPC2** — dekodersiz (implicit) latent model, latent fazoda rejalashtiradi. 104 vazifa, bitta 317M parametrli
  agent 80 vazifani bajaradi **[Hansen2024]**. "Dekoder shart emas" degan g'oyani tasdiqlaydi.
- **JEPA oilasi** (LeCun) — piksel emas, **embedding** bashorat qilinadi **[LeCun2022; Assran2023]**. V-JEPA videoda
  ishlaydi **[Bardes2024]**. V-JEPA 2-AC (~300M parametrli prediktor) robot qo'li bilan rejalashtirish uchun
  ishlatilgan **[Assran2025]**.
- **Obyekt doimiyligi uchun eng muhim dalil**: V-JEPA hech qanday maxsus o'qitishsiz IntPhys testida **98%** natija
  oladi. Piksel bashorat qiladigan modellar esa tasodif darajasida qoladi **[Garrido2025]**. Bu bizning §5.2 dagi
  "latent fazoda bashorat" tanlovimizni to'g'ridan-to'g'ri qo'llab-quvvatlaydi.
- **Kollaps xavfi**: JEPA hamma narsani bitta nuqtaga aylantirib, bashorat xatosini nolga tushirishi mumkin.
  Qarshi choralar: EMA maqsad-enkoderi **[Assran2023]** yoki VICReg dispersiya/kovariatsiya jarimasi **[Bardes2022]**.
- **MuZero** — modelni faqat qiymat va mukofot uchun foydali qismida o'rgatadi **[Schrittwieser2020]**.

### 2.3 Uzluksiz o'rganish va plastiklik

| Muammo / Usul | Nima topildi | Manba |
|---|---|---|
| **Plastiklik yo'qolishi** | Ko'p vazifali uzoq o'qitishda tarmoq yangi narsani o'rganish qobiliyatini yo'qotadi. Bu continual ImageNet, permuted MNIST va RL'da ko'rsatilgan. Standart betali Adam "halokatli". L2 va shrink-and-perturb yordam beradi. **Continual backprop** (kam foydali neyronlarni qayta ishga tushirish) muammoni hal qiladi | **[Dohare2024]** |
| Sabablari | Faollashuv statistikasi, o'lik neyronlar, katta vaznlar. **LayerNorm + weight decay** — eng barqaror yechim | **[Lyle2023; Lyle2024]** |
| O'lik neyronlar | ReDo: harakatsiz neyronlarni qayta tiklash | **[Sokar2023]** |
| RL'da plastiklik | CReLU yordam beradi | **[Abbas2023]** |
| Boshlang'ich vaznlarga L2 | Regenerativ regulyarizatsiya | **[Kumar2023]** |
| Unutish + plastiklik birga | UPGD: foydali vaznlarni himoya qiladi, foydasizlarini shovqin bilan yangilaydi | **[Elsayed2024upgd]** |
| Birlamchilik moyilligi (primacy bias) | Erta tajriba tarmoqni "qotiradi". Qayta ishga tushirish yordam beradi. *Lekin bizda to'liq reset taqiqlangan, shuning uchun faqat qisman reset mumkin* | **[Nikishin2022]** |
| Unutishga qarshi | EWC — muhim vaznlarni himoya qilish **[Kirkpatrick2017]**. Replay: CLEAR **[Rolnick2019]**, generativ replay **[vandeVen2020]** | |
| Nazariya | **CLS**: tez gippokamp + sekin po'stloq + replay orqali o'tkazish **[McClelland1995; Kumaran2016]** | |
| **Bitta oqimda RL** | Batch va replay'siz deep RL "stream barrier"ga uriladi. **Stream-X** retsepti uni yengadi: signal normallashtirish, LayerNorm, sparse init, ObGD qadam-boshqaruvi | **[Elsayed2024stream]** |
| Benchmark | Continual World CW20: oddiy fine-tuning'da unutish 0,73, EWC'da 0,02, PackNet'da 0 | **[Wolczyk2021]** |

Sharhlar: **[Klein2024; Wang2024survey; Khetarpal2022]**.

### 2.4 Kognitiv xaritalar agentlarda

- **Successor Representation (SR)**: gippokamp "keyin qayerga borishim mumkin"ni saqlaydigan bashorat xaritasi
  **[Stachenfeld2017]**. SR-TD latent o'rganishni yechadi, lekin **aylanib o'tishni yecha olmaydi**. SR-Dyna (SR +
  replay) ikkalasini ham yechadi **[Russek2017]**.
- **Tolman-Eichenbaum Machine (TEM)**: tuzilmani (grid-ga o'xshash) va mazmunni (joy-ga o'xshash) ajratadi va yangi
  muhitga tuzilmani ko'chiradi. Bu bizning #7 transfer testimizning nazariyasi **[Whittington2020]**. Transformer bilan
  aloqasi ham ko'rsatilgan **[Whittington2022]**.
- **CSCG** (klon-tuzilmali graflar): agent yorliq topadi va to'siq atrofida qayta rejalashtiradi. Lekin Tolman
  detour yoki latent o'rganishni aniq modellashtirmaydi **[George2021]**. Davomi: **[Raju2024]**.
- **Banino va b. 2018**: navigatsiya qilayotgan RNN'da panjara hujayralariga o'xshash birliklar paydo bo'lgan va
  agent yorliqlardan foydalangan **[Banino2018]**. **Ogohlantirish**: 11 000+ tarmoqni tekshirgan tadqiqot panjara
  hujayralari faqat qo'lda tanlangan sharoitda paydo bo'lishini ko'rsatdi **[Schaeffer2022]**. Demak, bizning
  neyro-zondlarimiz "panjara hujayrasi paydo bo'ldi" desa, bunga juda ehtiyotkorlik bilan qarash kerak.
- **Replay qaysi tartibda?** Mattar & Daw: ustuvorlik = **gain × need** (bu xotira siyosatni qanchalik yaxshilaydi ×
  bu holatga qanchalik tez-tez qaytiladi) **[Mattar2018]**. RNN rejalashtiruvchisi kalamush replay'iga o'xshash
  natija beradi **[Jensen2024]**.
- **Episodik nazorat**: yaxshi tajribalarni bevosita eslab qolish. Kam ma'lumotda tez ishlaydi **[Blundell2016; Pritzel2017]**.
- **Meta-RL**: rekurrent tarmoq "o'rganishni o'rganadi". Bunga Harlow'ning learning-set tajribasi misol bo'ladi
  **[Wang2016; Wang2018]**. Bu #6 serial reversal uchun muhim.

### 2.5 Katta loyihalar va maktablar

| Loyiha | Asosiy g'oya | Holati (2026) | Manba |
|---|---|---|---|
| **Alberta Plan** (Sutton, Bowling, Pilarski 2022) | Bitta agent, doimiy o'rganish, vaqt bo'yicha bir xillik (temporal uniformity), modelga asoslangan rejalashtirish, 12 qadam | Bizning konstitutsiyaga eng yaqin falsafa | **[Sutton2022]** |
| **OaK** (Options and Knowledge, Sutton) | Agent o'zi maqsad va opsiyalar yaratadi | **Faqat ma'ruza shaklida** (NeurIPS 2025 taklif qilingan ma'ruza). Maqola yo'q | **[TEKSHIRILMAGAN: maqola yo'q]** |
| **Keen Technologies** (Carmack) | Real vaqtda, haqiqiy Atari/robot bilan o'rganish | Sutton 2026 yil iyunda Keen'dan ketgan va Khurram Javed bilan Oak Lab'ni asos solgan | **[TheLogic2026 — koordinator manbasi]** |
| **Thousand Brains / Monty** (Numenta, Hawkins) | Ko'p kortikal ustunlar, har biri o'z "reference frame"ida obyekt modeli quradi. Sensor-motor o'rganish | Ochiq kod GitHub'da (tbp.monty) | **[Hawkins2021; Hawkins2019; Clay2024]** |
| **Virtual rodent** (DeepMind + Harvard) | MuJoCo'dagi kalamush tanasi. Uning tarmog'i haqiqiy kalamush neyron faolligini bashorat qiladi | Nature 2024 | **[Merel2020; Aldarondo2024]** |
| **Embodied Turing test** | AI hayvon hayvondan ajratib bo'lmaydigan darajada harakat qilishi kerak | NeuroAI dasturi | **[Zador2023]** |

---

## 3. 8 benchmark: eng yaqin hisoblash analoglari

| # | Bizning test | Eng yaqin AI benchmark / ish | Oldingi agentlar natijasi |
|---|---|---|---|
| 1 | Omon qolish | Crafter (omon qolish + yutuqlar) | Odam 50,5%, DreamerV2 10,0%, PPO 4,6%, tasodifiy 1,6% **[Hafner2022crafter]**. Tezroq JAX varianti: Craftax **[Matthews2024]** |
| 2 | Fazoviy xotira | Memory Maze (3D labirint, uzoq xotira) | 15×15 da: odam 67,7, oracle 87,7, IMPALA 17,7, Dreamer 5,6 **[Pasukonis2022]**. Morris suv labirinti RNN agentlarda: **[Banino2018]** |
| 3 | Aylanib o'tish | Animal-AI L3 (detour); SR-Dyna grid-world | Animal-AI'da AI 0% **[Voudouris2022]**. SR-Dyna nazariy jihatdan yechadi **[Russek2017]**. Banino yorliq topgan **[Banino2018]** |
| 4 | Latent o'rganish | SR-TD grid-world | Yechiladi **[Russek2017]**. Chuqur RL agentida standart benchmark **[TEKSHIRILMAGAN: topilmadi]** |
| 5 | Obyekt doimiyligi | Animal-AI L8; IntPhys; PLATO | Animal-AI'da AI 0%, bolalar mediani 0,63, AI 0,35 (hamma darajalar bo'yicha) **[Voudouris2022]**. V-JEPA IntPhys'da 98% **[Garrido2025]** |
| 6 | Qaytarish | Harlow / meta-RL | Meta-RL agent learning-set hosil qiladi **[Wang2018]** |
| 7 | Ko'chirish | TEM; Continual World transfer | TEM tuzilmani ko'chiradi **[Whittington2020]**. CW transfer metrikasi **[Wolczyk2021]** |
| 8 | Unutmaslik | Continual World CW20 | Unutish: fine-tune 0,73, EWC 0,02, PackNet 0 **[Wolczyk2021]** |

**Asosiy xulosa:** hayvon testlarida standart chuqur RL juda zaif. Agar Kalamush #3 va #5 da 0 dan yuqori natija
olsa, bu haqiqiy ilmiy natija bo'ladi. Shuning uchun baselinelar (D03 oracle, D04 PPO) albatta kerak.

---

## 4. Eng katta tuzoqlar va ularning yechimlari

| Tuzoq | Nima bo'ladi | Adabiyotdagi yechim | Kalamushda |
|---|---|---|---|
| **Noisy TV** | Qiziquvchan agent bashorat qilib bo'lmaydigan shovqinga tikilib qoladi | Learning progress **[Oudeyer2007]**, ansambl kelishmovchiligi **[Sekar2020]**. Muammo isboti: **[Burda2018large]** | Dunyoga ataylab "TV" qo'yish kerak (tasodifiy rang almashadigan devor). Agent unga yopishib qolmasligini test qilish kerak |
| **Plastiklik yo'qolishi** | Uzoq umrda o'rganish to'xtaydi | Continual backprop, L2, shrink-and-perturb **[Dohare2024]**, LayerNorm + weight decay **[Lyle2024]**, Stream-X **[Elsayed2024stream]** | Observatoriyada **o'lik neyronlar ulushi** va **samarali rang**ni (effective rank) kuzatish |
| **Unutish** | B ni o'rgansa, A ni unutadi | Replay **[Rolnick2019]**, EWC **[Kirkpatrick2017]**, CLS **[McClelland1995]** | §5.4 ga mos keladi |
| **Mukofotni aldash** (reward hacking) | Agent drayvni "aldash" yo'lini topadi | Spec-gaming ro'yxatlari, formal ta'rif **[Skalse2022; Krakovna2020]** | D01 (dunyoda mukofot yo'q) yaxshi. Yana bir xavf: agent o'z kuriozite modelini buzib, sun'iy "progress" yaratishi mumkin |
| **Yorliq / leak** (shortcut learning) | Tarmoq oson, lekin noto'g'ri belgini o'rganadi | **[Geirhos2020]** | D02 (hid), D08 (landmark) to'g'ri. Qo'shimcha xavf: ray-uzunlik naqshlari ham joyni "GPS" kabi oshkor qilishi mumkin |
| **Kollaps** (JEPA) | Latent doimiy qiymatga aylanib qoladi | EMA, VICReg **[Assran2023; Bardes2022]** | Latent dispersiyasini observatoriyada kuzatish |
| **Detachment / derailment** | Agent ilgari topgan qiziqarli joyga qaytolmay qoladi | "Avval qayt, keyin izla" **[Ecoffet2021]** | Episodik xotira bu muammoni yumshatishi mumkin |
| **Birlamchilik moyilligi** | Erta tajriba butun umrga ta'sir qiladi | **[Nikishin2022]** | Faqat qisman reset (continual backprop) |

---

## 5. Ega uchun o'qish yo'li (tartib bilan)

| # | Material | Nima uchun |
|---|---|---|
| 1 | **Sutton & Barto, *Reinforcement Learning: An Introduction*, 2-nashr** (bepul PDF) — 1–6, 9, 13-boblar, keyin 14–15 (psixologiya va neyrofan) | Hamma narsaning tili: qiymat, TD, actor-critic. 14–15-boblar dopamin va hayvon o'rganishini bevosita bog'laydi **[SuttonBarto2018]** |
| 2 | **David Silver, UCL RL kursi** (10 ma'ruza, YouTube) | Kitobni vizual tushuntiradi **[Silver2015]** |
| 3 | **Tolman 1948, "Cognitive maps in rats and men"** | Bizning 3 ta testimiz shu maqoladan kelib chiqqan. Qisqa va o'qish oson **[Tolman1948]** |
| 4 | **Jensen 2023, "An introduction to RL for neuroscience"** | RL ↔ miya ko'prigi: TD, dopamin, meta-RL, replay **[Jensen2023]** |
| 5 | **Behrens va b. 2018, "What is a cognitive map?"** + **Botvinick va b. 2019, "RL, fast and slow"** | Kognitiv xarita nazariyasi + episodik/meta-RL (tez o'rganish) **[Behrens2018; Botvinick2019]** |
| 6 | **Dohare va b. 2024 (Nature)** + **Elsayed va b. 2024 (Stream-X)** | Bizning bosh muammomiz: bitta umrda o'rganishni saqlash **[Dohare2024; Elsayed2024stream]** |
| 7 | **Sutton va b. 2022, Alberta Plan** | Konstitutsiyamizga eng yaqin tadqiqot dasturi **[Sutton2022]** |
| 8 | **LeCun 2022 + DreamerV3** | Ikki xil world model falsafasi: latent bashorat va rekonstruksiya **[LeCun2022; Hafner2025]** |
| 9 | **Hawkins, *A Thousand Brains* (2021)** | Ommabop, ilhom beradi. Reference frame g'oyasi. *Asosiy oqim emas, tanqidiy o'qing* **[Hawkins2021]** |
| 10 | **Buzsáki, *The Brain from Inside Out* (2019)** + **Neuromatch Academy** (bepul kurs) | Miya — harakat orqali gipotezalarni tekshiradigan "tadqiqotchi". Neuromatch — Python bilan amaliy kurs **[Buzsaki2019; Neuromatch]** |

Chuqurroq o'rganish uchun: Berkeley CS285 (Levine, deep RL) **[CS285]**.

---

## 6. Arxitektura uchun tavsiyalar (konstitutsiya §5 ga nisbatan o'zgarishlar)

Har biri `DECISIONS.md` ga **proposed** sifatida kiritilishi kerak. Ularni men kiritmadim: bu hujjat faqat tadqiqot.

**R1 — O'rganish retsepti: Stream-X + plastiklikni saqlash (§5.3, §5.4).** Standart betali Adam ishlatilmasin. Har
qatlamda LayerNorm, sparse init, kuzatuv va mukofotni normallashtirish, ObGD yoki unga teng qadam-cheklov, kichik
weight decay va continual backprop (past foydali neyronlarni sekin qayta ishga tushirish) bo'lsin. Observatoriya
o'lik neyron ulushi va samarali rangni kuzatsin. *Dalil:* **[Dohare2024; Elsayed2024stream; Lyle2024; Sokar2023]**.
*Sababi:* bizning §2.2 "bitta umr" + §2.3 "onlayn" cheklovlarimiz aynan shu tadqiqotlar "ishlamaydi" deb ko'rsatgan
rejimdir.

**R2 — Qiziqish = learning progress + ansambl kelishmovchiligi (§5.1).** Faqat LP ishlatilsa, "hudud" tushunchasini
qo'lda aniqlash kerak bo'ladi. Shuning uchun 3–5 ta kichik prediktordan iborat ansambl kerak. Kelishmovchilik
epistemik signal beradi, uning vaqt bo'yicha kamayishi esa LP bo'ladi. Dunyoga "noisy TV" sinov katagini qo'shish va
uni testlar ro'yxatiga kiritish kerak. *Dalil:* **[Sekar2020; Burda2018large; Oudeyer2007]**.

**R3 — World model yoniga SR (bashorat xaritasi) qo'shish, replay esa rejalashtiruvchi bo'lsin (§5.2–5.4).**
SR-TD #4 latent o'rganishni deyarli bepul beradi. #3 aylanib o'tish uchun esa replay (SR-Dyna) kerak. Demak, "uyqu"
faqat unutishga qarshi vosita emas, u **#3 ni yechadigan mexanizm**. Phase 5 va Phase 6 ni bitta mexanizm sifatida
loyihalash kerak. *Dalil:* **[Russek2017; Stachenfeld2017; Pfeiffer2013; Jensen2024]**.

**R4 — Episodik xotirani tanlash va replay tartibi = gain × need (§5.4).** "Ajablantiradigan, mukofotli, og'riqli"
evristikasi o'rniga (yoki unga qo'shimcha sifatida) Mattar–Daw ustuvorligi ishlatilsin. Ablyatsiya: tasodifiy replay
bilan ustuvor replay'ni solishtirish. *Dalil:* **[Mattar2018; Girardeau2009; Foster2006]**.

**R5 — JEPA kollapsiga qarshi himoya majburiy, dekoder yo'q (§5.2).** EMA maqsad-enkoderi yoki VICReg jarimasi
ishlatilsin. Pikselni rekonstruksiya qilishdan voz kechilsin. Bu #5 obyekt doimiyligi uchun eng kuchli dalilga ega
tanlov. *Dalil:* **[Garrido2025; Bardes2022; Hansen2024]**.

**R6 — Benchmark mezonlarini real kalamushga bog'lash (§6).** #2: "20–24 urinishda barqarorlashadi" +
place learning-set (yangi joyni 1–2 urinishda topish) qo'shimcha test sifatida. #6: 1→3-qaytarishda xatolar ≥ ~40%
kamayishi (Castañé raqamlari taxminiy). #3: sunburst emas, Tolman & Honzik uch yo'lli labirint shakli olinsin, chunki
sunburst yomon takrorlanadi. #5: "kalamushdan yuqori" deb belgilansin va Rat-Level v1 hisobiga kiritilmasin.
*Dalil:* **[Vorhees2006; Whishaw1985; Castane2010; Duvelle2026; Voudouris2022]**.

**R7 — Neyro-zondlar haqidagi da'volarga ehtiyotkorlik.** "Panjara yoki joy hujayrasi paydo bo'ldi" degan har bir da'vo
Skeptik tomonidan tekshirilishi va tasodifiy tarmoq bilan solishtirilishi kerak. *Dalil:* **[Schaeffer2022]**.

**R8 (ixtiyoriy) — Ko'p vaqt ufqli critic.** Bir nechta γ qiymatiga ega critic boshlari ishlatilsin. Bu biologik
jihatdan asoslangan va o'rganishga yordam berishi mumkin. *Dalil:* **[Masset2025]**. Arzon, lekin isbot talab qiladi.

**Hisob kuchi haqida eslatma:** DreamerV3, TD-MPC2 va V-JEPA 2 o'n millionlab–yuz millionlab parametr va GPU bilan
ishlaydi **[Hansen2024; Assran2025]**. D11 (~10⁶ parametr, faqat CPU) shartida biz ularning **g'oyalarini** olamiz,
o'lchamini emas. Stream-X va Continual backprop esa kichik tarmoqlarda ko'rsatilgan.
