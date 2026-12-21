# curl 상품 API CRUD 실습

## 학습 목표
GET으로 상품을 조회하고, POST로 등록하고, PATCH로 일부를 수정하고, DELETE로 삭제합니다. 응답 상태 코드와 JSON을 함께 확인합니다.

## 준비
Python 3와 curl이 필요합니다. 외부 Python 패키지는 필요하지 않습니다. 압축을 푼 폴더에서 터미널을 여세요. Windows PowerShell 예제는 curl.exe를 사용합니다. macOS/Linux에서는 curl.exe를 curl로 바꾸세요.

## 1. 서버 실행
첫 번째 터미널에서 다음 명령을 실행합니다.

    python products_api.py

Windows에서 python을 찾지 못하면 py products_api.py를 시도하세요. 서버는 127.0.0.1:8000에서 실행됩니다. 포트가 사용 중이면 python products_api.py --port 8001로 실행하고 아래 주소의 포트도 바꾸세요. 종료는 Ctrl+C입니다.

서버는 메모리에 데이터를 저장합니다. 재시작하면 초기 상품 101~103으로 돌아갑니다. 이 서버는 로컬 교육용입니다.

## 2. 요청 보내기
서버를 켜 둔 채 같은 폴더에서 두 번째 터미널을 엽니다. PowerShell에서 주소를 설정합니다.

    $base = "http://localhost:8000/api/v1/products"

### 전체 조회와 단일 조회
    curl.exe -i "$base"
    curl.exe -i "$base/101"

기대 결과는 200 OK입니다. 첫 응답은 배열, 두 번째는 상품 객체입니다. -i는 응답 헤더도 보여 줍니다.

### 가격 필터
    curl.exe -i "${base}?min_price=30000"

30,000원 이상 상품 배열이 반환됩니다. 일치하는 상품이 없으면 200과 빈 배열이 반환됩니다.

### 상품 등록
product.json에 요청 JSON이 들어 있습니다.

    curl.exe -i -H "Content-Type: application/json" --data-binary "@product.json" "$base"

데이터를 전달하면 curl은 기본적으로 POST를 사용합니다. 201 Created와 새 id를 확인하세요. 첫 등록 ID는 보통 104이며 이후 등록할 때마다 증가합니다. 아래 예제의 104를 실제 응답 id로 바꾸세요.

### 가격 수정
    curl.exe -i -X PATCH -H "Content-Type: application/json" --data-binary "@patch.json" "$base/104"

200 OK와 수정된 price 30000을 확인하세요. PATCH는 전달한 필드만 수정합니다.

### 상품 삭제
    curl.exe -i -X DELETE "$base/104"
    curl.exe -i "$base/104"

삭제는 204 No Content, 재조회는 404 Not Found가 예상됩니다. 삭제 대상 ID를 확인하세요.

## 3. 오류 실습
    curl.exe -i -H "Content-Type: application/json" --data-binary "@invalid.json" "$base"
    curl.exe -i "${base}?min_price=-1"
    curl.exe -i "$base/999"

각각 400, 400, 404가 예상됩니다. invalid.json의 price가 음수이므로 등록이 거절됩니다.

## 4. macOS / Linux
같은 폴더에서 서버를 실행한 뒤 다른 터미널에서 다음처럼 요청합니다. python 명령이 없으면 python3를 사용하세요.

    base="http://localhost:8000/api/v1/products"
    curl -i "$base"
    curl -i -H "Content-Type: application/json" --data-binary "@product.json" "$base"
    curl -i -X PATCH -H "Content-Type: application/json" --data-binary "@patch.json" "$base/104"
    curl -i -X DELETE "$base/104"

실제 등록된 id로 104를 바꾸세요. JSON 파일은 현재 작업 폴더에 있어야 합니다.

## 5. 확인 문제
- GET 단일 응답과 목록 응답의 JSON 구조는 어떻게 다른가요?
- POST 응답의 id는 이후 어떤 요청에 사용하나요?
- 204 응답의 본문은 왜 비어 있나요?
- min_price=-1과 존재하지 않는 ID는 각각 어떤 상태 코드를 반환하나요?

## 6. 자동 점검
서버를 별도로 켜지 않아도 다음 명령으로 임시 포트에서 테스트합니다.

    python -m unittest -v test_api

테스트가 OK로 끝나면 CRUD와 기본 오류 처리가 통과한 것입니다.
