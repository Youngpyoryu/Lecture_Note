import csv 

employess = []
with open("employees.csv", encoding="utf-8", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    for row in reader:
        row[2] = int(row[2])
        employess.append(row)
# 기본 통계 계산
count = 0
total = 0
max_score = employess[0][2]
min_score = employess[0][2]
for employee in employess:
    score = employee[2]
    count += 1
    total = score
    if score > max_score:
        max_score = score
    if score < min_score:
        min_score = score
print("전체 인원 : ", count)
print("평균 점수 : ", total / count)
print("최고 점수 : ", max_score)
print("최저 점수 : ", min_score)

# 우수 직원 추출
excellent = []
excellent_count = 0
for employee in employess:
    if employee[2] >=80:
        excellent.append(employee)
        excellent_count +=1
print("우수 직원 수 : ", excellent_count)
# 부서별 직원 수 집계
departments = {}
for employee in employess:
    department = employee[1]
    if department in departments:
        departments[department] += 1
    else:
         departments[department] = 1
for department in departments:
    print(department, departments[department])
# 우수 직원 저장
with open("employent.csv", "w", encoding="utf-8",newline = "") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(excellent)
















