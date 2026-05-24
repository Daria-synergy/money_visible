from flask import Flask, render_template, request, url_for, redirect, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime, timedelta, date
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
from apscheduler.schedulers.background import BackgroundScheduler
from flask_mail import Mail, Message

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///flask.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = 'qwerty'
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = ''
app.config['MAIL_PASSWORD'] = ''
mail = Mail(app)
db = SQLAlchemy(app)
migrate = Migrate(app, db, render_as_batch=True)
scheduler = BackgroundScheduler()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(128), unique=True, nullable=False)
    word = db.Column(db.String(256), nullable=False)
    token = db.Column(db.String(32))
    token_expiration = db.Column(db.DateTime)

    def set_password(self, password):
        """Устанавливает хешированный пароль"""
        self.word = generate_password_hash(password)

    def check_password(self, password):
        """Проверяет пароль"""
        return check_password_hash(self.word, password)

    def generate_token(self):
        """Генерирует токен и устанавливает срок его действия"""
        self.token = secrets.token_hex(16)
        self.token_expiration = datetime.utcnow() + timedelta(minutes=30)
        return self.token

class Money(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.String(64), nullable=False)
    users = db.Column(db.String(64), nullable=True)
    title = db.Column(db.String(64), nullable=False)
    sum_ = db.Column(db.Integer, nullable=False)
    balance = db.Column(db.Integer, nullable=False)
    cat = db.Column(db.String(64), nullable=False)
    status = db.Column(db.String(64), nullable=False)
    change = db.Column(db.Date)
    notification_user = db.Column(db.Boolean, nullable=True)
    notification_users = db.Column(db.String(64), nullable=True)

class Transactions(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    card = db.Column(db.Integer, nullable=False)
    operation = db.Column(db.String(1), nullable=False)
    sum_ = db.Column(db.Integer, nullable=False)
    change = db.Column(db.Date)

@app.route('/', methods=["GET", "POST"])
def home():
    if session.get("token") and session.get("user_id"):
        return redirect(url_for("money"))
    else:
        return render_template("home.html")

@app.route('/register', methods=["post", "get"])
def reg():
    if request.method == "GET":
        return render_template("reg.html")
    else:
        # Создаём нового пользователя
        l = request.form["login"]
        e = request.form["email"]
        w = request.form["word"]
        if not l or not e or not w:
            flash("Вы заполнили не все поля")
            return render_template("reg.html")
        session["l"] = l
        session["e"] = e
        session["w"] = w
        if User.query.filter_by(username = session.get("l")).first() or User.query.filter_by(email = session.get("e")).first():
            flash("Этот пользователь уже существует")
            return render_template("reg.html")
        '''user = User(username=l, email=e)
        user.set_password(w)  # Хешируем пароль
        user.generate_token()  # Генерируем токен
        db.session.add(user)
        db.session.commit()
        flash("Вы зарегистрированы")'''
        '''return redirect(url_for("login"))'''
        return redirect(url_for("email"))

@app.route('/email', methods=["post", "get"])
def email():
    try:
        if request.method == "GET":
            session["ecode"] = str(secrets.randbelow(900000) + 100000).zfill(6)
            msg = Message('Код подтверждения', sender='', recipients=[session["e"]])
            def get_verification_template(code, app_url="https://money--alexfevr.replit.app"):
                return f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1.0">
                    <title>Код подтверждения - Money App</title>
                </head>
                <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f4f7fa; line-height: 1.6;">
                    <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">
            
                        <!-- Header -->
                        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; text-align: center; color: white;">
                            <h1 style="margin: 0; font-size: 28px; font-weight: 700;">Подтверждение аккаунта</h1>
                            <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Money App</p>
                        </div>
            
                        <!-- Content -->
                        <div style="padding: 50px 40px;">
                            <h2 style="font-size: 24px; color: #2d3748; margin: 0 0 20px 0;">Привет! 👋</h2>
            
                            <p style="font-size: 16px; color: #4a5568; margin: 0 0 30px 0;">
                                Вы зарегистрировались в <strong>Money App</strong>. 
                                Для завершения регистрации введите код подтверждения:
                            </p>
            
                            <!-- Code Box -->
                            <div style="background: #f7fafc; border: 2px solid #e2e8f0; border-radius: 12px; padding: 30px; text-align: center; margin: 0 0 35px 0;">
                                <div style="background: #ffffff; display: inline-block; padding: 15px 25px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); font-size: 32px; font-weight: 700; letter-spacing: 8px; color: #2d3748; font-family: 'Courier New', monospace;">
                                    {code}
                                </div>
                            </div>
            
                            <div style="text-align: center; margin: 0 0 30px 0;">
                                <a href="{app_url}" style="
                                    background: linear-gradient(135deg, #48bb78, #38a169); 
                                    color: white; 
                                    padding: 15px 40px; 
                                    text-decoration: none; 
                                    border-radius: 10px; 
                                    font-weight: 600; 
                                    font-size: 16px; 
                                    display: inline-block;
                                    box-shadow: 0 4px 15px rgba(72,187,120,0.4);
                                    transition: all 0.3s;
                                ">Перейти в Money App</a>
                            </div>
            
                            <div style="background: #edf2f7; border-radius: 10px; padding: 25px; margin: 30px 0;">
                                <p style="margin: 0 0 10px 0; font-size: 15px; color: #4a5568; text-align: center;">
                                    <strong>Не запрашивали код?</strong>
                                </p>
                                <p style="margin: 0; font-size: 14px; color: #718096; text-align: center;">
                                    Просто проигнорируйте это письмо — аккаунт не будет создан.
                                </p>
                            </div>
                        </div>
            
                        <!-- Footer -->
                        <div style="background: #2d3748; color: #a0aec0; padding: 30px; text-align: center; font-size: 14px;">
                            <p style="margin: 0 0 10px 0;">
                                © 2026 Money App. Все права защищены.
                            </p>
                            <p style="margin: 0; opacity: 0.8;">
                                <a href="{app_url}" style="color: #63b3ed;">{app_url}</a>
                            </p>
                        </div>
                    </div>
                </body>
                </html>
                """
            msg.html = get_verification_template(session.get("ecode"), "https://money--alexfevr.replit.app")
            mail.send(msg)
            flash("Код отправлен")
            return render_template("email.html")
        else:
            if request.form["ecode"] == session.get("ecode"):
                user = User(username=session.get("l"), email=session.get("e"))
                user.set_password(session.get("w"))  # Хешируем пароль
                user.generate_token()  # Генерируем токен
                db.session.add(user)
                db.session.commit()
                flash("Вы зарегистрированы")
                return redirect(url_for("login"))
            else:
                flash("Введён некорректный код. Введите шестизначный код, отправленный Вам на почту")
                return render_template("email.html")
    except KeyError:
        return redirect(url_for("home"))

@app.route('/login', methods=["post", "get"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    else:
        user = User.query.filter_by(username=request.form['login']).first()
        if user and user.check_password(request.form['word']):
            # Генерируем новый токен при входе
            token = user.generate_token()
            db.session.commit()  # Сохраняем токен в базе
            session["token"] = token  # Сохраняем токен в сессии
            session["user_id"] = user.id  # Сохраняем ID пользователя
            session["user"] = user.username
            flash('Вы успешно вошли')
            return redirect(url_for("money"))
        else:
            flash('Неверные данные')
            return render_template("login.html")


@app.before_request
def check_auth():
    # Список страниц, доступных без авторизации
    allowed_endpoints = ['login', 'reg', 'static', 'home', 'yandex', 'email']

    # Если запрос к разрешённой странице - пропускаем
    if request.endpoint in allowed_endpoints:
        return None

    # Получаем токен и ID пользователя из сессии
    token = session.get("token")
    user_id = session.get("user_id")

    if not token or not user_id:
        flash('Пожалуйста, войдите в систему')
        return redirect(url_for('home'))

    # Проверяем токен в базе данных
    user = User.query.filter_by(id=user_id, token=token).first()

    if not user:
        flash('Недействительный токен. Войдите заново')
        session.clear()
        return redirect(url_for('home'))

    # Проверяем срок действия токена
    if not user.token_expiration or datetime.utcnow() > user.token_expiration:
        flash('Срок действия сессии истёк. Войдите заново')
        session.clear()
        return redirect(url_for('home'))

    return None


@app.route("/logout")
def logout():
    session.clear()  # Очищаем всю сессию
    flash('Вы вышли из системы')
    return redirect(url_for('home'))

@app.route("/yandex_6400b448f7e4d776.html")
def yandex():
    return render_template("yandex_6400b448f7e4d776.html")

@app.route("/money", methods=["post", "get"])
def money():
    if request.method == 'POST':
        try:
            t = request.form["h"]
            s = int(request.form["s"])
            bal = int(request.form["bal"])
            cat = request.form["cat"]
            session["t"] = t
            session["s"] = s
            session["bal"] = bal
            session["cat"] = cat
            if not t or not cat:
                flash("Вы заполнили не все поля")
                return render_template("create.html")
            else:
                if s <= 0:
                    flash("Итоговая сумма не может быть меньше либо равной нулю.")
                    return render_template("create.html")
                elif bal < 0:
                    flash("Баланс не может быть меньше нуля.")
                    return render_template("create.html")
                elif bal >= s:
                    flash('Баланс не может быть больше либо равным итоговой сумме.')
                    return render_template("create.html")
                else:
                    capital = Money(title=t, sum_=s, balance=bal, cat = cat, status="не достигнута", change=date.today(), user=session["user"])
                    flash('Цель успешно добавлена')
                    db.session.add(capital)
                    transaction = Transactions(card=Money.query.all()[-1].id, operation='+', sum_=bal, change=date.today())
                    db.session.add(transaction)
                    db.session.commit()

        except ValueError:
            flash("Вы можете ввести только целое числовое значение.")
            return render_template("create.html")
    n = Money.query.filter_by(user=session["user"])
    n1 = Money.query.filter(Money.user != session["user"]).all()
    session["t"] = ''
    session["s"] = ''
    session["bal"] = ''
    session["cat"] = ''
    return render_template("money.html", n=n, n1=n1)

@app.route("/create", methods=["post", "get"])
def create():
    return render_template("create.html")

@app.route("/card/<c>")
def card(c):
    try:
        n = Money.query.get(c)
        tr = Transactions.query.filter_by(card=n.id)
        if Money.query.get(c).user == session["user"] or session["user"] in Money.query.get(c).users.split():
            return render_template("card.html", n=n, tr=tr)
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("404.html")

@app.route("/delete/<c>")
def del_card(c):
    try:
        if Money.query.get(c).user == session["user"]:
            n = Money.query.get(c)
            db.session.delete(n)
            db.session.query(Transactions).filter(Transactions.card==n.id).delete()
            db.session.commit()
            flash("Цель успешно удалена")
            return redirect(url_for('money'))
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("404.html")

@app.route("/add_user/<c>", methods=["post", "get"])
def add_user(c):
    try:
        if Money.query.get(c).user == session["user"]:
            if request.method == 'POST':
                n = Money.query.get(c)
                u = request.form["u"]
                def get_group_added_template(group_name, app_url, app_url1):
                    return f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="UTF-8">
                        <meta name="viewport" content="width=device-width, initial-scale=1.0">
                        <title>Вы добавлены в группу накопления - Money App</title>
                    </head>
                    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f4f7fa; line-height: 1.6;">
                        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">

                            <!-- Header -->
                            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; text-align: center; color: white;">
                                <h1 style="margin: 0; font-size: 28px; font-weight: 700;">Группа совместного накопления</h1>
                                <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Money App</p>
                            </div>

                            <!-- Content -->
                            <div style="padding: 50px 40px;">
                                <h2 style="font-size: 24px; color: #2d3748; margin: 0 0 20px 0;">Добрый день!</h2>

                                <p style="font-size: 16px; color: #4a5568; margin: 0 0 30px 0;">
                                    Вы были <strong>добавлены в группу совместного накопления</strong>:
                                </p>

                                <!-- Group Name Box -->
                                <div style="background: #f7fafc; border: 2px solid #e2e8f0; border-radius: 12px; padding: 30px; text-align: center; margin: 0 0 35px 0;">
                                    <div style="background: #ffffff; display: inline-block; padding: 20px 35px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); font-size: 22px; font-weight: 700; color: #2d3748;">
                                        {group_name}
                                    </div>
                                    <p style="margin: 20px 0 0 0; font-size: 14px; color: #718096;">
                                        Совместное накопление
                                    </p>
                                </div>

                                <p style="font-size: 16px; color: #4a5568; margin: 0 0 30px 0;">
                                    Теперь вы можете пополнять баланс совместно с другими участниками группы.
                                </p>

                                <!-- Главная CTA кнопка -->
                                <div style="text-align: center; margin: 0 0 50px 0;">
                                    <a href="{app_url}" style="
                                        background: linear-gradient(135deg, #48bb78, #38a169); 
                                        color: white; 
                                        padding: 15px 40px; 
                                        text-decoration: none; 
                                        border-radius: 10px; 
                                        font-weight: 600; 
                                        font-size: 16px; 
                                        display: inline-block;
                                        box-shadow: 0 4px 15px rgba(72,187,120,0.4);
                                    ">Перейти в группу</a>
                                </div>

                                <!-- Информационная секция -->
                                <div style="background: #edf2f7; border-radius: 10px; padding: 25px; margin: 30px 0;">
                                    <p style="margin: 0 0 10px 0; font-size: 15px; color: #4a5568; text-align: center;">
                                        <strong>Что делать дальше:</strong>
                                    </p>
                                    <p style="margin: 0; font-size: 14px; color: #718096; text-align: center;">
                                        Перейдите по ссылке → пополните баланс → продолжайте копить вместе
                                    </p>
                                </div>
                            </div>

                            <!-- Ненавязчивое уведомление о выходе -->
                            <div style="padding: 20px 40px 40px 40px; background: #f7fafc; border-top: 1px solid #e2e8f0;">
                            <p style="margin: 0; font-size: 14px; color: #718096; text-align: center;">
                    Если Вас добавили в группу по ошибке, вы можете 
                    <a href="{app_url1}" style="color: #4a5568; font-weight: 500; text-decoration: underline;">выйти</a> 
                    из совместного накопления.
                    </p>
                        </div>
                        
                        <!-- Footer -->
                        <div style="background: #2d3748; color: #a0aec0; padding: 30px; text-align: center; font-size: 14px;">
                            <p style="margin: 0 0 10px 0;">
                                © 2026 Money App. Все права защищены.
                            </p>
                            <p style="margin: 0; opacity: 0.8;">
                                <a href="https://money--alexfevr.replit.app" style="color: #63b3ed;">https://money--alexfevr.replit.app</a>
                            </p>
                        </div>
                    </div>
                    </body>
                    </html>
                    """
                if not User.query.filter_by(username=u).first():
                    flash("Такого пользователя не существует")
                    s = "/card/" + str(c)
                    return redirect(s)
                elif u == session["user"]:
                    flash("Вы не можете ввести свой логин")
                    s = "/card/" + str(c)
                    return redirect(s)
                elif not n.users:
                    n.users = u
                    db.session.commit()
                    flash("Пользователь добавлен")
                    msg = Message('Уведомление', sender='', recipients=[User.query.filter_by(username=u).first().email])
                    s = "https://money--alexfevr.replit.app/card/" + str(n.id)
                    s1 = f"https://money--alexfevr.replit.app/del_user/{n.id}/{u}"
                    msg.html = get_group_added_template(n.title, s, s1)
                    mail.send(msg)
                    s = "/card/" + str(c)
                    return redirect(s)
                elif u in n.users.split(', '):
                    flash("Вы не можете ввести одного пользователя дважды")
                    s = "/card/" + str(c)
                    return redirect(s)
                else:
                    n.users += ', ' + u
                    db.session.commit()
                    flash("Пользователь добавлен")
                    msg = Message('Уведомление', sender='', recipients=[User.query.filter_by(username=u).first().email])
                    s = "https://money--alexfevr.replit.app/card/" + str(n.id)
                    s1 = f"https://money--alexfevr.replit.app/del_user/{n.id}/{u}"
                    msg.html = get_group_added_template(n.title, s, s1)
                    mail.send(msg)
                    s = "/card/" + str(c)
                    return redirect(s)
            else:
                return render_template("404.html")
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("404.html")

@app.route("/del_user/<c>/<us>", methods=["post", "get"])
def del_user(c, us):
    try:
        if Money.query.get(c).user == session["user"] or us == session["user"]:
            n = Money.query.get(c)
            all_users = list(n.users.split(', '))
            all_users.remove(us)
            n.users = ", ".join(all_users)
            db.session.commit()
            if Money.query.get(c).user == session["user"]:
                flash("Пользователь удалён")

                def get_group_removed_template(group_name, app_url="https://money--alexfevr.replit.app"):
                    return f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="UTF-8">
                        <meta name="viewport" content="width=device-width, initial-scale=1.0">
                        <title>Вы исключены из группы накопления - Money App</title>
                    </head>
                    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f4f7fa; line-height: 1.6;">
                        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">

                            <!-- Header -->
                            <div style="background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%); padding: 40px 30px; text-align: center; color: white;">
                                <h1 style="margin: 0; font-size: 28px; font-weight: 700;">Изменение в группе</h1>
                                <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Money App</p>
                            </div>

                            <!-- Content -->
                            <div style="padding: 50px 40px;">
                                <h2 style="font-size: 24px; color: #2d3748; margin: 0 0 20px 0;">Уведомление</h2>

                                <p style="font-size: 16px; color: #4a5568; margin: 0 0 30px 0;">
                                    Вы были <strong>исключены из группы совместного накопления</strong>:
                                </p>

                                <!-- Group Name Box -->
                                <div style="background: #fed7d7; border: 2px solid #feb2b2; border-radius: 12px; padding: 30px; text-align: center; margin: 0 0 35px 0;">
                                    <div style="background: #ffffff; display: inline-block; padding: 20px 35px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); font-size: 22px; font-weight: 700; color: #c53030;">
                                        {group_name}
                                    </div>
                                    <p style="margin: 20px 0 0 0; font-size: 14px; color: #742a2a;">
                                        Группа совместного накопления
                                    </p>
                                </div>

                                <p style="font-size: 16px; color: #4a5568; margin: 0 0 40px 0;">
                                    У вас больше нет доступа к данным накопления. Также вы больше не сможете изменять баланс накопления
                                </p>

                                <!-- CTA Button -->
                                <div style="text-align: center; margin: 0 0 35px 0;">
                                    <a href="{app_url}" style="
                                        background: linear-gradient(135deg, #48bb78, #38a169); 
                                        color: white; 
                                        padding: 15px 40px; 
                                        text-decoration: none; 
                                        border-radius: 10px; 
                                        font-weight: 600; 
                                        font-size: 16px; 
                                        display: inline-block;
                                        box-shadow: 0 4px 15px rgba(72,187,120,0.4);
                                    ">Посмотреть накопления</a>
                                </div>

                                <!-- Информационная секция -->
                                <div style="background: #edf2f7; border-radius: 10px; padding: 25px; margin: 30px 0;">
                                    <p style="margin: 0 0 10px 0; font-size: 15px; color: #4a5568; text-align: center;">
                                        <strong>Что произошло:</strong>
                                    </p>
                                    <p style="margin: 0; font-size: 14px; color: #718096; text-align: center;">
                                        Вы были удалены из группы администратором
                                    </p>
                                </div>
                            </div>

                            <!-- Footer -->
                            <div style="background: #2d3748; color: #a0aec0; padding: 30px; text-align: center; font-size: 14px;">
                            <p style="margin: 0 0 10px 0;">
                    © 2026 Money App. Все права защищены.
                                </p>
                                <p style="margin: 0; opacity: 0.8;">
                                    <a href="{app_url}" style="color: #63b3ed;">{app_url}</a>
                                </p>
                            </div>
                        </div>
                    </body>
                    </html>
                    """
                msg = Message('Уведомление', sender='', recipients=[User.query.filter_by(username=us).first().email])
                msg.html = get_group_removed_template(n.title)
                mail.send(msg)
                s = "/card/" + str(c)
                return redirect(s)
            else:
                flash("Вы вышли из накопления")
                return redirect("/money")
        else:
            return render_template("404.html")
    except Exception:
        return render_template("404.html")

@app.route("/update/<c>", methods=["post", "get"])
def upd_card(c):
    n = Money.query.get(c)
    try:
        if Money.query.get(c).user == session["user"]:
            if request.method == 'POST':
                try:
                    t = request.form["h"]
                    s = int(request.form["s"])
                    bal = int(request.form["bal"])
                    cat = request.form["cat"]
                    if not t or not cat:
                        flash("Вы заполнили не все поля")
                        return render_template("update.html", c=c, n=n)
                    else:
                        if s <= 0:
                            flash("Итоговая сумма не может быть меньше либо равной нулю.")
                            return render_template("update.html", c=c, n=n)
                        elif bal < 0:
                            flash("Баланс не может быть меньше нуля.")
                            return render_template("update.html", c=c, n=n)
                        elif bal >= s:
                            flash('Баланс не может быть больше либо равным итоговой сумме.')
                            return render_template("update.html", c=c, n=n)
                        else:
                            n = Money.query.get(c)
                            n.title = t
                            n.sum_ = s
                            tr = Transactions.query.filter_by(card=c)
                            n.balance = 0
                            for i in tr:
                                if i.operation == '+':
                                    n.balance += i.sum_
                                else:
                                    n.balance -= i.sum_
                                    if n.balance < 0:
                                        n.balance = 0
                            if n.balance > n.sum_:
                                n.balance = n.sum_
                                n.status = 'достигнута'
                            else:
                                n.status = 'не достигнута'
                            n.cat = cat
                            n.change = date.today()
                            db.session.commit()
                            flash("Цель успешно изменена")
                            s = "/card/" + str(c)
                            return redirect(s)
                except ValueError:
                    flash("Вы можете ввести только целое числовое значение.")
                    return render_template("update.html", c=c, n=n)
            else:
                return render_template("update.html", c=c, n=n)
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("404.html")

@app.route("/plus/<c>", methods=["post", "get"])
def plus_bal(c):
    try:
        if request.method == 'POST':
            n = Money.query.get(c)
            b = int(request.form["b"])
            n.balance += b
            if n.balance >= n.sum_:
                n.balance = n.sum_
                n.status = 'достигнута'
                flash("Вы достигли цели. Поздравляем!")
            n.change = date.today()
            tr = Transactions(card=n.id, operation='+', sum_= b, change = date.today())
            db.session.add(tr)
            db.session.commit()
            s = "/card/" + str(c)
            return redirect(s)
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("404.html")

@app.route("/minus/<c>", methods=["post", "get"])
def min_bal(c):
    try:
        if request.method == 'POST':
            n = Money.query.get(c)
            b = int(request.form["b"])
            n.balance -= b
            if n.balance < 0:
                n.balance = 0
            n.change = date.today()
            tr = Transactions(card=n.id, operation='-', sum_=b, change=date.today())
            db.session.add(tr)
            db.session.commit()
            s = "/card/" + str(c)
            return redirect(s)
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("404.html")

@app.route("/set_email/<c>", methods=["post", "get"])
def set_email(c):
    try:
        n = Money.query.get(c)
        if request.method == 'POST':
            if n.user == session["user"]:
                try:
                    if request.form["note"] == 'on':
                        n.notification_user = True
                except KeyError:
                    n.notification_user = False
                db.session.commit()
                s = "/card/" + str(c)
                return redirect(s)
            else:
                try:
                    if request.form["note"] == 'on':
                        if not n.notification_users:
                            n.notification_users = session["user"]
                            print(n.notification_users)
                        elif not session["user"] in n.notification_users:
                            n.notification_users += ', ' + session["user"]
                            print(n.notification_users)
                except KeyError:
                    if n.notification_users:
                        if session["user"] in n.notification_users.split(', '):
                            all_users = list(n.notification_users.split(', '))
                            all_users.remove(session["user"])
                            n.notification_users = ", ".join(all_users)
                db.session.commit()
                s = "/card/" + str(c)
                return redirect(s)
        elif request.method == 'GET' and session["user"] == n.user:
            if n.notification_user:
                n.notification_user = False
                db.session.commit()
                flash("Уведомления отключены")
            return redirect(url_for('money'))
        elif request.method == 'GET' and n.notification_users:
            if session["user"] in n.notification_users.split(', '):
                all_users = list(n.notification_users.split(', '))
                all_users.remove(session["user"])
                n.notification_users = ", ".join(all_users)
                db.session.commit()
                flash("Уведомления отключены")
            return redirect(url_for('money'))
        else:
            return render_template("404.html")
    except AttributeError:
        return render_template("index.html")

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

def send_notification():
    with app.app_context():
        n = Money.query.all()
        for i in n:
            dif = date.today() - i.change
            if dif.days >= 30:
                def get_reminder_template(title, app_url, app_url1):
                    return f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="UTF-8">
                        <meta name="viewport" content="width=device-width, initial-scale=1.0">
                        <title>Напоминание о накоплении - Money App</title>
                    </head>
                    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f4f7fa; line-height: 1.6;">
                        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-radius: 12px; overflow: hidden;">

                            <!-- Header (тот же стиль) -->
                            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; text-align: center; color: white;">
                                <h1 style="margin: 0; font-size: 28px; font-weight: 700;">Напоминание о накоплении</h1>
                                <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Money App</p>
                            </div>

                            <!-- Content -->
                            <div style="padding: 50px 40px;">
                                <h2 style="font-size: 24px; color: #2d3748; margin: 0 0 20px 0;">Добрый день!</h2>

                                <p style="font-size: 16px; color: #4a5568; margin: 0 0 30px 0;">
                                    Ваше накопление <strong>{title}</strong> не пополнялось уже долгое время.
                                </p>

                                <p style="font-size: 16px; color: #4a5568; margin: 0 0 40px 0;">
                                    Рекомендуем проверить состояние накопления и внести пополнение.
                                </p>

                                <!-- CTA Button (тот же стиль) -->
                                <div style="text-align: center; margin: 0 0 35px 0;">
                                    <a href="{app_url}" style="
                                        background: linear-gradient(135deg, #48bb78, #38a169); 
                                        color: white; 
                                        padding: 15px 40px; 
                                        text-decoration: none; 
                                        border-radius: 10px; 
                                        font-weight: 600; 
                                        font-size: 16px; 
                                        display: inline-block;
                                        box-shadow: 0 4px 15px rgba(72,187,120,0.4);
                                    ">Проверить накопление</a>
                                </div>

                                <!-- Информационная секция -->
                                <div style="background: #edf2f7; border-radius: 10px; padding: 25px; margin: 30px 0;">
                                    <p style="margin: 0 0 10px 0; font-size: 15px; color: #4a5568; text-align: center;">
                                        <strong>Что делать дальше:</strong>
                                    </p>
                                    <p style="margin: 0; font-size: 14px; color: #718096; text-align: center;">
                                        Перейдите по ссылке → пополните баланс → продолжайте копить
                                    </p>
                                </div>
                            </div>

                            <!-- Footer (тот же стиль) -->
                            <div style="background: #2d3748; color: #a0aec0; padding: 30px; text-align: center; font-size: 14px;">
                                <p style="margin: 0 0 10px 0;">
                                    © 2026 Money App. Все права защищены.
                                </p>
                                <p style="margin: 0; opacity: 0.8;">
                                    <a href="https://money--alexfevr.replit.app" style="color: #63b3ed;">https://money--alexfevr.replit.app</a> | 
                                    <a href="{app_url1}" style="color: #63b3ed;">Отписаться</a>
                                </p>
                            </div>
                        </div>
                    </body>
                    </html>
                    """
                if i.notification_user:
                    msg = Message('Напоминание', sender='', recipients=[User.query.filter_by(username = i.user).first().email])
                    s = "https://money--alexfevr.replit.app/card/" + str(i.id)
                    s1 = "https://money--alexfevr.replit.app/set_email/" + str(i.id)
                    msg.html = get_reminder_template(i.title, s, s1)
                    mail.send(msg)
                if i.notification_users:
                    for user_login in i.notification_users.split(', '):
                        msg = Message('Напоминание', sender='', recipients=[User.query.filter_by(username = user_login).first().email])
                        s = "/card/" + str(i.id)
                        s1 = "https://money--alexfevr.replit.app/set_email/" + str(i.id)
                        msg.html = get_reminder_template(i.title, s, s1)
                        mail.send(msg)

scheduler.add_job(send_notification, 'cron', hour=10, minute=0)
scheduler.start()

if __name__ == '__main__':
    app.run(debug=True)
