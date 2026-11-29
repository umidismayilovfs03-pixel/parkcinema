from flask import Flask, render_template, session, redirect, request, url_for, jsonify, abort, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from datetime import date, timedelta
import os
import re
import secrets
import click

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
# Gizli açar koda yazılmır: SECRET_KEY mühit dəyişənindən oxunur.
# Təyin edilməyibsə, hər işə salınmada təsadüfi açar yaradılır
# (bu halda server yenidən başladılanda hamı hesabdan çıxmış olur).
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # yüklənən şəkil ən çox 5 MB
DB_NAME = os.path.join(BASE_DIR, 'database.db')

# ========== 3-LANGUAGE TRANSLATION SYSTEM (AZ, EN, RU) ==========

LANGUAGES = {
    'az': 'AZE',
    'en': 'EN',
    'ru': 'RU',
}

FLAG_FILES = {
    'az': 'media/azerbaijan-flag-gradient-button-circle_78370-1099.avif',
    'en': 'media/english-language-button-7315218.webp',
    'ru': 'media/ru.svg',
}

TRANSLATIONS = {
    'az': {
        'nav_home': 'Ana səhifə',
        'nav_cinemas': 'Kinoteatrlar',
        'nav_faq': 'FAQ',
        'nav_contact': 'Əlaqə',
        'nav_login': 'Daxil ol ↗',
        'nav_login_short': 'Daxil ol',
        'nav_logout': 'Çıxış',
        'lang_label': 'AZE',
        'hero_kicker': 'PARK CINEMA • KİNO TƏCRÜBƏSİ',
        'hero_title_1': 'Hekayələr',
        'hero_title_2': 'burada',
        'hero_title_span': 'canlanır.',
        'hero_sub': 'Sevdiyin filmləri böyük ekranda izlə.',
        'hero_cta': 'Filmlərə bax →',
        'filter_cinema': 'Kinoteatr',
        'filter_all_cinemas': 'Bütün kinoteatrlar',
        'filter_date': 'Tarix',
        'filter_search': 'Axtar',
        'films_kicker': 'BÖYÜK EKRANDA',
        'films_heading': 'Filmlər',
        'tab_all': 'Hamısı',
        'tab_soon': 'Tezliklə',
        'badge_premiere': 'PREMYERA',
        'badge_soon': 'TEZLİKLƏ',
        'badge_family': 'AİLƏ ÜÇÜN',
        'btn_sessions': 'Seansları seç',
        'btn_details': 'Ətraflı',
        'footer_demo': '© 2026 Park Cinema — demo layihə',
        'footer_rights': '© Park Cinema 2026. Bütün hüquqlar qorunur.',
        'session_msg_prefix': 'Seçiminiz:',
        'session_msg_suffix': 'Nümunə layihədə real seans cədvəli yoxdur.',
        'ticket_alert': 'Bilet sifarişi üçün rəsmi Park Cinema saytına keçin: https://new.parkcinema.az/az',
        # Cinemas page
        'cinemas_kicker': 'BİZİM MƏKANLAR',
        'cinemas_title': 'Kinoteatrlarımız',
        'cinemas_sub': 'Sənə yaxın kinoteatrı seç.',
        'open_map': 'Xəritədə aç ↗',
        # Contact page
        'contact_title': 'Əlaqə',
        'contact_tickets': 'Bilet sifarişi üçün',
        'contact_ads': 'Kinoda reklam yerləşdirmək üçün',
        'contact_corp': 'Hədiyyəlik və korporativ biletlər üçün',
        'contact_email': 'E-mail ilə əlaqə',
        'contact_best': 'Kinonun ən yaxşı ünvanı!',
        'contact_follow': 'Bizi izləyin',
        'contact_terms': 'Hüquqi Şərtlər',
        'contact_privacy': 'Məxfilik Siyasəti',
        # FAQ page
        'faq_title': 'FAQ',
        'faq_sub': 'Park Cinema haqqında ən çox verilən sualların cavabları. Axtardığın cavabı aşağıdan tapa bilərsən.',
        'faq_search_ph': 'Sual axtar...',
        'faq_empty': 'Axtarışa uyğun sual tapılmadı.',
        # Sign page
        'sign_welcome': 'Xoş gəlmisiniz!',
        'sign_sub': 'Park Cinema hesabınıza daxil olun',
        'sign_tab_login': 'Giriş',
        'sign_tab_register': 'Qeydiyyat',
        'sign_phone': 'Telefon nömrəsi',
        'sign_password': 'Şifrə',
        'sign_name': 'Ad və soyad',
        'sign_email': 'E-mail',
        'sign_remember': 'Məni xatırla',
        'sign_forgot': 'Şifrəni unutdum?',
        'sign_btn_login': 'Daxil ol',
        'sign_btn_register': 'Hesab yarat',
        'sign_btn_recover': 'Şifrəni bərpa et',
        'sign_back_login': 'Girişə qayıt',
        'sign_show': 'Göstər',
        'sign_hide': 'Gizlət',
        'sign_title_register': 'Hesab yaradın',
        'sign_sub_register': 'Park Cinema ailəsinə qoşulun',
        'sign_title_forgot': 'Şifrəni unutmusunuz?',
        'sign_sub_forgot': 'E-mail ünvanınızı daxil edin',
        'sign_login_id': 'Telefon nömrəsi və ya e-mail',
        'nav_hello': 'Salam',
        # Flash messages
        'msg_welcome': 'Xoş gəldiniz, {name}!',
        'msg_login_failed': 'Telefon/e-mail və ya şifrə yanlışdır!',
        'msg_fill_all': 'Bütün sahələri doldurun!',
        'msg_bad_phone': 'Telefon nömrəsi düzgün deyil! Nümunə: +994 50 123 45 67',
        'msg_bad_email': 'E-mail ünvanı düzgün deyil!',
        'msg_short_password': 'Şifrə ən azı 6 simvol olmalıdır!',
        'msg_registered': 'Qeydiyyat uğurlu! İndi daxil ola bilərsiniz.',
        'msg_exists': 'Bu telefon nömrəsi və ya e-mail artıq qeydiyyatdan keçib!',
        'msg_logged_out': 'Hesabdan çıxış edildi.',
        'msg_login_required': 'Zəhmət olmasa əvvəlcə daxil olun!',
        'msg_order_ok': 'Sifarişiniz qəbul edildi!',
        'msg_forgot_sent': 'Bu e-mail qeydiyyatdadırsa, şifrə bərpası üçün təlimat göndəriləcək. (Demo layihədə real e-mail xidməti qoşulmayıb.)',
        # Yeni səhifələr (film, oturacaq, biletlər, aksiyalar, əlaqə formu)
        'nav_admin': 'Admin',
        'msg_no_access': 'Bu səhifəyə yalnız admin daxil ola bilər!',
        'nav_guide': 'Bələdçi',
        'nav_promotions': 'Aksiyalar',
        'nav_tickets': 'Biletlərim',
        'film_about': 'Film haqqında',
        'film_duration': 'Müddət',
        'film_minutes': 'dəq',
        'film_formats': 'Format',
        'film_trailer': 'Treyler',
        'film_trailer_soon': 'Treyler tezliklə əlavə olunacaq',
        'film_sessions': 'Seanslar',
        'film_sessions_hint': 'Kinoteatrı və tarixi seç, sonra seansın saatına kliklə.',
        'film_premiere_in': 'Premyeraya qalıb',
        'film_premiere_date': 'Premyera tarixi',
        'film_back': '← Filmlərə qayıt',
        'cd_days': 'gün',
        'cd_hours': 'saat',
        'cd_min': 'dəq',
        'cd_sec': 'san',
        'cd_started': 'Premyera başladı!',
        'seats_title': 'Oturacaq seçimi',
        'seats_screen': 'EKRAN',
        'seats_free': 'Boş',
        'seats_taken': 'Tutulub',
        'seats_selected': 'Seçilib',
        'seats_vip': 'VIP',
        'seats_your': 'Seçdiyin yerlər',
        'seats_none': 'Hələ yer seçilməyib',
        'seats_total': 'Cəmi',
        'seats_buy': 'Sifariş et',
        'seats_login': 'Sifariş üçün daxil ol ↗',
        'seats_back': '← Filmə qayıt',
        'seats_price_note': 'Standart yer — 8 AZN, VIP yer (H sırası) — 12 AZN',
        'msg_bad_session': 'Belə seans tapılmadı!',
        'msg_no_seats': 'Ən azı bir yer seçin!',
        'msg_seats_taken': 'Seçdiyiniz yerlərdən biri artıq tutulub. Zəhmət olmasa yenidən seçin.',
        'tickets_title': 'Biletlərim',
        'tickets_sub': 'Aldığın bütün biletlər burada saxlanılır.',
        'tickets_empty': 'Hələ bilet almamısan.',
        'tickets_seats': 'Yerlər',
        'tickets_order': 'Sifariş',
        'promo_kicker': 'XÜSUSİ TƏKLİFLƏR',
        'promo_title': 'Aksiyalar',
        'promo_sub': 'Kinoya daha sərfəli get.',
        'promo_more': 'Ətraflı →',
        'promo_book': 'Bilet al →',
        'contact_form_title': 'Bizə yazın',
        'contact_name': 'Adın',
        'contact_message': 'Mesaj',
        'contact_send': 'Göndər',
        'msg_contact_ok': 'Mesajın göndərildi. Təşəkkür edirik!',
    },
    'en': {
        'nav_home': 'Home',
        'nav_cinemas': 'Cinemas',
        'nav_faq': 'FAQ',
        'nav_contact': 'Contact',
        'nav_login': 'Sign In ↗',
        'nav_login_short': 'Sign In',
        'nav_logout': 'Log Out',
        'lang_label': 'EN',
        'hero_kicker': 'PARK CINEMA • CINEMA EXPERIENCE',
        'hero_title_1': 'Stories',
        'hero_title_2': 'come',
        'hero_title_span': 'alive here.',
        'hero_sub': 'Watch your favorite movies on the big screen.',
        'hero_cta': 'Browse Movies →',
        'filter_cinema': 'Cinema',
        'filter_all_cinemas': 'All Cinemas',
        'filter_date': 'Date',
        'filter_search': 'Search',
        'films_kicker': 'ON THE BIG SCREEN',
        'films_heading': 'Movies',
        'tab_all': 'All',
        'tab_soon': 'Coming Soon',
        'badge_premiere': 'PREMIERE',
        'badge_soon': 'COMING SOON',
        'badge_family': 'FOR FAMILY',
        'btn_sessions': 'Choose Sessions',
        'btn_details': 'Details',
        'footer_demo': '© 2026 Park Cinema — demo project',
        'footer_rights': '© Park Cinema 2026. All rights reserved.',
        'session_msg_prefix': 'Your selection:',
        'session_msg_suffix': 'No live session schedule in this demo project.',
        'ticket_alert': 'For ticket booking, visit the official Park Cinema website: https://new.parkcinema.az/en',
        # Cinemas page
        'cinemas_kicker': 'OUR LOCATIONS',
        'cinemas_title': 'Our Cinemas',
        'cinemas_sub': 'Choose the cinema closest to you.',
        'open_map': 'Open on Map ↗',
        # Contact page
        'contact_title': 'Contact',
        'contact_tickets': 'For Ticket Booking',
        'contact_ads': 'For Cinema Advertising',
        'contact_corp': 'For Gift & Corporate Tickets',
        'contact_email': 'Contact via E-mail',
        'contact_best': 'The best destination for cinema!',
        'contact_follow': 'Follow Us',
        'contact_terms': 'Legal Terms',
        'contact_privacy': 'Privacy Policy',
        # FAQ page
        'faq_title': 'FAQ',
        'faq_sub': 'Answers to the most frequently asked questions about Park Cinema. Find what you need below.',
        'faq_search_ph': 'Search questions...',
        'faq_empty': 'No matching questions found.',
        # Sign page
        'sign_welcome': 'Welcome!',
        'sign_sub': 'Sign in to your Park Cinema account',
        'sign_tab_login': 'Sign In',
        'sign_tab_register': 'Register',
        'sign_phone': 'Phone Number',
        'sign_password': 'Password',
        'sign_name': 'Full Name',
        'sign_email': 'E-mail',
        'sign_remember': 'Remember me',
        'sign_forgot': 'Forgot password?',
        'sign_btn_login': 'Sign In',
        'sign_btn_register': 'Create Account',
        'sign_btn_recover': 'Reset Password',
        'sign_back_login': 'Back to Sign In',
        'sign_show': 'Show',
        'sign_hide': 'Hide',
        'sign_title_register': 'Create an Account',
        'sign_sub_register': 'Join the Park Cinema family',
        'sign_title_forgot': 'Forgot your password?',
        'sign_sub_forgot': 'Enter your e-mail address',
        'sign_login_id': 'Phone number or e-mail',
        'nav_hello': 'Hi',
        # Flash messages
        'msg_welcome': 'Welcome, {name}!',
        'msg_login_failed': 'Wrong phone/e-mail or password!',
        'msg_fill_all': 'Please fill in all fields!',
        'msg_bad_phone': 'Invalid phone number! Example: +994 50 123 45 67',
        'msg_bad_email': 'Invalid e-mail address!',
        'msg_short_password': 'Password must be at least 6 characters!',
        'msg_registered': 'Registration successful! You can sign in now.',
        'msg_exists': 'This phone number or e-mail is already registered!',
        'msg_logged_out': 'You have been logged out.',
        'msg_login_required': 'Please sign in first!',
        'msg_order_ok': 'Your order has been received!',
        'msg_forgot_sent': 'If this e-mail is registered, password reset instructions will be sent. (No real e-mail service in this demo.)',
        # Yeni səhifələr (film, oturacaq, biletlər, aksiyalar, əlaqə formu)
        'nav_admin': 'Admin',
        'msg_no_access': 'Only admins can open this page!',
        'nav_guide': 'Guide',
        'nav_promotions': 'Promotions',
        'nav_tickets': 'My Tickets',
        'film_about': 'About the film',
        'film_duration': 'Duration',
        'film_minutes': 'min',
        'film_formats': 'Format',
        'film_trailer': 'Trailer',
        'film_trailer_soon': 'Trailer coming soon',
        'film_sessions': 'Showtimes',
        'film_sessions_hint': 'Choose a cinema and a date, then click a showtime.',
        'film_premiere_in': 'Premiere in',
        'film_premiere_date': 'Premiere date',
        'film_back': '← Back to movies',
        'cd_days': 'days',
        'cd_hours': 'hrs',
        'cd_min': 'min',
        'cd_sec': 'sec',
        'cd_started': 'The premiere has started!',
        'seats_title': 'Choose your seats',
        'seats_screen': 'SCREEN',
        'seats_free': 'Available',
        'seats_taken': 'Taken',
        'seats_selected': 'Selected',
        'seats_vip': 'VIP',
        'seats_your': 'Your seats',
        'seats_none': 'No seats selected yet',
        'seats_total': 'Total',
        'seats_buy': 'Book now',
        'seats_login': 'Sign in to book ↗',
        'seats_back': '← Back to the film',
        'seats_price_note': 'Standard seat — 8 AZN, VIP seat (row H) — 12 AZN',
        'msg_bad_session': 'Session not found!',
        'msg_no_seats': 'Please select at least one seat!',
        'msg_seats_taken': 'One of the selected seats is already taken. Please choose again.',
        'tickets_title': 'My Tickets',
        'tickets_sub': 'All your tickets are kept here.',
        'tickets_empty': "You don't have any tickets yet.",
        'tickets_seats': 'Seats',
        'tickets_order': 'Order',
        'promo_kicker': 'SPECIAL OFFERS',
        'promo_title': 'Promotions',
        'promo_sub': 'Go to the movies for less.',
        'promo_more': 'Learn more →',
        'promo_book': 'Buy tickets →',
        'contact_form_title': 'Write to us',
        'contact_name': 'Your name',
        'contact_message': 'Message',
        'contact_send': 'Send',
        'msg_contact_ok': 'Your message has been sent. Thank you!',
    },
    'ru': {
        'nav_home': 'Главная',
        'nav_cinemas': 'Кинотеатры',
        'nav_faq': 'FAQ',
        'nav_contact': 'Контакты',
        'nav_login': 'Войти ↗',
        'nav_login_short': 'Войти',
        'nav_logout': 'Выйти',
        'lang_label': 'RU',
        'hero_kicker': 'PARK CINEMA • МИР КИНО',
        'hero_title_1': 'Истории',
        'hero_title_2': 'оживают',
        'hero_title_span': 'здесь.',
        'hero_sub': 'Смотрите любимые фильмы на большом экране.',
        'hero_cta': 'Смотреть фильмы →',
        'filter_cinema': 'Кинотеатр',
        'filter_all_cinemas': 'Все кинотеатры',
        'filter_date': 'Дата',
        'filter_search': 'Поиск',
        'films_kicker': 'НА БОЛЬШОМ ЭКРАНЕ',
        'films_heading': 'Фильмы',
        'tab_all': 'Все',
        'tab_soon': 'Скоро',
        'badge_premiere': 'ПРЕМЬЕРА',
        'badge_soon': 'СКОРО',
        'badge_family': 'ДЛЯ СЕМЬИ',
        'btn_sessions': 'Выбрать сеансы',
        'btn_details': 'Подробнее',
        'footer_demo': '© 2026 Park Cinema — демо-проект',
        'footer_rights': '© Park Cinema 2026. Все права защищены.',
        'session_msg_prefix': 'Ваш выбор:',
        'session_msg_suffix': 'В демо-проекте нет актуального расписания сеансов.',
        'ticket_alert': 'Для покупки билетов перейдите на официальный сайт Park Cinema: https://new.parkcinema.az/ru',
        # Cinemas page
        'cinemas_kicker': 'НАШИ ЗАЛЫ',
        'cinemas_title': 'Наши кинотеатры',
        'cinemas_sub': 'Выберите ближайший к вам кинотеатр.',
        'open_map': 'Открыть на карте ↗',
        # Contact page
        'contact_title': 'Контакты',
        'contact_tickets': 'Для заказа билетов',
        'contact_ads': 'Для размещения рекламы в кино',
        'contact_corp': 'Подарочные и корпоративные билеты',
        'contact_email': 'Связаться по e-mail',
        'contact_best': 'Лучший адрес кино!',
        'contact_follow': 'Подписывайтесь на нас',
        'contact_terms': 'Правовые условия',
        'contact_privacy': 'Политика конфиденциальности',
        # FAQ page
        'faq_title': 'FAQ',
        'faq_sub': 'Ответы на самые частые вопросы о Park Cinema. Найдите нужный ответ ниже.',
        'faq_search_ph': 'Поиск вопроса...',
        'faq_empty': 'Подходящих вопросов не найдено.',
        # Sign page
        'sign_welcome': 'Добро пожаловать!',
        'sign_sub': 'Войдите в свой аккаунт Park Cinema',
        'sign_tab_login': 'Вход',
        'sign_tab_register': 'Регистрация',
        'sign_phone': 'Номер телефона',
        'sign_password': 'Пароль',
        'sign_name': 'Имя и фамилия',
        'sign_email': 'E-mail',
        'sign_remember': 'Запомнить меня',
        'sign_forgot': 'Забыли пароль?',
        'sign_btn_login': 'Войти',
        'sign_btn_register': 'Создать аккаунт',
        'sign_btn_recover': 'Восстановить пароль',
        'sign_back_login': 'Вернуться ко входу',
        'sign_show': 'Показать',
        'sign_hide': 'Скрыть',
        'sign_title_register': 'Создайте аккаунт',
        'sign_sub_register': 'Присоединяйтесь к Park Cinema',
        'sign_title_forgot': 'Забыли пароль?',
        'sign_sub_forgot': 'Введите ваш e-mail',
        'sign_login_id': 'Номер телефона или e-mail',
        'nav_hello': 'Привет',
        # Flash messages
        'msg_welcome': 'Добро пожаловать, {name}!',
        'msg_login_failed': 'Неверный телефон/e-mail или пароль!',
        'msg_fill_all': 'Заполните все поля!',
        'msg_bad_phone': 'Неверный номер телефона! Пример: +994 50 123 45 67',
        'msg_bad_email': 'Неверный адрес e-mail!',
        'msg_short_password': 'Пароль должен содержать не менее 6 символов!',
        'msg_registered': 'Регистрация прошла успешно! Теперь вы можете войти.',
        'msg_exists': 'Этот номер телефона или e-mail уже зарегистрирован!',
        'msg_logged_out': 'Вы вышли из аккаунта.',
        'msg_login_required': 'Пожалуйста, сначала войдите!',
        'msg_order_ok': 'Ваш заказ принят!',
        'msg_forgot_sent': 'Если этот e-mail зарегистрирован, инструкции по восстановлению будут отправлены. (В демо-проекте нет реальной почтовой службы.)',
        # Yeni səhifələr (film, oturacaq, biletlər, aksiyalar, əlaqə formu)
        'nav_admin': 'Админ',
        'msg_no_access': 'Эта страница доступна только администратору!',
        'nav_guide': 'Руководство',
        'nav_promotions': 'Акции',
        'nav_tickets': 'Мои билеты',
        'film_about': 'О фильме',
        'film_duration': 'Длительность',
        'film_minutes': 'мин',
        'film_formats': 'Формат',
        'film_trailer': 'Трейлер',
        'film_trailer_soon': 'Трейлер скоро появится',
        'film_sessions': 'Сеансы',
        'film_sessions_hint': 'Выберите кинотеатр и дату, затем нажмите на время сеанса.',
        'film_premiere_in': 'До премьеры',
        'film_premiere_date': 'Дата премьеры',
        'film_back': '← Назад к фильмам',
        'cd_days': 'дн',
        'cd_hours': 'ч',
        'cd_min': 'мин',
        'cd_sec': 'сек',
        'cd_started': 'Премьера началась!',
        'seats_title': 'Выбор мест',
        'seats_screen': 'ЭКРАН',
        'seats_free': 'Свободно',
        'seats_taken': 'Занято',
        'seats_selected': 'Выбрано',
        'seats_vip': 'VIP',
        'seats_your': 'Ваши места',
        'seats_none': 'Места ещё не выбраны',
        'seats_total': 'Итого',
        'seats_buy': 'Забронировать',
        'seats_login': 'Войдите, чтобы забронировать ↗',
        'seats_back': '← Назад к фильму',
        'seats_price_note': 'Стандартное место — 8 AZN, VIP-место (ряд H) — 12 AZN',
        'msg_bad_session': 'Сеанс не найден!',
        'msg_no_seats': 'Выберите хотя бы одно место!',
        'msg_seats_taken': 'Одно из выбранных мест уже занято. Пожалуйста, выберите снова.',
        'tickets_title': 'Мои билеты',
        'tickets_sub': 'Здесь хранятся все ваши билеты.',
        'tickets_empty': 'У вас пока нет билетов.',
        'tickets_seats': 'Места',
        'tickets_order': 'Заказ',
        'promo_kicker': 'СПЕЦПРЕДЛОЖЕНИЯ',
        'promo_title': 'Акции',
        'promo_sub': 'Ходите в кино выгоднее.',
        'promo_more': 'Подробнее →',
        'promo_book': 'Купить билет →',
        'contact_form_title': 'Напишите нам',
        'contact_name': 'Ваше имя',
        'contact_message': 'Сообщение',
        'contact_send': 'Отправить',
        'msg_contact_ok': 'Ваше сообщение отправлено. Спасибо!',
    },
}


# ========== MƏZMUN: FİLMLƏR, KİNOTEATRLAR, AKSİYALAR, FAQ ==========
# Bu məlumatlar bazada saxlanılır və admin panelindən idarə olunur.
# Başlanğıc məzmun seed.py faylındadır.
# Aşağıdakı CONTENT siyahısı hər bölmənin hansı sahələrdən ibarət olduğunu deyir.
# Admin formu və bazadakı cədvəl avtomatik olaraq bu siyahıdan qurulur.

POSTER_COLORS = [('p1', 'Qırmızı'), ('p2', 'Mavi'), ('p3', 'Tünd bənövşəyi'),
                 ('p4', 'Sarı-yaşıl'), ('p5', 'Bənövşəyi'), ('p6', 'Narıncı')]
BADGES = [('', 'Yoxdur (formatı göstər)'), ('badge_premiere', 'PREMYERA'),
          ('badge_soon', 'TEZLİKLƏ'), ('badge_family', 'AİLƏ ÜÇÜN')]
FILM_STATUS = [('now', 'Ekranda — bilet satılır'), ('soon', 'Tezliklə — geri sayım'),
               ('hidden', 'Gizli — saytda görünmür')]
YES_NO = [('yes', 'Bəli'), ('no', 'Xeyr')]
PROMO_BUTTONS = [('promo_more', 'Ətraflı →'), ('promo_book', 'Bilet al →')]


def F(name, label, kind, options=None, required=False, hint=''):
    """Bir form sahəsi: ad, başlıq, növ, seçimlər, məcburidirmi, kömək mətni."""
    return {'name': name, 'label': label, 'type': kind, 'options': options,
            'required': required, 'hint': hint}

# Sahə növləri:
#   i18n / i18n_textarea — 3 dildə mətn (bazada name_az, name_en, name_ru)
#   text / textarea / number / select / datetime / url / image

CONTENT = {
    'films': {
        'title': 'Filmlər', 'singular': 'Film', 'icon': '🎬', 'list_field': 'title',
        'fields': [
            F('title', 'Filmin adı', 'i18n', required=True),
            F('meta', 'Janr və yaş', 'i18n', hint='Məsələn: Macəra · 16+'),
            F('description', 'Film haqqında', 'i18n_textarea'),
            F('status', 'Status', 'select', FILM_STATUS),
            F('poster_text', 'Poster üzərindəki yazı', 'textarea', hint='Yeni sətir üçün Enter bas'),
            F('poster', 'Poster rəngi', 'select', POSTER_COLORS),
            F('badge', 'Poster nişanı', 'select', BADGES),
            F('duration', 'Müddət (dəqiqə)', 'number'),
            F('formats', 'Format', 'text', hint='Məsələn: 2D • 3D'),
            F('premiere', 'Premyera vaxtı', 'datetime', hint='"Tezliklə" filmləri üçün məcburidir'),
            F('trailer', 'YouTube video ID', 'text', hint='youtube.com/watch?v=XXXX ünvanındakı XXXX hissəsi'),
            F('sort_order', 'Sıra nömrəsi', 'number', hint='Kiçik nömrə əvvəldə göstərilir'),
        ],
    },
    'cinemas': {
        'title': 'Kinoteatrlar', 'singular': 'Kinoteatr', 'icon': '🏢', 'list_field': 'name',
        'fields': [
            F('name', 'Ad', 'text', required=True),
            F('address', 'Ünvan', 'i18n', required=True),
            F('hours', 'İş saatları', 'text', hint='Məsələn: 10:00 - 01:00'),
            F('phone', 'Telefon', 'text'),
            F('map_url', 'Xəritə linki', 'url', hint='https://maps.google.com/?q=...'),
            F('sells_tickets', 'Saytda bilet satılır?', 'select', YES_NO),
            F('sort_order', 'Sıra nömrəsi', 'number'),
        ],
    },
    'promotions': {
        'title': 'Aksiyalar', 'singular': 'Aksiya', 'icon': '🎁', 'list_field': 'title',
        'fields': [
            F('title', 'Başlıq', 'i18n', required=True),
            F('text', 'Mətn', 'i18n_textarea'),
            F('image', 'Şəkil', 'image', hint='Şəkil seç və ya yenisini yüklə'),
            F('icon', 'Emoji (şəkil yoxdursa)', 'text', hint='Məsələn: 🍿'),
            F('color', 'Fon rəngi', 'select', POSTER_COLORS),
            F('link_url', 'Düymənin linki', 'url', hint='Məsələn: /#films və ya https://...'),
            F('button', 'Düymənin yazısı', 'select', PROMO_BUTTONS),
            F('sort_order', 'Sıra nömrəsi', 'number'),
        ],
    },
    'faqs': {
        'title': 'FAQ', 'singular': 'Sual', 'icon': '❓', 'list_field': 'question',
        'fields': [
            F('question', 'Sual', 'i18n', required=True),
            F('answer', 'Cavab', 'i18n_textarea', required=True),
            F('sort_order', 'Sıra nömrəsi', 'number'),
        ],
    },
}

LANG_CODES = ['az', 'en', 'ru']
IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'avif', 'gif', 'svg'}
MEDIA_DIR = os.path.join(BASE_DIR, 'static', 'media')


def content_columns(kind):
    """Bölmənin bazadakı sütunları: {'title_az': 'TEXT', 'duration': 'INTEGER', ...}"""
    columns = {}
    for field in CONTENT[kind]['fields']:
        if field['type'].startswith('i18n'):
            for code in LANG_CODES:
                columns[f"{field['name']}_{code}"] = 'TEXT'
        elif field['type'] == 'number':
            columns[field['name']] = 'INTEGER'
        else:
            columns[field['name']] = 'TEXT'
    return columns


def seed_to_values(kind, item):
    """seed.py-dəki bir elementi bazanın sütunlarına çevirir."""
    values = {}
    for field in CONTENT[kind]['fields']:
        value = item.get(field['name'], '')
        if field['type'].startswith('i18n'):
            for code in LANG_CODES:
                values[f"{field['name']}_{code}"] = value.get(code, '') if value else ''
        else:
            values[field['name']] = value
    return values


def list_rows(kind, where='', params=()):
    conn = get_db()
    rows = conn.execute(f'SELECT * FROM {kind} {where} ORDER BY sort_order, id', params).fetchall()
    conn.close()
    return rows


def get_row(kind, item_id):
    conn = get_db()
    row = conn.execute(f'SELECT * FROM {kind} WHERE id = ?', (item_id,)).fetchone()
    conn.close()
    return row


def loc(row, field):
    """Sətrin cari dildəki mətni. Tərcümə yoxdursa, azərbaycanca göstərilir."""
    lang = current_lang()
    return row[f'{field}_{lang}'] or row[f'{field}_az'] or ''


app.jinja_env.globals['loc'] = loc


def media_files():
    """static/media qovluğundakı şəkillər (admin formundakı seçim üçün)."""
    if not os.path.isdir(MEDIA_DIR):
        return []
    return sorted('media/' + name for name in os.listdir(MEDIA_DIR)
                  if name.rsplit('.', 1)[-1].lower() in IMAGE_EXTENSIONS)


def save_upload(file):
    """Yüklənən şəkli static/media-ya yazır. Uğurlu olsa 'media/fayl.png' qaytarır."""
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in IMAGE_EXTENSIONS:
        return None
    name = secure_filename(file.filename.rsplit('.', 1)[0]) or 'sekil'
    filename = f'{name}.{ext}'
    while os.path.exists(os.path.join(MEDIA_DIR, filename)):
        filename = f'{name}-{secrets.token_hex(3)}.{ext}'
    os.makedirs(MEDIA_DIR, exist_ok=True)
    file.save(os.path.join(MEDIA_DIR, filename))
    return 'media/' + filename


def read_content_form(kind, form, files):
    """Admin formunu oxuyur və yoxlayır. (dəyərlər, xəta) qaytarır."""
    values, error = {}, None
    for field in CONTENT[kind]['fields']:
        name, kind_, label = field['name'], field['type'], field['label']

        if kind_.startswith('i18n'):
            for code in LANG_CODES:
                values[f'{name}_{code}'] = (form.get(f'{name}_{code}') or '').strip()[:5000]
            if field['required'] and not values[f'{name}_az']:
                error = error or f'"{label}" (AZ) boş ola bilməz.'
            continue

        value = (form.get(name) or '').strip()[:5000]

        if kind_ == 'number':
            value = int(value) if value.isdigit() else 0
        elif kind_ == 'select':
            if value not in [key for key, _ in field['options']]:
                error = error or f'"{label}" üçün yanlış seçim.'
        elif kind_ == 'datetime':
            if value and not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}', value):
                error = error or f'"{label}" yanlış formatdadır.'
        elif kind_ == 'url':
            if value and not value.startswith(('http://', 'https://', '/')):
                error = error or f'"{label}" http://, https:// və ya / ilə başlamalıdır.'
        elif kind_ == 'image':
            upload = files.get(f'{name}_upload')
            if upload and upload.filename:
                saved = save_upload(upload)
                if not saved:
                    error = error or 'Yalnız şəkil faylı yükləmək olar (png, jpg, webp...).'
                value = saved or ''
            elif value and value not in media_files():
                error = error or f'"{label}" tapılmadı.'

        if field['required'] and value in ('', None):
            error = error or f'"{label}" boş ola bilməz.'
        values[name] = value

    # Xüsusi qayda: "Tezliklə" filminin premyera vaxtı olmalıdır
    if kind == 'films' and values.get('status') == 'soon' and not values.get('premiere'):
        error = error or '"Tezliklə" filmi üçün premyera vaxtını yazın.'
    return values, error


def save_row(kind, values, item_id=None):
    conn = get_db()
    with conn:
        if item_id:
            sets = ', '.join(f'{col} = ?' for col in values)
            conn.execute(f'UPDATE {kind} SET {sets} WHERE id = ?', (*values.values(), item_id))
        else:
            cols = ', '.join(values)
            marks = ', '.join('?' for _ in values)
            conn.execute(f'INSERT INTO {kind} ({cols}) VALUES ({marks})', tuple(values.values()))
    conn.close()


# ========== SEANSLAR VƏ OTURACAQLAR ==========

SHOW_TIMES = ['11:00', '14:30', '18:00', '21:30']
DAYS_AHEAD = 7  # neçə gün qabağa bilet satılır

SEAT_ROWS = 'ABCDEFGH'   # H sırası VIP-dir
SEATS_PER_ROW = 12
VIP_ROW = 'H'
PRICE_STANDARD = 8
PRICE_VIP = 12


def seat_price(seat):
    return PRICE_VIP if seat.startswith(VIP_ROW) else PRICE_STANDARD


def valid_seat(seat):
    return (len(seat) >= 2 and seat[0] in SEAT_ROWS and seat[1:].isdigit()
            and 1 <= int(seat[1:]) <= SEATS_PER_ROW)


# ========== VERİTABANI FUNKSİYALARI ==========

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            full_name TEXT,
            phone TEXT
        )
    ''')

    # Köhnə verilənlər bazasında bu sütunlar yoxdursa, əlavə et
    columns = {row['name'] for row in cursor.execute('PRAGMA table_info(users)')}
    if 'full_name' not in columns:
        cursor.execute('ALTER TABLE users ADD COLUMN full_name TEXT')
    if 'phone' not in columns:
        cursor.execute('ALTER TABLE users ADD COLUMN phone TEXT')
    if 'is_admin' not in columns:
        cursor.execute('ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0')
    cursor.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_users_phone ON users(phone)')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Bilet sifarişi üçün lazım olan sütunlar (köhnə bazaya əlavə olunur)
    columns = {row['name'] for row in cursor.execute('PRAGMA table_info(orders)')}
    for name, kind in [('film_id', 'INTEGER'), ('cinema', 'TEXT'), ('show_date', 'TEXT'),
                       ('show_time', 'TEXT'), ('seats', 'TEXT')]:
        if name not in columns:
            cursor.execute(f'ALTER TABLE orders ADD COLUMN {name} {kind}')

    # Əlaqə formundan gələn mesajlar
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Məzmun cədvəlləri (films, cinemas, promotions, faqs) CONTENT-dən qurulur
    import seed
    seed_data = {'films': seed.FILMS, 'cinemas': seed.CINEMAS,
                 'promotions': seed.PROMOTIONS, 'faqs': seed.FAQS}
    for kind in CONTENT:
        columns = content_columns(kind)
        cols_sql = ', '.join(f'{col} {type_}' for col, type_ in columns.items())
        cursor.execute(f'CREATE TABLE IF NOT EXISTS {kind} (id INTEGER PRIMARY KEY AUTOINCREMENT, {cols_sql})')
        existing = {row['name'] for row in cursor.execute(f'PRAGMA table_info({kind})')}
        for col, type_ in columns.items():
            if col not in existing:
                cursor.execute(f'ALTER TABLE {kind} ADD COLUMN {col} {type_}')

        # Cədvəl boşdursa, seed.py-dəki başlanğıc məzmunu yaz
        if cursor.execute(f'SELECT COUNT(*) FROM {kind}').fetchone()[0] == 0:
            for item in seed_data[kind]:
                values = seed_to_values(kind, item)
                cols = ', '.join(values)
                marks = ', '.join('?' for _ in values)
                cursor.execute(f'INSERT INTO {kind} ({cols}) VALUES ({marks})', tuple(values.values()))

    conn.commit()
    conn.close()


try:
    init_db()
except sqlite3.OperationalError as err:
    print('Verilənlər bazası hazırlanmadı:', err)


# ========== KÖMƏKÇİ FUNKSİYALAR ==========

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def current_lang():
    lang = session.get('lang', 'az')
    return lang if lang in LANGUAGES else 'az'


def tr(key, **kwargs):
    """Cari dildə tərcüməni qaytarır (flash mesajları üçün)."""
    text = TRANSLATIONS[current_lang()].get(key) or TRANSLATIONS['az'].get(key, key)
    return text.format(**kwargs) if kwargs else text


def normalize_phone(raw):
    """Telefonu vahid formata salır: +994XXXXXXXXX. Yanlışdırsa None."""
    digits = re.sub(r'\D', '', raw or '')
    if len(digits) == 12 and digits.startswith('994'):
        pass
    elif len(digits) == 10 and digits.startswith('0'):
        digits = '994' + digits[1:]
    elif len(digits) == 9:
        digits = '994' + digits
    else:
        return None
    return '+' + digits


def log_in(user, remember=False):
    lang = session.get('lang')
    session.clear()  # köhnə sessiya məlumatını təmizlə
    if lang:
        session['lang'] = lang
    session.permanent = remember
    session['user_id'] = user['id']
    session['display_name'] = user['full_name'] or user['username']


# ========== CONTEXT PROCESSOR (LANGUAGE + USER) ==========

@app.context_processor
def inject_globals():
    lang = current_lang()
    return {
        'lang': lang,
        'lang_label': LANGUAGES[lang],
        'lang_flag': url_for('static', filename=FLAG_FILES[lang]),
        'flag_urls': {code: url_for('static', filename=path) for code, path in FLAG_FILES.items()},
        't': TRANSLATIONS[lang],
        'user': session.get('display_name'),
        'is_admin': is_admin(),
    }


# ========== DEKORATOR (Login Yoxlaması) ==========

def is_admin():
    """Giriş edən istifadəçi admindirmi? Hər dəfə bazadan yoxlanır."""
    if 'user_id' not in session:
        return False
    conn = get_db()
    row = conn.execute('SELECT is_admin FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    return bool(row and row['is_admin'])


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash(tr('msg_login_required'), 'warning')
            return redirect(url_for('sign'))
        if not is_admin():
            flash(tr('msg_no_access'), 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash(tr('msg_login_required'), 'warning')
            return redirect(url_for('sign'))
        return f(*args, **kwargs)
    return decorated_function


# ========== TRANSLATION API ROUTES ==========

@app.route('/api/translations/<lang>')
def api_translations(lang):
    if lang not in LANGUAGES:
        abort(404)
    session['lang'] = lang
    return jsonify({
        'lang': lang,
        'label': LANGUAGES[lang],
        'flag': url_for('static', filename=FLAG_FILES[lang]),
        'strings': TRANSLATIONS[lang],
    })


@app.route('/set_language/<lang>')
def set_language(lang):
    if lang not in LANGUAGES:
        abort(404)
    session['lang'] = lang
    return redirect(request.referrer or url_for('index'))


# ========== PAGE ROUTES ==========

@app.route('/templates/index.html')
@app.route('/index.html')
@app.route('/')
def index():
    return render_template('index.html', films=visible_films(), cinemas=ticket_cinemas())


@app.route('/templates/aksiyalar.htm')
@app.route('/aksiyalar.htm')
@app.route('/cinemas.html')
@app.route('/cinemas')
def cinemas():
    return render_template('aksiyalar.htm', cinemas=list_rows('cinemas'))


@app.route('/templates/FAQ.htm')
@app.route('/FAQ.htm')
@app.route('/faq.html')
@app.route('/faq')
def faq():
    return render_template('FAQ.htm', faqs=list_rows('faqs'))


@app.route('/templates/elaqe.htm')
@app.route('/elaqe.htm')
@app.route('/contact.html')
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        email = (request.form.get('email') or '').strip()
        message = (request.form.get('message') or '').strip()

        if not name or not email or not message:
            flash(tr('msg_fill_all'), 'danger')
        elif not EMAIL_RE.match(email):
            flash(tr('msg_bad_email'), 'danger')
        else:
            conn = get_db()
            with conn:
                conn.execute('INSERT INTO messages (name, email, message) VALUES (?, ?, ?)',
                             (name[:80], email[:120], message[:2000]))
            conn.close()
            flash(tr('msg_contact_ok'), 'success')
        return redirect(url_for('contact') + '#contact-form')

    return render_template('elaqe.htm', cinemas=list_rows('cinemas'))


@app.route('/guide')
@app.route('/beledci')
def guide():
    return render_template('beledci.htm')


@app.route('/promotions')
@app.route('/aksiyalar')
def promotions():
    return render_template('kampaniyalar.htm', promotions=list_rows('promotions'))


# ========== FİLM, OTURACAQ, BİLETLƏR ==========

def get_film(film_id):
    film = get_row('films', film_id)
    if not film or film['status'] == 'hidden':
        abort(404)
    return film


def visible_films():
    return list_rows('films', "WHERE status != 'hidden'")


def all_films_by_id():
    """Bütün filmlər (gizlilər də) — köhnə biletləri göstərmək üçün."""
    return {row['id']: row for row in list_rows('films')}


def ticket_cinemas():
    """Saytda bilet satılan kinoteatrların adları."""
    return [row['name'] for row in list_rows('cinemas', "WHERE sells_tickets = 'yes'")]


def show_dates():
    today = date.today()
    return [(today + timedelta(days=i)).isoformat() for i in range(DAYS_AHEAD)]


def read_show(source, film_id):
    """Formdan/ünvandan seansı oxuyur və yoxlayır. Yanlışdırsa None."""
    show = {
        'cinema': source.get('cinema', ''),
        'date': source.get('date', ''),
        'time': source.get('time', ''),
    }
    film = get_row('films', film_id)
    if (not film or film['status'] != 'now' or show['cinema'] not in ticket_cinemas()
            or show['date'] not in show_dates() or show['time'] not in SHOW_TIMES):
        return None
    return show


def taken_seats(film_id, show):
    conn = get_db()
    rows = conn.execute(
        'SELECT seats FROM orders WHERE film_id = ? AND cinema = ? AND show_date = ? AND show_time = ?',
        (film_id, show['cinema'], show['date'], show['time'])
    ).fetchall()
    conn.close()
    taken = set()
    for row in rows:
        taken.update((row['seats'] or '').split(','))
    return taken


@app.route('/film/<int:film_id>')
def film(film_id):
    return render_template('film.htm', film_id=film_id, film=get_film(film_id),
                           cinemas=ticket_cinemas(), dates=show_dates(), times=SHOW_TIMES)


@app.route('/film/<int:film_id>/seats')
def seats(film_id):
    film = get_film(film_id)
    show = read_show(request.args, film_id)
    if not show:
        flash(tr('msg_bad_session'), 'danger')
        return redirect(url_for('film', film_id=film_id))

    return render_template('seats.htm', film_id=film_id, film=film, show=show,
                           taken=taken_seats(film_id, show), rows=SEAT_ROWS,
                           per_row=SEATS_PER_ROW, vip_row=VIP_ROW,
                           price_standard=PRICE_STANDARD, price_vip=PRICE_VIP)


# ========== GİRİŞ / QEYDİYYAT ==========

@app.route('/templates/sign.htm', methods=['GET', 'POST'])
@app.route('/sign.htm', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
@app.route('/sign', methods=['GET', 'POST'])
def sign():
    if request.method == 'POST':
        login_id = (request.form.get('login_id') or '').strip()
        password = request.form.get('password') or ''
        remember = bool(request.form.get('remember'))

        user = None
        if login_id and password:
            conn = get_db()
            if '@' in login_id:
                user = conn.execute('SELECT * FROM users WHERE email = ?',
                                    (login_id.lower(),)).fetchone()
            else:
                phone = normalize_phone(login_id)
                if phone:
                    user = conn.execute('SELECT * FROM users WHERE phone = ?',
                                        (phone,)).fetchone()
            conn.close()

        if user and check_password_hash(user['password'], password):
            log_in(user, remember)
            flash(tr('msg_welcome', name=session['display_name']), 'success')
            return redirect(url_for('index'))

        flash(tr('msg_login_failed'), 'danger')
        return redirect(url_for('sign'))

    if 'user_id' in session:
        return redirect(url_for('index'))

    tab = request.args.get('tab', 'login')
    if tab not in ('login', 'register', 'forgot'):
        tab = 'login'
    return render_template('sign.htm', active_tab=tab)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method != 'POST':
        return redirect(url_for('sign', tab='register'))

    full_name = (request.form.get('full_name') or '').strip()
    raw_phone = (request.form.get('phone') or '').strip()
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''

    error = None
    phone = normalize_phone(raw_phone)
    if not full_name or not raw_phone or not email or not password:
        error = 'msg_fill_all'
    elif not phone:
        error = 'msg_bad_phone'
    elif not EMAIL_RE.match(email):
        error = 'msg_bad_email'
    elif len(password) < 6:
        error = 'msg_short_password'

    if error:
        flash(tr(error), 'danger')
        return redirect(url_for('sign', tab='register'))

    try:
        conn = get_db()
        with conn:
            conn.execute(
                'INSERT INTO users (username, email, password, full_name, phone) '
                'VALUES (?, ?, ?, ?, ?)',
                (phone, email, generate_password_hash(password), full_name, phone)
            )
        conn.close()
    except sqlite3.IntegrityError:
        flash(tr('msg_exists'), 'danger')
        return redirect(url_for('sign', tab='register'))

    flash(tr('msg_registered'), 'success')
    return redirect(url_for('sign'))


@app.route('/forgot', methods=['POST'])
def forgot():
    # Real e-mail xidməti yoxdur. Hesabın mövcud olub-olmadığını
    # bildirmirik ki, kənar şəxs e-mailləri yoxlaya bilməsin.
    flash(tr('msg_forgot_sent'), 'info')
    return redirect(url_for('sign', tab='forgot'))


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('display_name', None)
    session.pop('username', None)
    flash(tr('msg_logged_out'), 'info')
    return redirect(url_for('index'))


@app.route('/order', methods=['POST'])
@login_required
def order():
    film_id = request.form.get('film_id', type=int)
    if not film_id or not get_row('films', film_id):
        abort(404)
    show = read_show(request.form, film_id)
    if not show:
        flash(tr('msg_bad_session'), 'danger')
        return redirect(url_for('film', film_id=film_id))

    seats_back = url_for('seats', film_id=film_id, **show)
    chosen = sorted({s for s in (request.form.get('seats') or '').split(',') if valid_seat(s)})
    if not chosen:
        flash(tr('msg_no_seats'), 'danger')
        return redirect(seats_back)
    if taken_seats(film_id, show) & set(chosen):
        flash(tr('msg_seats_taken'), 'danger')
        return redirect(seats_back)

    # Qiymət serverdə hesablanır ki, brauzerdən dəyişdirilə bilməsin
    total = sum(seat_price(s) for s in chosen)
    conn = get_db()
    with conn:
        conn.execute(
            'INSERT INTO orders (user_id, total_price, status, film_id, cinema, show_date, show_time, seats) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (session['user_id'], total, 'paid', film_id, show['cinema'], show['date'],
             show['time'], ','.join(chosen))
        )
    conn.close()
    flash(tr('msg_order_ok'), 'success')
    return redirect(url_for('my_tickets'))


@app.route('/my-tickets')
@login_required
def my_tickets():
    conn = get_db()
    orders = conn.execute(
        'SELECT * FROM orders WHERE user_id = ? AND film_id IS NOT NULL ORDER BY id DESC',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    return render_template('biletler.htm', orders=orders, films=all_films_by_id())


@app.route('/templates/card 1.htm')
@app.route('/card1')
def card1():
    return render_template('card 1.htm')


@app.route('/templates/card 2.htm')
@app.route('/card2')
def card2():
    return render_template('card 2.htm')


# ========== ADMİN PANELİ ==========

@app.route('/admin')
@admin_required
def admin():
    tab = request.args.get('tab', 'stats')
    if tab not in ('stats', 'orders', 'users', 'messages', *CONTENT):
        tab = 'stats'

    conn = get_db()
    data = {
        'users_count': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
        'orders_count': conn.execute('SELECT COUNT(*) FROM orders WHERE film_id IS NOT NULL').fetchone()[0],
        'revenue': conn.execute('SELECT COALESCE(SUM(total_price), 0) FROM orders WHERE film_id IS NOT NULL').fetchone()[0],
        'messages_count': conn.execute('SELECT COUNT(*) FROM messages').fetchone()[0],
        # Hər film üzrə satış
        'by_film': conn.execute(
            'SELECT film_id, COUNT(*) AS orders, COALESCE(SUM(total_price), 0) AS revenue, '
            "GROUP_CONCAT(seats, ',') AS all_seats "
            'FROM orders WHERE film_id IS NOT NULL GROUP BY film_id'
        ).fetchall(),
        'orders': conn.execute(
            'SELECT orders.*, users.full_name, users.phone FROM orders '
            'LEFT JOIN users ON users.id = orders.user_id '
            'WHERE orders.film_id IS NOT NULL ORDER BY orders.id DESC'
        ).fetchall(),
        'users': conn.execute(
            'SELECT users.*, (SELECT COUNT(*) FROM orders WHERE orders.user_id = users.id '
            'AND orders.film_id IS NOT NULL) AS orders_count FROM users ORDER BY id DESC'
        ).fetchall(),
        'messages': conn.execute('SELECT * FROM messages ORDER BY id DESC').fetchall(),
    }
    conn.close()
    return render_template('admin.htm', tab=tab, films=all_films_by_id(), content=CONTENT,
                           rows=list_rows(tab) if tab in CONTENT else [], **data)


# ---------- Məzmunu idarə etmək: əlavə et / redaktə et / sil ----------

@app.route('/admin/content/<kind>/new', methods=['GET', 'POST'])
@app.route('/admin/content/<kind>/<int:item_id>/edit', methods=['GET', 'POST'])
@admin_required
def admin_content_edit(kind, item_id=None):
    if kind not in CONTENT:
        abort(404)
    row = get_row(kind, item_id) if item_id else None
    if item_id and not row:
        abort(404)

    if request.method == 'POST':
        values, error = read_content_form(kind, request.form, request.files)
        if error:
            flash(error, 'danger')
            # Yazılanlar itməsin deyə formu doldurulmuş halda yenidən göstər
            return render_template('admin_edit.htm', kind=kind, info=CONTENT[kind], item_id=item_id,
                                   values=values, media=media_files())
        save_row(kind, values, item_id)
        flash(f"{CONTENT[kind]['singular']} yadda saxlanıldı.", 'success')
        return redirect(url_for('admin', tab=kind))

    if row:
        values = dict(row)
    else:
        # Yeni element: sıra nömrəsi sonuncudan bir çox olsun
        values = {'sort_order': len(list_rows(kind)) + 1}
    return render_template('admin_edit.htm', kind=kind, info=CONTENT[kind], item_id=item_id,
                           values=values, media=media_files())


@app.route('/admin/content/<kind>/<int:item_id>/delete', methods=['POST'])
@admin_required
def admin_content_delete(kind, item_id):
    if kind not in CONTENT:
        abort(404)
    conn = get_db()
    if kind == 'films' and conn.execute('SELECT 1 FROM orders WHERE film_id = ?', (item_id,)).fetchone():
        conn.close()
        flash('Bu filmə bilet satılıb, ona görə silmək olmaz. Statusunu "Gizli" edin.', 'danger')
        return redirect(url_for('admin', tab=kind))
    with conn:
        conn.execute(f'DELETE FROM {kind} WHERE id = ?', (item_id,))
    conn.close()
    flash(f"{CONTENT[kind]['singular']} silindi.", 'info')
    return redirect(url_for('admin', tab=kind))


@app.route('/admin/orders/<int:order_id>/delete', methods=['POST'])
@admin_required
def admin_delete_order(order_id):
    conn = get_db()
    with conn:
        conn.execute('DELETE FROM orders WHERE id = ?', (order_id,))
    conn.close()
    flash(f'Sifariş #{order_id} ləğv edildi, yerlər yenidən boşdur.', 'info')
    return redirect(url_for('admin', tab='orders'))


@app.route('/admin/users/<int:user_id>/toggle-admin', methods=['POST'])
@admin_required
def admin_toggle_admin(user_id):
    if user_id == session['user_id']:
        flash('Özünü adminlikdən çıxara bilməzsən!', 'danger')
        return redirect(url_for('admin', tab='users'))
    conn = get_db()
    with conn:
        conn.execute('UPDATE users SET is_admin = 1 - COALESCE(is_admin, 0) WHERE id = ?', (user_id,))
    conn.close()
    flash('İstifadəçinin admin statusu dəyişdirildi.', 'success')
    return redirect(url_for('admin', tab='users'))


@app.route('/admin/messages/<int:message_id>/delete', methods=['POST'])
@admin_required
def admin_delete_message(message_id):
    conn = get_db()
    with conn:
        conn.execute('DELETE FROM messages WHERE id = ?', (message_id,))
    conn.close()
    flash('Mesaj silindi.', 'info')
    return redirect(url_for('admin', tab='messages'))


# Admin təyin etmək üçün terminal əmri:
#   python -m flask --app app make-admin example@gmail.com
@app.cli.command('make-admin')
@click.argument('login_id')
def make_admin(login_id):
    """E-mail və ya telefon nömrəsi ilə istifadəçini admin edir."""
    phone = normalize_phone(login_id)
    conn = get_db()
    with conn:
        cur = conn.execute('UPDATE users SET is_admin = 1 WHERE email = ? OR phone = ?',
                           (login_id.lower(), phone))
    conn.close()
    if cur.rowcount:
        print(f'{login_id} artıq admindir.')
    else:
        print(f'{login_id} ilə istifadəçi tapılmadı.')


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
