import logging
import re
logging.basicConfig(
    filename="processing.log",
    level=logging.INFO,
    encoding="utf-8",
    format="%(asctime)s - %(levelname)s - %(message)s"
)
quantities = ["3", "-2", "three", "", "5"]
logging.info("데이터 검증 시작")
for quantity in quantities:
    if quantity == "":
        logging.warning("수량 누락")
    elif not re.fullmatch(r"-?[0-9]+", quantity):
        logging.warning(f"형식 오류: {quantity}")
    elif int(quantity) < 1:
        logging.warning(f"범위 오류: {quantity}")
    else:
        logging.info(f"정상 수량: {quantity}")
logging.info("데이터 검증 완료")