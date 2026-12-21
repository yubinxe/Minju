import kr.dogfoot.hwplib.reader.HWPReader;
import kr.dogfoot.hwplib.object.HWPFile;
import kr.dogfoot.hwplib.object.bodytext.paragraph.Paragraph;
import kr.dogfoot.hwplib.object.bodytext.control.*;
import kr.dogfoot.hwplib.object.bodytext.control.table.*;
public class Cells { public static void main(String[] a) throws Exception {
  HWPFile f = HWPReader.fromFile(a[0]);
  var sec=f.getBodyText().getSectionList().get(0);
  var pd=f.getDocInfo();
  for (Paragraph pg: sec.getParagraphs()) if (pg.getControlList()!=null) for (Control c: pg.getControlList()) if (c instanceof ControlTable) {
    ControlTable t=(ControlTable)c; var tb=t.getTable();
    System.out.println("TABLE rows="+tb.getRowCount()+" cols="+tb.getColumnCount()+" w="+t.getHeader().getWidth()+" h="+t.getHeader().getHeight()+" borderFill="+tb.getBorderFillId());
    int r=0; for (Row row: t.getRowList()) { int ci=0; for (Cell cell: row.getCellList()) { var lh=cell.getListHeader();
      System.out.println(" R"+r+"C"+ci+" w="+lh.getWidth()+" h="+lh.getHeight()+" bf="+lh.getBorderFillId()+" pad="+lh.getLeftMargin()+","+lh.getTopMargin()+" valign="+lh.getProperty().getTextVerticalAlignment());
      int p=0; for (Paragraph cp: cell.getParagraphList()) { var h=cp.getHeader(); StringBuilder cs=new StringBuilder(); if (cp.getCharShape()!=null) for (var pc: cp.getCharShape().getPositonShapeIdPairList()) cs.append(pc.getPosition()+":"+pc.getShapeId()+" ");
        int segs = cp.getLineSeg()==null?0:cp.getLineSeg().getLineSegItemList().size();
        System.out.println("   P"+(p++)+" ps="+h.getParaShapeId()+" st="+h.getStyleId()+" cs=["+cs+"] segs="+segs+" text="+cp.getNormalString().replace("\n","\\n")); }
      ci++; } r++; }
  }
  for (Control c: sec.getParagraph(0).getControlList()) if (c instanceof ControlSectionDefine) { var sp=((ControlSectionDefine)c).getPageDef(); System.out.println("page w="+sp.getPaperWidth()+" h="+sp.getPaperHeight()+" L="+sp.getLeftMargin()+" R="+sp.getRightMargin()+" T="+sp.getTopMargin()+" B="+sp.getBottomMargin()+" header="+sp.getHeaderMargin()); }
  int i=0; for (var bf: pd.getBorderFillList()) { System.out.println("BF"+(i++)+" L="+bf.getLeftBorder().getType()+"/"+bf.getLeftBorder().getThickness()+" T="+bf.getTopBorder().getType()+" fill="+bf.getFillInfo().getType().getValue()); }
}}
