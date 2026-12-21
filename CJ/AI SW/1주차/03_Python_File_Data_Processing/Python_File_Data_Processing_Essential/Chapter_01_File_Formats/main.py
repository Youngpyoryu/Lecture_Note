import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
#main.py가 있는 디렉토리
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

input_file = DATA_DIR / "employent.csv"
output_file = OUTPUT_DIR / "result.csv"

#csv 파일 읽기~
with open(input_file,"r",encoding="utf-8",newline="") as f:
    reader = csv.reader(f)
    data = list(reader)

# csv 파일 저장
with open(output_file, "w", encoding="utf-8",newline="") as f:
    writer = csv.writer(f)
    writer.writerows(data)

print("저장 완료")

