"""Build dashboard/index.html — a self-contained, theme-aware, interactive view.

Reads the published aggregates and embeds them inline as JSON (no external
requests, no verbatim comments). Open the file directly, host it on GitHub Pages,
or publish it as an Artifact. Regenerate after the aggregates change.
"""
import json
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AGG = os.path.join(ROOT, "data", "aggregates")
OUT = os.path.join(ROOT, "dashboard", "index.html")


def load():
    cov = json.load(open(os.path.join(AGG, "coverage.json")))
    likert = pd.read_csv(os.path.join(AGG, "likert_distribution.csv")).to_dict("records")
    themes = pd.read_csv(os.path.join(AGG, "theme_valence_counts.csv")).to_dict("records")
    course = pd.read_csv(os.path.join(AGG, "course_consistency.csv")).to_dict("records")
    return {"coverage": cov, "likert": likert, "themes": themes, "course": course}


HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Teaching-evaluation evidence</title>
<style>
:root {{
  --bg:#fbfbf9; --card:#ffffff; --ink:#222; --muted:#666; --line:#e6e6e6;
  --pos:#018571; --pos2:#80cdc1; --neu:#bdbdbd; --neg:#dfc27d; --neg2:#a6611a;
  --accent:#018571;
}}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#16181a; --card:#1f2224; --ink:#e9e9e9; --muted:#a2a2a2;
           --line:#33383b; --pos:#2fbfa3; --pos2:#3f7d74; --neu:#5a5f63;
           --neg:#b89457; --neg2:#c9903f; --accent:#2fbfa3; }}
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif; }}
.wrap {{ max-width:900px; margin:0 auto; padding:28px 20px 60px; }}
h1 {{ font-size:24px; margin:0 0 6px; }}
h2 {{ font-size:17px; margin:34px 0 4px; }}
.lede {{ color:var(--muted); margin:0 0 22px; }}
.how {{ color:var(--muted); font-size:12.5px; margin:2px 0 14px; }}
.band {{ display:flex; flex-wrap:wrap; gap:10px; margin:16px 0 6px; }}
.stat {{ background:var(--card); border:1px solid var(--line); border-radius:10px;
  padding:12px 16px; flex:1 1 130px; }}
.stat b {{ display:block; font-size:22px; color:var(--accent); }}
.stat span {{ font-size:12px; color:var(--muted); }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:16px 18px; margin-top:10px; }}
.row {{ margin:12px 0; }}
.row .lab {{ font-size:13px; margin-bottom:3px; display:flex; justify-content:space-between; }}
.row .lab small {{ color:var(--muted); }}
.likert {{ display:flex; height:22px; border-radius:5px; overflow:hidden; }}
.seg {{ height:100%; }}
.bar {{ background:var(--pos); height:20px; border-radius:5px; }}
.tbar {{ display:flex; align-items:center; gap:10px; margin:9px 0; }}
.tbar .tl {{ width:180px; font-size:13px; text-align:right; color:var(--ink); }}
.tbar .tt {{ font-size:12.5px; color:var(--muted); white-space:nowrap; }}
table {{ border-collapse:collapse; width:100%; font-size:13.5px; margin-top:6px; }}
th,td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line);
  vertical-align:top; }}
th {{ color:var(--muted); font-weight:600; }}
.legend {{ display:flex; flex-wrap:wrap; gap:14px; font-size:12px; color:var(--muted);
  margin:8px 0 2px; }}
.legend i {{ display:inline-block; width:12px; height:12px; border-radius:3px;
  margin-right:5px; vertical-align:-1px; }}
select {{ font:inherit; padding:4px 8px; border-radius:7px; border:1px solid var(--line);
  background:var(--card); color:var(--ink); }}
.dot {{ display:inline-block; width:12px; height:12px; border-radius:50%; }}
.crow {{ display:flex; align-items:center; gap:8px; margin:7px 0; }}
.crow .cl {{ width:200px; font-size:13px; text-align:right; }}
.track {{ position:relative; flex:1; height:14px; background:linear-gradient(
  90deg,var(--line),var(--line)); border-radius:7px; }}
.track .tick {{ position:absolute; top:-3px; width:12px; height:12px; border-radius:50%;
  border:2px solid var(--card); transform:translateX(-50%); }}
.foot {{ color:var(--muted); font-size:12px; margin-top:30px; border-top:1px solid var(--line);
  padding-top:14px; }}
.tip {{ cursor:default; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Teaching-evaluation evidence</h1>
  <p class="lede">A short, honest read of student teaching evaluations —
    aggregate figures only. <span id="ledestat"></span></p>

  <div class="band" id="band"></div>

  <h2>1. How students rated the teaching</h2>
  <p class="how">Each bar is one question on a 1–5 scale; wider on the right = more positive.
     Lower ratings are shown, not hidden. Hover a segment for its share.</p>
  <div class="legend">
    <span><i style="background:var(--neg2)"></i>1 Poor</span>
    <span><i style="background:var(--neg)"></i>2 Fair</span>
    <span><i style="background:var(--neu)"></i>3 Good</span>
    <span><i style="background:var(--pos2)"></i>4 Very good</span>
    <span><i style="background:var(--pos)"></i>5 Outstanding</span>
  </div>
  <div class="card" id="likert"></div>

  <h2>2. What students wrote about</h2>
  <p class="how">Each written comment was hand-read; every theme it raises was tagged
     strength, suggestion, or mixed. A comment can raise several themes. Only counts
     are shown; no comment text.</p>
  <div class="legend">
    <span><i style="background:var(--pos)"></i>praised as a strength</span>
    <span><i style="background:#d8a657"></i>raised as a suggestion</span>
    <span><i style="background:var(--neu)"></i>mixed</span>
  </div>
  <div class="card" id="themes"></div>

  <h2>3. Consistency across courses</h2>
  <p class="how">Each dot is a course average on that question. Courses are not ranked —
     some have as few as 2–5 responses.</p>
  <div class="card">
    <div style="margin-bottom:8px">Highlight: <select id="csel"></select></div>
    <div id="course"></div>
  </div>

  <p class="foot">De-identified aggregates only, published under BC FIPPA / UVic GV0235.
     No raw forms, verbatim comments, or respondent-level records. Code and method:
     see the repository README and DATA.md.</p>
</div>

<script>
const DATA = {DATA_JSON};
const segCols = {{1:'var(--neg2)',2:'var(--neg)',3:'var(--neu)',4:'var(--pos2)',5:'var(--pos)'}};
const cv = DATA.coverage;

document.getElementById('ledestat').textContent =
  cv.respondents + ' respondents · ' + cv.courses + ' courses · ' +
  cv.tutorials + ' tutorial sections · ' + cv.terms + ' terms.';

const band = [
  [cv.respondents,'respondents'], [cv.overall_mean.toFixed(1)+' / 5','overall average'],
  [cv.pct_ratings_4_or_5.toFixed(0)+'%','rated 4–5'],
  [cv.written_comments,'written comments'],
  [cv.rating_cells_completed+' / '+cv.rating_cells_total,'ratings completed']
];
document.getElementById('band').innerHTML = band.map(function(s){{
  return '<div class="stat"><b>'+s[0]+'</b><span>'+s[1]+'</span></div>'; }}).join('');

document.getElementById('likert').innerHTML = DATA.likert.map(function(r){{
  var segs = [1,2,3,4,5].map(function(k){{
    var p = r['pct_'+k];
    if (p<=0) return '';
    var inside = p>=8 ? '<span style="color:#fff;font-size:10px;font-weight:700;'+
      'display:flex;align-items:center;justify-content:center;height:100%">'+Math.round(p)+'%</span>':'';
    return '<div class="seg tip" title="'+({{1:'Poor',2:'Fair',3:'Good',4:'Very good',5:'Outstanding'}}[k])+
      ': '+p+'%" style="width:'+p+'%;background:'+segCols[k]+'">'+inside+'</div>';
  }}).join('');
  return '<div class="row"><div class="lab"><span>'+r.label+'</span>'+
    '<small>'+r.pct_4_5.toFixed(0)+'% rated 4–5 · mean '+r.mean.toFixed(1)+' · n='+r.n+'</small></div>'+
    '<div class="likert">'+segs+'</div></div>';
}}).join('');

var vcol = {{strength:'var(--pos)', suggestion:'#d8a657', mixed:'var(--neu)'}};
var tmax = Math.max.apply(null, DATA.themes.map(function(t){{return t.total_mentions;}}));
document.getElementById('themes').innerHTML = DATA.themes.map(function(t){{
  var segs = ['strength','suggestion','mixed'].map(function(v){{
    if(!t[v]) return '';
    return '<span title="'+v+': '+t[v]+'" style="display:inline-block;height:100%;width:'+
      (t[v]/tmax*100)+'%;background:'+vcol[v]+'"></span>';
  }}).join('');
  return '<div class="tbar"><div class="tl">'+t.theme+'</div>'+
    '<div style="flex:1;height:18px;display:flex;border-radius:5px;overflow:hidden">'+segs+'</div>'+
    '<div class="tt">'+t.strength+' praised · '+t.pct_strength_of_79.toFixed(0)+'%</div></div>';
}}).join('');

var courses = Array.from(new Set(DATA.course.map(function(c){{return c.course;}})));
var items = Array.from(new Set(DATA.course.map(function(c){{return c.label;}})));
var cpal = ['#7570b3','#d95f02','#1b9e77','#e7298a'];
var csel = document.getElementById('csel');
csel.innerHTML = '<option value="">all courses</option>' +
  courses.map(function(c){{return '<option>'+c+'</option>';}}).join('');
function drawCourse(hl){{
  document.getElementById('course').innerHTML = items.map(function(lab){{
    var dots = DATA.course.filter(function(c){{return c.label===lab;}}).map(function(c){{
      var ci = courses.indexOf(c.course);
      var dim = (hl && hl!==c.course) ? 0.18 : 1;
      var left = (c.mean-1)/4*100;
      return '<span class="tick tip" title="'+c.course+': '+c.mean.toFixed(1)+' (n='+c.n+')" '+
        'style="left:'+left+'%;background:'+cpal[ci%4]+';opacity:'+dim+'"></span>';
    }}).join('');
    return '<div class="crow"><div class="cl">'+lab+'</div><div class="track">'+dots+'</div></div>';
  }}).join('') +
  '<div class="legend" style="margin-top:12px">'+courses.map(function(c,i){{
    return '<span><span class="dot" style="background:'+cpal[i%4]+'"></span> '+c+'</span>';}}).join('')+
  '</div>';
}}
csel.addEventListener('change', function(){{ drawCourse(csel.value); }});
drawCourse('');
</script>
</body>
</html>
"""


def main():
    data = load()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    # template doubles braces for readability; collapse them, then inject JSON last
    html = HTML.replace("{{", "{").replace("}}", "}").replace("{DATA_JSON}", json.dumps(data))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {OUT} ({len(html)//1024} KB)")


if __name__ == "__main__":
    main()
