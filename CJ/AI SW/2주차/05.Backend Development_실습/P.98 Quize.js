function handleResponseStatus(status) {
  if (!Number.isInteger(status)) {
    return "알 수 없는 응답입니다.";
  } else if (status >= 200 && status <= 299) {
    return "요청이 성공적으로 처리되었습니다.";
  } else if (status === 401) {
    return "로그인이 필요합니다.";
  } else if (status === 403) {
    return "접근 권한이 없습니다.";
  } else if (status === 404) {
    return "요청한 데이터를 찾을 수 없습니다.";
  } else if (status === 422) {
    return "입력값을 확인해 주세요.";
  } else if (status === 429) {
    return "요청이 너무 많습니다. 잠시 후 다시 시도해 주세요.";
  } else if (status >= 500 && status <= 599) {
    return "서버 오류가 발생했습니다.";
  } else {
    return "알 수 없는 응답입니다.";
  }
}

// 테스트
console.log(handleResponseStatus(201));
console.log(handleResponseStatus(401));
console.log(handleResponseStatus(422));
console.log(handleResponseStatus(503));