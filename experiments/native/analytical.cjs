// Use the same compiled physical geometry, series and annotations as the Python adapter.
module.exports = function draw(ppt, slide, item) {
  const style = item.native_style || {font:"Arial", header:"E6EDF1", background:"FFFFFF", title:"0B2540"};
  const bounds = ([x, y, w, h]) => ({x, y, w, h});
  if (item.xy) {
    const s = item.xy;
    const data = [{name:'Difference (pp)', values:s.x},
      ...s.series.map(row => ({name:row.name, values:row.y}))];
    slide.addChart(ppt.ChartType.scatter, data, {
      ...bounds(s.box), layout:{x:.03,y:.05,w:.94,h:.90},
      catAxisMinVal:s.scale[0], catAxisMaxVal:s.scale[1], valAxisMinVal:0, valAxisMaxVal:1,
      catAxisHidden:true, valAxisHidden:true, catGridLine:{style:'none'},valGridLine:{style:'none'},
      chartColors:s.series.map(row=>row.color), lineSize:3, lineDataSymbol:'none',
      lineSmooth:false, showLegend:false,showTitle:false,showValue:false,showLabel:false,
      showCatName:false, displayBlanksAs:'gap'
    });
  }
  if (item.matrix) {
    const s=item.matrix;
    const rows=s.rows.map((row,i)=>row.map((text,j)=>({text,options:{
      bold:i===0||j===0, fontSize:i===0?15:19, fill:{color:i===0?style.header:style.background}
    }})));
    slide.addTable(rows,{...bounds(s.box),colW:s.widths,rowH:s.box[3]/rows.length,
      autoPage:false,fontFace:style.font,color:style.title,margin:[0,.1,0,.12],valign:'middle',
      border:{pt:.5,color:style.header}});
  }
  for(const t of item.blocks) {
    slide.addText(t.text,{...bounds(t.box),objectName:t.name,fontFace:style.font,fontSize:t.pt,
      bold:t.bold,color:t.color,align:t.align,valign:'middle',margin:0,breakLine:false});
  }
  slide.addNotes(item.notes);
};
