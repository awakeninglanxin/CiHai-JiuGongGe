# -*- coding: utf-8 -*-
import json, os, subprocess, sys, tempfile
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), "网页版", "慈海九宫格_即时解读.html"))
PROBE = r"""
<script>
window.__errs=[];
window.addEventListener('error', function(e){ window.__errs.push(String(e.message)); });
window.addEventListener('load', function(){ setTimeout(function(){
  try{
    var out={};
    var b=document.getElementById('fBirth'), sc=document.getElementById('fShichen');
    var t=function(id){var e=document.getElementById(id);return e?(e.innerText||'').replace(/\s+/g,' ').trim():'';};
    var fire=function(el,ev){ el.dispatchEvent(new Event(ev||'change',{bubbles:true})); };
    out.ruleOpts = Array.prototype.map.call(document.querySelectorAll('#fRule option'), function(o){return o.value+':'+o.textContent;});
    sc.value='巳时';
    var dates=['1991-08-16','2012-12-21','1991-12-24','1901-01-07','2000-01-07','2000-02-24'];
    out.p12={};
    dates.forEach(function(dd){
      b.value=dd; fire(b); fire(sc);
      var txt=t('palace12-body');
      out.p12[dd]=txt.slice(0,420);
    });
    out.sb=t('soul-base').slice(0,260);
    out.errs=window.__errs;
    document.body.setAttribute('data-probe', JSON.stringify(out));
  }catch(e){ document.body.setAttribute('data-probe', JSON.stringify({fatal:e.message, stack:String(e.stack).slice(0,300), errs:window.__errs})); }
},700); });
</script>
"""

def main():
    src = open(HTML, encoding="utf-8").read()
    tmp = os.path.join(tempfile.gettempdir(), "_probe_p12.html")
    open(tmp, "w", encoding="utf-8").write(src.replace("</body>", PROBE + "</body>"))
    prof = tempfile.mkdtemp()
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--user-data-dir=" + prof, "--window-size=1300,2000",
           "--virtual-time-budget=30000", "--dump-dom",
           "file:///" + tmp.replace("\\", "/")]
    dom = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    i = dom.find('data-probe="')
    if i < 0:
        print('NO DATA', len(dom)); print(dom[:400]); return
    j = dom.index('"', i + len('data-probe="'))
    raw = dom[i + len('data-probe="'):j].replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    d = json.loads(raw)
    print('ruleOpts', d.get('ruleOpts'))
    for k, v in (d.get('p12') or {}).items():
        print('==', k, '==')
        print(v[:360])
    print('sb', d.get('sb'))
    print('errs', d.get('errs'))
    if 'fatal' in d:
        print('FATAL', d['fatal'], d.get('stack'))

if __name__ == '__main__':
    main()
