import kr.dogfoot.hwplib.reader.HWPReader;
import kr.dogfoot.hwplib.writer.HWPWriter;
import kr.dogfoot.hwplib.object.HWPFile;
import kr.dogfoot.hwplib.object.bodytext.paragraph.Paragraph;
import kr.dogfoot.hwplib.object.bodytext.paragraph.text.*;
import kr.dogfoot.hwplib.object.bodytext.control.*;
import kr.dogfoot.hwplib.object.bodytext.control.table.*;
import kr.dogfoot.hwplib.object.bodytext.control.gso.textbox.TextVerticalAlignment;
import kr.dogfoot.hwplib.object.docinfo.*;
import kr.dogfoot.hwplib.object.docinfo.parashape.Alignment;
import java.nio.file.*;
import java.util.*;

/** 양식 HWP의 상자(1칸 표) 안 문단을 content.txt 내용으로 바꿔 새 HWP로 저장한다. */
public class Build {
  static HWPFile f;

  static int addCS(int base, int size) {
    CharShape c = f.getDocInfo().getCharShapeList().get(base).clone();
    c.setBaseSize(size);
    f.getDocInfo().addNewCharShape();
    List<CharShape> l = f.getDocInfo().getCharShapeList();
    l.set(l.size() - 1, c);
    return l.size() - 1;
  }
  static int addPS(int base, Alignment al, int left, int indent, int top, int bottom) {
    ParaShape c = f.getDocInfo().getParaShapeList().get(base).clone();
    if (al != null) c.getProperty1().setAlignment(al);
    if (al == Alignment.Center) c.getProperty1().setLineDivideForHangul(kr.dogfoot.hwplib.object.docinfo.parashape.LineDivideForHangul.ByWord);
    c.setLeftMargin(left); c.setIndent(indent); c.setTopParaSpace(top); c.setBottomParaSpace(bottom);
    f.getDocInfo().addNewParaShape();
    List<ParaShape> l = f.getDocInfo().getParaShapeList();
    l.set(l.size() - 1, c);
    return l.size() - 1;
  }

  /** 문단의 일반 글자만 바꾸고, 구역·단 정의 같은 조판 부호와 문단 끝 부호는 지킨다. */
  static void setText(Paragraph p, List<String[]> runs, int psId) throws Exception {
    ParaText pt = p.getText();
    ArrayList<HWPChar> list = pt.getCharList();
    ArrayList<HWPChar> ctrls = new ArrayList<>();
    HWPChar end = null;
    for (HWPChar ch : list) {
      if (ch.getType() == HWPCharType.Normal) continue;
      if (ch.getCode() == 13) end = ch; else ctrls.add(ch);
    }
    list.clear(); list.addAll(ctrls);
    // addString은 문단 끝 부호(13)를 스스로 붙이고 그 앞에 끼워 넣는다. 위치는 끝 부호를 빼고 센다.
    p.deleteCharShape(); p.createCharShape();
    int n = 0;
    for (String[] r : runs) {
      if (r[0].isEmpty()) continue;
      int size = pt.getCharSize();
      boolean tail = !list.isEmpty() && list.get(list.size() - 1).getCode() == 13;
      int pos = n == 0 ? 0 : size - (tail ? 1 : 0);
      p.getCharShape().addParaCharShape(pos, Integer.parseInt(r[1])); n++;
      pt.addString(r[0]);
    }
    if (n == 0) { p.getCharShape().addParaCharShape(0, Integer.parseInt(runs.get(0)[1])); n = 1; }
    // 문단 끝 부호(13)는 맨 끝에 정확히 하나
    list.removeIf(ch -> ch.getType() != HWPCharType.Normal && ch.getCode() == 13);
    pt.addString("");
    p.getHeader().setCharacterCount(pt.getCharSize());
    p.getHeader().setCharShapeCount(n);
    p.getHeader().setParaShapeId(psId);
    p.deleteLineSeg();
    p.getHeader().setLineAlignCount(0);
  }

  /** '**굵게** 보통' 표기를 글자 모양 구간으로 나눈다. */
  static List<String[]> runs(String prefix, String s, int bold, int normal) {
    List<String[]> out = new ArrayList<>();
    if (!prefix.isEmpty()) out.add(new String[]{prefix, String.valueOf(normal)});
    int a = s.indexOf("**");
    if (a >= 0) {
      int b = s.indexOf("**", a + 2);
      if (a > 0) out.add(new String[]{s.substring(0, a), String.valueOf(normal)});
      out.add(new String[]{s.substring(a + 2, b), String.valueOf(bold)});
      out.add(new String[]{s.substring(b + 2), String.valueOf(normal)});
    } else out.add(new String[]{s, String.valueOf(normal)});
    return out;
  }

  public static void main(String[] a) throws Exception {
    f = HWPReader.fromFile(a[0]);
    List<String> lines = Files.readAllLines(Paths.get(a[1]), java.nio.charset.StandardCharsets.UTF_8);

    // 양식이 지정한 글자 모양: 제목 CS27(HY울릉도B 20), 15p CS10, 목차 CS32(휴먼명조 12 굵게), 본문 CS35(11), 굵게 CS37(11)
    final int T = 27, P15 = 10, H = 32, BODY = 35, BOLD = 37;
    final int REF = addCS(BODY, 900);   // 참고 문헌 9p, 검정
    final int PS_C = addPS(17, Alignment.Center, 0, 0, 0, 200);
    final int PS_R = addPS(17, Alignment.Right, 0, 0, 0, 0);
    final int PS_H = addPS(17, Alignment.Justify, 0, 0, 400, 300);
    final int PS_B = addPS(17, Alignment.Justify, 0, 0, 300, 200);
    final int PS_1 = addPS(17, Alignment.Justify, 400, -1300, 0, 250);
    final int PS_RF = addPS(17, Alignment.Justify, 0, -1700, 0, 120);
    final int PS_E = addPS(17, Alignment.Justify, 0, 0, 0, 0);

    var sec = f.getBodyText().getSectionList().get(0);
    Paragraph outer = sec.getParagraph(0);
    ControlTable box = null;
    for (Paragraph pg : sec.getParagraphs()) if (pg.getControlList() != null)
      for (Control c : pg.getControlList()) if (c instanceof ControlTable) box = (ControlTable) c;
    box.getTable().getProperty().setDivideAtPageBoundary(DivideAtPageBoundary.Divide);
    Cell cell = box.getRowList().get(0).getCellList().get(0);
    cell.getListHeader().getProperty().setTextVerticalAlignment(TextVerticalAlignment.Top);
    var plist = cell.getParagraphList();
    Paragraph proto = plist.getParagraph(7);

    List<Paragraph> made = new ArrayList<>();
    for (String ln : lines) {
      if (ln.isBlank()) continue;
      String k = ln.substring(0, ln.indexOf('|')), s = ln.substring(ln.indexOf('|') + 1);
      if (k.equals("X")) { int cs0 = (int) outer.getCharShape().getPositonShapeIdPairList().get(0).getShapeId();
        setText(outer, runs("", s, cs0, cs0), outer.getHeader().getParaShapeId()); continue; }
      Paragraph p = proto.clone();
      switch (k) {
        case "T": setText(p, runs("", s, T, T), PS_C); break;
        case "S": setText(p, runs("", s, P15, P15), PS_C); break;
        case "N": setText(p, runs("", s, P15, P15), PS_R); break;
        case "H": setText(p, runs("", s, H, H), PS_H); break;
        case "B": setText(p, runs("", s, BOLD, BOLD), PS_B); break;
        case "1": setText(p, runs("○ ", s, BOLD, BODY), PS_1); break;
        case "R": setText(p, runs("", s, REF, REF), PS_RF); break;
        default: setText(p, runs("", " ", BODY, BODY), PS_E);  // 빈 줄은 공백 한 칸 문단
      }
      p.getHeader().setLastInList(false);
      made.add(p);
    }
    made.get(made.size() - 1).getHeader().setLastInList(true);
    plist.deleteAllParagraphs();
    for (int i = 0; i < made.size(); i++) plist.insertParagraph(i, made.get(i));
    HWPWriter.toFile(f, a[2]);
    System.out.println("saved " + a[2] + " paragraphs=" + made.size());
  }
}
