# AI Use Log

**Tool:** Claude (Anthropic), chat assistant.
**Student:** Aisulu Azimkhan.
**Language of prompts:** Russian. Each key prompt is quoted as written, with an English translation.

## Key prompts

1. **Understanding the assignment**
   Prompt: "давай теперь сделаем этот ассаймент шаг за шагом" (let's do this assignment step by step), with the Assignment 1 file attached.
   Purpose: explain the requirements in Russian and split them into steps.
   Affected parts: report structure.

2. **Choosing a topic**
   Prompts: "я еще тему ничего не выбрала. я одна в команде" (I have not chosen a topic yet; I work alone); "а может что то связанное с магазином женской одежды" (maybe something about a women's clothing store); "может что-то связанное с продуктовым магазином... у моих родителей сеть магазинов, 3 магазина в городе Астана" (maybe something about grocery stores; my parents have a chain of 3 stores in Astana).
   Purpose: get topic ideas.
   Affected parts: topic choice. I rejected several ideas because UMAG already covers them, and chose expiry date tracking.

3. **Checking feasibility**
   Prompt: "Товаров очень много. Как система узнает, что срок годности товара заканчивается?" (There are very many products. How will the system know that a product is about to expire?)
   Purpose: check whether the topic is realistic.
   Affected parts: scope. The project was limited to perishable products, with dates entered at goods receipt.

4. **Drafting the report**
   Prompts: my answers about the stores, for example "мы списание не делаем, мы просто обменяем испорченные товары на новые" (we do not write off goods; we exchange spoiled goods for new ones) and "покупатели возвращают нам товар... срок там уже прошел" (customers return products whose date has passed).
   Purpose: draft Parts A, B and C in English from my facts.
   Affected parts: Sections 1 to 5 (drafts, then reviewed and edited by me).

5. **Sources and existing solutions**
   Purpose: find 3 to 5 real sources and solutions with links.
   Affected parts: Section 3. I checked each link; facts that could not be confirmed are written as "unknown".

6. **Technology stack**
   Prompt: "Я знаю Python, JavaScript, SQL, но ты выбери сам, какую лучше использовать" (I know Python, JavaScript, SQL; you choose which is best).
   Purpose: choose and justify the stack.
   Affected parts: Section 4.

7. **Store data**
   Prompts: UMAG screenshots and exports (product list, goods receipts).
   Purpose: learn how to export data and count products, suppliers and deliveries.
   Affected parts: Section 1 (evidence). Only total numbers are used; the data files are not stored in this repository.

8. **Estimates**
   Prompt: "я сейчас переспросила и возвраты от покупателей приходят 3-4 раза в неделю" (I asked again: customers return expired goods 3 to 4 times a week).
   Purpose: add the owners' estimate as evidence (an earlier, rougher guess of 5 to 10 per month was replaced).
   Affected parts: Sections 1 and 5, marked as owner estimates.

9. **Repository and formatting**
   Prompts: "создай репозиторий сам" (create the repository yourself); "убери лишние знаки, длинные дефисы, ненужные таблицы" (remove extra symbols, long dashes, unneeded tables).
   Purpose: set up this repository and simplify the report.
   Affected parts: README, this log, report formatting.

10. **Strengthening the project**
    Prompt: "а вообще тебе не кажется что тема слабая... давай усилим проект" (don't you think the topic is weak? let's make the project stronger).
    Purpose: get ideas to make the MVP stronger.
    Affected parts: Sections 2, 4 and 5. I added a sell-through risk flag (simple rule based on UMAG sales), barcode scanning by phone camera, a morning Telegram message and criterion SC8.

11. **Reorder idea**
    Prompt: "в Телеграме мне приходит уведомление, что вот какой-то товар уже заканчивается... чтобы мы каждый раз заказывали то, что у нас заканчивается" (I want a Telegram alert when a product is running low, so we order only what is running out).
    Purpose: check whether my idea fits the project.
    Affected parts: Section 5 (stretch goal) and issue #14.

12. **Charter and task board**
    Prompt: "Project Charter у меня нету" and "а ты можешь сам написать таблицу задач... сперва отправь мне черновик" (I have no charter; can you draft the task list for me to approve first?).
    Purpose: add a short project charter to the report and plan the tasks with hours.
    Affected parts: the Project charter part of Section 6 and issues #1 to #25. I reviewed the draft, asked for concrete tasks and removed agreeing the sources before the deadline.

# Assignment 2

13. **Starting Assignment 2**
    Prompts: "теперь помоги мне сделать этот ассаймент шаг за шагом" (now help me do this assignment step by step); "давай сегодня полностью сделаем этот ассаймент" (let's do this whole assignment today).
    Purpose: plan and draft the whole assignment.
    Affected parts: all sections of the report. The text, tables, estimates and risk values were drafted by Claude.

14. **Correcting Assignment 1**
    Prompt: "на втором ассике думаю мы можем исправить неправильные места первого ассаймента и продолжить с правильными" (in the second assignment we can correct the wrong places of the first one and continue with the correct ones).
    Purpose: find weak points of the first report and correct them.
    Affected parts: Section 1.

15. **Sale on the last day and storage periods**
    Prompts: "да мы продаем товар в последний день срока. а вообще это нормально в казахстане?" (yes, we sell on the last day; is this allowed in Kazakhstan?); "поищи вообще сколько дней можно хранить эти товары по отдельности и напиши реальные данные" (find how many days each of these products can be stored and use real data).
    Purpose: check the law and find storage periods with sources.
    Affected parts: BR-01, BR-02, the table of warning periods and Section 9.

16. **Available time**
    Prompt: "да я могу уделить максимально время. я хочу сделать сильный проект" (yes, I can give as much time as possible; I want to make a strong project).
    Purpose: confirm about 30 hours a week until 17 January.
    Affected parts: Section 12.

17. **Proof of concept and first version of the application**
    Purpose: test barcode scanning and build the first workflow. No separate prompt was given. Claude wrote the code and tests and ran the measurements as part of prompt 13.
    Affected parts: folders `accounts`, `batches`, `catalogue`, `config`, `risk`, `tests`, `e2e`, `scripts` and `poc`, and Sections 7, 8, 10 and 11.

18. **Phone test**
    Prompt: I sent the results of 21 scans that I made on my iPhone with the test page.
    Purpose: add the real measurement to the report.
    Affected parts: Section 10, risks R-03 and R-13, ADR-002 and the Week 5 plan. I did the scans and the comparison with the packages, and explained which products were not read and that the code with a book prefix belongs to a Caesar salad. Claude calculated the medians and wrote the text.

19. **One barcode for several dishes**
    Prompt: "там одинаковые штрих-коды у всех салатов и у всех обедов одинаковый штрих-код, хотя там внутри разные блюда" (all salads have the same barcode and all lunches have the same barcode, although the dishes inside are different).
    Purpose: correct the design, which allowed one product for each barcode. Claude proposed the list of dishes and changed the code and tests.
    Affected parts: FR-02, FR-05, AT-02, AT-05, R-13, Figure 4, ADR-002, Section 10 and the folders `catalogue`, `batches`, `tests` and `e2e`.

20. **Shelf audit of 27 December**
    Prompt: I sent my count of expired products for the dairy shelf and the ready food.
    Purpose: record the first weekly baseline audit. I did the count. Claude calculated the share and wrote the text.
    Affected parts: Section 6.

21. **Academic style**
    Prompt: "файл должен выглядеть максимально академическим. без лишних знаков и без лишних не нужных слов" (the file must look as academic as possible, without extra signs and unnecessary words).
    Purpose: edit the language and format of the whole report. I also sent one of my earlier reports as a sample of the layout. Claude rewrote the text, numbered all sections and tables, removed repeated passages after I asked for a shorter report, and checked that the figures did not change.
    Affected parts: all sections of the report and the three decision records.

## Verification of Assignment 1

All facts about the stores come from me and my parents. I opened and checked every reference. I read and edited all AI-assisted text and can explain every part of it.
