const fs = require('node:fs');
const pptxgen = require('pptxgenjs');

async function generate(f, output) {
  const ppt = new pptxgen();
  ppt.defineLayout({name: 'Study', width: f.size[0], height: f.size[1]});
  ppt.layout = 'Study';
  const {colors, sizes} = f;
  const rect = role => {
    const [x, y, w, h] = f.boxes[role];
    return {x, y, w, h};
  };
  for (const item of f.slides) {
    const slide = ppt.addSlide();
    if (item.blocks) {
      require("./analytical.cjs")(ppt, slide, item);
      continue;
    }
    for (const [role, size] of Object.entries({title:'title_pt', context:'subtitle_pt', caveat:'body_pt', footer:'source_pt'})) {
      slide.addText(item[role], {...rect(role), fontFace:f.font, fontSize:sizes[size],
        color:role === 'title' ? colors.title : colors.body, bold:role === 'title', margin:0, valign:'top'});
    }
    slide.addShape(ppt.ShapeType.rect, {...rect('rule'), line:{transparency:100}, fill:{color:colors.grid}});
    if (item.chart) {
      slide.addChart(ppt.ChartType.bar, [item.chart], {...rect('exhibit'), barDir:'bar', barGrouping:'clustered',
        chartColors:[colors.focus], catAxisOrientation:'maxMin', showValue:true, showLegend:false,
        showTitle:false, dataLabelPosition:'outEnd', dataLabelFormatCode:'0.00"×"',
        dataLabelFontBold:true, dataLabelColor:colors.title, barGapWidthPct:80,
        dataLabelFontFace:f.font, dataLabelFontSize:sizes.chart_label_pt,
        catAxisLabelFontFace:f.font, valAxisLabelFontFace:f.font, catAxisLabelFontSize:sizes.chart_label_pt,
        valAxisLabelFontSize:sizes.chart_label_pt, catAxisLabelColor:colors.body, valAxisLabelColor:colors.body,
        valAxisMinVal:0, valAxisMaxVal:1.5, valAxisMajorUnit:.5, valAxisLabelFormatCode:'0.0"×"',
        valGridLine:{color:colors.grid,size:1}, catGridLine:{style:'none'}});
    } else {
      const rows = item.table.map((row, i) => row.map(text => ({text,
        options:{bold:i === 0, fill:{color:i === 0 ? colors.surface : colors.background}}})));
      const {w,h} = rect('exhibit');
      slide.addTable(rows, {...rect('exhibit'), autoPage:false, colW:Array(rows[0].length).fill(w/rows[0].length), rowH:h/rows.length,
        fontFace:f.font, fontSize:sizes.body_pt, color:colors.body, valign:'middle', margin:0.1,
        border:{type:'solid',pt:.75,color:colors.grid}});
    }
    slide.addNotes(item.notes);
  }
  fs.writeFileSync(output, await ppt.write({outputType:'nodebuffer'}), {flag:'wx'});
}
generate(JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), process.argv[3]).catch(e => {console.error(e); process.exitCode=1;});
