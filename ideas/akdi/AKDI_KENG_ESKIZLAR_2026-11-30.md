# Qidiruv hisobotlari kelmasdan oldingi eskizlar

Bu eskizlar yordamchi hisobotlari ko'rilmasdan yozildi. Ikkalasi ham qo'lda tekshiruvdan o'tmadi, shuning uchun ular **g'oya sifatida qulflanmadi va 3 ta g'oya hisobiga kirmaydi**. Ularning tuzatilgan varianti yozilmaydi. Yangiligi da'vo qilinmaydi.

## E1. Faqat keyin o'rganib bo'lmaydigan narsani hozir o'rgan
**Qayerdan chiqdi:** oldingi hisobotda o'rganish narxi qo'shilganda, sodda holatda kutish yutqazmasdi.

Hozirgi o'rganish narxi `a`, keyingisi `b`, kerak bo'lish ehtimoli `P`. Kerak bo'lganda bilim bo'lmasa, zarar `v`. Farazlar: kechikish zararsiz, saqlash tekin, bo'sh vaqtdagi hisob ham pullik, bilim boshqa ishlarni arzonlashtirmaydi.
- Hozir o'rganish narxi: `a`.
- Kutishning kutilgan narxi: `P × min(b, v)`.

**Foydali qism:** `b ≤ a` bo'lsa, `P × min(b, v) ≤ b ≤ a`. Demak, **har qanday `P` va `v` da kutish yomonroq emas**. Bunday narsani e'tiborsiz qoldirish uchun prior kerak emas. Bu sodda dominantlik hisobi, yangi teorema emas. `a` va `b` ni bilish yoki baholash kerak, bu narx esa hisobga kirmagan.

**Nega o'tmaydi:** `b > a` bo'lgan narsalar orasida tanlash uchun yana `P` va `v` kerak. Ularsiz tizim **takrorlanmas shovqinni** yig'adi: u keyin tiklanmaydi, ya'ni `b` cheksiz. Bu **5-to'siq**.

## E2. Faqat kutib olib bo'lmaydigan bashoratli ma'lumotni ol
Shovqinni chiqarib tashlash uchun tajriba natijasi `Z` kelajak `F` ni bashorat qilishi kerak. Kutganda tekin keladigan kuzatuv `O` ayiriladi:

> `I(Z; F | O)`

**Misol:** A tajribasi 5 bit beradi, lekin ertaga shu 5 bit tekin keladi. B tajribasi 2 bit beradi va uni faqat bugun qilish mumkin. Ular bir-biriga bog'liq emas, narxlari teng. Faqat bugungi ma'lumot foydasini ko'radigan usul A ni (5 > 2), E2 esa B ni tanlaydi (0 < 2).

**Nega o'tmaydi:** uzoqroq rejalaydigan raqib jami ma'lumotni hisoblaydi. Zanjir qoidasiga ko'ra:

> `I(Z, O; F) = I(O; F) + I(Z; F | O)`

`O` tanlovga bog'liq bo'lmasa, `I(O; F)` barcha variantlarda bir xil. Shuning uchun narx ham bir xil hisoblansa, raqib **doim ayni tanlovni qiladi**. Misolda jami A uchun 5, B uchun 7 bit, u ham B ni oladi. Bu **6-to'siq**. Bundan tashqari, `F` ning qaysi qismi muhimligi va uning modeli baribir kerak.

## Saboq
1. Tiklash narxi **nimani hozircha qoldirishni** ayrim shartlarda priorsiz aniqlaydi. U qolganlardan birini tanlab bermaydi.
2. Keyingi g'oya uzoqroq rejalaydigan raqib bilan **birinchi bo'lib** solishtiriladi.
