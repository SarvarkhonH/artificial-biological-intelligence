# "Nega?" mashinasi (v2): shu g'oya bo'yicha qidirishdan oldin

**Sana:** 2026-11-30. 1-g'oya (Tayanch) **yangi prinsip emas**: yaqin ishlar topildi. Bu uning yangi varianti emas, **boshqa mexanizm**. Uni yozishdan oldin CKP, KGEval, PowerPlay, Herrmann va boshqalar, Minimo va Fermat ishlarining bir qismini ko'rgan edim. Minimo mualliflari o'sib boradigan bilimni hali hal qilinmagan vazifa deb ko'rsatgan, bu fikrlashimga ta'sir qilgan. **Yangiligi tekshirilmagan.** Kod va run yo'q. Bu matn keyin o'zgartirilmaydi.

## Prinsip
> **Tizimni xato, mukofot yoki omon qolish emas, tushuntirilmagan moslik harakatga keltiradi.** Hozirgi bilimga ko'ra mustaqil ikki manba tasodifga o'xshamaydigan darajada mos kelsa, tizim "nega?" deb so'raydi.

**Manba** – tizim yangi natija oladigan narsa, masalan, hisoblash dasturi, o'lchov yoki tajriba. **Moslik** – ikki manba natijalarining tengligi. Boshqa bog'lanishlar, masalan, biri ikkinchisining teskarisi bo'lishi ham mumkin, lekin ularning ro'yxati oldindan belgilanadi.

## Qanday ishlaydi?
1. **Boy bilim:** manbalar, ularning natijalari va ma'lum qoidalar saqlanadi.
2. **Iz:** har bir manba bir xil savollarda sinaladi. Natijalar qisqa **iz**ga aylanadi. Mos izlar har bir juftlikni alohida tekshirmasdan, hash jadvali orqali topiladi.
3. **Ajablanish bali:**
   `B = -log2 P(shu moslik | hozirgi bilim) - log2(tekshirilgan juftlik va bog'lanishlar soni)`
   Hozirgi bilim moslikni tushuntirsa, P taxminan 1 bo'ladi va B musbat bo'lmaydi. Ikkinchi qism ko'p juftlik ko'rilganda tasodifiy mosliklarni kamaytiradi. P noto'g'ri hisoblansa, B ham noto'g'ri chiqadi.
4. **Rad etishga urinish:** tizim moslikni buzishi mumkin bo'lgan **yangi** savolni topadi. Moslik buzilsa, shu savol farazni rad etadi. Saqlansa, B ortadi, lekin **bu isbot emas**.
5. **"Nega?":** avval ma'lum qoidalardan sabab izlanadi. Topilmasa, tizim bir nechta moslikni tushuntiradigan **eng qisqa yangi qoida yoki tushunchani** sinaydi. U tajribadan oldin **yangi moslikni** bashorat qilishi kerak.
6. **O'sish:** tasdiqlangan tushuncha yangi manbaga aylanishi mumkin. Uning izi yana yangi mosliklarga yo'l ochadi.
7. **Qaror:** tizim qolgan ajablanish va mumkin bo'lgan bilimni **narxi** bilan solishtiradi. Foyda qolmasa, to'xtaydi. "Mumkin bo'lgan bilim"ning aniq bahosi hali yo'q.

**A va B yo'llari:** qoidalar va savol tili o'zgarmasa, bu A yo'li. Yangi tushuncha yaratilsa, bu B yo'li va 3-muammoning bir qismi.

## Nega bu talablarga mos?
- **O'zi harakat qiladi:** odam vazifa bermasa ham, tushuntirilmagan moslik unga ish topadi. Birinchi manbalar va qoidalarni odam beradi.
- **Bilimga boy:** n ta manbada taxminan n²/2 juftlik bor. Yangi bilim **yangi savollar** yaratishi mumkin, lekin har bir juftlik foydali emas.
- **Omon qolish ehtiyoji yo'q:** harakat sababi bilimda, tizimning o'z hayotida emas.
- **Shovqin:** tasodifiy shovqin takroriy moslikni kamdan-kam beradi. Tuzatish uni yanada kamaytiradi, lekin bog'liq yoki noto'g'ri modellashtirilgan shovqin baribir aldashi mumkin.

## Qo'lda hisob: katta bilimda ham arzonmi?
n ta mustaqil manbaning har biri m ta savolga 0 yoki 1 javob beradi. Javoblar tasodifiy va shovqinsiz. Tasodifan to'liq mos keladigan juftliklarning kutilgan soni:

`E = [n(n-1)/2] / 2^m`

`E ≤ δ` bo'lishi uchun `m ≥ log2[n(n-1) / (2δ)]` yetarli. n = 1 000 000 va δ = 0.01 bo'lsa, n(n-1)/2 ≈ 5 × 10¹¹, shuning uchun **m = 46**. Unda E ≈ 5 × 10¹¹ / 7.04 × 10¹³ ≈ **0.0071**.

Har bir manbaga 46 ta savol kerak, jami **46 million savol**. Juftliklarni birma-bir ko'rish esa taxminan **500 milliard taqqoslash** bo'lardi. Iz usuli to'liq teng juftliklarni jadvaldan topadi. Bu odatiy hash va ehtimollik hisobi, yangi natija emas. Shovqin, o'xshash manbalar va boshqa bog'lanishlarda bu raqam o'zgaradi. Raqib ham shu usuldan foydalanishi mumkin.

## Farqli bashorat: egizak qulflar
Har biri alohida oldindan aytib bo'lmaydigan ikkita qutini olaylik. Ular ayni bir savolga **doim bir xil javob** beradi, lekin tizim buni hali bilmaydi.

- **Har qutini alohida o'rganadigan curiosity tizimi** rivojlanmaydi va zerikishi mumkin.
- **"Nega?" mashinasi** izlarning mosligini topadi va umumiy sababni izlaydi.

Bir qutining javobidan ikkinchisini taxmin qiladigan model ham buni topishi mumkin. Kuchli Bayes tizimi mumkin bo'lgan bog'lanishlarni hisobga olsa, u ham topadi. Demak, faqat izolyatsiyada ishlaydigan curiosity'ni yutish yetarli emas. Ustunlik **juftliklarni arzon izlash va to'g'ri keyingi savolni tanlashdan** kelishi kerak.

Moslik ko'p, lekin ular mavjud qoidadan kelib chiqsa, tizim ularga vaqt sarflamasligi kerak. **"Moslik bor" va "tushuntirilmagan moslik bor"** ni ajratish asosiy nazorat bo'ladi.

## Asosiy xavflar
1. **Eskilik:** theory exploration (QuickSpec, Hipster), Ramanujan Machine, tasodiflar nazariyasi, CorEx, compression progress va sababiy kashfiyot juda yaqin bo'lishi mumkin. Barlow'ning "suspicious coincidences" g'oyasini ham xotiradan bilaman.
2. **P ni hisoblash qiyin:** haqiqiy manbalar mustaqil emas. Umumiy ma'lumot, bitta xato yoki bir xil kod soxta moslik beradi.
3. **Ahamiyatsiz tengliklar:** tizim qoidalardan oson chiqadigan mosliklarda qolib ketishi mumkin.
4. **Noto'g'ri sabab:** moslik sabab degani emas. Uchinchi umumiy sabab ham bo'lishi mumkin.
5. **Foydasiz bilim:** tushuntirilgan moslik keyingi maqsadlarga yordam bermasligi mumkin.

## Rad etish
- Aynan shu mexanizm va bashorat mavjud bo'lsa, **yangi prinsip demayman**.
- Juftliklarni topadigan, xuddi shu iz usulidan foydalanadigan kuchli raqib teng xarajatda shu savollarni tanlasa va shuncha yangi bilim topsa, **ustunlik da'vosi to'xtaydi**.
- "Tushuntirilmagan" qismi olib tashlanganda natija yomonlashmasa, u mexanizmning foydasi ko'rsatilmagan bo'ladi.
- Yangi tushuncha yangi moslikni tajribadan **oldin** bashorat qila olmasa, u kashfiyot deb hisoblanmaydi.
