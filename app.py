from turtle import pd
from xml.dom.minidom import Document
from flask import Flask, render_template, url_for, request, redirect, g, flash, jsonify
import os
import requests
import sqlite3
from FDataBase import FDataBase
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user ,login_required,current_user,logout_user
from UserLogin import UserLogin

DATABASE = '/db/flsite.db'
DEBUG = True
SECRET_KEY = 'fdfdfdbnbn4n3nkwk1lklk54w'

app = Flask(__name__)
app.config.from_object(__name__)

app.config.update(dict(DATABASE=os.path.join(app.root_path,'flsite.db')))

login_manager = LoginManager(app)

app.secret_key = 'fdfdfdbnbn4n3nkwk1lklk54w'
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@login_manager.user_loader
def load_user(user_id):
    print("load user")
    return UserLogin().fromDB(user_id,dbase)

def connect_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn


def create_db():
    db = connect_db()
    with app.open_resource('templates/sq_db.sql', mode='r') as f:
        db.cursor().executescript(f.read())
    db.commit()
    db.close()



def get_db():
    if not hasattr(g,'link_db'):
        g.link_db = connect_db()
    return g.link_db

@app.route('/')
@app.route('/home')
def index():
    return render_template('index.html')

from flask import session

@app.route('/add_expense', methods=["POST", "GET"])
@login_required
def addExpense():
    if request.method == "POST":
        # Clear any existing flashed messages
        session.pop('_flashes', None)

        form_type = request.form.get('form_type')

        if form_type == 'expense':
            if len(request.form['name']) > 2:
                user_id = current_user.get_id()
                res = dbase.addExpense(request.form['name'], request.form['cost'], request.form['category'], user_id)
                if not res:
                    flash('Ошибка добавления расхода', category='error')
                else:
                    flash('Расход успешно добавлен', category='success')
            else:
                flash('Ошибка добавления расхода', category='error')

        elif form_type == 'income':
            if float(request.form['amount']) > 0:
                user_id = current_user.get_id()
                res = dbase.addIncome(request.form['source'], request.form['amount'], user_id)
                if not res:
                    flash('Ошибка добавления дохода', category='error')
                else:
                    flash('Доход успешно добавлен', category='success')
            else:
                flash('Ошибка добавления дохода', category='error')

    return render_template('add_expense.html', title="Добавление расхода")


from datetime import datetime


from itertools import groupby

@app.route('/history')
@login_required
def history():
    user_id = current_user.get_id()
    expenses = dbase.getExpenses(user_id)
    incomes = dbase.getIncomes(user_id)

    combined = []
    for expense in expenses:
        combined.append({
            'id': expense[0],
            'name': expense[1],
            'cost': expense[2],
            'category': expense[3],
            'date': datetime.fromtimestamp(expense[4]).strftime('%Y-%m-%d %H:%M:%S'),
            'date_only': datetime.fromtimestamp(expense[4]).strftime('%m-%d'),
            'type': 'expense'
        })
    for income in incomes:
        combined.append({
            'id': income[0],
            'source': income[1],
            'amount': income[2],
            'date': datetime.fromtimestamp(income[3]).strftime('%Y-%m-%d %H:%M:%S'),
            'date_only': datetime.fromtimestamp(income[3]).strftime('%m-%d'),
            'type': 'income'
        })

    # Сортировка комбинированного списка по дате в обратном порядке
    combined.sort(key=lambda x: x['date'], reverse=True)

    # Группировка записей по дате
    grouped_records = {}
    for date, group in groupby(combined, key=lambda x: x['date_only']):
        grouped_records[date] = list(group)

    return render_template('history.html', grouped_records=grouped_records)


@app.template_filter('custom_date_format')
def custom_date_format(value):
    # Преобразование "мм-дд" в "день месяца на русском"
    months = {
        '01': 'января', '02': 'февраля', '03': 'марта',
        '04': 'апреля', '05': 'мая', '06': 'июня',
        '07': 'июля', '08': 'августа', '09': 'сентября',
        '10': 'октября', '11': 'ноября', '12': 'декабря'
    }
    month_num = value[:2]  # Первые два символа "мм"
    day_num = value[3:]    # Символы после "мм-"

    return f"{int(day_num)} {months[month_num]}"

@app.route('/delete_record/<int:record_id>', methods=['POST'])
@login_required
def delete_record(record_id):
    user_id = current_user.get_id()
    res = dbase.deleteRecord(record_id, user_id)
    if not res:
        flash('Ошибка при удалении записи', category='error')
    else:
        flash('Запись успешно удалена', category='success')
    return redirect(url_for('history'))


dbase=None
@app.before_request
def before_request():
    global dbase
    db = get_db()
    dbase = FDataBase(db)

@app.teardown_appcontext
def close_db(error):
    if hasattr(g,'link_db'):
        g.link_db.close()


@app.route('/about')
def about():
    return render_template('about.html')

from werkzeug.utils import secure_filename
import pickle

# Load the TF-IDF vectorizer and KNN model
with open('tfidf_vectorizer.pkl', 'rb') as f:
    tfidf_vectorizer = pickle.load(f)

with open('knn_model.pkl', 'rb') as f:
    knn_model = pickle.load(f)

@app.route('/scan')
def scan():
    return render_template('scan.html')

@app.route('/upload_receipt', methods=['POST'])
def upload_receipt():
    if 'receipt' not in request.files:
        flash('No file part')
        return redirect(request.url)

    file = request.files['receipt']
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)

    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        url = 'https://proverkacheka.com/api/v1/check/get'
        data = {'token': '25740.utP6yiiuSBUhRoppn'}
        files = {'qrfile': open(filepath, 'rb')}

        r = requests.post(url, data=data, files=files)


        response_data = r.json()
        items = response_data['data']['json']['items']


        product_info = [{'name': item['name'], 'sum': item['sum']/100} for item in items]
        products = [item['name'] for item in items]


        tfidf_vectors = tfidf_vectorizer.transform(products)


        predicted_categories = knn_model.predict(tfidf_vectors)


        for i, product in enumerate(product_info):
            product['category'] = predicted_categories[i]

        predefined_categories = [
            'Продукты', 'Косметика и гигиена', 'Детские товары',
            'Товары для дома, дачи, авто', 'Бытовая химия и уборка',
            'Одежда', 'Зоотовары', 'Бытовая техника и электроника',
            'Спорт и активный отдых', 'Здоровье и медицина', 'ЖКХ',
            'Кафе и рестораны', 'Транспорт', 'Культура'
        ]

        for product in product_info:
            product['unique_categories'] = [category for category in predefined_categories if
                                            category != product['category']]
        minimal_product_info = 0;
        return render_template('scan.html', product_info=product_info,minimal_product_info=minimal_product_info)

    return render_template('upload_receipt.html')



import json


@app.route('/save_expenses', methods=['POST'])
@login_required
def save_expenses():
    if request.method == 'POST':
        minimal_product_info_json = request.form.get('minimal_product_info')

        try:
            minimal_product_info = json.loads(minimal_product_info_json)
        except json.JSONDecodeError as e:
            flash(f'Ошибка декодирования JSON: {str(e)}', category='error')
            return redirect(url_for('addExpense'))

        for product in minimal_product_info:
            name = product['name']
            sum = product['sum']
            category = product['category']

            user_id = current_user.get_id()
            res = dbase.addExpense(name, sum, category, user_id)
            if not res:
                flash('Ошибка добавления товара', category='error')
            else:
                flash('Товар успешно добавлен', category='success')

        return redirect(url_for('scan'))

    return render_template('scan.html')

@app.route('/analytics')
@login_required
def analytics():
    return render_template('analytics.html')

import time

import logging


@app.route('/get_analytics_data')
@login_required
def get_analytics_data():
    try:
        data_type = request.args.get('type')
        period = request.args.get('period', 'month')  # По умолчанию 'month', если не указано
        user_id = current_user.get_id()
        current_time = time.time()
        if period == 'week':
            start_time = current_time - 7 * 24 * 60 * 60  # Последние 7 дней
        elif period == 'month':
            start_time = current_time - 30 * 24 * 60 * 60  # Последние 30 дней
        elif period == 'year':
            start_time = current_time - 365 * 24 * 60 * 60  # Последние 365 дней
        else:
            start_time = 0  # По умолчанию все время, если период неизвестен

        # Получаем записи расходов или доходов для текущего пользователя
        if data_type == 'expenses':
            records = dbase.getExpenses(user_id)
        else:
            records = dbase.getIncomes(user_id)

        categories = {}
        for record in records:
            record_time = record[4] if data_type == 'expenses' else record[3]
            if record_time >= start_time:
                category = record[3] if data_type == 'expenses' else record[1]
                cost = record[2]
                if category in categories:
                    categories[category] += cost
                else:
                    categories[category] = cost

        response_data = {
            'labels': list(categories.keys()),
            'values': list(categories.values())
        }
        return jsonify(response_data)
    except Exception as e:
        logging.error(f"Ошибка получения get_analytics_data: {e}")
        return jsonify({"error": "Ошибка при получении данных"}), 500



from flask import Flask, send_file, request
from flask_login import login_required, current_user
import pandas as pd
import time
import io
from docx import Document


@app.route('/download_report')
@login_required
def download_report():
    try:
        data_type = request.args.get('type')
        period = request.args.get('period', 'month')  # По умолчанию 'month', если не указано
        grouping = request.args.get('grouping', 'category')
        file_format = request.args.get('format', 'excel')
        user_id = current_user.get_id()

        # Получаем записи на основе типа и периода
        current_time = time.time()
        if period == 'week':
            start_time = current_time - 7 * 24 * 60 * 60  # Последние 7 дней
        elif period == 'month':
            start_time = current_time - 30 * 24 * 60 * 60  # Последние 30 дней
        elif period == 'year':
            start_time = current_time - 365 * 24 * 60 * 60  # Последние 365 дней
        else:
            start_time = 0  # По умолчанию все время, если период неизвестен

        if data_type == 'expenses':
            records = dbase.getExpenses(user_id)
        else:
            records = dbase.getIncomes(user_id)

        # Обработка данных на основе группировки
        categories = {}
        total_sum = 0
        for record in records:
            record_time = record[4] if data_type == 'expenses' else record[3]
            if record_time >= start_time:
                if grouping == 'category':
                    category = record[3] if data_type == 'expenses' else record[1]
                else:
                    category = time.strftime('%Y-%m-%d', time.localtime(record_time))  # Группировка по дате
                expense_name = record[1]  # название расхода находится во 2-м столбце
                cost = round(record[2], 2)  # стоимость находится в 3-м столбце
                if category not in categories:
                    categories[category] = []
                categories[category].append({'expense': expense_name, 'cost': cost})
                total_sum += cost

        total_sum = round(total_sum, 2)

        # Генерация файла
        if file_format == 'excel':
            # Генерация Excel файла
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                rows = []
                for category, expenses in categories.items():
                    total_amount = round(sum(item['cost'] for item in expenses), 2)
                    for idx, expense in enumerate(expenses):
                        cost_text = f"{expense['cost']} ₽"
                        amount_text = f"{total_amount} ₽" if idx == 0 else ''
                        if idx == 0:
                            rows.append([category, expense['expense'], cost_text, amount_text])
                        else:
                            rows.append(['', expense['expense'], cost_text, ''])
                rows.append(['', '', '', ''])  # Пустая строка перед общей суммой
                rows.append(['', '', 'Общий итог', f"{total_sum} ₽"])
                df = pd.DataFrame(rows, columns=['Категория' if grouping == 'category' else 'Дата', 'Название', 'Сумма', 'Итог'])
                df.to_excel(writer, index=False, sheet_name='Sheet1')

                # Применяем жирный шрифт к заголовку
                workbook = writer.book
                worksheet = writer.sheets['Sheet1']
                header_format = workbook.add_format({'bold': True})
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, header_format)
            output.seek(0)
            return send_file(output, download_name='report.xlsx', as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        else:
            # Генерация Word файла
            output = io.BytesIO()
            document = Document()
            document.add_heading('Отчёт', 0)
            table = document.add_table(rows=1, cols=4)
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Категория' if grouping == 'category' else 'Дата'
            hdr_cells[1].text = 'Название'
            hdr_cells[2].text = 'Сумма'
            hdr_cells[3].text = 'Итог'
            for cell in hdr_cells:
                run = cell.paragraphs[0].runs[0]
                run.bold = True
            for category, expenses in categories.items():
                total_amount = round(sum(item['cost'] for item in expenses), 2)
                for idx, expense in enumerate(expenses):
                    row_cells = table.add_row().cells
                    cost_text = f"{expense['cost']} ₽"
                    amount_text = f"{total_amount} ₽" if idx == 0 else ''
                    if idx == 0:
                        row_cells[0].text = category
                        row_cells[3].text = amount_text
                    else:
                        row_cells[0].text = ''
                        row_cells[3].text = ''
                    row_cells[1].text = expense['expense']
                    row_cells[2].text = cost_text
            # Добавляем строку для общей суммы
            total_row_cells = table.add_row().cells
            total_row_cells[2].text = 'Общий итог'
            total_row_cells[3].text = f"{total_sum} ₽"
            document.save(output)
            output.seek(0)
            return send_file(output, download_name='report.docx', as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    except Exception as e:
        # Обработка исключений
        return str(e), 500




@app.route("/login", methods=["POST","GET"])
def login():
    if request.method == "POST":
        user = dbase.getUserByEmail(request.form['email'])
        if user and check_password_hash(user['psw'], request.form['psw']):
            userlogin = UserLogin().create(user)
            login_user(userlogin)
            return redirect(url_for('addExpense'))
        flash("Неверная пара логин/пароль","error")
    return render_template("login.html", title="Авторизация")


@app.route("/register", methods=["POST","GET"])
def register():
    if request.method == "POST":
        if len(request.form['name'])>4 and len(request.form['email'])>4 and len(request.form['psw'])>4 and request.form['psw']==request.form['psw2']:
            hash = generate_password_hash(request.form['psw'])
            res = dbase.addUser(request.form['name'], request.form['email'], hash)
            if res:
                flash("Вы успешно зарегистрированы", "success")
                return redirect(url_for('login'))
            else:
                flash("Ошибка при добавлении в БД", "error")
        else:
            flash("Неверно заполнены поля", "error")

    return render_template("register.html", title="Регистрация")

@app.route('/logout')
@login_required
def logout():
    logout_user()  # Выход пользователя из сеанса
    return redirect(url_for('index'))

if __name__=="__main__":
    app.run(debug=True)
