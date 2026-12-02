# -*- coding: utf-8 -*-
"""Build three TEO decks: PPTX. Numbers only from edition 7.12."""
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree
import os

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = Inches(13.333), Inches(7.5)
INK = RGBColor(0x1A, 0x1A, 0x1A)
FOREST = RGBColor(0x1C, 0x3A, 0x2E)
CREAM = RGBColor(0xF7, 0xF3, 0xEB)
GOLD = RGBColor(0xC6, 0xA1, 0x5B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x5E, 0x58, 0x50)
FACT = RGBColor(0x2F, 0x6B, 0x4F)
SCENE = RGBColor(0x8A, 0x62, 0x32)
HYPO = RGBColor(0x5C, 0x6B, 0x73)
PLAN = RGBColor(0x3D, 0x5A, 0x80)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xE4, 0xDB, 0xCC)

def set_run(run, text, size, bold, color, font):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font

def add_text(slide, l, t, w, h, text, size=18, bold=False, color=INK, font="Calibri", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.clear()
    p.alignment = align
    r = p.add_run()
    set_run(r, text, size, bold, color, font)
    tf.paragraphs[0].space_after = Pt(0)
    box.text_frame.auto_size = None
    try:
        tf._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[anchor])
    except Exception:
        pass
    return box

def rect(slide, l, t, w, h, fill, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
    sh.shadow.inherit = False
    # remove default text
    sh.text_frame.text = ""
    return sh

def rrect(slide, l, t, w, h, fill):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.text = ""
    return sh

def chip(slide, l, t, label, kind="fact"):
    colors = {"fact": FACT, "scene": SCENE, "hypo": HYPO, "plan": PLAN}
    c = colors[kind]
    w = Inches(0.22 + 0.11 * len(label))
    sh = rrect(slide, l, t, w, Inches(0.32), c)
    add_text(slide, l, t, w, Inches(0.32), label, 11, True, WHITE, "Calibri", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    return w

def bg(slide):
    rect(slide, 0, 0, W, H, CREAM)
    rect(slide, 0, 0, Inches(0.12), H, FOREST)

def footer(slide, n, total, src):
    add_text(slide, Inches(0.45), Inches(7.12), Inches(10.2), Inches(0.28), src, 10, False, MUTED)
    add_text(slide, Inches(11.2), Inches(7.12), Inches(1.7), Inches(0.28), f"{n} / {total}", 10, False, MUTED, align=PP_ALIGN.RIGHT)

def title_bar(slide, kicker, title):
    add_text(slide, Inches(0.48), Inches(0.28), Inches(12), Inches(0.28), kicker.upper(), 12, True, GOLD, "Calibri")
    add_text(slide, Inches(0.45), Inches(0.52), Inches(12.2), Inches(0.7), title, 32, True, FOREST, "Georgia")

def new(prs):
    layout = prs.slide_layouts[6]
    s = prs.slides.add_slide(layout)
    bg(s)
    return s

def card(slide, l, t, w, h, title, body, kind):
    rrect(slide, l, t, w, h, WHITE)
    rect(slide, l, t, Inches(0.08), h, {"fact": FACT, "scene": SCENE, "hypo": HYPO, "plan": PLAN}[kind])
    add_text(slide, l + Inches(0.28), t + Inches(0.18), w - Inches(0.4), Inches(0.36), title, 16, True, FOREST, "Georgia")
    add_text(slide, l + Inches(0.28), t + Inches(0.58), w - Inches(0.4), h - Inches(0.72), body, 14, False, INK)

def build_pitch():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    T = 7
    # 1
    s = new(prs)
    rect(s, 0, 0, Inches(0.12), H, GOLD)
    add_text(s, Inches(0.55), Inches(1.5), Inches(12), Inches(0.3), "ПУБЛИЧНАЯ РЕДАКЦИЯ 7.12  ·  2 ДЕКАБРЯ 2026", 13, True, GOLD)
    add_text(s, Inches(0.5), Inches(2.0), Inches(12), Inches(1.4), "Родовое Поместье 3.0", 54, True, FOREST, "Georgia")
    add_text(s, Inches(0.55), Inches(3.45), Inches(11), Inches(1.1), "Свой дом и своё дело.\nЗагородную жизнь можно сначала попробовать.", 28, False, INK, "Georgia")
    add_text(s, Inches(0.55), Inches(5.3), Inches(10), Inches(0.7), "Знакомство — визит в общий дом, не покупка гектара.", 18, False, MUTED)
    footer(s, 1, T, "Источник: манифест. Это не обещание, что жизнь здесь лучше городской.")
    # 2
    s = new(prs)
    title_bar(s, "Что это", "Сеть поселений, не один романтический посёлок")
    card(s, Inches(0.45), Inches(1.6), Inches(4.0), Inches(4.8), "Семья", "Свой участок и дом. Профессия любая. Удалённая работа желательна и билетом не служит.", "fact")
    card(s, Inches(4.65), Inches(1.6), Inches(4.0), Inches(4.8), "Ядро", "Связь, цех, общий дом. Узел вычислений — предложение. Его подтверждает практика, не чертёж.", "hypo")
    card(s, Inches(8.85), Inches(1.6), Inches(4.0), Inches(4.8), "Сеть", "Единица сети — 50–200 семей. Сбой одного места не обнуляет портфель. 500+ узлов — архив, не план.", "scene")
    footer(s, 2, T, "Источник: манифест, раздел «Сеть поселений».")
    # 3
    s = new(prs)
    title_bar(s, "Право", "Три сосуда не смешиваются")
    items = [
        ("1", "Земля и дом семьи", "Не обеспечивают чужой долг."),
        ("2", "Инфраструктурное ядро", "Отдельный контур. ЗПИФ — схема, не уже созданный фонд."),
        ("3", "Дела жителей", "Своя выручка. Инфраструктура её не забирает."),
    ]
    for i, (n, t, b) in enumerate(items):
        x = Inches(0.5 + i * 4.2)
        rrect(s, x, Inches(1.8), Inches(3.9), Inches(4.3), WHITE)
        add_text(s, x + Inches(0.3), Inches(2.1), Inches(3.2), Inches(0.8), n, 40, True, GOLD, "Georgia")
        add_text(s, x + Inches(0.3), Inches(3.1), Inches(3.2), Inches(0.8), t, 22, True, FOREST, "Georgia")
        add_text(s, x + Inches(0.3), Inches(4.1), Inches(3.2), Inches(1.4), b, 16, False, INK)
    footer(s, 3, T, "Источник: манифест и раздел 8. Состав собственного залога семьи не утверждён.")
    # 4
    s = new(prs)
    title_bar(s, "Пилот ПРП ONN", "Что уже есть и чего нет")
    card(s, Inches(0.45), Inches(1.55), Inches(6.2), Inches(5.0), "Факт быта", "88 участков, около половины активны. СНТ и правление. Дом-клуб 60–70 м². Интернет с 19.08.2026. Коворкинг с 01.09.2026. Огнетушитель есть.", "fact")
    card(s, Inches(6.85), Inches(1.55), Inches(6.0), Inches(5.0), "Ещё не построено", "Шкафа вычислений и контейнера нет. Школы и медицины на площадке нет. Пожарный проект не сдан. Выписок ЕГРН в корпусе нет.", "plan")
    footer(s, 4, T, "Источник: манифест и приложение 1. Имя посёлка в публичный текст не входит.")
    # 5
    s = new(prs)
    title_bar(s, "Для кого", "Три входа, три разных ожидания")
    card(s, Inches(0.45), Inches(1.55), Inches(4.0), Inches(5.0), "Семья", "Сначала пробует общий дом. Гектар не продаётся с этого слайда.", "fact")
    card(s, Inches(4.65), Inches(1.55), Inches(4.0), Inches(5.0), "Инвестор", "Видит сценарии, не обещание IRR. Куда идут Pre-Seed и Seed, автор ещё не выбрал.", "scene")
    card(s, Inches(8.85), Inches(1.55), Inches(4.0), Inches(5.0), "Исследователь", "Быт полигона работает. Вычисления, микрогрид и агророботы — ориентир TRL 3–4.", "hypo")
    footer(s, 5, T, "Источник: манифест. Операционная субсидия не запрашивается.")
    # 6
    s = new(prs)
    title_bar(s, "Деньги одной строкой", "Сбор не возвращает капитал")
    data = CategoryChartData()
    data.categories = ["38 семей", "44 семьи", "50 семей"]
    data.add_series("Сервисный сбор, млн руб./год", (11.4, 13.2, 15.0))
    data.add_series("OPEX первого года, млн руб.", (15.0, 15.0, 15.0))
    chart = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.4), Inches(1.5), Inches(8.2), Inches(5.2), data).chart
    chart.has_legend = True
    chart.legend.include_in_layout = False
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    rrect(s, Inches(8.8), Inches(1.7), Inches(4.05), Inches(4.8), WHITE)
    add_text(s, Inches(9.05), Inches(1.95), Inches(3.6), Inches(4.3), "25 000 руб. в месяц — канон сбора.\n\nНа 50 семьях это 15,0 млн в год и равно OPEX первого года.\n\nВозврата капитала 148,4 млн в этой строке нет.", 16, False, INK)
    footer(s, 6, T, "Источник: раздел 5.0. Арифметика канона, не прогноз доходности.")
    # 7
    s = new(prs)
    title_bar(s, "Дальше", "Читать корпус, не верить слайду")
    add_text(s, Inches(0.5), Inches(1.8), Inches(12), Inches(1.2), "Полный текст — папка ТЭО.\nОдин файл для своего аудита — мастер в папке «Аудиты».", 26, False, FOREST, "Georgia")
    add_text(s, Inches(0.5), Inches(3.6), Inches(12), Inches(1.5), "Финансовые коридоры — модельный расчёт.\nПрактика — критерий истины.", 20, False, INK)
    footer(s, 7, T, "Редакция 7.12. База фонда не выбрана. Помесячная книга не собрана.")
    prs.save(os.path.join(OUT, "01_Питч.pptx"))

def build_investor():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    T = 14
    s = new(prs)
    rect(s, 0, 0, Inches(0.12), H, GOLD)
    add_text(s, Inches(0.55), Inches(1.35), Inches(12), Inches(0.3), "ИНВЕСТИЦИОННАЯ КОЛОДА  ·  РЕДАКЦИЯ 7.12", 13, True, GOLD)
    add_text(s, Inches(0.5), Inches(1.8), Inches(12), Inches(1.5), "Родовое Поместье 3.0", 48, True, FOREST, "Georgia")
    add_text(s, Inches(0.55), Inches(3.4), Inches(11), Inches(1.2), "Сценарии капитала отдельно от факта полигона.\nДоходность этим комплектом не обещается.", 22, False, INK, "Georgia")
    footer(s, 1, T, "Источник: README ТЭО и раздел 5.0.")
    s = new(prs)
    title_bar(s, "Задача", "Жить на своей земле и держать профессию")
    card(s, Inches(0.45), Inches(1.6), Inches(6.1), Inches(5.0), "Что закрывает проект", "Без связи, дохода и права семьи возвращались в город. Гектар семьи и площадка узла — разные контуры.", "fact")
    card(s, Inches(6.75), Inches(1.6), Inches(6.1), Inches(5.0), "Чего слайд не говорит", "Что жизнь здесь лучше городской. Что доход выше городского. Что страна получит демографический эффект.", "plan")
    footer(s, 2, T, "Источник: раздел 2 и манифест.")
    s = new(prs)
    title_bar(s, "Продукт", "Семья, ядро, сеть")
    rows = [
        ("Семья", "Участок и дом. Правило «1 га» к пилоту — только после факта площади участков. Сейчас это пробел."),
        ("Ядро", "Энергия, связь, цех, общий дом. Узел вычислений без назначенной площади."),
        ("Сеть", "50–200 семей на поселение. Следующие площадки вдоль трасс — рекомендация, не смета. Пилот не переносится."),
    ]
    for i, (a, b) in enumerate(rows):
        y = Inches(1.6 + i * 1.7)
        rrect(s, Inches(0.45), y, Inches(12.4), Inches(1.5), WHITE)
        add_text(s, Inches(0.7), y + Inches(0.25), Inches(2.4), Inches(1.0), a, 22, True, FOREST, "Georgia", anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(3.2), y + Inches(0.25), Inches(9.2), Inches(1.0), b, 16, False, INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 3, T, "Источник: манифест и реестр прав приложения 1.")
    s = new(prs)
    title_bar(s, "Факт", "Полигон ПРП ONN уже живёт бытом")
    facts = [("88", "участков"), ("~40", "активных"), ("60–70 м²", "дом-клуб"), ("19.08.2026", "интернет"), ("01.09.2026", "коворкинг")]
    for i, (n, l) in enumerate(facts):
        x = Inches(0.4 + i * 2.55)
        rrect(s, x, Inches(1.7), Inches(2.4), Inches(2.3), WHITE)
        add_text(s, x + Inches(0.1), Inches(1.9), Inches(2.2), Inches(1.0), n, 22, True, FOREST, "Georgia", PP_ALIGN.CENTER)
        add_text(s, x + Inches(0.1), Inches(3.0), Inches(2.2), Inches(0.7), l, 14, False, MUTED, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(4.4), Inches(12), Inches(2.2), "СНТ и правление есть. Дом-клуб, пруд и общие 4,5 + 1,5 га — собственность СНТ, со слов автора, выписки нет.\nЦех и 8 га под ним — собственность физического лица. Это не размер ЦОД.", 18, False, INK)
    footer(s, 4, T, "Источник: приложение 1. Статус прав — «со слов автора».")
    s = new(prs)
    title_bar(s, "Гипотеза", "Вычислительный контур не эксплуатируется")
    card(s, Inches(0.45), Inches(1.6), Inches(4.0), Inches(4.9), "Очередь 0", "Шкаф 3–5 кВт в существующем помещении. Смета 1,2–1,8 млн внутри пилотного бюджета, не сверху 148,4 млн, пока отдельная смета не принята.", "hypo")
    card(s, Inches(4.65), Inches(1.6), Inches(4.0), Inches(4.9), "Очередь 1", "Контейнер 15–20 кВт только после технических условий и подписанного заказа. В CAPEX моделей А и Б не входит.", "plan")
    card(s, Inches(8.85), Inches(1.6), Inches(4.0), Inches(4.9), "Готовность", "Ориентир TRL 3–4. Микрогрид как продукт и агророботы — та же ранняя стадия.", "hypo")
    footer(s, 5, T, "Источник: приложение 1, очереди узла. IRR контейнера не назначен.")
    s = new(prs)
    title_bar(s, "Право", "Кто чем владеет и кто чем управляет")
    lines = [
        "Семья — свой участок и дом, когда право оформлено.",
        "СНТ — дом-клуб, пруд, общие 4,5 и 1,5 га. Собрание нужно до коммерческого использования.",
        "Физическое лицо — цех и 8 га сельхозземли под ним.",
        "Управляющая компания фонда и оператор поселения — разные роли. Фонд не «учреждает УК» одной фразой.",
        "Продажа энергии, воды и связи требует статусов. Это сверка юриста, не полученная лицензия.",
    ]
    for i, line in enumerate(lines):
        y = Inches(1.55 + i * 1.0)
        rect(s, Inches(0.5), y, Inches(0.08), Inches(0.7), GOLD)
        add_text(s, Inches(0.8), y, Inches(11.8), Inches(0.8), line, 18, False, INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 6, T, "Источник: приложение 1 и раздел 8. Маркер: требуется сверка юристом.")
    s = new(prs)
    title_bar(s, "Сценарий", "Две модели входа. Это не касса")
    rrect(s, Inches(0.45), Inches(1.6), Inches(6.1), Inches(4.9), WHITE)
    add_text(s, Inches(0.75), Inches(1.85), Inches(5.5), Inches(0.5), "Модель А", 26, True, FOREST, "Georgia")
    add_text(s, Inches(0.75), Inches(2.5), Inches(5.5), Inches(3.5), "CAPEX 148,4 млн руб.\nТолько инфраструктура.\nДома строят семьи.\nIRR в записи: 24,5–32%.\nПоток этой доходности в корпусе не показан.", 18, False, INK)
    rrect(s, Inches(6.8), Inches(1.6), Inches(6.05), Inches(4.9), WHITE)
    add_text(s, Inches(7.1), Inches(1.85), Inches(5.5), Inches(0.5), "Модель Б", 26, True, FOREST, "Georgia")
    add_text(s, Inches(7.1), Inches(2.5), Inches(5.5), Inches(3.5), "CAPEX 520 млн руб.\nЗемля, сети и 50 домов.\nIRR в записи: 14–16% / 35% / 52%.\nКомпактный набросок 15–20 га с оферты снят.", 18, False, INK)
    footer(s, 7, T, "Источник: раздел 5. Одно число IRR на все модели не назначается.")
    s = new(prs)
    title_bar(s, "Арифметика сбора", "OPEX закрывается на бумаге только у 50 семей")
    data = CategoryChartData()
    data.categories = ["38 семей", "44 семьи", "50 семей"]
    data.add_series("Сбор, млн руб./год", (11.4, 13.2, 15.0))
    data.add_series("OPEX года 1, млн руб.", (15.0, 15.0, 15.0))
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.35), Inches(1.45), Inches(8.4), Inches(5.3), data).chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    add_text(s, Inches(8.9), Inches(1.8), Inches(4.0), Inches(4.6), "38 семей: 11,4 против 15,0.\nРазрыв 3,6 млн.\n\n44 семьи: 13,2.\nРазрыв остаётся.\n\n50 семей: сбор равен OPEX.\nКапитал не возвращается.", 16, False, INK)
    footer(s, 8, T, "Источник: раздел 5.0. 25 000 × 12 × число семей. Не точка безубыточности проекта.")
    s = new(prs)
    title_bar(s, "Запрос", "Суммы раунда — заявка, не оценка")
    card(s, Inches(0.45), Inches(1.6), Inches(4.0), Inches(4.9), "Pre-Seed", "15–20 млн руб.\nУпаковка, меморандум земли, учёт пилота.\nНе доля ядра и не обещание IRR.", "scene")
    card(s, Inches(4.65), Inches(1.6), Inches(4.0), Inches(4.9), "Seed", "50 млн руб. за 10%.\n500 млн — арифметика этой заявки, не заключение оценщика.", "scene")
    card(s, Inches(8.85), Inches(1.6), Inches(4.0), Inches(4.9), "Не выбрано", "Куда идут эти деньги: сервисы ONN, новая площадка или платформа учёта. Решение автора открыто.", "plan")
    footer(s, 9, T, "Источник: раздел 5.0–5.1 и README. База фонда 2,5% / 10% не выбрана.")
    s = new(prs)
    title_bar(s, "Ещё одна иллюстрация", "2045 год — не деньги на счёте")
    rrect(s, Inches(0.5), Inches(1.8), Inches(12.3), Inches(4.4), WHITE)
    add_text(s, Inches(0.9), Inches(2.1), Inches(11.5), Inches(3.8), "В таблице §5.11 к 2045 году: город 51,79 млн руб., поместье 52,84 млн руб.\nРазница около 2%.\n\nЭто условная оценка контуров, не сумма к снятию.\nИмена преподавателей к таблице не привязаны.\nЧерновики 2018 года — не действующая модель.", 22, False, INK, "Georgia")
    footer(s, 10, T, "Источник: раздел 5.11, редакция 7.12.")
    s = new(prs)
    title_bar(s, "Риски, которые уже названы", "Их нельзя закрыть формулировкой слайда")
    risks = [
        ("Права", "Выписок нет. 88 частных участков проекту не принадлежат."),
        ("Сбор", "Готовность платить 25 000 руб. не проверена."),
        ("Пожар", "Огнетушитель есть. Проект систем не сдан."),
        ("Связанная сторона", "Ставка лицензии входит в фонд только после проверки пайщиками."),
        ("Касса", "Одним сбором на 38 семьях год расходов не закрывается."),
    ]
    for i, (a, b) in enumerate(risks):
        y = Inches(1.5 + i * 1.05)
        add_text(s, Inches(0.5), y, Inches(3.2), Inches(0.8), a, 18, True, FOREST, "Georgia", anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(3.8), y, Inches(9.0), Inches(0.8), b, 16, False, INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 11, T, "Источник: разделы 5, 8 и приложение 1. Депозиты и лиды — статус «сообщено», файлов нет.")
    s = new(prs)
    title_bar(s, "Трекшн", "Названные числа не равны проверке")
    add_text(s, Inches(0.5), Inches(1.7), Inches(12), Inches(2.2), "340 лидов, 150+ заявок, 40+ интервью, 15 писем о намерениях, 5 возвратных депозитов.", 22, False, FOREST, "Georgia")
    add_text(s, Inches(0.5), Inches(4.0), Inches(12), Inches(2.2), "В корпусе это помечено как «сообщено».\nКто принял депозит и под какой объект — пробел.\nУчастки СНТ принадлежат собственникам.", 20, False, INK)
    footer(s, 12, T, "Источник: разделы 7, 13 и 14.")
    s = new(prs)
    title_bar(s, "Что читать", "Слайд не заменяет раздел")
    items = [("Манифест", "Обещание и граница"), ("Раздел 5", "Сценарии денег"), ("Раздел 8", "Роли и сверка юриста"), ("Приложение 1", "Факт полигона"), ("Мастер-файл", "Весь корпус одним текстом")]
    for i, (a, b) in enumerate(items):
        x = Inches(0.4 + (i % 5) * 2.55)
        rrect(s, x, Inches(2.2), Inches(2.4), Inches(2.6), WHITE)
        add_text(s, x + Inches(0.15), Inches(2.45), Inches(2.1), Inches(1.1), a, 16, True, FOREST, "Georgia", PP_ALIGN.CENTER)
        add_text(s, x + Inches(0.15), Inches(3.6), Inches(2.1), Inches(0.9), b, 13, False, MUTED, align=PP_ALIGN.CENTER)
    footer(s, 13, T, "Папка ТЭО_Родовое_Поместье_Кейс. Мастер — Аудиты/MASTER_TEO_NEURO_ESTATE_ДЛЯ_ИИ.txt")
    s = new(prs)
    title_bar(s, "Следующий шаг", "Не новый процент, а три документа")
    card(s, Inches(0.45), Inches(1.7), Inches(4.0), Inches(4.6), "Выписки", "ЕГРН на дом-клуб, пруд, общие гектары, цех и 8 га.", "plan")
    card(s, Inches(4.65), Inches(1.7), Inches(4.0), Inches(4.6), "Пожарный проект", "Системы проектируются. Огнетушитель проект не заменяет.", "plan")
    card(s, Inches(8.85), Inches(1.7), Inches(4.0), Inches(4.6), "Объект раунда", "Автор выбирает, куда идут 15–20 и 50 млн.", "plan")
    footer(s, 14, T, "Инвестиционная готовность редакцией 7.12 не подтверждена.")
    prs.save(os.path.join(OUT, "02_Инвесторам.pptx"))

def build_residents():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    T = 11
    s = new(prs)
    rect(s, 0, 0, Inches(0.12), H, GOLD)
    add_text(s, Inches(0.55), Inches(1.6), Inches(12), Inches(0.3), "ДЛЯ ТЕХ, КТО ХОЧЕТ ПОСМОТРЕТЬ", 13, True, GOLD)
    add_text(s, Inches(0.5), Inches(2.1), Inches(12), Inches(1.6), "Свой дом\nи своё дело", 52, True, FOREST, "Georgia")
    add_text(s, Inches(0.55), Inches(4.6), Inches(11), Inches(1.0), "Загородную жизнь можно сначала попробовать.\nНачинают с общего дома.", 22, False, INK, "Georgia")
    footer(s, 1, T, "Источник: манифест. Это не приглашение купить участок с этого слайда.")
    s = new(prs)
    title_bar(s, "Обещание", "Короткое и проверяемое")
    add_text(s, Inches(0.55), Inches(1.8), Inches(12), Inches(2.4), "Семья держит дом, профессию и решение о своей жизни.\nПоселение добавляет инфраструктуру и соседство.\nОно не назначает число детей и не обещает доход выше городского.", 26, False, FOREST, "Georgia")
    footer(s, 2, T, "Источник: README ТЭО и раздел 11.")
    s = new(prs)
    title_bar(s, "Ваше и общее", "Граница, которую нельзя стереть")
    card(s, Inches(0.45), Inches(1.6), Inches(6.1), Inches(5.0), "Ваше", "Дом и участок, когда право оформлено. Земля семьи не обеспечивает чужой долг. Профессия может быть любой.", "fact")
    card(s, Inches(6.75), Inches(1.6), Inches(6.1), Inches(5.0), "Общее", "Дом-клуб, пруд и общие земли СНТ. Цех — на земле физического лица. Пользование общим решают собственники.", "fact")
    footer(s, 3, T, "Источник: приложение 1 и раздел 8. Площадь участков пилота в гектарах — пробел.")
    s = new(prs)
    title_bar(s, "Общий дом", "Уже открыт. Это не готовый кампус")
    stats = [("60–70 м²", "площадь"), ("19.08.2026", "интернет"), ("01.09.2026", "коворкинг"), ("Есть", "огнетушитель")]
    for i, (a, b) in enumerate(stats):
        x = Inches(0.45 + i * 3.2)
        rrect(s, x, Inches(1.6), Inches(3.0), Inches(2.2), WHITE)
        add_text(s, x + Inches(0.1), Inches(1.8), Inches(2.8), Inches(0.9), a, 20, True, FOREST, "Georgia", PP_ALIGN.CENTER)
        add_text(s, x + Inches(0.1), Inches(2.8), Inches(2.8), Inches(0.6), b, 14, False, MUTED, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.5), Inches(4.2), Inches(12), Inches(2.2), "В зале есть экран, проектор и колонки. Расписание примерное.\nПожарная сигнализация, охрана, вода и эвакуация проектируются. Проект не сдан.\nДетские занятия идут только в режиме, который это допускает.", 18, False, INK)
    footer(s, 4, T, "Источник: приложения 1 и 5.")
    s = new(prs)
    title_bar(s, "Приоритет времени", "Сначала работа и учёба, потом досуг")
    steps = [("1", "Заработок", "Своя профессия, удалёнка, репетиторство."), ("2", "Дети", "Школа, задания, экзамены."), ("3", "Кружки", "Музыка, компьютер, спорт, кухня."), ("4", "Досуг", "Кино на выбор, игры, пикник.")]
    for i, (n, t, b) in enumerate(steps):
        x = Inches(0.4 + i * 3.2)
        rrect(s, x, Inches(1.8), Inches(3.0), Inches(4.4), WHITE)
        add_text(s, x + Inches(0.2), Inches(2.05), Inches(2.6), Inches(0.6), n, 28, True, GOLD, "Georgia")
        add_text(s, x + Inches(0.2), Inches(2.8), Inches(2.6), Inches(0.7), t, 22, True, FOREST, "Georgia")
        add_text(s, x + Inches(0.2), Inches(3.6), Inches(2.6), Inches(2.0), b, 15, False, INK)
    footer(s, 5, T, "Источник: приложение 5. Рабочая зона не уступает место кино.")
    s = new(prs)
    title_bar(s, "Деньги семьи", "Несколько способов, ни один не гарантирован")
    card(s, Inches(0.45), Inches(1.6), Inches(4.0), Inches(4.9), "Вне поселения", "Работа в городе или удалённо. Она желательна и вход ею не ограничен.", "fact")
    card(s, Inches(4.65), Inches(1.6), Inches(4.0), Inches(4.9), "Рядом с домом", "Цех, сервис соседям, своё дело. Спрос заранее не назначается.", "hypo")
    card(s, Inches(8.85), Inches(1.6), Inches(4.0), Inches(4.9), "Не профессия посёлка", "Доставка и пункт выдачи — сервис комфорта, не смена, на которой держится проект.", "fact")
    footer(s, 6, T, "Источник: README и раздел 16. Прогноз местной занятости без договоров не делается.")
    s = new(prs)
    title_bar(s, "Свобода", "Что нельзя сделать обязательным")
    lines = [
        "Духовная практика не обязательна.",
        "Оценки жителя и социального рейтинга нет.",
        "Отказ от кружка не снимает базовый доступ по договору.",
        "Помощь старших добровольна и не заменяет школу, врача и опеку.",
        "Публичность семьи добровольна.",
    ]
    for i, line in enumerate(lines):
        y = Inches(1.55 + i * 1.0)
        rrect(s, Inches(0.5), y, Inches(12.3), Inches(0.85), WHITE)
        add_text(s, Inches(0.8), y, Inches(11.7), Inches(0.85), line, 20, False, INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 7, T, "Источник: кодекс в составе ТЭО и раздел 9. Перечень строк здесь не повторяется.")
    s = new(prs)
    title_bar(s, "Чего на площадке нет", "Честная карта, чтобы не ждать лишнего")
    missing = [("Школа и медицина", "На площадке не подтверждены"), ("Узел вычислений", "Не эксплуатируется"), ("Пожарный проект", "Проектируется"), ("Готовый гектар «под ключ»", "Площадь участков пилота не заполнена"), ("Гарантия дохода", "В документе её нет")]
    for i, (a, b) in enumerate(missing):
        y = Inches(1.5 + i * 1.05)
        add_text(s, Inches(0.55), y, Inches(5.5), Inches(0.8), a, 20, True, FOREST, "Georgia", anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(6.2), y, Inches(6.4), Inches(0.8), b, 18, False, INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 8, T, "Источник: манифест и приложение 1.")
    s = new(prs)
    title_bar(s, "Как попробовать", "Один визит, не контракт")
    add_text(s, Inches(0.55), Inches(1.8), Inches(12), Inches(2.0), "Приехать в общий дом.\nПосмотреть связь, зал и расписание.\nРешить, нужно ли говорить дальше.", 28, False, FOREST, "Georgia")
    add_text(s, Inches(0.55), Inches(4.4), Inches(12), Inches(1.5), "Первые семьи в навигаторе ТЭО названы «пионерами».\nОсобые условия входа в этом комплекте не расписаны: их нет как готового договора.", 18, False, MUTED)
    footer(s, 9, T, "Источник: манифест. «Первые 10 семей — особые условия» в README не равно оферте.")
    s = new(prs)
    title_bar(s, "Рядом с домом", "Что может появиться, если будет спрос")
    card(s, Inches(0.45), Inches(1.6), Inches(6.1), Inches(4.9), "На своей земле семьи", "Сад и дом. Товарное поле на гектар семьи этим слайдом не назначается.", "fact")
    card(s, Inches(6.75), Inches(1.6), Inches(6.1), Inches(4.9), "На соседней земле", "150–200 га на примете. В баланс не входят, пока нет права. Теплица, сад, пасека — меню, не обязанность.", "hypo")
    footer(s, 10, T, "Источник: приложение 8. Земля под цехом под распашку не идёт.")
    s = new(prs)
    title_bar(s, "Если останется вопрос", "Ответ ищите в тексте, не в пересказе")
    add_text(s, Inches(0.55), Inches(1.9), Inches(12), Inches(3.5), "Образ жизни — раздел 17.\nДоходы — раздел 16.\nРасписание дома — приложение 5.\n\nПрактика — критерий истины.", 26, False, FOREST, "Georgia")
    footer(s, 11, T, "Редакция 7.12 · 2 декабря 2026")
    prs.save(os.path.join(OUT, "03_Резидентам.pptx"))

if __name__ == "__main__":
    build_pitch()
    build_investor()
    build_residents()
    print("pptx ok")
