# 한글(HWP) 양식 채우기

받은 `.hwp` 양식을 그대로 두고, 그 안의 문단만 원문 텍스트로 바꿔 새 `.hwp`를 만든다. 양식의 글꼴·크기·테두리·쪽 설정은 손대지 않는다.

```bash
cd tools/hwp
mvn -q compile dependency:build-classpath -Dmdep.outputFile=cp.txt
J="java -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -cp target/classes:$(cat cp.txt)"
$J Cells 양식.hwp                        # 1) 양식 구조 읽기: 상자(표), 문단, 글자 모양 번호
$J Build 양식.hwp 원문.txt 결과.hwp      # 2) 채우기
$J Verify 결과.hwp 원문.txt              # 3) 깨짐 검증: 다시 읽어 한 글자씩 대조. 실패하면 종료 코드 1
```

원문 형식(한 줄에 한 문단): `X|` 상자 밖 첫 줄, `T|` 제목, `S|` 부제, `N|` 이름(오른쪽), `H|` 목차 제목, `B|` 소제목(굵게), `1|` ○ 본문(`**앞부분**`은 굵게), `R|` 참고 문헌(9p), `E|` 빈 줄.

## 깨짐 검증은 생략하지 않는다

1. `Verify`: 불일치 0, 물음표·대체문자(U+FFFD) 0, 글꼴 이름이 한글로 그대로인지
2. 렌더 확인: `@rhwp/core`(npm, HWP 렌더러)로 쪽 이미지를 만들어 눈으로 본다. `view.html` + `shot.js` 참고
3. 자바 출력은 반드시 `-Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8`. 빠뜨리면 터미널에 `???`로 보인다(파일은 멀쩡해도 검증을 못 한다)

주의: hwplib의 `ParaText.addString`은 문단 끝 부호(13)를 스스로 맨 끝에 붙인다. 끝 부호를 직접 또 넣지 않는다. 글자 모양 위치는 끝 부호를 빼고 센다.
