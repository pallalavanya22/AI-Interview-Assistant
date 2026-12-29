import urllib.request, urllib.parse, time, subprocess, http.cookiejar, sqlite3
p = subprocess.Popen(['.\\.venv\\Scripts\\python', 'app.py'])
time.sleep(3)

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
urllib.request.install_opener(opener)

login_data = urllib.parse.urlencode({'email':'profile@test.com','password':'pw'}).encode('utf-8')
try:
    urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5000/login', data=login_data))
except Exception: pass

conn = sqlite3.connect('database.db')
c = conn.cursor()
# Use standard INSERT since sqlite doesn't like OR REPLACE without unique constraints sometimes
try:
    c.execute("INSERT INTO resumes (id, user_id, filename, filepath, extracted_text) VALUES (1, 1, 'res.pdf', 'x', 'skills')")
    c.execute("INSERT INTO job_descriptions (id, user_id, company_name, job_role, jd_text) VALUES (1, 1, 'comp', 'role', 'jd skills')")
    c.execute("INSERT INTO interviews (id, user_id, resume_id, jd_id, interview_type, difficulty, total_questions, current_question_index, status) VALUES (1, 1, 1, 1, 'Technical', 'Easy', 5, 0, 'in_progress')")
    c.execute("INSERT INTO interview_questions (id, interview_id, question_text) VALUES (1, 1, 'What is python?')")
    conn.commit()
except Exception:
    pass # Likely already inserted
conn.close()

ans_data = urllib.parse.urlencode({'answer': 'Python is a snake.'}).encode('utf-8')
urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5000/interview/answer/1', data=ans_data))

res = urllib.request.urlopen('http://127.0.0.1:5000/interview/feedback/1').read().decode('utf-8')
if 'AI Evaluation' in res:
    print('POST /interview/answer & GET /interview/feedback passed')

p.kill()
