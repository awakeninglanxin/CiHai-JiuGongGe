# -*- coding: utf-8 -*-
import json, os, subprocess, sys, tempfile
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
HTML = os.path.abspath(os.path.join(os.path.dirname(__file__), "网页版", "慈海九宫格_即时解读.html"))
PROBE = r"""
<script>
window.__errs=[];
window.addEventListener('error', function(e){ window.__errs.push(String(e.message)); });
window.addEventListener('load', function(){ setTimeout(function(){
  try{
    var out={};
    var b=document.getElementById('fBirth'); b.value='2012-12-21';
    document.getElementById('fShichen').value='巳时';
    document.getElementById('btnRun').click();
    var t=function(id){var e=document.getElementById(id);return e?(e.innerText||'').replace(/\s+/g,' ').trim():'';};
    out.yang=state.res.yang; out.yin=state.res.yin; out.route=state.res.a.route;
    out.mb=state.res.a.mainBlock; out.sec=state.res.a.sec;
    out.al=t('al-body').slice(0,300); out.struct=t('q-struct');
    // 稀有度是否有分
    out.rar=t('rar-body').slice(0,160);
    // 关闰月开关
    document.getElementById('fLeap').checked=false; document.getElementById('fLeap').dispatchEvent(new Event('change',{bubbles:true}));
    out.leapOff={leap:readForm().leap};
    // 闰月日 2020-05-23
    document.getElementById('fLeap').checked=true; document.getElementById('fLeap').dispatchEvent(new Event('change',{bubbles:true}));
    b.value='2020-05-23'; document.getElementById('btnRun').click();
    out.leapDay={yang:state.res.yang,yin:state.res.yin};
    document.getElementById('fLeap').checked=false; document.getElementById('fLeap').dispatchEvent(new Event('change',{bubbles:true}));
    out.leapDayOff={yin:state.res.yin};
    document.getElementById('fLeap').checked=true; document.getElementById('fLeap').dispatchEvent(new Event('change',{bubbles:true}));
    // MultiSoul 2000-02-24
    b.value='2000-02-24'; document.getElementById('btnRun').click();
    out.ms0={yang:state.res.yang};
    document.getElementById('fMulti').checked=true; document.getElementById('fMulti').dispatchEvent(new Event('change',{bubbles:true}));
    out.ms1={yang:state.res.yang};
    document.getElementById('fMulti').checked=false; document.getElementById('fMulti').dispatchEvent(new Event('change',{bubbles:true}));
    // exclude_root 1901-01-07
    b.value='1901-01-07'; document.getElementById('btnRun').click();
    out.ex0={yang:state.res.yang};
    document.getElementById('fExcl').checked=true; document.getElementById('fExcl').dispatchEvent(new Event('change',{bubbles:true}));
    out.ex1={yang:state.res.yang};
    document.getElementById('fExcl').checked=false; document.getElementById('fExcl').dispatchEvent(new Event('change',{bubbles:true}));
    // 子时 前 2000-01-07
    b.value='2000-01-07'; document.getElementById('fShichen').value='前子时'; document.getElementById('btnRun').click();
    out.zi={yang:state.res.yang,adj:state.res.adjDate,y1:state.res.yang1};
    out.ziAl=t('al-body').slice(240,420);
    // APK 原始版
    document.getElementById('fShichen').value='午时';
    var fa=document.getElementById('fAlgo'); fa.value='apk'; fa.dispatchEvent(new Event('change',{bubbles:true}));
    out.apk={yang:state.res.yang,algo:state.res.a.algo};
    fa.value='cihai'; fa.dispatchEvent(new Event('change',{bubbles:true}));
    // 结构卡
    b.value='2012-12-21'; document.getElementById('btnRun').click();
    out.sb=t('soul-base').slice(0,220);
    // 报告长度
    out.md={rp:(state.md.rp||'').length,tm:(state.md.tm||'').length,sl:(state.md.sl||'').length};
    // 月历详情
    try{ renderCalDetail('2020-05-23'); out.cal=t('calDetail').slice(0,120); }catch(e){ out.cal='ERR '+e.message; }
    out.errs=window.__errs;
    document.body.setAttribute('data-probe', JSON.stringify(out));
  }catch(e){ document.body.setAttribute('data-probe', JSON.stringify({fatal:e.message, stack:String(e.stack).slice(0,300), errs:window.__errs})); }
},400); });
</script>
"""
def main():
    src=open(HTML,encoding='utf-8').read()
    tmp=os.path.join(tempfile.gettempdir(),'_probe_v51.html')
    open(tmp,'w',encoding='utf-8').write(src.replace('</body>', PROBE+'</body>'))
    prof=tempfile.mkdtemp()
    cmd=[CHROME,"--headless=new","--disable-gpu","--no-sandbox","--user-data-dir="+prof,
         "--window-size=1300,2000","--virtual-time-budget=30000","--dump-dom",
         "file:///"+tmp.replace("\\","/")]
    dom=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace').stdout
    i=dom.find('data-probe="')
    if i<0: print('NO DATA', len(dom)); print(dom[:500]); return
    j=dom.index('"', i+len('data-probe="'))
    raw=dom[i+len('data-probe="'):j].replace('&quot;','"').replace('&amp;','&').replace('&lt;','<').replace('&gt;','>')
    d=json.loads(raw)
    for k,v in d.items():
        print('==',k,'=='); print(v)
if __name__=='__main__': main()
