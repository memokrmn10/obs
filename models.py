from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, academic, student
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student_profile = db.relationship('Student', backref='user', uselist=False, cascade='all, delete-orphan')
    academic_profile = db.relationship('Academic', backref='user', uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    student_no = db.Column(db.String(20), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)

    enrollments = db.relationship('Enrollment', backref='student', cascade='all, delete-orphan')
    grades = db.relationship('Grade', backref='student', cascade='all, delete-orphan')
    attendances = db.relationship('Attendance', backref='student', cascade='all, delete-orphan')

    def get_gno(self):
        """GNO (Genel Not Ortalaması) hesapla"""
        total_credits = 0
        total_weighted = 0
        for enrollment in self.enrollments:
            course = enrollment.course
            grade = Grade.query.filter_by(
                student_id=self.id,
                course_id=course.id
            ).first()
            if grade and grade.final is not None:
                letter_coeff = grade.get_letter_coeff()
                total_credits += course.credits
                total_weighted += letter_coeff * course.credits
        if total_credits == 0:
            return 0.0
        return round(total_weighted / total_credits, 2)

    def __repr__(self):
        return f'<Student {self.student_no}>'


class Academic(db.Model):
    __tablename__ = 'academics'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(50), nullable=False)  # Dr., Prof. Dr., Doç. Dr., vb.
    department = db.Column(db.String(100), nullable=False)

    courses = db.relationship('Course', backref='academic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Academic {self.user.full_name}>'


class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    credits = db.Column(db.Integer, nullable=False, default=3)
    academic_id = db.Column(db.Integer, db.ForeignKey('academics.id'), nullable=True)
    semester = db.Column(db.String(20), nullable=False, default='2024-2025 Güz')

    enrollments = db.relationship('Enrollment', backref='course', cascade='all, delete-orphan')
    grades = db.relationship('Grade', backref='course', cascade='all, delete-orphan')
    attendances = db.relationship('Attendance', backref='course', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Course {self.code}>'


class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', name='unique_enrollment'),
    )


class Grade(db.Model):
    __tablename__ = 'grades'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    vize = db.Column(db.Float, nullable=True)
    final = db.Column(db.Float, nullable=True)
    proje = db.Column(db.Float, nullable=True)
    sunum = db.Column(db.Float, nullable=True)

    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', name='unique_grade'),
    )

    def get_raw_score(self):
        """Ham notu hesapla: Vize %30, Final %40, Proje %20, Sunum %10"""
        score = 0
        weight = 0
        if self.vize is not None:
            score += self.vize * 0.30
            weight += 0.30
        if self.final is not None:
            score += self.final * 0.40
            weight += 0.40
        if self.proje is not None:
            score += self.proje * 0.20
            weight += 0.20
        if self.sunum is not None:
            score += self.sunum * 0.10
            weight += 0.10
        if weight == 0:
            return None
        return round(score / weight * 1, 2)

    def get_letter_grade(self):
        """Harf notunu hesapla"""
        score = self.get_raw_score()
        if score is None:
            return '-'
        if score >= 90:
            return 'AA'
        elif score >= 85:
            return 'BA'
        elif score >= 80:
            return 'BB'
        elif score >= 75:
            return 'CB'
        elif score >= 70:
            return 'CC'
        elif score >= 65:
            return 'DC'
        elif score >= 60:
            return 'DD'
        elif score >= 50:
            return 'FD'
        else:
            return 'FF'

    def get_letter_coeff(self):
        """Harf notunun katsayısını döndür"""
        letter = self.get_letter_grade()
        coeffs = {
            'AA': 4.0, 'BA': 3.5, 'BB': 3.0, 'CB': 2.5,
            'CC': 2.0, 'DC': 1.5, 'DD': 1.0, 'FD': 0.5, 'FF': 0.0, '-': 0.0
        }
        return coeffs.get(letter, 0.0)


class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    attended = db.Column(db.Integer, nullable=False, default=0)   # Katıldığı ders sayısı
    total = db.Column(db.Integer, nullable=False, default=0)       # Toplam ders sayısı

    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', name='unique_attendance'),
    )

    def get_percentage(self):
        if self.total == 0:
            return 100
        return round((self.attended / self.total) * 100, 1)
