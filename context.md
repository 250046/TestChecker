TECHNICAL SPECIFICATION
Mr Qilichbek Test Tekshiruvchi Telegram Bot

Backend: Python (aiogram)
Database: Supabase (PostgreSQL)
Deployment: Railway
Bot language: Uzbek (Latin)

1. SYSTEM ARCHITECTURE
Telegram User
      ↓
Telegram Bot (aiogram)
      ↓
Supabase PostgreSQL
      ↓
Railway Hosting

2. TECHNOLOGY STACK
Component	Technology
Bot Framework	Python (aiogram v3)
Database	Supabase (PostgreSQL)
ORM / DB Access	asyncpg / SQLAlchemy
Hosting	Railway
Environment Variables	Railway Secrets
Admin Auth	Telegram user_id whitelist
3. DATABASE DESIGN (SUPABASE)
3.1 users table
users (
    id BIGINT PRIMARY KEY,        -- Telegram user_id
    full_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
)

3.2 tests table
tests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    test_code TEXT UNIQUE NOT NULL,
    test_name TEXT NOT NULL,
    correct_answers TEXT[] NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
)

3.3 test_points table
test_points (
    test_id UUID REFERENCES tests(id),
    points INTEGER[] NOT NULL
)

3.4 results table
results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id BIGINT REFERENCES users(id),
    test_id UUID REFERENCES tests(id),
    score INTEGER NOT NULL,
    submitted_at TIMESTAMP DEFAULT NOW(),
    UNIQUE (user_id, test_id)
)


👉 UNIQUE (user_id, test_id) enforces “each test only once” rule

4. BOT LOGIC (STATE MACHINE)
4.1 /start

Bot message (Uzbek):

Assalom alaykum Mr Qilichbek ning test tekshiruvchi botiga xush kelibsiz.
Iltimos ism familiyangizni kiriting.

4.2 Name Validation Logic

Validation rules:

Two words required

No numbers or symbols

Last name:

Ends with v → male

Ends with va → female

❌ Invalid → repeat request
✅ Valid → save to users table

Bot (invalid):

Ism familiya noto‘g‘ri kiritildi.
Familiya erkaklar uchun "v", ayollar uchun "va" bilan tugashi kerak.
Iltimos qayta kiriting.

4.3 Test Submission

Input format:

testkodi*a,b,c,d,-1,2,1/2,1.2


Bot (instructions):

Hurmatli (Ism Familiya),
qaysi testni tekshirtirmoqchi bo‘lsangiz avval test kodi va yulduzcha qo‘yib javoblaringizni kiriting.
Xatolar yo‘qligiga amin bo‘lsangiz keyin menga tashlang,
sababi har bir testni bir marta tekshirtira olasiz.

4.4 Submission Validation

Checks:

Test code exists

Format contains *

Answer count matches

User hasn’t submitted before

Bot (already submitted):

Siz ushbu testni avval topshirgansiz.
Har bir test faqat bir marta tekshiriladi.

4.5 Score Calculation
FOR each answer:
    IF user_answer == correct_answer:
        add corresponding point


Score stored in results table.

4.6 Result Response
(Test nomi) testidan (XXX) ball oldingiz.

< 700
Kamchiliklaringiz ko‘p ekan.
Ustingizda ko‘proq ishlang yoki Mr Qilichbek kurslariga qo‘shiling.

750–799
Mayda xatolar bor ekan.
Ustingizda ozroq ishlang.

800
Juda zo‘r natija (Ism Familiya)!
Imtihonda ham shu natijaga erishish nasib qilsin.

5. ADMIN SYSTEM
5.1 Admin Access

Admin IDs stored in environment variable:

ADMIN_IDS=12345678,98765432


Command: /admin

❌ Not admin:

Siz admin emassiz.


✅ Admin:

Admin panelga xush kelibsiz.

5.2 Admin Keyboard

Buttons:

➕ Test yaratish

⭐ Ball qo‘shish

📊 Statistika

5.3 Test Creation

Input format:

Test nomi+a,b,c,d,a,c,b


Actions:

Generate test_code

Save to tests

Bot:

Test muvaffaqiyatli yaratildi.

5.4 Assign Points

Input:

5,5,5,5,5


Saved to test_points.

5.5 Statistics

Query:

SELECT users.full_name, tests.test_name, results.score, results.submitted_at
FROM results
JOIN users ON results.user_id = users.id
JOIN tests ON results.test_id = tests.id;


Bot output:

Ism Familiya: Ali Qodirov
Test: Matematika
Ball: 760
Sana: 2026-01-02 14:35

6. DEPLOYMENT (RAILWAY)
6.1 Railway Setup

Create Railway project

Connect GitHub repository

Add environment variables:

BOT_TOKEN=xxxxx
SUPABASE_DB_URL=postgresql://...
ADMIN_IDS=...

6.2 Run Command
python main.py

7. SECURITY NOTES

Supabase Row Level Security enabled

Admin-only actions protected by Telegram ID

Database credentials stored only in Railway Secrets