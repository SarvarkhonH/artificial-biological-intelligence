# Asbob-bilim (v3): shu g'oya bo'yicha qidirishdan oldin

**Sana:** 2026-11-30. 2-g'oya ("Nega?") yangi prinsip emas: QuickSpec va Griffiths ishlari juda yaqin. Bu **boshqa mexanizm**: v2 turli manbalardagi o'xshashlikni izlardi, v3 esa hozircha bir xil ko'ringan narsalarni **ajratadi va buning uchun o'zi bilgan narsalardan yangi o'lchov yasaydi**. Uni yozishdan oldin v1 va v2 uchun topilgan ishlarni ko'rgan edim. **Yangiligi tekshirilmagan.** Kod va run yo'q. Bu matn keyin o'zgartirilmaydi.

## Prinsip
> **Har bir o'rganilgan narsa keyingi narsalarni o'lchaydigan asbobga aylanadi. Tizimni harakatga keltiradigan narsa – hozirgi asboblari ajrata olmaydigan narsalar ("egizaklar").**

Oddiy tizimda bilim javob sifatida saqlanadi. Bu yerda u **yangi savol berish vositasi** ham bo'ladi.

## Nega asboblar o'sishi kerak? Qo'lda topilgan devor
Tizim grafda faqat nuqta va chiziq sonini ko'radi. Uning ikkita amali bor: **to'ldiruvchi graf** va **chiziqli graf**.

- **S** – yulduz K1,3: 4 nuqta va 3 chiziq.
- **U** – uchburchak va alohida nuqta, K3∪K1: 4 nuqta va 3 chiziq.

Ular birinchi qarashda bir xil. Amallar ham yordam bermaydi:
- S ning to'ldiruvchisi U, U ning to'ldiruvchisi S. Son yana bir xil.
- Ikkalasining chiziqli grafi K3. Keyingi barcha natijalar ham bir xil.

**Demak, bu amallarni istalgan tartibda va istalgancha ishlatsa ham, tizim S va U ni ajrata olmaydi.** Bu kuchliroq o'rganish bilan hal bo'lmaydi: kerakli farq unga ko'rinmaydi. Bu ma'lum bisimulation fikrining oddiy misoli, yangi teorema emas.

## Yechim: egizakning o'zidan asbob yasash
Tizimga umumiy solishtirish amali beramiz: `hom(F, G)`. U F nuqtalarini G ga necha xil joylash mumkinligini sanaydi. F dagi har bir chiziq G dagi chiziqqa tushishi kerak, turli nuqtalar esa bitta joyga tushishi mumkin. **F – asbob, G – o'lchanadigan narsa.**

- F = K3: `hom(K3, S) = 0`, `hom(K3, U) = 6`. **Ajratdi.**
- F = K1,2: daraja kvadratlari yig'indisi S da 9+1+1+1 = **12**, U da 4+4+4+0 = **12**. Ajratmadi.
- F = K1,3: daraja kublari yig'indisi S da 27+1+1+1 = **30**, U da 8+8+8+0 = **24**. Ajratdi.

Uchburchak asbobini tashqaridan berish shart emas. U ning alohida nuqtasini uchburchakning bir nuqtasi bilan **birlashtirsak**, K3 chiqadi. K1,3 esa S ning o'zi.

### Egizak kaliti (qo'lda isbot)
A va B – oddiy, chekli, izomorf bo'lmagan graflar. Nuqta va chiziq sonlari teng. Unda A ning o'zi yoki nuqtalarini birlashtirib olingan, ilmoqsiz kamida bitta graf F uchun `hom(F, A) ≠ hom(F, B)`.

**Isbot:**
1. `inj(A, X)` – A ning X ga turli nuqtalarni turli joylarga qo'yadigan joylashlari soni. A o'ziga joylashadi, shuning uchun `inj(A, A) ≥ 1`.
2. A dan B ga bunday joylash bo'lsa, nuqta va chiziq sonlari tengligi sababli u izomorfizm bo'lardi. A va B izomorf emas, demak `inj(A, B) = 0`.
3. Birlashtirishlar bo'yicha Möbius formulasiga ko'ra, `inj(A, X)` – A ning birlashtirilgan shakllari uchun `hom(F, X)` larning X ga bog'liq bo'lmagan koeffitsiyentli yig'indisi. Ilmoqli shakllar oddiy X uchun 0 beradi.
4. Barcha F uchun `hom(F, A) = hom(F, B)` bo'lsa, 1 va 2-qadam natijalari ham teng bo'lardi. Bu mumkin emas. ∎

**Ma'nosi:** ikki narsani ajratadigan kalit **ularning birining o'zidan** yasalishi mumkin. Uni barcha mumkin bo'lgan asboblar orasidan izlash shart emas. Bu Lovász (1967) teoremasi va isbotiga juda yaqin (xotiradan), **yangi teorema deb da'vo qilmayman**. U faqat shu graf muhiti uchun isbotlandi.

## Qanday ishlaydi?
1. **Bilim:** tizim narsalarni, asboblarni va barcha o'lchov natijalarini saqlaydi.
2. **Ish sababi:** hozirgi asboblar bilan bir xil ko'ringan narsalar bitta guruhga tushadi. Birdan ko'p narsasi bor har bir guruh **ochiq savol**.
3. **Asbob yasash:** tizim guruhdagi bir narsani oladi va qismlarini birlashtirib, kichikroq asboblar yasaydi. Arzonlarini birinchi sinaydi.
4. **Umumiylik sinovi:** asbob shu juftlikni ajratgani yetarli emas. Tizim u **yasashda ishlatilmagan narsalarni** ham ajrata oladimi, tekshiradi. Faqat bitta narsani taniydigan asbob yodlab olish bo'lishi mumkin.
5. **Saqlash:** yangi farqlar soni hisoblash va xotira narxiga arzisa, asbob saqlanadi.
6. **Qonun topish:** yangi asbob natijasini eski asboblar aniq bashorat qilsa, bu qonun nomzodi bo'ladi. Tizim qarshi misol izlaydi. Qonun topilsa, ortiqcha o'lchovlar kamayadi.
7. **Dunyoni kengaytirish:** egizak qolmasa, tizim bilgan narsalarini birlashtirib yoki o'zgartirib, yangi narsalar yasaydi. Yangi farq ham, foydali qonun ham chiqmasa yoki xarajat chegarasiga yetsa, **to'xtaydi**.

**Shovqinli muhitda:** farq takroriy o'lchovda ham saqlanishi kerak. Graf misolida bunday shovqin yo'q.

## Talablarga mosligi
- **O'zi harakat qiladi:** ishni tashqi vazifa emas, ajratilmagan narsalar boshlaydi.
- **Bilimga boy:** har bir yangi narsa ham bilim, ham mumkin bo'lgan asbob. Lekin hamma asbobni saqlash foydali emas.
- **Omon qolish ehtiyoji yo'q:** tizim o'zini emas, narsalar orasidagi farqlarni o'rganadi. Bu umumiy xavfsizlik isboti emas.
- **Odam nimani beradi?** Boshlang'ich narsalar, solishtirish amali, birlashtirish amali va xarajat qoidasi. **Tizim nimani topadi?** Foydali asboblar, farqlar va ular orasidagi qonunlar. Demak, u butunlay noldan boshlamaydi.
- **Yo'l:** yangi tushuncha yaratilgani uchun bu **B yo'li** va 3-muammo bilan qisman kesishadi.

## Farqli bashorat
1. Asboblari o'zgarmaydigan tizim S/U devoridan **hech qachon** o'ta olmaydi. Asbob-bilim esa o'tadi.
2. Yasalgan asboblar yangi narsalarda ham foydali bo'lsa, keyin berilgan savollarda tizim kam o'lchov bilan yaxshi natija olishi kerak.
3. Asboblar egizakdan emas, **tasodifiy graflardan** yoki **kichikdan kattaga tartibda** yasalsa, teng xarajatdagi natija yomonlashishi kerak. Yomonlashmasa, asosiy g'oyaning foydasi ko'rsatilmaydi.

## Asosiy xavflar
1. **Eskilik:** Lovász, homomorfizm sonlariga asoslangan graf usullari, Yoneda g'oyasi, dissimilarity representation, landmark usullari, L*, bisimulation, PSR va test cover juda yaqin bo'lishi mumkin. Ularni xotiradan bilaman, hali tekshirmadim.
2. **Juda ko'p shakl:** birlashtirishlar soni Bell sonlari kabi tez o'sadi. 4 nuqta uchun 15 ta, 7 nuqta uchun 877 ta, 10 nuqta uchun 115 975 ta. Bu ilmoqli va takrorlangan shakllarni ham o'z ichiga oladi. Homomorfizmlarni sanash ham qimmat bo'lishi mumkin.
3. **Yodlash:** egizak kaliti har doim bor, lekin u umumiy tushuncha bo'lmasligi mumkin.
4. **Faqat graflar:** isbot boshqa muhitlarga avtomatik o'tmaydi.
5. **Maqsad farazi:** tizim narsalarni ajratish keyin foydali bo'ladi deb hisoblaydi. Keyingi savollarga bu farqlar kerak bo'lmasa, ustunlik yo'qolishi kerak. X/Y muammosi **hal bo'lmagan**.
6. **Kuchli raqib:** bir xil asboblarga ega bo'lgan eng yaxshi test tanlovchi ham shu tanlovni qilishi mumkin. Ustunlik bo'lsa, u **asboblarni egizakdan yasashdan** kelishi kerak.

## Rad etish
- Egizaklardan asbob yasab, ularni keyingi kashfiyotda ishlatadigan mexanizm oldin bo'lsa, **yangi prinsip demayman**.
- Teng hisoblash xarajatida kichikdan kattaga terish yoki tasodifiy asboblar shunday yoki yaxshiroq ishlasa, **ustunlik rad etiladi**.
- Asboblar yangi narsalarda ishlamasa, bu yodlash deb yoziladi.
- Natija noaniq bo'lsa, u "rad etildi" emas, **"xulosa yo'q"** deb yoziladi.
