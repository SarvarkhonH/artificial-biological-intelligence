# Tizim nimani o'rganishni qanday tanlaydi? Qog'ozdagi izlanish natijasi

**Sana:** 2026-11-30. **Ruxsat:** "Ha, izla": ko'pi bilan 3 soat, $0, kod yo'q. Ish 14:43:24 da boshlandi, oxirgi manba 14:50:08 da o'qib bo'lindi. Ajratilgan vaqtning oz qismi ishlatildi. To'xtash sababi vaqt emas, quyida.

## Xulosa
**Yangi prinsip topilmadi va kod taklif qilinmaydi.** Ikkala g'oya ham qidiruvdan oldin yozilgan o'z qoidasi bo'yicha to'xtadi.

| G'oya | Nega to'xtadi |
|---|---|
| **v4 Til farqi:** menga qimmat, boshqa tillarda sodda narsani o'rgan | Shu til aralashmasini ishlatadigan raqib **ta'rifan ayni qarorni** qiladi. Bu yangi qoida emas, boshqa boshlang'ich taxmin |
| **v5 Qarz:** yo'qligi uchun to'langan narx o'rganish narxiga yetganda o'rgan | Chegara qoidasi ma'lum. Bruno–Chaudhuri (2007) buni baza indekslari uchun qilgan |

3-bo'limdagi qo'lda hisob: tanlov **kelajak haqidagi taxminga ham, hisobga olingan narx va resursga ham bog'liq**. O'rganish narxi qo'shilsa, oldindan o'rganish sodda holatda umuman foyda bermaydi.

## 1. v4 tekshiruvi
Aralashma: `P(x) = Σ w_i 2^(−K_i(x))`. v4 bahosi: `P(x) × 2^(K_men(x))`. Asosiy raqib bahosi ham **aynan shu**. Shu sababli ular orasida farqli misol tuzib bo'lmaydi.

| Raqib | Natija |
|---|---|
| Alien Coding | Maqsadlar unga berilgan, u nimani o'rganishni tanlamaydi |
| Eng soddasini tanlash | Farq bor: u x ni, v4 y ni oladi (v4 fayli, 3-bo'lim) |
| PowerPlay va kutubxona o'rganish | Alohida misol bilan solishtirilmadi. Hukm bunga bog'liq emas |
| **Ayni aralashmali P × narx** | **Har doim bir xil qaror. v4 to'xtaydi** |

- **Müller** kompyuterlarning bir-birini taqlid qilishidan tabiiy aralashma izlagan. Barcha universal kompyuterlar to'plami uchun bunday barqaror taqsimot **yo'q**, ayrim cheklangan to'plamlar uchun bor. Uning fikricha, natijalarni qayta nomlash erkinligi tufayli mashinaga bog'liqlikni to'liq yo'qotib bo'lmaydi. Bu umumiyroq xulosa – uning talqini.
- **Leike–Hutter:** AIXI uchun tanlangan universal mashina xulqni keskin o'zgartirishi mumkin. Ularning 1-lemmasi ham aralashma yana aralashma bo'lishini ko'rsatadi. Bu AIXI haqidagi natija, v4 haqida alohida teorema emas.

## 2. v5 tekshiruvi
### Baza indekslari
Bruno–Chaudhuri usuli indeks yo'qligi uchun boy berilgan foydani yig'adi (`Δ − Δmin`). U yaratish narxiga (`B`) yetsa, indeks yaratiladi. Tejash manfiy bo'lmasa, `Δmin = 0` va shart `D ≥ p` ga aylanadi. Bu v5 sharti, faqat "indeks" o'rnida "tushuncha". Farqlar:
- v5 chegaraga yetkazgan ishdan **oldin** o'rganadi, ularniki **keyin** yaratadi.
- Ularning usuli indeksni o'chiradi ham. Bitta indeks uchun 3 baravarlik kafolat aytiladi, ko'p indeks uchun bu kafolat **yo'q**.

Online Specialization ishi keltirgan klassik ski rental qoidasi ham jami tejash narxga yetguncha kutadi.

**Tuzatish:** chatda "faqat qaror vaqti bir ishga farq qiladi" degan edim. Bu juda keng gap. U faqat bitta nomzod bo'lsa, tejash manfiy bo'lmasa, o'chirish, xotira cheklovi va nomzodlar orasida bog'liqlik bo'lmasa to'g'ri. Bruno–Chaudhuri usuli bu holatlarni ham ko'radi. Uning 3 baravarlik yuqori chegarasini mustaqil tekshirmadim.

### Online MDL
MDL tejalgan bit tushuncha uzunligidan oshganda uni qo'shadi. Narxlar bitda, nomzod va qaror vaqti bir xil, tenglik holati ham bir xil hal qilinsa, bu **ayni qoida**.

**Misol:** o'rganish narxi 10 bit, har bir ish 4 bit tejaydi. Qarz 4 → 8 → 12. Uchinchi ish hisobga olinganda ikkalasi ham tushunchani o'rganadi.

### Ko'p tushuncha bo'lsa
Online Specialization ishida usullar umumiydan maxsusga qarab zanjir hosil qiladi va maxsusrog'ini yaratish arzonroq emas. Shu modelda:
- Har qadamda o'tgan ishlar uchun eng yaxshi yechimga ergashadigan sodda usul maxsus misolda eng yaxshi narxdan kamida `(n−1)/2` baravar qimmat bo'lishi mumkin.
- Teorema matniga ko'ra, shu modeldagi har qanday online usul uchun quyi chegara kamida `(log n)/4`. Ularning usuli uchun yuqori chegara `1 + 13 log n`.

Bu v5 ning o'zi haqidagi isbot emas. Lekin bitta tushuncha uchun 2 baravarlik kafolatni tushunchalar zanjiriga shunchaki ko'chirib bo'lmasligini ko'rsatadi.

**v5 ishni boshlamaydi ham:** qarz faqat bajarilayotgan ishdan yig'iladi. U AKDI 1-muammosini baribir yechmasdi. Facility location va set cover ishlari o'qilmadi, chunki 1- va 2-raqibning o'zi hukm uchun yetarli edi.

## 3. Tanlov taxmin va narxga bog'liq
v4 hisobi dasturning **ishlash vaqtini** tashlab ketgan edi. Uni qo'shamiz. Bu v4 ni qutqarish emas, farazlarni tekshirish.

**Farazlar:** har bir narsani asosan bitta dastur hosil qiladi (uzunligi `l` bit, ishlash vaqti `t`). Uni keyin topish narxi taxminan `2^l × t` (Levin qidiruvi). Saqlash va tekshirish narxi hamda o'zgarmas ko'paytuvchilar hisobga olinmaydi. Taxmin bergan qiymat narsaning **kerak bo'lish ehtimoli** deb olinadi. Bu alohida faraz: aslida bu taxminlar satr boshlanishlari uchun berilgan.

### Yalpi foyda (hozir o'rganish narxisiz)
**Yalpi foyda ≈ kerak bo'lish ehtimoli × keyin qidirish narxi.** Bu to'liq qaror qoidasi emas.

| Kerak bo'lish haqidagi taxmin | Ehtimol | Yalpi foyda | Faqat yalpi foyda bo'yicha |
|---|---|---|---|
| Solomonoff | `2^(−l)` | `t` | **Hisoblash uzoq** narsani o'rgan |
| S_Kt | `2^(−l)/t` | `1` | Farqi yo'q |
| Schmidhuber Speed Prior | `2^(−2l)/t` | `2^(−l)` | **Eng qisqa** narsani o'rgan |

**Misol:** A: `l = 10`, `t = 100`. B: `l = 14`, `t = 10 000`.

| Taxmin | A | B | Tanlov |
|---|---:|---:|---|
| Solomonoff | 100 | 10 000 | **B** |
| S_Kt | 1 | 1 | teng |
| Speed Prior | 0.00098 | 0.000061 | **A** |

Narsalar, dasturlar va qidirish usuli bir xil, faqat **kelajak haqidagi taxmin boshqa**.

### O'rganish narxi qo'shilsa
Hozir o'rganish ham taxminan `C = 2^l × t` turadi. Yuqoridagi jadval va v4 hisobi buni **qo'shmagan**.

**1. Oldindan o'rganish foyda bermaydi.** Narx hozir ham, keyin ham `C`, kechikish zararsiz va bo'sh vaqtdagi hisob tekin emas, deylik. Sof foyda `P×C − C = (P−1)×C ≤ 0`. Birinchi kerak bo'lganda topib, tekin saqlash mumkin bo'lsa, **takroriy foydalanish ham buni o'zgartirmaydi**: kutib turgan tizim ham bir marta `C` to'laydi. Bo'sh vaqtdagi hisob arzon, kechikish qimmat yoki o'rganilgan narsa boshqalarini arzonlashtirsa, natija o'zgarishi mumkin.

**2. Tartib ham o'zgarishi mumkin.** Arzon, lekin cheklangan hisob resursi bo'lsa, har bir hisob birligiga yalpi foyda `P×C / C = P`. Yuqoridagi misolda:

| Taxmin | A: `P` | B: `P` | Tanlov |
|---|---:|---:|---|
| Solomonoff | 9.8 × 10⁻⁴ | 6.1 × 10⁻⁵ | **A** |
| S_Kt | 9.8 × 10⁻⁶ | 6.1 × 10⁻⁹ | **A** |
| Speed Prior | 9.5 × 10⁻⁹ | 3.7 × 10⁻¹³ | **A** |

Bu misolda **uchala taxmin ham A ni tanlaydi**, ya'ni uch xil natija yo'qoladi. Boshqa misolda taxmin yana ta'sir qilishi mumkin. Masalan, D: `l = 10`, `t = 10 000`; E: `l = 11`, `t = 10`. Solomonoff D ni tanlaydi (9.8 × 10⁻⁴ > 4.9 × 10⁻⁴). S_Kt esa E ni tanlaydi (9.8 × 10⁻⁸ < 4.9 × 10⁻⁵). Narsalar bo'linmasa, bu nisbat bo'yicha tanlash har doim ham optimal emas. Xotira cheklangan bo'lsa, `P×C` ni egallangan joyga solishtirish kerak.

**Xulosa:** tanlov kerak bo'lish ehtimoliga, narxga va cheklangan resursga bog'liq. Chatdagi "bitta hisob uch xil o'rganish qoidasini beradi" degan gapim faqat **yalpi foydaga** tegishli edi. v4 hukmi o'zgarmaydi: bir xil `P` va bir xil narxlarda asosiy raqib shu hisobni ham ayni shunday qiladi.

**Bu yangi teorema emas.** S_Kt ta'rifi va Speed Prior formulasi Filan–Hutter–Leike ishidan (2-formula va Proposition 3, o'zgarmas ko'paytuvchi aniqligida). Bu ish nimani o'rganishni tanlash haqida emas. Birinchi qator Bennettning "mantiqiy chuqurlik" tushunchasiga yaqin: u narsaning ishonarli kelib chiqishi necha hisob qadamini talab qilishini o'lchaydi. Hisobning o'zi avval chiqarilgan-chiqarilmagani **tekshirilmagan**. Yangiligi da'vo qilinmaydi.

**Uzoq hisoblash foydali degani emas.** Masalan, xeshni milliard marta hisoblash natijasi qisqa tavsifga ega va uni topish uzoq bo'lishi mumkin, lekin odatda foydasi yo'q.

## 4. Tanlov uchun ma'lumot qayerdan keladi?
Bu o'qilgan ishlar va qo'lda hisoblardan chiqqan **ishchi xulosa, umumiy isbot emas**.

| Manba | Nima beradi? | Cheklovi |
|---|---|---|
| **Taxmin (prior)** | Narx va resurs ham ma'lum bo'lsa, tanlov | Boshqa taxmin boshqa tanlov berishi mumkin (3-bo'lim) |
| **Dunyo** | Maqsad kelguncha dunyo qoidalarini o'rganish | Jin va boshqalar: faqat holatlari cheklangan, jadvalli va epizodli MDP uchun. Asosiy yuqori chegara `H⁵S²A/ε²` (log ko'paytuvchilarsiz), quyi chegara `S²AH²/ε²`. Ular H bo'yicha farq qiladi. Quyi chegara cheksiz ko'p mukofotli holat uchun. Bitta ma'lum mukofotga nisbatan farq taxminan S baravar. Tushuncha yaratilmaydi |
| **Dunyo + eng yomon holat** | Mashq vazifalarini tanlash | Gupta va boshqalar: dunyo qoidalari o'zgarmaydi, dinamikasi deterministik, o'rganish usullari turi cheklangan, mukofot oxirgi qadamda. Shu shartlarda maqsadlar yoki traektoriyalar bo'yicha bir tekis taqsimot optimal |
| **O'tgan ishlar** | Xarajat kafolati (v5) | Asosan bitta narsa uchun, ish esa boshqa joydan keladi |
| **Kelajak vazifalari modeli** | Keyingi ishga mos tushuncha | Prospective Compression maqsadli prinsipni yozadi, lekin yashirin tartibni topadigan tizim qurmaydi. Vazifalarni tadqiqotchilar beradi |

**AKDI uchun ma'nosi:** aniq dunyoda maqsadsiz o'rganish mumkin, bunga ma'lum usullar ham bor. Ochiq qolgan qiyinchilik – **katta va ochiq dunyoda nimani e'tiborsiz qoldirish**. Bu yerda ma'lumot yo farazdan, yo dunyodan, yo o'tgan ishlardan, yo maqsaddan kelishi kerak. Tizim o'zini saqlashga intilishi shart emas, lekin **nima muhimligini belgilaydigan biror manba** kerak.

## 5. Nega shu yerda to'xtadim?
Uchinchi formulani o'ylab topish mumkin edi. Lekin aniq boshqacha va kuchli raqiblarga qarshi imkoni bor g'oya topmadim. v4 da ko'ringanidek, yangi formula aslida boshqa taxmin bo'lib chiqishi mumkin. Bu egasi taqiqlagan qutqaruvchi formulalar qatoriga aylanardi. Bu yangi prinsip **bo'lishi mumkin emas** degani emas. Qisqa izlanish buni isbotlamaydi.

"Avval imkonsiz, endi mumkin" sharti **bajarilmagan**. Kod, hisob skripti, tajriba va push bo'lmadi. Buyruqlar maqolalarni yuklab, matnini ajratib o'qish, fayllarni ko'rish, vaqtni yozish va hash olish uchun ishlatildi.

## 6. Nima o'qildi?
**Ajratib olingan matni boshidan oxirigacha o'qilgan.** Rasmlar alohida ko'rilmadi, ayrim formulalarda belgilar tushib qolgan. Men isbotlarni mustaqil qayta tekshirmadim:
1. [Alien Coding](https://arxiv.org/abs/2301.11479) (ilovadagi ayrim kod qisqarib qolgan)
2. [Prospective Compression](https://arxiv.org/abs/2605.09985) (rasm sonlaridan iborat jadval qatorlarining bir qismi tashlab o'tildi)
3. [Müller: Stationary Algorithmic Probability](https://arxiv.org/abs/cs/0608095)
4. [Leike–Hutter: Bad Universal Priors](https://arxiv.org/abs/1510.04931)
5. [Gupta va boshqalar: Unsupervised Meta-RL](https://arxiv.org/abs/1806.04640)
6. [Bruno–Chaudhuri: Online Physical Design Tuning](https://www.microsoft.com/en-us/research/wp-content/uploads/2007/01/continuous.pdf)
7. [Hong: The Online Specialization Problem](https://dmtcs.episciences.org/359/pdf)
8. [Jin va boshqalar: Reward-Free Exploration](https://arxiv.org/abs/2002.02794)
9. [Schmidhuber: The Speed Prior](https://www.gwern.net/doc/reinforcement-learning/model/2002-schmidhuber.pdf)
10. [Filan–Hutter–Leike: Speed Priors](https://arxiv.org/abs/1604.03343)
11. [Bennett 1994: Complexity in the Universe](https://cqi.inf.usi.ch/qic/94_Bennett.pdf)

**O'qilmagan:** Bennettning 1988 yilgi asosiy maqolasi, PowerPlay (bu izlanishda), online facility location va set cover, Stitch, LILO, Leroy, AbstractBeam, makro-amallar va Minton ishlari, ski rental manbalari, 2510.12066, kodlash teoremasi tajribalari, JIT ishlari, mantiqiy chuqurlik va ijod haqidagi 2021 yilgi maqola, Online String Attractors. Bularning ayrimlari faqat qidiruv xulosasida ko'rindi. Qidiruvda topilmagani yangilik isboti emas. Jin ishidan keyingi ishlar qidirilmadi. Shuning uchun bu **to'liq adabiyot tahlili emas**.

## Fayllar
| Fayl | SHA-256 |
|---|---|
| `AKDI_GOYA_v4_TIL_FARQI_2026-11-30.md` (14:44:40 da qulflangan) | `b7e206fe…c9f7de` |
| `AKDI_GOYA_v5_QARZ_2026-11-30.md` (14:48:14 da qulflangan) | `85a9014a…982b9e` |
