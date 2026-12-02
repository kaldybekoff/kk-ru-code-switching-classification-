# Model and error analysis · human_v2

Main test: 245 human annotations from 49 videos. Training also uses human labels from the same annotator.

| Representation | Classifier | Macro-F1 | Errors | Negative examples recognized |
|---|---|---:|---:|---:|
| Word TF-IDF | logreg | 0.489 | 119/245 | 25/63 |
| Word TF-IDF | svm | 0.475 | 119/245 | 27/63 |
| Character TF-IDF | logreg | 0.528 | 107/245 | 33/63 |
| Character TF-IDF | svm | 0.508 | 106/245 | 30/63 |
| fastText | logreg | 0.583 | 100/245 | 40/63 |
| fastText | svm | 0.578 | 99/245 | 39/63 |
| Frozen XLM-R | logreg | 0.566 | 104/245 | 40/63 |
| Frozen XLM-R | svm | 0.404 | 115/245 | 13/63 |

## Confusion matrices · logistic regression

Rows are human labels; columns are predictions in `pos / neg / neu` order.

| Representation | pos | neg | neu |
|---|---|---|---|
| Word TF-IDF | 69 / 22 / 24 | 14 / 25 / 24 | 17 / 18 / 32 |
| Character TF-IDF | 80 / 19 / 16 | 15 / 33 / 15 | 21 / 21 / 25 |
| fastText | 66 / 27 / 22 | 6 / 40 / 17 | 8 / 20 / 39 |
| Frozen XLM-R | 65 / 30 / 20 | 3 / 40 / 20 | 13 / 18 / 36 |

## Code-switching density

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | Frozen XLM-R |
|---|---:|---:|---|---:|---:|---:|---:|
| mono | 79 | 49 | 38/22/19 | 0.478 | 0.549 | 0.626 | 0.572 |
| low | 69 | 47 | 30/21/18 | 0.372 | 0.455 | 0.580 | 0.463 |
| med | 48 | 36 | 25/10/13 | 0.565 | 0.563 | 0.551 | 0.558 |
| high | 31 | 22 | 14/9/8 | 0.474 | 0.536 | 0.566 | 0.655 |

## Length

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | Frozen XLM-R |
|---|---:|---:|---|---:|---:|---:|---:|
| ≤6 words | 47 | 35 | 23/7/17 | 0.544 | 0.629 | 0.634 | 0.448 |
| 7–15 words | 106 | 41 | 44/28/34 | 0.478 | 0.485 | 0.565 | 0.549 |
| ≥16 words | 92 | 42 | 48/28/16 | 0.451 | 0.523 | 0.573 | 0.474 |

Subgroup results are descriptive: class composition and length differ. Density is measured by a dictionary independently of manual sentiment.

## Error examples

The first 12 errors of the system with the highest observed macro-F1, ordered by ID. These examples are illustrative; error types have not been coded to estimate their prevalence.

| Case | Human label | Prediction | Text |
|---:|---|---|---|
| 2 | pos | neg | Мне очень понравилось дизайнер Наталья ❤❤❤Иногда её так часто перебивают. |
| 3 | pos | neg | Назарбаев елге жаксылык коп жасады. Она жокка шыгармау керек |
| 4 | neg | neu | 3 номердеги Турганов таза агаш! Ордабасыдада косалкы курамда отырады, Шыкса сразу ошибка и гол жибереди! 1 труда Иртыш карсы канды ишкен, содан сон банкада отырады! |
| 5 | pos | neg | «Вот это уровень! Баян Алагузова и Турсенгали Алагузов — это уже не просто выпуск, это целая атмосфера ✨ Смотришь и понимаешь: настоящий уют — это не только интерьер, а люди, которые его создают ❤️ Хочется пересматривать и вдохнов |
| 9 | neu | pos | Дом сделан из кирпича и бруса. А состоит из надежд и мечтаний. |
| 10 | pos | neu | Алем Элтон Джон сияқты киiнiп алыпты ғой 😂😂 |
| 16 | pos | neu | Қанат ты прав. Чебатков взял , и обесценил вас . Выставил нас , глупыми . Хотя сам не является этническим Казахом . Қанат сіздікі дұрыс, керек емес бұндай қалжын . 🇰🇿❤️🇰🇿❤️🇰🇿✊🏽 |
| 18 | pos | neg | Именно осы подкастта реклама жоқ, тыңдауға кайф, ештеңе кедергі келтірмейді |
| 20 | neu | neg | Сұхбат алушы таза қазақша сөйлесе дұрыс болар еді. Калька көп сөйлеу барысында. Кәсіби журналист болмасаңыз, әрине кешірімді |
| 22 | pos | neg | Расул очень начитанный, приятно слушать. Истории его жесть просто |
| 24 | pos | neu | Мен подологпын, биз туралы алы ешким азил шыгармаган😂 |
| 26 | neg | neu | Халыкты алдаған шайтан дар,урылар Нурсултан аулети Сараның оли тири екенин жасырған халыктын каргысына ушырагадыктан |

[Full metrics and statistical tests](final_report.md) · [All errors](tables/reviewed_errors.csv)
