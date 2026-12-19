# Keng izlanish natijasi

**Sana:** 2026-11-30. **Ruxsat:** "davom et, kengroq izla va yangi mexanizm top". Shartlar: $0, ko'pi bilan 3 soat, kod, hisob skripti va push yo'q. Ish 14:56:17 da boshlandi, oxirgi maqola 15:04:56 da o'qib bo'lindi. Ajratilgan vaqtning oz qismi ishlatildi. Qoida (`AKDI_KENG_IZLANISH_QOIDASI_2026-11-30.md`) qidiruvdan oldin qulflangan va o'zgartirilmagan.

## Xulosa
**Yangi mexanizm topilmadi, kod taklif qilinmaydi.** 1 ta g'oya qulflandi (v6) va to'xtadi. 4 ta eskiz qo'lda tekshiruvdan o'tmadi. Qoida 3 tagacha g'oyaga ruxsat berardi, lekin qolgan 2 ta o'rin ishlatilmadi: to'siqlardan o'tish imkoni bor va aniq boshqacha g'oya topmadim. **Bu bunday mexanizm yo'q degan isbot emas.**

| G'oya | Qisqacha | Nega to'xtadi? |
|---|---|---|
| **v6 Magistral** (qulflangan) | O'rganish qobiliyatini eng tez o'stiradigan ishlarni tanla | Ma'lum turnpike g'oyasi (2), behuda o'sish (5), uzoq rejalaydigan raqib misolda ayni tanlovni qiladi (6) |
| E1 | Keyin o'rganib bo'lmaydiganini hozir o'rgan | Takrorlanmas shovqinni yig'adi (5) |
| E2 | Kutganda tekin kelmaydigan bashoratli ma'lumotni ol | Tekin ma'lumot tanlovga bog'liq bo'lmasa, uzoq rejalaydigan raqib ayni tanlovni qiladi (6) |
| E3 | Ziddiyatlarni hal qil | Ishonchni o'chirish maqsadni bajaradi (5). Ziddiyatsiz tizim ish boshlamaydi (1) |
| E4 | Mustaqil ishlarda kerak bo'lgan bilimni o'rgan | Shu ishlar o'rtachasini hisoblaydigan raqib ayni tanlovni qiladi (6). Ishlarni tanlash – yashirin prior (3) |

Qavsdagi sonlar – to'siq raqami.

## v6 ni tekshirish
### Qayta nomlash (2-to'siq)
[Panek (2022)](https://journals.pan.pl//Content/122362/mainFile.pdf) modelida faqat **yakuniy holat** baholanadi. Uning shartlarida optimal yo'l magistraldan `ε` dan uzoq bo'lgan davrlar soni chegaralangan. Bu chegara umumiy muddatga bog'liq emas. Magistral – eng yuqori o'sishli muvozanatli yo'llar. Model sarmoya texnologiyani yaxshilaydigan holatni ham ko'radi, ya'ni "bilim o'rganishni tezlashtiradi" g'oyasiga yaqin.

v6 shu g'oyadagi tovarni ko'nikmaga almashtiradi. Noma'lum texnologiyani o'rganishning yangi usuli unda yo'q. [Radner (1961)](https://link.springer.com/chapter/10.1057/978-1-349-15492-0_16) asl ishi faqat qidiruv xulosasida ko'rildi.

**Muhim shartlar:**
- **Texnologiya:** ishlab chiqarish to'plami yopiq qavariq konus, texnologiya chegaralangan limitga ega va muvozanat narxlariga oid qo'shimcha shart bor.
- **Yakuniy baho:** uzluksiz, botiq, o'suvchi va 1-darajali bir jinsli. U muvozanat narxlari orqali yuqoridan chegaralangan.
- **Yo'l:** magistralga muddat tugashidan oldin chiqish mumkin.
- **Chegara:** davrlar soni chegarasi **yakuniy bahoga bog'liq** (isbotdagi `A` orqali).

Shuning uchun teorema **har qanday maqsad uchun bir xil yo'l** degani emas.

### Behuda o'sish (5-to'siq)
`1 j → 2 j` bo'lib, `j` hech bir maqsadga yaramasa, v6 uni tanlashi mumkin. Buni to'sish uchun o'sadigan narsani maqsad bilan bog'laydigan shart kerak.

### Uzoq rejalaydigan raqib (6-to'siq)
v6 misolida to'rtta davr bor, oxirgisida maqsad ma'lum:

| Raqib tanlagan bitta maqsad | Eng yaxshi reja | Natija |
|---|---|---:|
| 1-maqsad | C, C, C, D1 | 10.125 `y1` |
| 2-maqsad | C, C, C, D2 | 6.75 `y2` |

Maqsad tasodifan tanlansa ham, dastlabki uch ish **v6 niki bilan bir xil**. Bitta reja tuzishga nisbatan v6 ning hisob ustunligi ko'rsatilmadi. Bu sodda misol Panek shartlariga to'liq mos emas, masalan, faqat `y1` ni baholash uning yakuniy baho shartiga to'g'ri kelmaydi. Shuning uchun u teoremaning misoli emas, alohida hisob.

## Yopilayotgan bo'shliq: umumiy qismlar
Xaritada [Horvitz (2001)](https://www.erichorvitz.com/cc_aij_horvitz.pdf) bir nechta vazifaga yaraydigan umumiy qismlarni keyingi ishga qoldirgani ko'rsatilgan edi. [Shahaf–Horvitz (2009)](https://www.erichorvitz.com/continual_computation_IJCAI_2009.pdf) buni qisman yopadi:
- Kichik vazifalar mustaqil bo'lsa, ular ehtimoli bo'yicha tartiblanadi: `p(S_j) = Σ p(I_i)`, yig'indi `S_j` kerak bo'lgan barcha vazifalar bo'yicha. Bu keyingi davrdagi kutilgan hisob vaqtini eng kam qiladi.
- Ixtiyoriy tartib bog'lanishlarida qaror masalasi NP-qiyin.
- Umumiy monoton foyda funksiyalari uchun `½(1 − 1/e)` kafolatli yaqinlashish bor. Mualliflar isbotni boshqa ishga tayanib beradi, men uni tekshirmadim.

Vazifalar ro'yxati va ularning ehtimoli yoki ehtimol tartibi baribir kerak. E4 shu fikrga yaqin, lekin ehtimolni mustaqil ishlardan baholaydi va narxlarni ham qo'shadi.

**Faqat qidiruv xulosasida ko'rilgan, o'qilmagan yaqin raqiblar:**
- **Ehtimolsiz tayyorgarlik:** [demand-robust covering](https://www.microsoft.com/en-us/research/wp-content/uploads/2017/01/how_to_pay.pdf) va [thresholded covering](https://www.contrib.andrew.cmu.edu/~ravi/MP-Threshold-Gupta-2014.pdf). Hozir sotib olish yoki keyin qimmatroq to'lashni tanlab, eng yomon holatdagi xarajatni kamaytiradi.
- **Qachon to'xtash:** [STADS](https://arxiv.org/abs/1803.02130v1). Dastur sinovida `f1/n` orqali topilmagan narsalar xavfini baholaydi.

## Nimani o'rgandik?
1. **Har qanday ehtimolda kutish mumkin bo'lgan holat bor.** Keyin o'rganish hozirgidan qimmat bo'lmasa, kutish yomonroq emas. Bu `AKDI_KENG_ESKIZLAR` E1 dagi farazlarda to'g'ri. Bu yangi teorema emas, keyingi narxni bilish esa tekin emas.
2. **O'zini ko'paytirish foyda dalili emas.** Tizim o'zi yaratgan ehtiyojni sanasa, behuda bilimni foydali deb o'ylashi mumkin (v6 dagi `j`, E4 dagi `J`).
3. **Uzoq muddat maqsadning ta'sirini kamaytirishi mumkin, lekin faqat kuchli shartlarda.** Bu ma'lum turnpike natijasining bir qismi. Uning real o'rganishda ishlashi ko'rsatilmagan.
4. **Shu paytgacha asosan yangi tanlov formulasini izladim.** Bir xil maqsad va ma'lumotda optimal rejalaydigan raqibdan yaxshiroq tanlov bo'lmaydi. Maqsad, prior yoki mezonni o'zgartirish alohida asos talab qiladi. Yana bir yo'l – **teng resursda kuchli raqiblardan samaraliroq usul**. Buni qo'ldagi kichik misol emas, isbot yoki tajriba ko'rsatadi. Bu ishchi xulosa, umumiy imkonsizlik isboti emas.

## Taklif
Yana formula o'ylab topishdan oldin **mavjud kuchli usullar qayerda yiqilishini o'lchaydigan sinovni qog'ozda loyihalash**:
- vazifalar oldindan berilmagan, umumiy kichik qismlari bor va kengayib boradigan **bitta aniq dunyo**;
- keyingi vazifalar tizimga ko'rsatilmaydi, lekin **qayerdan kelishi oldindan yoziladi**: shu taxminni yashirmaymiz;
- raqiblar: Shahaf–Horvitz uslubi, mustaqil ishlar o'rtachasi, learning progress, metareasoning, tasodifiy tanlash va umuman tayyorlanmasdan kutish;
- o'rganish, tanlash va kutish narxi birga o'lchanadi;
- yakuniy ma'lumotsiz dastlabki tekshiruv: usullar **boshqa-boshqa ish tanlaydimi**? Tanlamasa, yakuniy sinov o'tkazilmaydi (AKDI-0 saboqi);
- kuchli raqiblar yiqilmasa, bu dunyoda yangi mexanizm izlashga sabab yo'q va shu yo'l to'xtaydi.

Taklif qilingan bosqich faqat loyiha: $0, ko'pi bilan 2 soat, kodsiz. Sinovni qurish va ishga tushirish uchun **yana alohida ruxsat** kerak. Sinov yangi AI yaratmaydi, u mexanizm izlash uchun **o'lchangan muammo** bor-yo'qligini ko'rsatadi.

## Nima o'qildi?
**Ajratib olingan matni boshidan oxirigacha o'qildi:** Panek (2022) va Shahaf–Horvitz (2009). Ikkalasida ham ayrim formula belgilari yo'qolgan, rasmlar ko'rilmagan. Isbotlarni mustaqil tekshirmadim.

**Yuklab olindi, lekin to'liq o'qilmadi:** Horvitz (2001), [Turner va boshqalar](https://arxiv.org/abs/1912.01683), [Thorstad](https://arxiv.org/pdf/2606.08832), [Khan–Piazza](https://economics.uq.edu.au/files/44697/397.pdf).

**Matnini ololmadim:** [Straatman](https://research.library.mun.ca/8808/1/Straatman_Bastiaan.pdf), [Universal Growth](https://papers.nips.cc/paper/7467-universal-growth-in-production-economies) va [2011 yilgi maqola](https://ps.stat.gov.pl/Article/2011/1-2/075-087).

Shuning uchun v6 qoidasidagi 4-raqib (o'rganishni o'rganish, resurs to'plash, empowerment va power-seeking) **to'liq tekshirilmadi**. Hukm unga bog'liq emas. Inson kapitali modellari ham o'qilmadi.

**Xarita:** to'rtta yordamchi AI, qarorlar nazariyasi, biologiya va matematika/informatikani ko'rdi. Ular hech bir ishni to'liq o'qimagan, ko'p ma'lumot kichik model orqali olingan. Rational inattention, zamonaviy real optionlar, o'yin nazariyalari, rivojlanish tarafkashligi va information bottleneck qidirilmagan. Habituation faqat qidiruv xulosasida ko'rilgan. Bu **to'liq adabiyot tahlili emas** va yangilik haqidagi xulosa xaritadan chiqarilmadi.

## Fayllar
| Fayl | Saqlangan vaqt | SHA-256 |
|---|---|---|
| `AKDI_KENG_IZLANISH_QOIDASI_2026-11-30.md` | 14:56:38 | `68b8f38f…7a866c` |
| `AKDI_KENG_ESKIZLAR_2026-11-30.md` (E1, E2) | 14:57:49 | `2182cc56…9aafb` |
| `AKDI_GOYA_v6_MAGISTRAL_2026-11-30.md` | 15:02:15 | `e373f9c3…986941` |
| `AKDI_KENG_ESKIZLAR_2_2026-11-30.md` (E3, E4) | 15:04:34 | `97efc191…47a2d` |
