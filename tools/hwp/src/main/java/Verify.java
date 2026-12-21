import kr.dogfoot.hwplib.reader.HWPReader;
import kr.dogfoot.hwplib.object.HWPFile;
import kr.dogfoot.hwplib.object.bodytext.paragraph.Paragraph;
import kr.dogfoot.hwplib.object.bodytext.control.*;
import java.nio.file.*;
import java.util.*;
/** 한글 깨짐 검증: 저장한 HWP를 다시 읽어 원문과 한 글자씩 대조한다. */
public class Verify { public static void main(String[] a) throws Exception {
  HWPFile f = HWPReader.fromFile(a[0]);
  List<String> exp = new ArrayList<>();
  for (String ln : Files.readAllLines(Paths.get(a[1]), java.nio.charset.StandardCharsets.UTF_8)) {
    if (ln.isBlank()) continue; String k = ln.substring(0, ln.indexOf('|')), s = ln.substring(ln.indexOf('|') + 1).replace("**", "");
    if (k.equals("X")) continue; exp.add(k.equals("1") ? "○ " + s : (k.equals("E") ? " " : s)); }
  var sec = f.getBodyText().getSectionList().get(0);
  String outer = sec.getParagraph(0).getNormalString();
  List<String> got = new ArrayList<>();
  for (Paragraph pg : sec.getParagraphs()) if (pg.getControlList() != null) for (Control c : pg.getControlList())
    if (c instanceof kr.dogfoot.hwplib.object.bodytext.control.ControlTable)
      for (Paragraph cp : ((ControlTable) c).getRowList().get(0).getCellList().get(0).getParagraphList()) got.add(cp.getNormalString());
  int bad = 0;
  for (int i = 0; i < Math.max(exp.size(), got.size()); i++) {
    String e = i < exp.size() ? exp.get(i) : "<없음>", g = i < got.size() ? got.get(i) : "<없음>";
    if (!e.equals(g)) { bad++; System.out.println("불일치 " + i + "\n  기대: " + e + "\n  실제: " + g); }
  }
  String all = outer + String.join("\n", got);
  long q = all.chars().filter(ch -> ch == '?' || ch == 0xFFFD).count();
  long hangul = all.chars().filter(ch -> ch >= 0xAC00 && ch <= 0xD7A3).count();
  long latin = all.chars().filter(ch -> (ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z')).count();
  System.out.println("바깥 문단: " + outer);
  System.out.println("문단 " + got.size() + "개, 불일치 " + bad + ", 물음표·대체문자 " + q + ", 한글 " + hangul + "자, 로마자 " + latin + "자");
  StringBuilder faces = new StringBuilder(); for (var fn : f.getDocInfo().getHangulFaceNameList()) faces.append(fn.getName()).append(" / ");
  System.out.println("글꼴: " + faces);
  System.exit(bad == 0 && q == 0 ? 0 : 1);
}}
