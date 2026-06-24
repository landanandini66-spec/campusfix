from flask import Flask

from flask import render_template

from flask import request

from flask import redirect

from flask import session



from models import db

from models import User

from models import Complaint



import os

from werkzeug.utils import secure_filename



app = Flask(__name__)



app.secret_key = "campusfix"



app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

app.config['UPLOAD_FOLDER'] = 'static/uploads'



db.init_app(app)



with app.app_context():

    db.create_all()





# ================= HOME =================



@app.route('/')

def home():

    return redirect('/admin_login')





# ================= REGISTER =================



@app.route('/register', methods=['GET', 'POST'])

def register():



    if request.method == 'POST':



        name = request.form['name']

        email = request.form['email']

        password = request.form['password']



        existing = User.query.filter_by(email=email).first()



        if existing:

            return "Email already registered"



        user = User(

            name=name,

            email=email,

            password=password

        )



        db.session.add(user)

        db.session.commit()



        return redirect('/login')



    return render_template('register.html')





# ================= STUDENT LOGIN =================



@app.route('/login', methods=['GET', 'POST'])

def login():



    if request.method == 'POST':



        email = request.form['email']

        password = request.form['password']



        user = User.query.filter_by(

            email=email

        ).first()



        if user and user.password == password:



            session['user_id'] = user.id



            return redirect('/dashboard')



        return render_template(

            'login.html',

            error="Invalid Email or Password"

        )



    return render_template('login.html')





# ================= STUDENT DASHBOARD =================



@app.route('/dashboard')

def dashboard():



    if 'user_id' not in session:

        return redirect('/login')



    complaints = Complaint.query.filter_by(

        user_id=session['user_id']

    ).all()



    return render_template(

        'dashboard.html',

        complaints=complaints

    )





# ================= NEW COMPLAINT =================



@app.route('/complaint', methods=['GET', 'POST'])

def complaint():



    if 'user_id' not in session:

        return redirect('/login')



    if request.method == 'POST':



        title = request.form['title']

        category = request.form['category']

        description = request.form['description']



        image = request.files['image']



        filename = ""



        if image and image.filename != "":



            filename = secure_filename(

                image.filename

            )



            image.save(

                os.path.join(

                    app.config['UPLOAD_FOLDER'],

                    filename

                )

            )



        c = Complaint(

            title=title,

            category=category,

            description=description,

            image=filename,

            status="Pending",

            user_id=session['user_id']

        )



        db.session.add(c)

        db.session.commit()



        return redirect('/dashboard')



    return render_template('complaint.html')





# ================= ADMIN LOGIN =================



@app.route('/admin_login', methods=['GET', 'POST'])

def admin_login():



    if request.method == 'POST':



        email = request.form['email']

        password = request.form['password']



        if (

            email == "admin@campusfix.com"

            and password == "admin123"

        ):



            session['admin'] = True



            return redirect('/admin')



        return render_template(

            'admin_login.html',

            error="Invalid Admin Credentials"

        )



    return render_template('admin_login.html')





# ================= ADMIN DASHBOARD =================



@app.route('/admin')

def admin():



    if 'admin' not in session:

        return redirect('/admin_login')



    complaints = Complaint.query.all()



    return render_template(

        'admin_dashboard.html',

        complaints=complaints

    )





# ================= UPDATE STATUS =================



@app.route('/update_status/<int:id>/<status>')

def update_status(id, status):



    if 'admin' not in session:

        return redirect('/admin_login')



    complaint = Complaint.query.get(id)



    if complaint:



        complaint.status = status



        db.session.commit()



    return redirect('/admin')





# ================= RESOLVE COMPLAINT =================



@app.route('/resolve/<int:id>')

def resolve(id):



    if 'admin' not in session:

        return redirect('/admin_login')



    complaint = Complaint.query.get(id)



    if complaint:



        complaint.status = "Resolved"



        db.session.commit()



    return redirect('/admin')





# ================= ADMIN LOGOUT =================



@app.route('/admin_logout')

def admin_logout():



    session.pop('admin', None)



    return redirect('/admin_login')





# ================= STUDENT LOGOUT =================



@app.route('/logout')

def logout():



    session.clear()



    return redirect('/login')





# ================= RUN APP =================



if __name__ == '__main__':



    app.run(

        debug=True

    )   