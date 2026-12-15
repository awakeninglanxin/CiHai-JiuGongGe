# -*- coding: utf-8 -*-
import io, re

FN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/gini算法瑟尔幻方与schauberger与六角幻方系统与向量均衡体/企业制度_财富分配算法整合台.html'
s = io.open(FN, encoding='utf-8').read()
n0 = len(s)

# ---------- A. yangCalcJS -> v5.1 ----------
a0 = s.index('/* ---------- 卢先生九宫格：从 nine_palace_core_v5.py 精确移植 ---------- */')
a1 = s.index('/* ---------- 农历表 + 阴格')
newA = '''/* ---------- 卢先生九宫格 v5.1（2026-12-15 定案）：阳格 = 时历 APK jggCompute 公式 ----------
   total = sy+sm+sd；total<=10 直拼 [sy,sm,sd]（=10 再补字面 "10"，路线 C；<10 路线 B）；
   total>10 和值链 [total, ds(total), …] 直到 <=9（路线 A）；
   sec = 魄升魂 + body；主魂块 = 数根 root + jggReps(sec)（一次性、不递归、不排除 root）；阳格 = sec + 主魂块。
   旧 v5.0 的「合计=10 走路线 A」「MultiSoul 九位特例」「追加排除主魂」已删除。 */
function ds(n){return String(n).split("").reduce((s,c)=>s+(parseInt(c,10)||0),0);}
function rds(n){while(n>=10)n=ds(n);return n;}
function jggRepsJS(s0){
  const c={};String(s0==null?"":s0).split("").forEach(ch=>{if(ch>="0"&&ch<="9")c[ch]=(c[ch]||0)+1;});
  let o="";for(let i=0;i<=9;i++){const k=String(i);o+=k.repeat(Math.floor((c[k]||0)/3));}return o;
}
function yangCalcJS(y,m,d){
  const sy=ds(y),sm=ds(m),sd=ds(d),tot=sy+sm+sd,root=rds(tot);
  const po=String(y).split("").map(Number)
    .concat(String(m).padStart(2,"0").split("").map(Number))
    .concat(String(d).padStart(2,"0").split("").map(Number));
  const cnt={};po.forEach(x=>cnt[x]=(cnt[x]||0)+1);
  const up=[];Object.keys(cnt).map(Number).sort((a,b)=>a-b).forEach(x=>{
    for(let i=0;i<Math.floor(cnt[x]/3);i++)up.push(x);});
  let bodyParts,route;
  if(tot<=10){
    bodyParts=[sy,sm,sd];
    if(tot===10)bodyParts.push("10");
    route=tot===10?"C":"B";
  }else{
    bodyParts=[];let t=tot;
    while(t>9){bodyParts.push(t);t=ds(t);}
    route="A";
  }
  const body=bodyParts.map(String).join("");
  const sec=up.join("")+body;
  const extra=jggRepsJS(sec);
  const mainBlock=String(root)+extra;
  return {yang:sec+mainBlock,po:po,up:up,total:tot,root:root,sy:sy,sm:sm,sd:sd,body:body,
          bodyParts:bodyParts,route:route,sec:sec,extra:extra,main:root,mainBlock:mainBlock};
}
/* engine 结果 → 结构对象（供主魂/落宫用）：soul12 = ds(合计)（可落 1–12），soul10 = 数根（1–9） */
function structFromYang(r,grid,leap){
  return {up:r.up.join(""),chain:(r.route==="A"?r.bodyParts.map(Number):[]),
          main:r.root,extra:r.extra,grid:grid||r.yang,route:r.route,parsed:false,engine:true,
          mainBlock:r.mainBlock,sec:r.sec,total:r.total,
          soul12:ds(r.total),soul10:r.root,leap:!!leap};
}

'''
s = s[:a0] + newA + s[a1:]

# ---------- B. 头注释 + yinCalcJS ----------
old_b1 = '''   阳格 = yangCalcJS(公历生日)。
   阴格 = 先把公历转农历，再把【农历年月日】当生日跑同一套阳格算法；
          原引擎 yin_calc 就是这样，且闰月不加前缀（lunarcalendar.month 恒正，原判据恒假）。'''
new_b1 = '''   阳格 = yangCalcJS(公历生日)（v5.1）。
   阴格 = 先把公历转农历，再把【农历年月日】当生日跑同一套阳格算法；
          v5.1：闰月（lu.leap）在阴格数字串最前面加前缀 1（原书「闰月前加 1、放在所有数字最前面」，月份数字不变）。'''
assert old_b1 in s
s = s.replace(old_b1, new_b1)

old_b2 = '''function yinCalcJS(y,m,d){
  var lu=solar2lunarJS(y,m,d);
  if(!lu)return {grid:"0",po:[],lu:null};
  var po=String(lu.y).split("").map(Number)
    .concat(String(lu.m).padStart(2,"0").split("").map(Number))
    .concat(String(lu.d).padStart(2,"0").split("").map(Number));
  return {grid:yangCalcJS(lu.y,lu.m,lu.d).yang,po:po,lu:lu};
}'''
new_b2 = '''function yinCalcJS(y,m,d){
  var lu=solar2lunarJS(y,m,d);
  if(!lu)return {grid:"0",po:[],lu:null,st:null};
  var po=String(lu.y).split("").map(Number)
    .concat(String(lu.m).padStart(2,"0").split("").map(Number))
    .concat(String(lu.d).padStart(2,"0").split("").map(Number));
  var r=yangCalcJS(lu.y,lu.m,lu.d);
  var grid=(lu.leap?"1":"")+r.yang;
  return {grid:grid,po:po,lu:lu,st:structFromYang(r,grid,lu.leap)};
}'''
assert old_b2 in s
s = s.replace(old_b2, new_b2)

# ---------- C. parseGridStruct / mainSoulOf / structNote / palaceOf ----------
c0 = s.index('function extraOk(extra,main,grid){')
c1 = s.index('/* 功能天赋替补（老师 2026-12-06 口径）')
newC = '''function parseGridStruct(str,upLen){
  const s0=String(str==null?"":str).replace(/[^0-9]/g,"");
  if(!s0)return null;
  const ks=[],kmax=Math.min(4,s0.length-4);
  if(typeof upLen==="number"&&upLen>=0&&upLen<=kmax)ks.push(upLen);
  for(let k0=0;k0<=kmax;k0++)if(ks.indexOf(k0)<0)ks.push(k0);
  /* 路线 A（合计 > 10 的和值链）：辅魂 + 合计(两位) + [和值链] + 数根 + 主魂位再升 */
  for(let ki=0;ki<ks.length;ki++){
    const k=ks[ki];
    const tot=parseInt(s0.substr(k,2),10);
    if(!(tot>=11&&tot<=72))continue;
    const chain=[tot];let i=k+2,bad=false;
    while(true){
      const nx=ds(chain[chain.length-1]);
      if(nx<10)break;
      if(i+1<s0.length&&parseInt(s0.substr(i,2),10)===nx){chain.push(nx);i+=2;}
      else{bad=true;break;}
    }
    if(bad||i>=s0.length)continue;
    if(parseInt(s0.charAt(i),10)!==rds(tot))continue;
    const sec=s0.slice(0,i),extra=s0.slice(i+1);
    if(extra!==jggRepsJS(sec))continue;
    if(!upOk(s0.slice(0,k),tot))continue;
    return {up:s0.slice(0,k),chain:chain,main:rds(tot),extra:extra,grid:s0,route:"A",parsed:true,
            soul12:ds(tot),soul10:rds(tot),mainBlock:String(rds(tot))+extra,sec:sec};
  }
  /* 路线 C（合计 = 10）：辅魂 + 年/月/日数根 + "10" + 数根(1) + 再升 */
  for(let ki=0;ki<ks.length;ki++){
    const k=ks[ki];
    if(k+6>s0.length)continue;
    const n1=+s0.charAt(k),n2=+s0.charAt(k+1),n3=+s0.charAt(k+2);
    if(n1+n2+n3!==10)continue;
    if(s0.substr(k+3,2)!=="10")continue;
    if(s0.charAt(k+5)!=="1")continue;
    const sec=s0.slice(0,k+6),extra=s0.slice(k+6);
    if(extra!==jggRepsJS(sec))continue;
    if(!upOk(s0.slice(0,k),10))continue;
    return {up:s0.slice(0,k),chain:[],main:1,extra:extra,grid:s0,route:"C",parsed:true,
            soul12:1,soul10:1,mainBlock:"1"+extra,sec:sec};
  }
  /* 路线 B（合计 < 10）：辅魂 + 年/月/日数根 + 合计 + 数根(=合计) + 再升 */
  for(let kb=0;kb+5<=s0.length&&kb<=4;kb++){
    const tB=(+s0.charAt(kb))+(+s0.charAt(kb+1))+(+s0.charAt(kb+2));
    if(tB>=10)continue;
    if(+s0.charAt(kb+3)!==tB)continue;
    if(+s0.charAt(kb+4)!==tB)continue;
    const sec=s0.slice(0,kb+5),extra=s0.slice(kb+5);
    if(extra!==jggRepsJS(sec))continue;
    if(!upOk(s0.slice(0,kb),tB))continue;
    return {up:s0.slice(0,kb),chain:[],main:tB,extra:extra,grid:s0,route:"B",parsed:true,
            soul12:tB,soul10:tB,mainBlock:String(tB)+extra,sec:sec};
  }
  return null;
}
/* 主魂（12 进制）：优先吃 engine 结构；纯串时走上面的 parseGridStruct；都不行才回退末位 */
function mainSoulOf(grid,upLen,st){
  if(st)return String(st.soul12);
  if(!grid)return"";
  const s=parseGridStruct(grid,upLen);
  if(s)return String(s.soul12);
  const g=String(grid).replace(/[^0-9]/g,"");
  return g?g.slice(-1):"";
}
function structNote(st){
  if(!st)return"结构未识别";
  if(st.route==="A")return"链 "+st.chain.join("｜")+(st.chain.length>=2?"，第二段":"，单段⇒末位")+" "+st.soul12;
  if(st.route==="B")return"路线 B（合计 "+st.main+" < 10，两种进制同位）";
  if(st.route==="C")return"路线 C（合计 10 ⇒ 数根 1）";
  return"结构未识别";
}
function palaceOf(yang,mainSoul,upLen,st){
  if(!yang)return{palace:null,why:"无阳格"};
  const s=st||parseGridStruct(yang,upLen);
  const m=mainSoul||(s?String(s.soul12):mainSoulOf(yang,upLen));
  const p=parseInt(m,10);
  if(isFinite(p)&&p>=1&&p<=12)
    return{palace:p,why:"主魂="+m+"（"+structNote(s)+"）→ "+p+" 号宫",st:s};
  return{palace:null,why:"主魂 "+m+" 不在 1–12（结构反解失败，请核对手工阳格串）",st:s};
}

'''
s = s[:c0] + newC + s[c1:]

# ---------- D. gridCombosJS: 带结构 ----------
old_d = '''  function one(yy,mm,dd,tag){
    var r=yangCalcJS(yy,mm,dd),ig=yinCalcJS(yy,mm,dd);
    out.push({name:"阳格",kind:"阳",tag:tag,grid:r.yang,basis:"公历 "+dateStrJS({y:yy,m:mm,d:dd})});
    out.push({name:"阴格",kind:"阴",tag:tag,grid:ig.grid,
      basis:ig.lu?("农历 "+ig.lu.y+"-"+pad2JS(ig.lu.m)+"-"+pad2JS(ig.lu.d)):"农历超出表范围（1900–2100）"});
  }'''
new_d = '''  function one(yy,mm,dd,tag){
    var r=yangCalcJS(yy,mm,dd),ig=yinCalcJS(yy,mm,dd);
    out.push({name:"阳格",kind:"阳",tag:tag,grid:r.yang,st:structFromYang(r),basis:"公历 "+dateStrJS({y:yy,m:mm,d:dd})});
    out.push({name:"阴格",kind:"阴",tag:tag,grid:ig.grid,st:ig.st,
      basis:ig.lu?("农历 "+ig.lu.y+"-"+pad2JS(ig.lu.m)+"-"+pad2JS(ig.lu.d)+(ig.lu.leap?"（闰月，前加 1）":"")):"农历超出表范围（1900–2100）"});
  }'''
assert old_d in s
s = s.replace(old_d, new_d)

# ---------- E. renderGridCombos: 用结构取主魂 + 文案 ----------
old_e1 = '''    var t=box.list[i],ms=mainSoulOf(t.grid);'''
new_e1 = '''    var t=box.list[i],ms=mainSoulOf(t.grid,null,t.st);'''
assert old_e1 in s
s = s.replace(old_e1, new_e1)

old_e2 = '''"<p class=\\"cap\\" style=\\"margin:0 0 6px\\">原版算法：阳格＝公历生日跑 yangCalcJS；阴格＝公历换农历后，用<b>农历年月日</b>再跑同一套算法（闰月不加前缀）。"+
    "串结构＝<b>辅魂 + 结构层 + 末位 + 追加</b>。"+z.label+"。"+(z.isZishi?"当天与换日各出阴阳两格。":"非子时只有阴阳两格。")+"</p>"+'''
new_e2 = '''"<p class=\\"cap\\" style=\\"margin:0 0 6px\\">v5.1 算法（2026-12-15 定案）：阳格＝公历生日跑 yangCalcJS（合计 ≤10 直拼、>10 和值链、主魂块＝数根+再升）；阴格＝公历换农历后，用<b>农历年月日</b>再跑同一套算法，<b>闰月在阴格最前加 1</b>（月份数字不变）。"+
    "串结构＝<b>辅魂 + 主体 + 数根 + 主魂位再升</b>（路线 A / B / C）。"+z.label+"。"+(z.isZishi?"当天与换日各出阴阳两格。":"非子时只有阴阳两格。")+"</p>"+'''
assert old_e2 in s, 'e2 not found'
s = s.replace(old_e2, new_e2)

# ---------- F. runPalace / rosterPerson ----------
old_f1 = '''      const r=yangCalcJS(Y,M,D);
      combo=gridCombosJS(Y,M,D,sc);
      yang=r.yang;main=mainSoulOf(yang,r.up.length);
      const lc=lifeCycleJS(Y,gender);
      phase=lc.phase+"（年龄 "+lc.age+"，"+lc.start.toFixed(1)+"–"+lc.end.toFixed(1)+" 岁）";
      const p=palaceOf(yang,main,r.up.length);palace=p.palace;why=p.why;'''
new_f1 = '''      const r=yangCalcJS(Y,M,D),st=structFromYang(r);
      combo=gridCombosJS(Y,M,D,sc);
      yang=r.yang;main=String(st.soul12);
      const lc=lifeCycleJS(Y,gender);
      phase=lc.phase+"（年龄 "+lc.age+"，"+lc.start.toFixed(1)+"–"+lc.end.toFixed(1)+" 岁）";
      const p=palaceOf(yang,main,r.up.length,st);palace=p.palace;why=p.why;'''
assert old_f1 in s
s = s.replace(old_f1, new_f1)

old_f2 = '''    const r=yangCalcJS(p.y,p.mo,p.d);yang=r.yang;
    main=mainSoulOf(yang,r.up.length);
    const lc=lifeCycleJS(p.y,p.gender,year);
    phase=lc.phase;type=lc.type;age=lc.age;start=lc.start;end=lc.end;
    const pp=palaceOf(yang,main,r.up.length);palace=pp.palace;why=pp.why;'''
new_f2 = '''    const r=yangCalcJS(p.y,p.mo,p.d),st=structFromYang(r);yang=r.yang;
    main=String(st.soul12);
    const lc=lifeCycleJS(p.y,p.gender,year);
    phase=lc.phase;type=lc.type;age=lc.age;start=lc.start;end=lc.end;
    const pp=palaceOf(yang,main,r.up.length,st);palace=pp.palace;why=pp.why;'''
assert old_f2 in s
s = s.replace(old_f2, new_f2)

# 顶部说明文字
s = s.replace('主魂按<b>结构</b>读，不按字符位置读：阳格串＝<b>辅魂 + 结构层 + 末位 + 追加</b>，结构层是数根链上仍 ≥10 的两位数，<b>12 进制主魂 = ds(合计)</b>（链只一段时等于末位）。',
              '主魂按<b>结构</b>读，不按字符位置读：v5.1 阳格串＝<b>辅魂 + 主体 + 数根 + 主魂位再升</b>（合计 ≤10 直拼、=10 补 "10"、>10 和值链），<b>12 进制主魂 = ds(合计)</b>（合计 <10 时即合计本身；=10 时恒为 1）。')
s = s.replace('逐例：358→8、37101→10、29112→11、39123→12、<b>1291121→11</b>、<b>0937101→10</b>；宫位 1–12。',
              '逐例：358→8、37101→10、29112→11、39123→12、<b>1291121→11</b>、<b>0217101→1（路线 C）</b>；宫位 1–12。')

io.open(FN, 'w', encoding='utf-8', newline='').write(s)
print('ok', n0, '->', len(s), 'MultiSoul left:', s.count('MultiSoul'))
