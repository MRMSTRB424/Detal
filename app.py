"""ДетальНайти — одностраничный Flask MVP без хранения заявок.
Локально: python -m pip install "Flask>=3.1,<4" && python app.py
Render: Build: pip install "Flask>=3.1,<4" "gunicorn>=23,<27"
        Start: gunicorn --bind 0.0.0.0:$PORT app:app
"""
import re
from datetime import date
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

# key, label, max length; validated on the server as well as in the browser.
LIMITS = {
    "name": 80, "phone": 40, "email": 254, "vin": 17,
    "article": 100, "make": 80, "model": 80, "year": 4, "part_vin": 500, "part_article": 500, "part_car": 500,
}
MODES = {"vin": "По VIN-коду", "article": "По артикулу", "car": "По автомобилю"}

PAGE = r'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#202124"><title>ДетальНайти — заявка на запчасть</title>
<style>
:root{--ink:#202124;--muted:#686b70;--line:#e1e2e4;--paper:#fff;--ground:#f5f5f6;--accent:#f3a51b;--accent-hover:#df8e08;--radius:12px}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--ground);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}a{color:inherit}header{background:#202124;color:#fff}.nav{width:min(1120px,92%);min-height:68px;margin:auto;display:flex;align-items:center;justify-content:space-between;gap:20px}.brand{font-size:21px;font-weight:760;letter-spacing:-.04em;text-decoration:none}.navlinks{display:flex;gap:26px}.navlinks a{color:#e4e4e5;text-decoration:none;font-size:14px}.navlinks a:hover{color:var(--accent)}main{width:min(1000px,92%);margin:auto}.hero{text-align:center;padding:66px 10px 36px}.eyebrow{font-size:12px;font-weight:750;letter-spacing:.1em;text-transform:uppercase;color:#787b80}.hero h1{max-width:820px;margin:13px auto 12px;font-size:clamp(34px,6vw,58px);line-height:1.08;letter-spacing:-.045em}.hero p{margin:0 auto;color:var(--muted);max-width:620px;font-size:17px}.form-card{max-width:800px;margin:0 auto;background:var(--paper);border:1px solid #e6e6e8;border-radius:var(--radius);padding:clamp(20px,4vw,38px);box-shadow:0 8px 28px #2021240c}.tabs{display:grid;grid-template-columns:repeat(3,1fr);padding:5px;background:#f0f0f1;border-radius:9px;gap:5px;margin:21px 0 25px}.tab{border:0;border-radius:6px;padding:11px 8px;background:transparent;color:#505258;font:650 14px system-ui;cursor:pointer}.tab[aria-selected="true"]{background:#fff;color:var(--ink);box-shadow:0 1px 4px #00000018}.fields{display:grid;grid-template-columns:1fr 1fr;gap:16px}.field{min-width:0}.field.full{grid-column:1/-1}label{display:block;margin:0 0 6px;font-size:14px;font-weight:650}input,textarea{display:block;width:100%;border:1px solid #d5d6d8;background:#fff;border-radius:7px;padding:11px 12px;color:var(--ink);font:inherit;outline:none}textarea{min-height:92px;resize:vertical}input:focus,textarea:focus{border-color:#c68009;box-shadow:0 0 0 3px #f3a51b30}.field-error{color:#ad2920;font-size:13px;margin:4px 0 0}.section-title{margin:24px 0 13px;font-size:15px;font-weight:750}.divider{border:0;border-top:1px solid var(--line);margin:23px 0}.submit{width:100%;margin-top:22px;border:0;border-radius:7px;background:var(--accent);color:#211b10;font:750 16px system-ui;padding:14px;cursor:pointer}.submit:hover{background:var(--accent-hover)}.demo-note{margin:13px 0 0;text-align:center;color:var(--muted);font-size:13px}.alert{margin:0 0 18px;padding:13px 15px;border-radius:7px;background:#fff6df;border:1px solid #f4d38b;color:#5a4214}.alert.success{background:#edf7ed;border-color:#c3dfc5;color:#245329}.examples{padding:55px 0 58px}.examples h2{text-align:center;font-size:28px;letter-spacing:-.03em;margin:7px 0 22px}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card{overflow:hidden;background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 4px 16px #20212408}.card img{display:block;width:100%;height:150px;object-fit:cover;background:#ececee}.card h3{font-size:15px;margin:13px 15px 16px}footer{background:#202124;color:#fff}.foot{width:min(1120px,92%);margin:auto;padding:19px 0;display:flex;justify-content:space-between;gap:12px;color:#d4d4d5;font-size:14px}.foot strong{color:#fff}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}:focus-visible{outline:3px solid #bd7400;outline-offset:2px}@media(max-width:640px){.nav{min-height:60px}.navlinks{gap:14px}.navlinks a{font-size:13px}.hero{padding:43px 2px 27px}.hero p{font-size:15px}.form-card{padding:19px}.fields,.cards{grid-template-columns:1fr}.field.full{grid-column:auto}.cards{gap:12px}.card{display:grid;grid-template-columns:105px 1fr;align-items:center}.card img{height:90px}.card h3{margin:12px}.tabs{gap:3px}.tab{font-size:13px;padding:10px 3px}.examples{padding:43px 0}.foot{flex-wrap:wrap}}
</style></head><body>
<header><nav class="nav" aria-label="Главная навигация"><a class="brand" href="#top">ДетальНайти</a><div class="navlinks"><a href="#top">Главная</a><a href="#request">Оставить заявку</a></div></nav></header>
<main id="top"><section class="hero"><span class="eyebrow">Заявка на поиск автозапчасти</span><h1>Найдите нужную запчасть для своего автомобиля</h1><p>Укажите данные автомобиля и необходимой детали, чтобы оставить заявку на поиск.</p></section>
<section id="request" class="form-card" aria-labelledby="form-title"><span class="eyebrow">Данные для заявки</span><h2 id="form-title" style="font-size:23px;margin:5px 0 0">Как искать запчасть?</h2>
{% if sent %}<div class="alert success" role="status" aria-live="polite"><strong>Заявка проверена и принята в демонстрационном режиме.</strong><br>Данные не сохраняются и не передаются продавцам.</div><a href="{{ url_for('home', _anchor='request') }}">Заполнить ещё одну заявку</a>
{% else %}{% if errors.get('_form') %}<div class="alert" role="alert">{{ errors['_form'] }}</div>{% endif %}
<form method="post" action="{{ url_for('home', _anchor='request') }}" id="request-form" novalidate>
<div class="tabs" role="tablist" aria-label="Способ поиска запчасти">{% for key,label in modes.items() %}<button type="button" role="tab" class="tab" id="tab-{{ key }}" aria-controls="panel-{{ key }}" aria-selected="{{ 'true' if mode == key else 'false' }}" tabindex="{{ '0' if mode == key else '-1' }}" data-mode="{{ key }}">{{ label }}</button>{% endfor %}</div>
<input type="hidden" name="mode" id="mode" value="{{ mode }}">
<div class="mode-panel" id="panel-vin" role="tabpanel" aria-labelledby="tab-vin" {% if mode != 'vin' %}hidden{% endif %}><div class="fields">
<div class="field full"><label for="vin">VIN автомобиля <span aria-hidden="true">*</span></label><input id="vin" name="vin" value="{{ values.get('vin','') }}" maxlength="17" placeholder="Например, XW8ZZZ..." autocomplete="off" {% if mode == 'vin' %}required{% endif %}><p class="field-error" data-error="vin">{{ errors.get('vin','') }}</p></div>
<div class="field full"><label for="part-vin">Какая запчасть нужна? <span aria-hidden="true">*</span></label><textarea id="part-vin" name="part_vin" maxlength="500" placeholder="Название или описание детали" {% if mode == 'vin' %}required{% endif %}>{{ values.get('part_vin','') }}</textarea><p class="field-error" data-error="part_vin">{{ errors.get('part_vin','') }}</p></div></div></div>
<div class="mode-panel" id="panel-article" role="tabpanel" aria-labelledby="tab-article" {% if mode != 'article' %}hidden{% endif %}><div class="fields">
<div class="field full"><label for="article">Артикул детали <span aria-hidden="true">*</span></label><input id="article" name="article" value="{{ values.get('article','') }}" maxlength="100" placeholder="Номер или код детали" {% if mode == 'article' %}required{% endif %}><p class="field-error" data-error="article">{{ errors.get('article','') }}</p></div>
<div class="field full"><label for="part-article">Какая запчасть нужна? <span aria-hidden="true">*</span></label><textarea id="part-article" name="part_article" maxlength="500" placeholder="Название или описание детали" {% if mode == 'article' %}required{% endif %}>{{ values.get('part_article','') }}</textarea><p class="field-error" data-error="part_article">{{ errors.get('part_article','') }}</p></div></div></div>
<div class="mode-panel" id="panel-car" role="tabpanel" aria-labelledby="tab-car" {% if mode != 'car' %}hidden{% endif %}><div class="fields">
<div class="field"><label for="make">Марка автомобиля <span aria-hidden="true">*</span></label><input id="make" name="make" value="{{ values.get('make','') }}" maxlength="80" placeholder="Например, Kia" {% if mode == 'car' %}required{% endif %}><p class="field-error" data-error="make">{{ errors.get('make','') }}</p></div>
<div class="field"><label for="model">Модель автомобиля <span aria-hidden="true">*</span></label><input id="model" name="model" value="{{ values.get('model','') }}" maxlength="80" placeholder="Например, Rio" {% if mode == 'car' %}required{% endif %}><p class="field-error" data-error="model">{{ errors.get('model','') }}</p></div>
<div class="field"><label for="year">Год выпуска <span aria-hidden="true">*</span></label><input id="year" name="year" value="{{ values.get('year','') }}" inputmode="numeric" maxlength="4" placeholder="2018" {% if mode == 'car' %}required{% endif %}><p class="field-error" data-error="year">{{ errors.get('year','') }}</p></div>
<div class="field full"><label for="part-car">Какая запчасть нужна? <span aria-hidden="true">*</span></label><textarea id="part-car" name="part_car" maxlength="500" placeholder="Название или описание детали" {% if mode == 'car' %}required{% endif %}>{{ values.get('part_car','') }}</textarea><p class="field-error" data-error="part_car">{{ errors.get('part_car','') }}</p></div></div></div>
<hr class="divider"><h3 class="section-title">Контактные данные</h3><div class="fields">
<div class="field"><label for="name">Имя <span aria-hidden="true">*</span></label><input id="name" name="name" value="{{ values.get('name','') }}" maxlength="80" autocomplete="name" placeholder="Как к вам обращаться" required><p class="field-error" data-error="name">{{ errors.get('name','') }}</p></div>
<div class="field"><label for="phone">Телефон <span aria-hidden="true">*</span></label><input id="phone" name="phone" value="{{ values.get('phone', '+7') }}" type="tel" maxlength="18" autocomplete="tel" inputmode="tel" placeholder="+7 (___) ___-__-__" aria-describedby="phone-hint" required><p class="field-error" data-error="phone">{{ errors.get('phone','') }}</p></div>
<div class="field full"><label for="email">Электронная почта <span class="hint">(необязательно)</span></label><input id="email" name="email" value="{{ values.get('email','') }}" type="email" maxlength="254" autocomplete="email" placeholder="name@example.com"><p class="field-error" data-error="email">{{ errors.get('email','') }}</p></div></div>
<button class="submit" type="submit">Отправить заявку</button></form>{% endif %}</section>
<section class="examples" aria-labelledby="examples-title"><span class="eyebrow" style="display:block;text-align:center">Примеры</span><h2 id="examples-title">Какие детали можно описать</h2><div class="cards">
<article class="card"><img alt="Фотография автомобильных тормозных колодок" loading="lazy" src="https://object.pscloud.io/cms/cms/Uploads/image_O4wrbp.png"><h3>Тормозной диск и суппорт</h3></article>
<article class="card"><img alt="Фотография автомобильного масляного фильтра" loading="lazy" src="https://oilnn.ru/wa-data/public/shop/products/82/04/20482/images/2192/2192.970.jpg"><h3>Масляный фильтр</h3></article>
<article class="card"><img alt="Фотография бокового зеркала автомобиля" loading="lazy" src="https://tuningstock.ru/image/cache/catalog/4601/whatsappimage2023-02-09at10.10.55%281%29-900x600.jpeg"><h3>Левое боковое зеркало</h3></article></div></section></main>
<footer><div class="foot"><strong>ДетальНайти</strong><span>Демонстрационный проект</span></div></footer>
<script>
(() => {
 const form = document.querySelector('#request-form');
 if (!form) return;
 const tabs = [...document.querySelectorAll('[role="tab"]')];
 const modeInput = document.querySelector('#mode');
 function activate(mode, focusTab=false) {
   modeInput.value = mode;
   tabs.forEach(tab => {
     const active = tab.dataset.mode === mode;
     tab.setAttribute('aria-selected', String(active));
     tab.tabIndex = active ? 0 : -1;
     document.getElementById(tab.getAttribute('aria-controls')).hidden = !active;
     document.getElementById(tab.getAttribute('aria-controls')).querySelectorAll('input,textarea').forEach(field => { field.required = active; field.disabled = !active; });
     if (active && focusTab) tab.focus();
   });
 }
 tabs.forEach((tab, index) => {
   tab.addEventListener('click', () => activate(tab.dataset.mode));
   tab.addEventListener('keydown', event => {
     if (!['ArrowRight','ArrowLeft','Home','End'].includes(event.key)) return;
     event.preventDefault();
     const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length-1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
     activate(tabs[next].dataset.mode, true);
   });
 });
 activate(modeInput.value);
 // Автоматический код России +7 и форматирование номера при вводе.
 const phoneInput = form.elements.namedItem('phone');
 function formatRussianPhone(raw) {
   let digits = raw.replace(/\D/g, '');
   if (digits.startsWith('7') || digits.startsWith('8')) digits = digits.slice(1);
   digits = digits.slice(0, 10);
   let result = '+7';
   if (digits.length) result += ' (' + digits.slice(0, 3);
   if (digits.length >= 3) result += ')';
   if (digits.length > 3) result += ' ' + digits.slice(3, 6);
   if (digits.length > 6) result += '-' + digits.slice(6, 8);
   if (digits.length > 8) result += '-' + digits.slice(8, 10);
   return result;
 }
 phoneInput.addEventListener('focus', () => {
   if (!phoneInput.value.trim()) phoneInput.value = '+7';
 });
 phoneInput.addEventListener('input', () => {
   phoneInput.value = formatRussianPhone(phoneInput.value);
   phoneInput.setSelectionRange(phoneInput.value.length, phoneInput.value.length);
 });
 if (phoneInput.value.trim()) phoneInput.value = formatRussianPhone(phoneInput.value);
 // Клиентская проверка с ясными сообщениями; сервер повторяет её независимо.
 form.addEventListener('submit', event => {
   document.querySelectorAll('.field-error').forEach(el => el.textContent = '');
   const mode = modeInput.value;
   const required = mode === 'vin' ? ['vin','part_vin'] : mode === 'article' ? ['article','part_article'] : ['make','model','year','part_car'];
   required.push('name','phone');
   const errors = {};
   for (const key of required) {
     const input = form.elements.namedItem(key);
     if (!input.value.trim()) errors[key] = 'Заполните это поле.';
   }
   const phone = form.elements.namedItem('phone').value.trim();
   const phoneDigits = phone.replace(/\D/g, '');
   if (phoneDigits.length !== 11 || phoneDigits[0] !== '7') {
     errors.phone = 'Введите корректный российский номер: +7 (900) 123-45-67.';
   }
   const email = form.elements.namedItem('email').value.trim();
   if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) errors.email = 'Проверьте адрес электронной почты.';
   if (mode === 'car') {
     const year = form.elements.namedItem('year').value.trim();
     if (year && (!/^\d{4}$/.test(year) || Number(year) < 1900 || Number(year) > new Date().getFullYear()+1)) errors.year = 'Укажите корректный год выпуска.';
   }
   for (const [key, message] of Object.entries(errors)) {
     const target = document.querySelector(`[data-error="${key}"]`);
     if (target) target.textContent = message;
   }
   if (Object.keys(errors).length) {
     event.preventDefault();
     const first = form.elements.namedItem(Object.keys(errors)[0]);
     if (first) first.focus();
   }
 });
})();
</script></body></html>'''


def validate(values, mode):
    errors = {}
    if mode not in MODES:
        errors["_form"] = "Выберите способ поиска запчасти."
        mode = "vin"
    active = {"vin": ["vin", "part_vin"], "article": ["article", "part_article"],
              "car": ["make", "model", "year", "part_car"]}[mode]
    required = active + ["name", "phone"]
    for key, limit in LIMITS.items():
        if key in required + ["email"] and len(values.get(key, "")) > limit:
            errors[key] = f"Допустимо не более {limit} символов."
    for key in required:
        if not values.get(key, "").strip():
            errors[key] = "Заполните это поле."
    phone = values.get("phone", "").strip()
    phone_digits = re.sub(r"\D", "", phone)
    # Принимаем российский номер в формате +7, 7 или 8 и приводим к +7.
    national_digits = phone_digits[1:] if phone_digits.startswith(("7", "8")) else phone_digits
    if len(national_digits) != 10 or not national_digits.isdigit():
        errors["phone"] = "Введите корректный российский номер: +7 (900) 123-45-67."
    else:
        values["phone"] = f"+7 ({national_digits[:3]}) {national_digits[3:6]}-{national_digits[6:8]}-{national_digits[8:10]}"
    email = values.get("email", "").strip()
    if email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        errors["email"] = "Проверьте адрес электронной почты."
    if mode == "car":
        year = values.get("year", "").strip()
        if year and (not re.fullmatch(r"\d{4}", year) or not 1900 <= int(year) <= date.today().year + 1):
            errors["year"] = "Укажите корректный год выпуска."
    return mode, errors


@app.route("/", methods=["GET", "POST"])
def home():
    values, errors = {}, {}
    mode = "vin"
    if request.method == "POST":
        values = {key: request.form.get(key, "").strip() for key in LIMITS}
        mode, errors = validate(values, request.form.get("mode", ""))
        if not errors:
            # No data is stored or sent; only a clean demo confirmation is shown.
            return redirect(url_for("home", sent="1", _anchor="request"), code=303)
    sent = request.method == "GET" and request.args.get("sent") == "1"
    return render_template_string(PAGE, values=values, errors=errors, mode=mode,
                                  modes=MODES, sent=sent), 422 if errors else 200


if __name__ == "__main__":
    app.run(debug=False)

