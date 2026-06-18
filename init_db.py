"""
OBS Sistemi - Demo Veri Yükleyici
Çalıştırma: python init_db.py
"""
from app import app, db
from models import User, Student, Academic, Course, Enrollment, Grade, Attendance


def init_database():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ── ADMIN ──────────────────────────────────────────────────────
        admin = User(
            username='admin',
            full_name='Sistem Yöneticisi',
            email='admin@obs.edu.tr',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)

        # ── AKADEMİSYENLER ────────────────────────────────────────────
        academic_users = [
            {'username': 'drcelik', 'full_name': 'Dr. Ahmet Çelik',
             'email': 'acelik@obs.edu.tr', 'title': 'Dr.', 'department': 'Bilgisayar Mühendisliği'},
            {'username': 'profkaya', 'full_name': 'Prof. Dr. Ayşe Kaya',
             'email': 'akaya@obs.edu.tr', 'title': 'Prof. Dr.', 'department': 'Yazılım Mühendisliği'},
            {'username': 'docyilmaz', 'full_name': 'Doç. Dr. Mehmet Yılmaz',
             'email': 'myilmaz@obs.edu.tr', 'title': 'Doç. Dr.', 'department': 'Bilgisayar Mühendisliği'},
        ]

        academics = []
        for au in academic_users:
            u = User(username=au['username'], full_name=au['full_name'],
                     email=au['email'], role='academic')
            u.set_password('hoca123')
            db.session.add(u)
            db.session.flush()
            a = Academic(user_id=u.id, title=au['title'], department=au['department'])
            db.session.add(a)
            db.session.flush()
            academics.append(a)

        # ── DERSLER ───────────────────────────────────────────────────
        courses_data = [
            {'code': 'BM101', 'name': 'Programlamaya Giriş', 'credits': 4, 'academic': academics[0], 'semester': '2024-2025 Güz'},
            {'code': 'BM201', 'name': 'Veri Yapıları', 'credits': 3, 'academic': academics[0], 'semester': '2024-2025 Güz'},
            {'code': 'BM301', 'name': 'Algoritma Analizi', 'credits': 3, 'academic': academics[1], 'semester': '2024-2025 Güz'},
            {'code': 'BM401', 'name': 'Veritabanı Sistemleri', 'credits': 4, 'academic': academics[1], 'semester': '2024-2025 Güz'},
            {'code': 'BM501', 'name': 'Yapay Zeka', 'credits': 3, 'academic': academics[2], 'semester': '2024-2025 Güz'},
            {'code': 'BM601', 'name': 'Bilgisayar Ağları', 'credits': 3, 'academic': academics[2], 'semester': '2024-2025 Güz'},
        ]

        courses = []
        for cd in courses_data:
            c = Course(
                code=cd['code'], name=cd['name'],
                credits=cd['credits'], academic_id=cd['academic'].id,
                semester=cd['semester']
            )
            db.session.add(c)
            db.session.flush()
            courses.append(c)

        # ── ÖĞRENCİLER ────────────────────────────────────────────────
        students_data = [
            {'username': 'std001', 'full_name': 'Ali Veli', 'email': 'ali.veli@student.obs.edu.tr',
             'student_no': '20210001', 'department': 'Bilgisayar Mühendisliği'},
            {'username': 'std002', 'full_name': 'Zeynep Arslan', 'email': 'zeynep.arslan@student.obs.edu.tr',
             'student_no': '20210002', 'department': 'Bilgisayar Mühendisliği'},
            {'username': 'std003', 'full_name': 'Emre Şahin', 'email': 'emre.sahin@student.obs.edu.tr',
             'student_no': '20210003', 'department': 'Yazılım Mühendisliği'},
            {'username': 'std004', 'full_name': 'Selin Güneş', 'email': 'selin.gunes@student.obs.edu.tr',
             'student_no': '20210004', 'department': 'Yazılım Mühendisliği'},
            {'username': 'std005', 'full_name': 'Kaan Demir', 'email': 'kaan.demir@student.obs.edu.tr',
             'student_no': '20210005', 'department': 'Bilgisayar Mühendisliği'},
        ]

        students = []
        for sd in students_data:
            u = User(username=sd['username'], full_name=sd['full_name'],
                     email=sd['email'], role='student')
            u.set_password('ogrenci123')
            db.session.add(u)
            db.session.flush()
            s = Student(user_id=u.id, student_no=sd['student_no'], department=sd['department'])
            db.session.add(s)
            db.session.flush()
            students.append(s)

        # ── KAYITLAR & NOTLAR ─────────────────────────────────────────
        enrollment_data = [
            # (student_idx, course_idx, vize, final, proje, sunum, attended, total)
            (0, 0, 75, 82, 90, 85, 12, 14),
            (0, 1, 68, 74, 78, 70, 11, 14),
            (0, 2, 55, 60, 65, 58, 10, 14),
            (0, 4, 88, 92, 95, 90, 14, 14),

            (1, 0, 90, 88, 95, 92, 14, 14),
            (1, 1, 85, 87, 80, 88, 13, 14),
            (1, 3, 78, 80, 85, 82, 12, 14),
            (1, 5, 70, 75, 72, 68, 11, 14),

            (2, 0, 60, 55, 70, 65, 9, 14),
            (2, 2, 72, 68, 75, 70, 10, 14),
            (2, 4, 80, 85, 88, 82, 13, 14),

            (3, 1, 88, 90, 85, 92, 14, 14),
            (3, 3, 75, 78, 80, 76, 12, 14),
            (3, 5, 65, 70, 68, 72, 11, 14),

            (4, 0, 45, 50, 55, 48, 8, 14),
            (4, 2, 58, 62, 60, 55, 9, 14),
            (4, 4, 72, 70, 75, 68, 10, 14),
        ]

        for si, ci, vize, final, proje, sunum, attended, total in enrollment_data:
            enr = Enrollment(student_id=students[si].id, course_id=courses[ci].id)
            db.session.add(enr)
            grade = Grade(
                student_id=students[si].id, course_id=courses[ci].id,
                vize=vize, final=final, proje=proje, sunum=sunum
            )
            db.session.add(grade)
            att = Attendance(
                student_id=students[si].id, course_id=courses[ci].id,
                attended=attended, total=total
            )
            db.session.add(att)

        db.session.commit()

        print("=" * 60)
        print("  OBS Veritabani basariyla olusturuldu!")
        print("=" * 60)
        print("\nGIRIS BILGILERI:")
        print("\n[ADMIN]")
        print("   Kullanici adi : admin")
        print("   Sifre         : admin123")
        print("\n[AKADEMISYENLER] (sifre: hoca123):")
        for au in academic_users:
            print(f"   {au['full_name']:30s} -> {au['username']}")
        print("\n[OGRENCILER] (sifre: ogrenci123):")
        for sd in students_data:
            print(f"   {sd['full_name']:30s} -> {sd['username']}")
        print("\n" + "=" * 60)


if __name__ == '__main__':
    init_database()
