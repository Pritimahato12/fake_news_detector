from news import app
from flask import render_template, redirect, url_for, flash
from news.models import User
from news.forms import RegisterForm, LoginForm
from news import db
from flask_login import login_user
from flask_login import login_user, logout_user, login_required
from news.ai_agent import chat as ai_chat, clear_chat as ai_clear_chat
# from news.url_scraper import extract_text_from_url, analyze_news_url, ai_agent_response
from flask import request, jsonify
import re
import datetime



@app.route('/')
@app.route('/home')
# @login_required
def home_page():
    return render_template('home.html')

@app.route('/about')
def about_page():
  return render_template('about.html')

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()
    if form.validate_on_submit():
        user_to_create = User(username=form.username.data,
                              email_address=form.email_address.data,
                              password=form.password1.data)
        db.session.add(user_to_create)
        db.session.commit()
        login_user(user_to_create)
        flash(f"Account created successfully! You are now logged in as {user_to_create.username}", category='success')
        return redirect(url_for('home_page'))
    
    if form.errors != {}: #If there are not errors from the validations
        for err_msg in form.errors.values():
            flash(f'There was an error with creating a user: {err_msg}', category='danger')
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm()
    if form.validate_on_submit():
        attempted_user = User.query.filter_by(username=form.username.data).first()
        if attempted_user and attempted_user.check_password_correction(
                attempted_password=form.password.data
        ):
            login_user(attempted_user)
            flash(f'Success! You are logged in as: {attempted_user.username}', category='success')
            return redirect(url_for('home_page'))
        else:
            flash('Username and password are not match! Please try again', category='danger')

    return render_template('login.html', form=form)


@app.route('/logout')
def logout_page():
    logout_user()
    flash("You have been logged out!", category='info')
    return redirect(url_for("home_page"))

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json()
    user_message = data.get("message", "")
    if not user_message:
        return jsonify({"reply": "No message received."})

    today = datetime.date.today().isoformat()
    user_message = f"[Date: {today}] {user_message}"
    
    reply = ai_chat(user_message)
    return jsonify({"reply": reply})


# Optional: clear chat endpoint
@app.route("/clear_chat", methods=["POST"])
def clear_chat_endpoint():
    ai_clear_chat()
    return jsonify({"status": "cleared"})