from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Student, Academic, Course, Enrollment, Grade, Attendance
from werkzeug.security import generate_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'obs-super-secret-key-2024')

# Vercel: /tmp klasörü yazılabilir tek dizin; local: instance/ klasörü
if os.environ.get('VERCEL'):
    DB_PATH = '/tmp/obs.db'
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), 'obs.db')

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Lütfen giriş yapınız.'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─── AUTH ROUTES ───────────────────────────────────────────────────────────────

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for(f'{current_user.role}.dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(f'{current_user.role}.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', '').strip()
        user = User.query.filter_by(username=username, role=role).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            return redirect(url_for(f'{role}.dashboard'))
        flash('Kullanıcı adı, şifre veya rol hatalı!', 'error')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# ─── ADMIN ROUTES ──────────────────────────────────────────────────────────────

admin_bp = __import__('flask').Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.before_request
@login_required
def admin_required():
    if current_user.role != 'admin':
        flash('Bu sayfaya erişim yetkiniz yok.', 'error')
        return redirect(url_for('login'))


@admin_bp.route('/dashboard')
def dashboard():
    total_students = Student.query.count()
    total_academics = Academic.query.count()
    total_courses = Course.query.count()
    total_users = User.query.count()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        'admin/dashboard.html',
        total_students=total_students,
        total_academics=total_academics,
        total_courses=total_courses,
        total_users=total_users,
        recent_users=recent_users
    )


@admin_bp.route('/users')
def users():
    students = User.query.filter_by(role='student').all()
    academics = User.query.filter_by(role='academic').all()
    return render_template('admin/users.html', students=students, academics=academics)


@admin_bp.route('/users/add', methods=['POST'])
def add_user():
    role = request.form.get('role')
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    username = request.form.get('username')
    password = request.form.get('password')
    department = request.form.get('department')

    if User.query.filter_by(username=username).first():
        flash(f'"{username}" kullanıcı adı zaten kullanımda!', 'error')
        return redirect(url_for('admin.users'))
    if User.query.filter_by(email=email).first():
        flash(f'"{email}" e-posta zaten kayıtlı!', 'error')
        return redirect(url_for('admin.users'))

    user = User(username=username, full_name=full_name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    if role == 'student':
        student_no = request.form.get('student_no')
        student = Student(user_id=user.id, student_no=student_no, department=department)
        db.session.add(student)
    elif role == 'academic':
        title = request.form.get('title', 'Dr.')
        academic = Academic(user_id=user.id, title=title, department=department)
        db.session.add(academic)

    db.session.commit()
    flash(f'{full_name} başarıyla sisteme eklendi!', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Admin kullanıcısı silinemez!', 'error')
        return redirect(url_for('admin.users'))
    name = user.full_name
    db.session.delete(user)
    db.session.commit()
    flash(f'{name} başarıyla silindi!', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/courses')
def courses():
    courses = Course.query.all()
    academics = Academic.query.all()
    return render_template('admin/courses.html', courses=courses, academics=academics)


@admin_bp.route('/courses/add', methods=['POST'])
def add_course():
    code = request.form.get('code')
    name = request.form.get('name')
    credits = int(request.form.get('credits', 3))
    academic_id = request.form.get('academic_id') or None
    semester = request.form.get('semester', '2024-2025 Güz')

    if Course.query.filter_by(code=code).first():
        flash(f'"{code}" ders kodu zaten mevcut!', 'error')
        return redirect(url_for('admin.courses'))

    course = Course(code=code, name=name, credits=credits,
                    academic_id=academic_id, semester=semester)
    db.session.add(course)
    db.session.commit()
    flash(f'{name} dersi başarıyla eklendi!', 'success')
    return redirect(url_for('admin.courses'))


@admin_bp.route('/courses/delete/<int:course_id>', methods=['POST'])
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    name = course.name
    db.session.delete(course)
    db.session.commit()
    flash(f'{name} dersi silindi!', 'success')
    return redirect(url_for('admin.courses'))


@admin_bp.route('/courses/assign', methods=['POST'])
def assign_course():
    course_id = request.form.get('course_id')
    academic_id = request.form.get('academic_id')
    course = Course.query.get_or_404(course_id)
    course.academic_id = academic_id if academic_id else None
    db.session.commit()
    flash('Ders ataması güncellendi!', 'success')
    return redirect(url_for('admin.courses'))


app.register_blueprint(admin_bp)


# ─── ACADEMIC ROUTES ───────────────────────────────────────────────────────────

academic_bp = __import__('flask').Blueprint('academic', __name__, url_prefix='/academic')


@academic_bp.before_request
@login_required
def academic_required():
    if current_user.role != 'academic':
        flash('Bu sayfaya erişim yetkiniz yok.', 'error')
        return redirect(url_for('login'))


@academic_bp.route('/dashboard')
def dashboard():
    academic = current_user.academic_profile
    courses = academic.courses if academic else []
    total_students = sum(len(c.enrollments) for c in courses)
    return render_template(
        'academic/dashboard.html',
        academic=academic,
        courses=courses,
        total_students=total_students
    )


@academic_bp.route('/course/<int:course_id>')
def course_students(course_id):
    academic = current_user.academic_profile
    course = Course.query.get_or_404(course_id)
    if course.academic_id != academic.id:
        flash('Bu derse erişim yetkiniz yok.', 'error')
        return redirect(url_for('academic.dashboard'))
    enrollments = course.enrollments
    student_data = []
    for enr in enrollments:
        student = enr.student
        grade = Grade.query.filter_by(student_id=student.id, course_id=course.id).first()
        attendance = Attendance.query.filter_by(student_id=student.id, course_id=course.id).first()
        student_data.append({
            'student': student,
            'grade': grade,
            'attendance': attendance
        })
    return render_template(
        'academic/students.html',
        course=course,
        student_data=student_data
    )


@academic_bp.route('/student/<int:student_id>')
def student_profile(student_id):
    academic = current_user.academic_profile
    student = Student.query.get_or_404(student_id)
    # Sadece bu akademisyenin dersine kayıtlı öğrencileri görebilir
    my_course_ids = [c.id for c in academic.courses]
    enrolled_in_my_courses = [e for e in student.enrollments if e.course_id in my_course_ids]
    if not enrolled_in_my_courses:
        flash('Bu öğrenciye erişim yetkiniz yok.', 'error')
        return redirect(url_for('academic.dashboard'))
    all_enrollments = student.enrollments
    course_details = []
    for enr in all_enrollments:
        grade = Grade.query.filter_by(student_id=student.id, course_id=enr.course_id).first()
        attendance = Attendance.query.filter_by(student_id=student.id, course_id=enr.course_id).first()
        course_details.append({
            'course': enr.course,
            'grade': grade,
            'attendance': attendance
        })
    gno = student.get_gno()
    return render_template(
        'academic/student_profile.html',
        student=student,
        course_details=course_details,
        gno=gno
    )


@academic_bp.route('/grades/save', methods=['POST'])
def save_grades():
    student_id = int(request.form.get('student_id'))
    course_id = int(request.form.get('course_id'))
    academic = current_user.academic_profile
    course = Course.query.get_or_404(course_id)
    if course.academic_id != academic.id:
        return jsonify({'error': 'Yetki yok'}), 403

    grade = Grade.query.filter_by(student_id=student_id, course_id=course_id).first()
    if not grade:
        grade = Grade(student_id=student_id, course_id=course_id)
        db.session.add(grade)

    def parse_float(val):
        try:
            v = float(val)
            return max(0, min(100, v))
        except (TypeError, ValueError):
            return None

    grade.vize = parse_float(request.form.get('vize'))
    grade.final = parse_float(request.form.get('final'))
    grade.proje = parse_float(request.form.get('proje'))
    grade.sunum = parse_float(request.form.get('sunum'))

    # Devamsızlık
    att = Attendance.query.filter_by(student_id=student_id, course_id=course_id).first()
    if not att:
        att = Attendance(student_id=student_id, course_id=course_id)
        db.session.add(att)
    att_attended = request.form.get('attended')
    att_total = request.form.get('total')
    if att_attended is not None:
        try:
            att.attended = int(att_attended)
        except ValueError:
            pass
    if att_total is not None:
        try:
            att.total = int(att_total)
        except ValueError:
            pass

    db.session.commit()
    flash('Notlar kaydedildi!', 'success')
    return redirect(url_for('academic.course_students', course_id=course_id))


app.register_blueprint(academic_bp)


# ─── STUDENT ROUTES ────────────────────────────────────────────────────────────

student_bp = __import__('flask').Blueprint('student', __name__, url_prefix='/student')


@student_bp.before_request
@login_required
def student_required():
    if current_user.role != 'student':
        flash('Bu sayfaya erişim yetkiniz yok.', 'error')
        return redirect(url_for('login'))


@student_bp.route('/dashboard')
def dashboard():
    student = current_user.student_profile
    course_details = []
    for enr in student.enrollments:
        grade = Grade.query.filter_by(student_id=student.id, course_id=enr.course_id).first()
        attendance = Attendance.query.filter_by(student_id=student.id, course_id=enr.course_id).first()
        course_details.append({
            'course': enr.course,
            'grade': grade,
            'attendance': attendance
        })
    gno = student.get_gno()
    return render_template(
        'student/dashboard.html',
        student=student,
        course_details=course_details,
        gno=gno
    )


@student_bp.route('/course/<int:course_id>')
def course_detail(course_id):
    student = current_user.student_profile
    course = Course.query.get_or_404(course_id)
    enr = Enrollment.query.filter_by(student_id=student.id, course_id=course_id).first()
    if not enr:
        flash('Bu derse kayıtlı değilsiniz.', 'error')
        return redirect(url_for('student.dashboard'))
    grade = Grade.query.filter_by(student_id=student.id, course_id=course_id).first()
    attendance = Attendance.query.filter_by(student_id=student.id, course_id=course_id).first()
    return render_template(
        'student/course_detail.html',
        course=course,
        grade=grade,
        attendance=attendance,
        student=student
    )


app.register_blueprint(student_bp)


# ─── API ROUTES ────────────────────────────────────────────────────────────────

@app.route('/api/stats')
@login_required
def api_stats():
    if current_user.role != 'admin':
        return jsonify({'error': 'Yetki yok'}), 403
    return jsonify({
        'students': Student.query.count(),
        'academics': Academic.query.count(),
        'courses': Course.query.count(),
        'users': User.query.count()
    })


def seed_db():
    """Demo verileri yükle (sadece boş DB için)"""
    if User.query.count() > 0:
        return

    admin = User(username='admin', full_name='Sistem Yoneticisi', email='admin@obs.edu.tr', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)

    academic_data = [
        ('drcelik', 'Dr. Ahmet Celik', 'acelik@obs.edu.tr', 'Dr.', 'Bilgisayar Muhendisligi'),
        ('profkaya', 'Prof. Dr. Ayse Kaya', 'akaya@obs.edu.tr', 'Prof. Dr.', 'Yazilim Muhendisligi'),
        ('docyilmaz', 'Doc. Dr. Mehmet Yilmaz', 'myilmaz@obs.edu.tr', 'Doc. Dr.', 'Bilgisayar Muhendisligi'),
    ]
    academics = []
    for uname, fname, email, title, dept in academic_data:
        u = User(username=uname, full_name=fname, email=email, role='academic')
        u.set_password('hoca123')
        db.session.add(u)
        db.session.flush()
        a = Academic(user_id=u.id, title=title, department=dept)
        db.session.add(a)
        db.session.flush()
        academics.append(a)

    courses_data = [
        ('BM101', 'Programlamaya Giris', 4, academics[0], '2024-2025 Guz'),
        ('BM201', 'Veri Yapilari', 3, academics[0], '2024-2025 Guz'),
        ('BM301', 'Algoritma Analizi', 3, academics[1], '2024-2025 Guz'),
        ('BM401', 'Veritabani Sistemleri', 4, academics[1], '2024-2025 Guz'),
        ('BM501', 'Yapay Zeka', 3, academics[2], '2024-2025 Guz'),
        ('BM601', 'Bilgisayar Aglari', 3, academics[2], '2024-2025 Guz'),
    ]
    courses = []
    for code, name, cred, acad, sem in courses_data:
        c = Course(code=code, name=name, credits=cred, academic_id=acad.id, semester=sem)
        db.session.add(c)
        db.session.flush()
        courses.append(c)

    student_data = [
        ('std001', 'Ali Veli', 'ali.veli@student.obs.edu.tr', '20210001', 'Bilgisayar Muhendisligi'),
        ('std002', 'Zeynep Arslan', 'zeynep.arslan@student.obs.edu.tr', '20210002', 'Bilgisayar Muhendisligi'),
        ('std003', 'Emre Sahin', 'emre.sahin@student.obs.edu.tr', '20210003', 'Yazilim Muhendisligi'),
        ('std004', 'Selin Gunes', 'selin.gunes@student.obs.edu.tr', '20210004', 'Yazilim Muhendisligi'),
        ('std005', 'Kaan Demir', 'kaan.demir@student.obs.edu.tr', '20210005', 'Bilgisayar Muhendisligi'),
    ]
    students = []
    for uname, fname, email, sno, dept in student_data:
        u = User(username=uname, full_name=fname, email=email, role='student')
        u.set_password('ogrenci123')
        db.session.add(u)
        db.session.flush()
        s = Student(user_id=u.id, student_no=sno, department=dept)
        db.session.add(s)
        db.session.flush()
        students.append(s)

    enrollment_data = [
        (0, 0, 75, 82, 90, 85, 12, 14), (0, 1, 68, 74, 78, 70, 11, 14),
        (0, 2, 55, 60, 65, 58, 10, 14), (0, 4, 88, 92, 95, 90, 14, 14),
        (1, 0, 90, 88, 95, 92, 14, 14), (1, 1, 85, 87, 80, 88, 13, 14),
        (1, 3, 78, 80, 85, 82, 12, 14), (1, 5, 70, 75, 72, 68, 11, 14),
        (2, 0, 60, 55, 70, 65,  9, 14), (2, 2, 72, 68, 75, 70, 10, 14),
        (2, 4, 80, 85, 88, 82, 13, 14), (3, 1, 88, 90, 85, 92, 14, 14),
        (3, 3, 75, 78, 80, 76, 12, 14), (3, 5, 65, 70, 68, 72, 11, 14),
        (4, 0, 45, 50, 55, 48,  8, 14), (4, 2, 58, 62, 60, 55,  9, 14),
        (4, 4, 72, 70, 75, 68, 10, 14),
    ]
    for si, ci, vize, final, proje, sunum, att, tot in enrollment_data:
        db.session.add(Enrollment(student_id=students[si].id, course_id=courses[ci].id))
        db.session.add(Grade(student_id=students[si].id, course_id=courses[ci].id,
                             vize=vize, final=final, proje=proje, sunum=sunum))
        db.session.add(Attendance(student_id=students[si].id, course_id=courses[ci].id,
                                  attended=att, total=tot))
    db.session.commit()


# Vercel ve local icin DB'yi baslatma
with app.app_context():
    db.create_all()
    seed_db()


if __name__ == '__main__':
    app.run(debug=True, port=5000)
