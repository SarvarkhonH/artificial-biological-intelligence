# AKDI g'oyalari v1: internetdan qidirishdan oldin

**Sana:** 2026-11-30. Bu g'oyalar shu bosqichdagi internet qidiruvidan **oldin** yozildi. Men undan oldin kengash hisobotlarini va oldingi adabiyotni ko'rganman, shuning uchun ular butunlay mustaqil emas. **Yangiligi tekshirilmagan.** Kod va run yo'q. Bu matn keyin o'zgartirilmaydi.

## Talablar
1. Tizim **o'zi** harakat boshlaydi va qaror qiladi. Har safar odam vazifa bermaydi.
2. U **bilimga boy** va o'zi o'rganadi.
3. O'zini saqlash ehtiyoji va insonga o'xshash majburiyati yo'q.
4. LLM yoki tayyor o'qitilgan modelga tayanmaydi.

**Asosiy savol:** omon qolish ehtiyoji ham, tashqi vazifa ham bo'lmasa, tizimni nima harakatga keltiradi va u nimani o'rganishni qanday tanlaydi?

## 1-g'oya: Tayanch (hozir eng kuchli nomzod)
> **Bilimning o'zi ish tug'diradi.** Tizim har bir da'voga qancha boshqa bilim tayanganini biladi. Ko'p narsa tayangan, lekin yetarli tekshirilmagan da'vo uni harakatga keltiradi.

1. **Yozuv:** har bir da'voning dalili, xato ehtimoli `p` va unga tayangan xulosalari saqlanadi.
2. **Yuk:** da'vo xato bo'lsa, unga tayangan xulosalarning qanchasi buzilishi hisoblanadi. Xulosaning boshqa mustaqil dalili bo'lsa, yuk kamayadi.
3. **Qurish:** tizim eski da'volardan yangi xulosa chiqaradi. Yangi bilim eski da'volarning yukini **oshiradi**.
4. **Tekshirish:** `p × yuk > tekshirish narxi` bo'lsa, tizim tajriba o'tkazishni ko'rib chiqadi. Bir nechta nomzod bo'lsa, (`p × yuk - narx`) eng kattasini tanlaydi. Bu tajriba xatoni aniq topadi degan soddalashtirish.
5. **Tuzatish:** da'vo xato chiqsa, faqat unga tayangan bilim qayta ko'riladi. Boshqa dalili bor xulosalar o'chmaydi. Qarama-qarshiliklar yangi savol bo'ladi.
6. **Tanlov:** tizim yangi bilim qurish foydasini tekshirish foydasi bilan solishtiradi. Ikkalasi ham xarajatni qoplamasa, **to'xtaydi**.

**Omon qolishdan farqi:** tizim o'zini emas, **bilimining ishonchliligini** nazorat qiladi. Tizimning o'chirilishiga qarshilik qilishi uchun bu qoidada sabab yo'q. Lekin bu umumiy xavfsizlik isboti emas.

**Farqli bashorat:** bitta da'vo juda noaniq, lekin unga hech narsa tayanmaydi. Boshqasi ancha ishonchli, lekin unga 1 000 ta xulosa tayanadi. Faqat noaniqlikka qaraydigan tizim birinchisini tanlaydi. Tayanch esa `p × yuk` kattaroq bo'lsa, ikkinchisini tanlaydi.

**Qo'lda hisoblanadigan taxmin:** tizim tekshirmasdan ketma-ket bilim qursa, xato ham ko'payadi. Zanjir va daraxt uchun tekshirish oralig'i **har xil qonun** bilan o'zgarishi kerak. Formulasi hali chiqarilmagan.

**Yashirin faraz:** hozir ko'p bilim tayangan narsa keyin ham kerak bo'ladi. Noto'g'ri bo'lsa, ustunlik yo'qolishi kerak.

**Asosiy xavf:** bu axborot qiymati, truth maintenance system (ATMS), diagnostika yoki bilim bazasini tekshirish usullarining boshqa nomi bo'lishi mumkin. To'liq hisoblaydigan Bayes rejalashtiruvchisini yutib bo'lmaydi. Ustunlik bo'lsa, faqat **hisoblash cheklanganida** bo'lishi mumkin.

## 2-g'oya: Savollar bozori
> **Bilimning qiymati tizimning o'z ochiq savollariga yordamidan kelib chiqadi.**

1. Tizim ochiq savollar daftarini yuritadi.
2. Savol qiymati u yopishi mumkin bo'lgan boshqa savollardan kelib chiqadi.
3. Har bir savol cheklangan resurs uchun "narx" taklif qiladi.
4. Tizim eng foydali tajribani tanlaydi va natijani barcha tegishli savollarga beradi.
5. Savol o'zi va'da qilgan foydani bermasa, keyingi taklifi kamayadi.

**Farqli bashorat:** tizim alohida, qiziq savoldan ko'ra boshqa savollarga yo'l ochadigan oddiy savolni tanlaydi.

**Asosiy xavf:** tizim o'ziga oson savollar to'plab, aylana qiymat yaratishi mumkin. Savol o'z foydasini o'zi baholamasligi kerak, uni haqiqiy tajriba tekshiradi. Bozor usullari va curiosity'ga juda yaqin bo'lishi mumkin.

## 3-g'oya: O'zini imtihon qiluvchi bilim
> **Tizim bilimining bir qismini vaqtincha yashiradi va qolganidan tiklab ko'radi.**

1. Tasodifiy va muhim bilim qismlari vaqtincha yashiriladi. Ulardan chiqqan xulosalar va nusxalar ham yashiriladi, aks holda javob sizib chiqadi.
2. Tizim ularni qolgan bilimdan tiklaydi.
3. To'g'ri tiklansa, u boshqa dalillarga bog'langan bo'lishi mumkin.
4. Tiklanmasa, bu bog'lanmagan yangi fakt, yetishmayotgan qoida yoki imkonsiz savol bo'lishi mumkin.
5. Qolgan dalillar yashirilgan yozuvga zid bo'lsa, qaysi biri xato ekanini **haqiqiy tajriba** tekshiradi. Yashirilgan yozuv doim to'g'ri deb olinmaydi.

**Farqli bashorat:** noaniqligi bir xil ikki yozuvdan tizim boshqa dalillarga zid chiqqanini birinchi tekshiradi.

**Asosiy xavf:** ma'lumotni yashirib tiklash keng tarqalgan usul, bilim bazasidagi xatolarni topishga ham yaqin. Asosiy ma'lumotda bo'lmagan narsani uning o'zi kashf etmaydi.

## Bilimga boy bo'lish uchun muhit
Tizim tez, arzon va tekshiriladigan tajribalar qiladigan muhit kerak. Birinchi nomzod – **hisoblab tekshirish mumkin bo'lgan matematika**: sonlar ketma-ketliklari, kichik graflar yoki chekli algebra. Afzalligi: kompyuterdagi hisob tajriba bo'la oladi. Lekin ko'p misolning to'g'ri chiqishi umumiy teorema isboti emas. Qarshi misol esa, to'g'ri tekshirilsa, umumiy da'voni rad etadi.

Keyinroq ochiq bilim bazalari qo'shilishi mumkin, lekin ma'lumot yuklash, litsenziya va sifatini tekshirish uchun alohida qaror kerak. **Bazadagi ko'p fakt intellekt emas.** Boy bilim tizim tanlagan savol va tajribalarni yaxshilashi kerak.

**Yaqin bo'lishi mumkin (xotiradan):** AM/EURISKO, NELL, Graffiti, theory exploration, PowerPlay, Minimo, Robot Scientist, ATMS, KGEval. Ularni g'oyalarimni rad etish uchun tekshiraman.

## Qachon boshqa g'oyaga o'tamiz?
- Asosiy mexanizm va farqli bashorat oldingi ishda bo'lsa, bu g'oyani **yangi prinsip deb aytmayman**.
- Oddiy kuchli raqib teng xarajatda shu tanlovni qilsa, mexanizm ustunligi haqidagi da'voni olib tashlayman.
- Qutqaruvchi variantlar qilmayman. Keyin **boshqa mexanizmga** o'taman.
- Hech biri qolmasa, buni ochiq yozaman. Ma'lum usullardan foydali tizim qurish mumkin bo'lsa, buni yangilikdan **alohida** aytaman.
