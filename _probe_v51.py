# -*- coding: utf-8 -*-
import json, os, subprocess, sys, tempfile
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
HTML = sys.argv[1] if len(sys.argv)>1 else os.path.abspath(os.path.join(os.path.dirname(__file__), "网页版", "慈海九宫格_即时解读.html"))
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
    b.value='2012-12-21'; fire(b); sc.value='巳时'; fire(sc);
    out.duo0=t('q-duo').slice(0,120); out.struct=t('q-struct');
    out.rar=t('rar-body').slice(0,200);
    out.al=t('al-body').slice(0,460);
    b.value='2020-05-23'; fire(b);
    out.leapOn=t('q-duo').slice(0,90);
    var fl=document.getElementById('fLeap'); fl.checked=false; fire(fl);
    out.leapOff=t('q-duo').slice(0,90);
    fl.checked=true; fire(fl);
    b.value='2000-01-07'; fire(b); sc.value='前子时'; fire(sc);
    out.zi=t('q-duo').slice(0,170); out.ziNote=t('q-plates').slice(0,200);
    b.value='2012-12-21'; fire(b); sc.value='巳时'; fire(sc);
    out.sb=t('soul-base').slice(0,300);
    var fa=document.getElementById('fAlgo'); fa.value='apk'; fire(fa);
    out.apk={duo:t('q-duo').slice(0,90), struct:t('q-struct').slice(0,170), rar:t('rar-body').slice(0,170),
             issues:t('al-issues').slice(0,260)};
    fa.value='cihai'; fire(fa);
    out.errs=window.__errs;
    document.body.setAttribute('data-probe', JSON.stringify(out));
  }catch(e){ document.body.setAttribute('data-probe', JSON.stringify({fatal:e.message, stack:String(e.stack).slice(0,300), errs:window.__errs})); }
},600); });
</script>
"""


def main():
    src = open(HTML, encoding="utf-8").read()
    tmp = os.path.join(tempfile.gettempdir(), "_probe_v51.html")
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
    for k, v in d.items():
        print('==', k, '=='); print(v)


if __name__ == '__main__':
    main()
