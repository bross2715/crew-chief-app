/* COTA National Course replay card for the Fix tab (Full track view).
   One replay state (CC.st) drives both the 2D map and the 3D view. Toggling views never resets it.
   Built in lines come from cota/COTA_Registered_Replay.json and are labelled estimated.
   Imported lines are stored as their own entries and never overwrite the built in My Line or Target Line. */
var CC={geo:null,rep:null,roles:[],loading:null,failed:null,gl:null,glState:'idle',glMsg:'',nImp:0,
st:{p:0,play:true,spd:1,mode:'time',view:'2d',sector:null,focus:'mine',follow:false,hold:0,vis:{}}};
var CT_COL={mine:'#38bdf8',preferred:'#22c55e',pro:'#ffffff',proposed:'#f5c518'};
var CT_NAME={mine:'My Line',preferred:'Target Line',pro:'Pro Line',proposed:'Proposed Line'};
var CT_GATE=['#f5c518','#ff8a1f','#ef4444','#a855f7','#38bdf8','#22c55e','#ffffff'];
try{var _cv=localStorage.getItem('cc_ctv');if(_cv==='3d'||_cv==='2d')CC.st.view=_cv}catch(e){}

/* ---------- data ---------- */
function ctFetch(u){return fetch(u,{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error(u+' '+r.status);return r.json()})}
function ctLoad(){
 if(CC.geo&&CC.rep)return Promise.resolve();
 if(CC.loading)return CC.loading;
 CC.loading=Promise.all([ctFetch('cota/COTA_Replay_Geometry.json'),ctFetch('cota/COTA_Registered_Replay.json')]).then(function(r){
  CC.geo=r[0];CC.rep=r[1];
  var v=ctValidate(r[1]);if(!v.ok)throw new Error('built in replay: '+v.err);
  ctAddRoles(r[1],'built-in',null);
  CC.failed=null;
 }).catch(function(e){CC.failed=String(e&&e.message||e);CC.loading=null;throw e});
 return CC.loading}

/* A replay holds unique roles mine, preferred, pro. Samples {s,lane} or {s,lane,t,mph?}. At most 8000 per role. */
function ctValidate(p){
 if(!p||typeof p!=='object'||!Array.isArray(p.tracks))return{ok:false,err:'no tracks array'};
 if(p.trackId&&p.trackId!=='COTA')return{ok:false,err:'trackId is '+p.trackId+', expected COTA'};
 var seen={};
 for(var k=0;k<p.tracks.length;k++){var T=p.tracks[k],S=T&&T.samples;
  if(!T||['mine','preferred','pro'].indexOf(T.role)<0)return{ok:false,err:'unknown role '+(T&&T.role)};
  if(seen[T.role])return{ok:false,err:'role '+T.role+' appears twice'};seen[T.role]=1;
  if(!Array.isArray(S)||S.length<2)return{ok:false,err:T.role+' needs at least 2 samples'};
  if(S.length>8000)return{ok:false,err:T.role+' has more than 8000 samples'};
  var timed=S[0].t!=null,ps=-1,pt=-1;
  for(var i=0;i<S.length;i++){var q=S[i];
   if(!isFinite(q.s)||!isFinite(q.lane))return{ok:false,err:T.role+' sample '+i+' is not numeric'};
   if(q.s<0||q.s>1)return{ok:false,err:T.role+' sample '+i+' s is outside 0..1'};
   if(q.lane<-0.1||q.lane>1.1)return{ok:false,err:T.role+' sample '+i+' lane is outside the road'};
   if(q.s<ps)return{ok:false,err:T.role+' s goes backwards at sample '+i};
   if(timed){if(q.t==null||!isFinite(q.t)||q.t<0)return{ok:false,err:T.role+' sample '+i+' has a bad time'};if(q.t<pt)return{ok:false,err:T.role+' time goes backwards at sample '+i};pt=q.t}
   ps=q.s}}
 return{ok:true}}

function ctAddRoles(p,source,fname){
 var imp=source!=='built-in',n=imp?++CC.nImp:0,out=[];
 p.tracks.forEach(function(T){
  var S=T.samples,timed=S[0].t!=null,role=T.role,id=role,label=(CT_NAME[role]||role);
  if(imp&&role!=='pro'){role='proposed';id='import'+n+':'+T.role;label=(T.role==='mine'?'Imported My Line':'Proposed Line')+' ('+(fname||'import '+n)+')'}
  else if(imp){id='import'+n+':pro';label='Pro Line ('+(fname||'import '+n)+')'}
  if(CC.roles.some(function(r){return r.id===id}))return;
  var r={id:id,role:role,label:label,source:source,evidence:p.evidence||'unspecified',note:p.label||'',timed:timed,
   S:S.map(function(q){return q.s}),LN:S.map(function(q){return q.lane}),TT:timed?S.map(function(q){return q.t}):null,MP:S.some(function(q){return q.mph!=null})?S.map(function(q){return q.mph==null?null:q.mph}):null};
  r.est=(r.evidence==='estimated'||r.evidence==='unspecified');r.s0=r.S[0];r.s1=r.S[r.S.length-1];r.full=r.s0<=0.002&&r.s1>=0.998;
  r.t0=timed?r.TT[0]:null;r.t1=timed?r.TT[r.TT.length-1]:null;
  CC.roles.push(r);if(CC.st.vis[id]==null)CC.st.vis[id]=1;out.push(r)});
 return out}

function ctRole(id){for(var i=0;i<CC.roles.length;i++)if(CC.roles[i].id===id)return CC.roles[i];return null}
function ctMaxT(){var m=0;CC.roles.forEach(function(r){if(r.timed&&CC.st.vis[r.id]!==0&&r.t1>m)m=r.t1});if(!m)CC.roles.forEach(function(r){if(r.timed&&r.t1>m)m=r.t1});return m||100}
function ctBisect(a,v){var lo=0,hi=a.length-1;while(lo<hi){var m=(lo+hi)>>1;if(a[m]<v)lo=m+1;else hi=m}return lo}
function ctLerp(r,arr,i,v,key){if(i<=0)return arr[0];var a=key[i-1],b=key[i],w=b===a?1:(v-a)/(b-a);return arr[i-1]+(arr[i]-arr[i-1])*w}

/* position of a role at the shared playhead. visible:false means the line has no data there. Nothing is invented. */
function ctPose(r,p,mode){
 var s,lane,t=null,mph=null,vis=true;
 if(mode==='time'&&r.timed){var T=p*ctMaxT();
  if(T<r.t0&&!r.full){vis=false;T=r.t0}
  if(T>r.t1){if(r.full)T=r.t1;else vis=false;T=Math.min(T,r.t1)}
  T=Math.max(r.t0,Math.min(r.t1,T));var i=ctBisect(r.TT,T);
  s=ctLerp(r,r.S,i,T,r.TT);lane=ctLerp(r,r.LN,i,T,r.TT);t=T;if(r.MP&&r.MP[i]!=null&&r.MP[Math.max(0,i-1)]!=null)mph=ctLerp(r,r.MP,i,T,r.TT)}
 else{s=p;if(s<r.s0-1e-6||s>r.s1+1e-6){vis=false;s=Math.max(r.s0,Math.min(r.s1,s))}
  var j=ctBisect(r.S,s);lane=ctLerp(r,r.LN,j,s,r.S);if(r.timed)t=ctLerp(r,r.TT,j,s,r.S);if(r.MP&&r.MP[j]!=null&&r.MP[Math.max(0,j-1)]!=null)mph=ctLerp(r,r.MP,j,s,r.S)}
 return{s:Math.min(1,s),lane:lane,t:t,mph:mph,visible:vis&&CC.st.vis[r.id]!==0}}

function ctSectorAt(s){var S=CC.geo.sectors;if(s>=1)return S.length-1;for(var i=0;i<S.length;i++){var g=S[i].ranges;for(var k=0;k<g.length;k++)if(s>=g[k][0]&&s<g[k][1])return i}return S.length-1}
function ctTimeAtS(r,s){if(!r.timed)return null;var j=ctBisect(r.S,Math.max(r.s0,Math.min(r.s1,s)));return ctLerp(r,r.TT,j,s,r.S)}
function ctFocusRole(){var r=ctRole(CC.st.focus);if(r&&CC.st.vis[r.id]!==0)return r;for(var i=0;i<CC.roles.length;i++)if(CC.st.vis[CC.roles[i].id]!==0)return CC.roles[i];return CC.roles[0]}

/* ---------- public API for a host that embeds the card (same contract as the handoff viewer) ---------- */
window.crewChiefReplay={
 setReplay:function(payload,name){var v=ctValidate(payload);if(!v.ok)return{ok:false,error:v.err};
  var go=function(){var rs=ctAddRoles(payload,'import',name||null);ctRebuild();return{ok:true,added:rs.map(function(r){return r.id})}};
  if(CC.geo)return go();ctLoad().then(go,function(){});return{ok:true,pending:true}},
 setView:function(v){CC.st.view=v==='3d'?'3d':'2d';ctApplyView();return CC.st.view},
 seek:function(f){CC.st.play=false;CC.st.p=Math.max(0,Math.min(1,+f||0));ctSyncPlayBtn();ctDraw(true)}};

/* ---------- card markup ---------- */
function cotaCard(t){
 if(!t||t.track!=='COTA')return'';
 var vb=CC.st.view;
 var chips=['S1','S2','S3','S4','S5','S6','S7'].map(function(s,i){return'<button class="cchip ctch" data-ctsec="'+i+'" aria-pressed="false"><i style="background:'+CT_GATE[i]+'"></i>'+s+'</button>'}).join('');
 return'<div class="card cotacard" id="cotacard" style="grid-column:span 12;margin-top:0">'
 +'<div class="lbl">COTA National Course<em>2025-26 Cup layout · lines are estimates</em></div>'
 +'<div class="seg ctseg" role="group" aria-label="Replay view"><button data-ctv="2d" class="'+(vb==='2d'?'on':'')+'" aria-pressed="'+(vb==='2d')+'">2D map</button><button data-ctv="3d" class="'+(vb==='3d'?'on':'')+'" aria-pressed="'+(vb==='3d')+'">3D replay</button></div>'
 +'<div class="lvt" id="ctlines" role="group" aria-label="Show or hide lines"></div>'
 +'<div class="ctview" id="ctview"><svg id="ct2d" viewBox="0 0 10 10" preserveAspectRatio="xMidYMid meet" role="img" aria-label="COTA National Course map with replay"></svg>'
 +'<canvas id="ct3d" hidden tabindex="0" aria-label="COTA National Course 3D replay. Drag to orbit, pinch or scroll to zoom."></canvas>'
 +'<div class="ctmsg" id="ctmsg" hidden></div><div class="ctnote" id="ctnote"></div></div>'
 +'<div class="cchips ctchips" id="ctchips" role="group" aria-label="Sector gates">'+chips+'</div>'
 +'<div class="fcb ctf"><button data-ctp="play" id="ctplay">Pause</button><button data-ctsp="0.5">0.5x</button><button data-ctsp="1" class="on">1x</button><button data-ctsp="2">2x</button><button data-ctsp="4">4x</button><span class="cmc" id="ctclock">0:00.0</span></div>'
 +'<input type="range" id="ctscrub" min="0" max="1000" value="0" aria-label="Replay position" style="width:100%">'
 +'<div class="fcb ctf"><button data-ctm="time" class="on">Lap time</button><button data-ctm="dist">Distance</button>'
 +'<select id="ctfocus" aria-label="Car focus"></select><button data-ctfollow id="ctfollow" hidden aria-pressed="false">Follow car</button></div>'
 +'<div class="fcb ctf ct3only" id="ctpre" hidden><button data-ctcam="overhead">Overhead</button><button data-ctcam="turn1">Turn 1</button><button data-ctcam="t6">6A-6B</button><button data-ctcam="tower">Tower</button><button data-ctcam="pit">Pit straight</button><button data-ctcam="stands">Grandstands</button><button data-ctstands id="ctstands" class="on" aria-pressed="true">Stand labels</button></div>'
 +'<div class="cthud" id="cthud"></div>'
 +'<details class="more ctimp"><summary>Load a replay (Pro Line or a proposed line)</summary><div class="sub" style="margin:8px 0">A file here is added as its own line. The built in My Line and Target Line are never replaced. A Proposed Line shows in gold and is named after its file. A partial Pro Line only shows where it has data.</div><input type="file" id="ctfile" accept=".json,application/json" aria-label="Load replay JSON"><div id="ctimsg" class="sub" role="status"></div></details>'
 +'<div class="sub ctfoot">Lines are visual guides registered to the model road edges. Clocks and speeds marked &asymp; are estimated from video. A line cannot prove a cut or a penalty. Elevation is +133 ft at Turn 1 above start/finish, other heights are estimated.</div>'
 +'</div>'}

/* ---------- init and draw ---------- */
var CTX=null;
function cotaInit(){
 var el=document.getElementById('cotacard');if(!el||el.getAttribute('data-on'))return;
 el.setAttribute('data-on','1');
 if(CTX&&CTX.gl){try{CTX.gl.dispose()}catch(e){}CC.gl=null;CC.glState='idle'}
 CTX={el:el,svg:el.querySelector('#ct2d'),cv:el.querySelector('#ct3d'),msg:el.querySelector('#ctmsg'),last:0,key:'',gl:null,cars2:{},lines2:{},secP:null,vb:null};
 ctMsg('Loading COTA...');
 ctLoad().then(function(){if(!document.body.contains(el))return;ctMsg('');ctBuild2D();ctBuildChrome();ctWire();ctApplyView();ctDraw(true);requestAnimationFrame(ctTick)},
  function(){ctMsg('COTA replay files could not be loaded ('+esc(CC.failed||'offline')+'). Open the live app online once and try again.',true)})}

function ctMsg(t,err){var m=CTX&&CTX.msg;if(!m)return;m.hidden=!t;m.innerHTML=t||'';m.className='ctmsg'+(err?' err':'')}
function ctTick(now){var el=CTX&&CTX.el;if(!el||!document.body.contains(el)){if(CTX&&CTX.gl){try{CTX.gl.dispose()}catch(e){}CTX.gl=null;CC.gl=null;CC.glState='idle'}return}
 var dt=CTX.last?Math.min(0.1,(now-CTX.last)/1000):0;CTX.last=now;var st=CC.st;
 if(dt&&st.play){var T=ctMaxT();if(st.p>=1){st.hold+=dt;if(st.hold>1.5){st.p=0;st.hold=0}}else st.p=Math.min(1,st.p+dt*st.spd/T)}
 ctDraw(false);requestAnimationFrame(ctTick)}

function ctEdgeAt(s,lane){var E=CC.geo.edges,n=E.length-1;s=s-Math.floor(s);var f=s*n,i=Math.min(n-1,Math.floor(f)),w=f-i,a=E[i],b=E[i+1];
 var lx=a[0]+(b[0]-a[0])*w,ly=a[1]+(b[1]-a[1])*w,rx=a[2]+(b[2]-a[2])*w,ry=a[3]+(b[3]-a[3])*w;return[lx+(rx-lx)*lane,ly+(ry-ly)*lane]}

function ctBuild2D(){
 var G=CC.geo,E=G.edges,svg=CTX.svg,xs=[],ys=[];
 E.forEach(function(q){xs.push(q[0],q[2]);ys.push(q[1],q[3])});
 var x0=Math.min.apply(null,xs),x1=Math.max.apply(null,xs),y0=Math.min.apply(null,ys),y1=Math.max.apply(null,ys),u=(x1-x0)/340,pad=u*30;
 CTX.u=u;CTX.vb0=[x0-pad,y0-pad,x1-x0+2*pad,y1-y0+2*pad];svg.setAttribute('viewBox',CTX.vb0.join(' '));CTX.ar=CTX.vb0[2]/CTX.vb0[3];
 var L=E.map(function(q,i){return(i?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)}).join(''),R=E.slice().reverse().map(function(q){return'L'+q[2].toFixed(1)+' '+q[3].toFixed(1)}).join('');
 var h='<rect x="'+(x0-pad*3)+'" y="'+(y0-pad*3)+'" width="'+(x1-x0+pad*6)+'" height="'+(y1-y0+pad*6)+'" fill="#dce1d5"/>'
  +'<path d="'+L+R+'Z" fill="#3a3d44" stroke="#3a3d44" stroke-width="'+(u*3.2)+'" stroke-linejoin="round"/>';
 h+='<g id="ctsec"></g>';
 G.sectors.forEach(function(sc,i){var a=ctEdgeAt(sc.ranges[0][0],-0.08),b=ctEdgeAt(sc.ranges[0][0],1.08);
  h+='<line x1="'+a[0].toFixed(1)+'" y1="'+a[1].toFixed(1)+'" x2="'+b[0].toFixed(1)+'" y2="'+b[1].toFixed(1)+'" stroke="'+CT_GATE[i]+'" stroke-width="'+(u*1.5)+'"/>'});
 h+='<g id="ctlines2"></g>';
 // turn labels from the supplied landmarks, placed off the road at the nearest station
 var cx=(x0+x1)/2,cy=(y0+y1)/2,C=G.centers;
 G.landmarks.forEach(function(lm){var nm=lm[0];if(!/^T\d/.test(nm))return;var bi=0,bd=1e18;for(var i=0;i<C.length;i+=2){var dx=C[i][0]-lm[1][0],dy=C[i][1]-lm[1][1],d=dx*dx+dy*dy;if(d<bd){bd=d;bi=i}}
  var e=E[bi],mx=(e[0]+e[2])/2,my=(e[1]+e[3])/2,dx2=mx-cx,dy2=my-cy,l=Math.sqrt(dx2*dx2+dy2*dy2)||1,bx=mx+dx2/l*u*13,by=my+dy2/l*u*13,tx=nm.replace('T0','').replace('T','');
  h+='<g class="ctturn"><circle cx="'+bx.toFixed(1)+'" cy="'+by.toFixed(1)+'" r="'+(u*6.4)+'" fill="#0b1118" opacity=".88" stroke="#e8ecf2" stroke-width="'+(u*0.5)+'"/><text x="'+bx.toFixed(1)+'" y="'+(by+u*2.3).toFixed(1)+'" font-size="'+(u*6.4)+'" font-weight="800" text-anchor="middle" fill="#fff">'+tx+'</text></g>'});
 // starter's flag stand: small symbol on the pit wall side of the start/finish line
 var fs=G.landmarks.filter(function(q){return q[0]==='Flag stand'})[0],sf=ctEdgeAt(0,0.5),sx=sf[0],sy=sf[1];
 if(fs){var bi2=0,bd2=1e18;for(var k=0;k<C.length;k+=1){var ddx=C[k][0]-fs[1][0],ddy=C[k][1]-fs[1][1],dd=ddx*ddx+ddy*ddy;if(dd<bd2){bd2=dd;bi2=k}}var fe=E[bi2];sx=(fe[0]+fe[2])/2;sy=(fe[1]+fe[3])/2}
 var a0=ctEdgeAt(0,-0.02),b0=ctEdgeAt(0,1.02);
 h+='<line x1="'+a0[0].toFixed(1)+'" y1="'+a0[1].toFixed(1)+'" x2="'+b0[0].toFixed(1)+'" y2="'+b0[1].toFixed(1)+'" stroke="#fff" stroke-width="'+(u*2.2)+'" stroke-dasharray="'+(u*1.4)+' '+(u*1.4)+'"/>'
  +'<g class="ctflag" transform="translate('+(sx-u*9).toFixed(1)+' '+(sy+u*6).toFixed(1)+')"><rect x="'+(-u*2.6)+'" y="'+(-u*2.6)+'" width="'+(u*5.2)+'" height="'+(u*5.2)+'" rx="'+(u*.8)+'" fill="#f2eee2" stroke="#19242c" stroke-width="'+(u*.5)+'"/><path d="M'+(-u*.8)+' '+(u*1.4)+'V'+(-u*1.9)+'L'+(u*1.9)+' '+(-u*1.0)+'L'+(-u*.8)+' '+(u*0)+'Z" fill="#c75145"/></g>';
 h+='<g id="ctcars2"></g>';
 svg.innerHTML=h;
 // lines and cars
 CTX.lines2={};
 var lg=svg.querySelector('#ctlines2'),cg=svg.querySelector('#ctcars2'),body='';
 CC.roles.forEach(function(r){var pts=[],gap=true,d='';for(var i=0;i<r.S.length;i++){var q=ctEdgeAt(r.S[i],r.LN[i]);d+=(i&&Math.abs(r.S[i]-r.S[i-1])<0.02?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)}
  var p=document.createElementNS('http://www.w3.org/2000/svg','path');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',CT_COL[r.role]);p.setAttribute('stroke-width',u*1.9);p.setAttribute('opacity','.78');p.setAttribute('stroke-linecap','round');p.setAttribute('stroke-linejoin','round');
  if(r.source!=='built-in')p.setAttribute('stroke-dasharray',(u*4)+' '+(u*2.4));lg.appendChild(p);CTX.lines2[r.id]=p;
  var g=document.createElementNS('http://www.w3.org/2000/svg','g');g.innerHTML='<path d="M-10 -5L-6 -7L8 -7L12 -3L12 3L8 7L-6 7L-10 5Z" fill="'+CT_COL[r.role]+'" stroke="#0b1118" stroke-width="1.1" stroke-linejoin="round"/><path d="M-1 -4L5 0L-1 4Z" fill="#0b1118" opacity=".55"/>';
  g.setAttribute('visibility','hidden');cg.appendChild(g);CTX.cars2[r.id]=g})}

function ctRebuild(){if(!CTX||!CC.geo)return;ctBuild2D();ctBuildChrome();ctWire2();if(CTX.gl)ctPush3DLines();ctDraw(true)}

function ctBuildChrome(){
 var el=CTX.el,lv=el.querySelector('#ctlines');
 lv.innerHTML=CC.roles.map(function(r){var on=CC.st.vis[r.id]!==0;return'<button data-ctl="'+esc(r.id)+'" title="'+esc(r.source+' · '+r.evidence)+'" aria-pressed="'+on+'" class="'+(on?'on':'')+'"><i style="background:'+CT_COL[r.role]+'"></i>'+esc(r.label)+(r.full?'':' (partial)')+'</button>'}).join('');
 var sel=el.querySelector('#ctfocus');sel.innerHTML=CC.roles.map(function(r){return'<option value="'+esc(r.id)+'"'+(CC.st.focus===r.id?' selected':'')+'>Focus: '+esc(r.label)+'</option>'}).join('')}

function ctWire(){
 var el=CTX.el;
 el.addEventListener('click',function(e){var b;
  if(b=e.target.closest('[data-ctv]')){CC.st.view=b.getAttribute('data-ctv');try{localStorage.setItem('cc_ctv',CC.st.view)}catch(x){}ctApplyView();ctDraw(true);return}
  if(b=e.target.closest('[data-ctp]')){CC.st.play=!CC.st.play;if(CC.st.play&&CC.st.p>=1)CC.st.p=0;ctSyncPlayBtn();return}
  if(b=e.target.closest('[data-ctsp]')){CC.st.spd=+b.getAttribute('data-ctsp');Array.prototype.forEach.call(el.querySelectorAll('[data-ctsp]'),function(q){q.classList.toggle('on',q===b)});return}
  if(b=e.target.closest('[data-ctm]')){var m=b.getAttribute('data-ctm')==='dist'?'dist':'time';ctSetMode(m);return}
  if(b=e.target.closest('[data-ctl]')){var id=b.getAttribute('data-ctl');CC.st.vis[id]=CC.st.vis[id]===0?1:0;var on=CC.st.vis[id]!==0;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);if(CTX.gl)CTX.gl.showLine(id,on);ctDraw(true);return}
  if(b=e.target.closest('[data-ctsec]')){var i=+b.getAttribute('data-ctsec');ctSelectSector(CC.st.sector===i?null:i);return}
  if(b=e.target.closest('[data-ctfollow]')){CC.st.follow=!CC.st.follow;ctApplyFollow();return}
  if(b=e.target.closest('[data-ctstands]')){CC.st.stands=CC.st.stands===false;var on=CC.st.stands!==false;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);if(CTX.gl)CTX.gl.setStands(on);return}
  if(b=e.target.closest('[data-ctcam]')){CC.st.follow=false;ctApplyFollow(true);if(CTX.gl)CTX.gl.view(b.getAttribute('data-ctcam'));return}
 });
 el.querySelector('#ctfocus').addEventListener('change',function(){CC.st.focus=this.value;if(CC.st.follow)ctApplyFollow();ctDraw(true)});
 var rg=el.querySelector('#ctscrub');rg.addEventListener('input',function(){CC.st.play=false;CC.st.hold=0;ctSyncPlayBtn();CC.st.p=rg.value/1000;ctDraw(true)});
 el.querySelector('#ctfile').addEventListener('change',function(){var f=this.files&&this.files[0],out=el.querySelector('#ctimsg');if(!f)return;
  var fr=new FileReader();fr.onload=function(){var j;try{j=JSON.parse(fr.result)}catch(x){out.textContent='That file is not valid JSON.';return}
   var res=window.crewChiefReplay.setReplay(j,f.name.replace(/\.json$/i,''));out.textContent=res.ok?'Added '+(res.added||[]).join(', ')+'. Your built in lines were not changed.':'Not loaded: '+res.error};fr.readAsText(f)});
 ctWire2();ctSyncPlayBtn()}
function ctWire2(){}
function ctSyncPlayBtn(){var b=CTX&&CTX.el.querySelector('#ctplay');if(b)b.textContent=CC.st.play?'Pause':'Play'}
function ctSetMode(m){var st=CC.st,f=ctFocusRole(),pose=ctPose(f,st.p,st.mode);
 // keep the focus car where it is when the clock changes meaning
 if(m==='time'&&f.timed){st.p=Math.min(1,(ctTimeAtS(f,pose.s)||0)/ctMaxT())}else if(m==='dist'){st.p=pose.s}
 st.mode=m;Array.prototype.forEach.call(CTX.el.querySelectorAll('[data-ctm]'),function(q){var on=q.getAttribute('data-ctm')===m;q.classList.toggle('on',on);q.setAttribute('aria-pressed',on)});ctDraw(true)}
function ctSelectSector(i){var st=CC.st;st.sector=i;
 if(i!=null){var s0=CC.geo.sectors[i].ranges[0][0],f=ctFocusRole();st.hold=0;
  if(st.mode==='time'&&f.timed){var T=ctTimeAtS(f,Math.max(f.s0,s0));st.p=Math.min(1,T/ctMaxT())}else st.p=s0;}
 if(CTX.gl)CTX.gl.setSector(i);ctDraw(true)}

/* ---------- view switching (shared state, nothing resets) ---------- */
function ctApplyView(){if(!CTX||!CTX.el)return;var is3=CC.st.view==='3d';
 Array.prototype.forEach.call(CTX.el.querySelectorAll('[data-ctv]'),function(q){var on=q.getAttribute('data-ctv')===CC.st.view;q.classList.toggle('on',on);q.setAttribute('aria-pressed',on)});
 var vw=CTX.el.querySelector('#ctview');vw.style.aspectRatio=(is3&&CC.glState!=='fail')?'4/3':(CTX.ar||1.4)+'';
 var avail=is3&&ctGLUsable();CTX.svg.hidden=avail;CTX.cv.hidden=!avail;
 CTX.el.querySelector('#ctpre').hidden=!avail;CTX.el.querySelector('#ctfollow').hidden=!avail;
 if(is3&&CC.glState==='idle')ctStart3D();
 if(is3&&CC.glState==='fail'){CTX.svg.hidden=false;CTX.cv.hidden=true;CTX.el.querySelector('#ctpre').hidden=true;CTX.el.querySelector('#ctfollow').hidden=true}}
function ctGLUsable(){return CC.glState==='ready'&&CTX&&CTX.gl}
function ctNoteEl(){return CTX&&CTX.el.querySelector('#ctnote')}
function ctStart3D(){
 if(CC.glState==='loading')return;CC.glState='loading';
 var fail=function(why){CC.glState='fail';CC.glMsg=why;ctMsg('3D is not available here ('+esc(why)+'). The 2D replay still works with the same playhead.',true);ctApplyView()};
 var go=function(){
  if(!window.CotaGL||!CotaGL.webglOk()){fail('no WebGL on this device');return}
  var gl;try{gl=CotaGL.mount({canvas:CTX.cv,geo:CC.geo,base:'',preserve:/[?&]ctshot=1/.test(location.search)})}catch(e){fail('WebGL could not start');return}
  var n=ctNoteEl();gl.load().then(function(){if(!document.body.contains(CTX.el)){gl.dispose();return}
   CTX.gl=gl;CC.glState='ready';CC.gl=gl;ctMsg('');if(n)n.textContent='';ctPush3DLines();gl.setSector(CC.st.sector);gl.setStands(CC.st.stands!==false);gl.onUserOrbit=function(){CC.st.follow=false;ctApplyFollow(true)};ctApplyView();ctApplyFollow(true);ctDraw(true)},
   function(e){try{gl.dispose()}catch(x){}fail('the venue model did not load')});};
 ctMsg('Loading 3D model (about 11 MB, saved after the first time)...');
 if(window.CotaGL){go();return}
 var s=document.createElement('script');s.src='vendor/cota3d.js';s.onload=go;s.onerror=function(){fail('the 3D code did not load')};document.head.appendChild(s)}
function ctPush3DLines(){if(!CTX.gl)return;CTX.gl.setLines(CC.roles.map(function(r){return{id:r.id,role:r.role,visible:CC.st.vis[r.id]!==0,samples:r.S.map(function(s,i){return{s:s,lane:r.LN[i]}})}}))}
function ctApplyFollow(quiet){var b=CTX.el.querySelector('#ctfollow');b.setAttribute('aria-pressed',CC.st.follow);b.classList.toggle('on',CC.st.follow);
 if(!CTX.gl)return;if(CC.st.follow){CTX.gl.follow(CC.st.focus)}else if(!quiet){CTX.gl.view('overhead')}else{CTX.gl.follow(null)}}

/* ---------- per frame ---------- */
function ctDraw(force){
 if(!CTX||!CC.geo||!CTX.svg.childNodes.length)return;var st=CC.st,poses={},hud=[],T=ctMaxT();
 CC.roles.forEach(function(r){poses[r.id]=ctPose(r,st.p,st.mode)});
 var f=ctFocusRole(),pf=poses[f.id],sec=ctSectorAt(pf.s);
 if(CTX.cv&&!CTX.cv.hidden&&CTX.gl){var P={};CC.roles.forEach(function(r){var q=poses[r.id];P[r.id]={role:r.role,s:q.s,lane:q.lane,visible:q.visible}});CTX.gl.setPoses(P)}
 if(!CTX.svg.hidden){CC.roles.forEach(function(r){var q=poses[r.id],g=CTX.cars2[r.id];if(!g)return;
   if(!q.visible){g.setAttribute('visibility','hidden');return}
   var a=ctEdgeAt(q.s,q.lane),b=ctEdgeAt(q.s+0.002,q.lane),c=ctEdgeAt(q.s-0.002,q.lane),ang=Math.atan2(b[1]-c[1],b[0]-c[0])*180/Math.PI,sc=CTX.u*0.9;
   g.setAttribute('transform','translate('+a[0].toFixed(1)+' '+a[1].toFixed(1)+') rotate('+ang.toFixed(1)+') scale('+sc.toFixed(2)+')');g.setAttribute('visibility','visible')});
  var sp=CTX.svg.querySelector('#ctsec');if(sp&&CTX.secKey!==st.sector){CTX.secKey=st.sector;sp.innerHTML='';if(st.sector!=null){var rg=CC.geo.sectors[st.sector].ranges[0],E=CC.geo.edges,n=E.length-1,a0=Math.floor(rg[0]*n),a1=Math.min(n,Math.ceil(rg[1]*n)),Ld='',Rd='';for(var i=a0;i<=a1;i++){Ld+=(i>a0?'L':'M')+E[i][0].toFixed(1)+' '+E[i][1].toFixed(1);}for(var j=a1;j>=a0;j--)Rd+='L'+E[j][2].toFixed(1)+' '+E[j][3].toFixed(1);
    sp.innerHTML='<path d="'+Ld+Rd+'Z" fill="'+CT_GATE[st.sector%7]+'" opacity=".38" stroke="'+CT_GATE[st.sector%7]+'" stroke-width="'+(CTX.u*.7)+'"/>'}}}
 // readouts
 var el=CTX.el,clock=el.querySelector('#ctclock'),rg2=el.querySelector('#ctscrub');
 clock.textContent=st.mode==='time'?'≈ '+ctFmt(st.p*T):'≈ '+Math.round(pf.s*CC.geo.curveStationLength)+' m';
 if(document.activeElement!==rg2)rg2.value=Math.round(st.p*1000);
 Array.prototype.forEach.call(el.querySelectorAll('.ctch'),function(b,i){b.classList.toggle('on',i===st.sector);b.classList.toggle('live',i===sec&&i!==st.sector);b.setAttribute('aria-pressed',i===st.sector)});
 var rows='';CC.roles.forEach(function(r){var q=poses[r.id];if(CC.st.vis[r.id]===0)return;
  rows+='<div class="cth"><i style="background:'+CT_COL[r.role]+'"></i><b>'+esc(r.label)+'</b><span>'+(q.visible?(q.t!=null?(r.est?'≈ ':'')+ctFmt(q.t):'')+(q.mph!=null?' · '+(r.est?'≈ ':'')+Math.round(q.mph)+' mph':''):'no data here')+'</span></div>'});
 var gap='',m=ctRole('mine'),pr=ctRole('preferred');
 if(m&&pr&&m.timed&&pr.timed&&CC.st.vis.mine!==0&&CC.st.vis.preferred!==0){var qm=poses.mine,qp=poses.preferred;
  if(st.mode==='dist'&&qm.t!=null&&qp.t!=null){var d=qm.t-qp.t;gap='Time to the Target Line at this spot: <b class="'+(d>.05?'r':'g')+'">'+(d>=0?'+':'-')+Math.abs(d).toFixed(2)+' s</b> ≈'}
  else if(qm.t!=null){var dd=(qp.s-qm.s)*CC.geo.curveStationLength;gap='Distance to the Target Line now: <b class="'+(dd>1?'r':'g')+'">'+(dd>=0?'':'-')+Math.abs(Math.round(dd))+' m</b> ≈'}}
 var z=ctElev(pf.s),key=sec+'|'+rows+gap+z;
 if(force||key!==CTX.key){CTX.key=key;el.querySelector('#cthud').innerHTML='<div class="cths">Sector now: <b style="color:'+CT_GATE[sec%7]+'">'+esc(CC.geo.sectors[sec].id+' '+CC.geo.sectors[sec].name)+'</b> · height ≈ '+z+' ft above start/finish</div>'+rows+(gap?'<div class="cthg">'+gap+'</div>':'')}
}
function ctFmt(v){var m=Math.floor(v/60),s=v-m*60;return m+':'+(s<10?'0':'')+s.toFixed(1)}
function ctElev(s){var C=CC.geo.centers,n=C.length-1,f=Math.max(0,Math.min(0.99999,s-Math.floor(s)))*n,i=Math.floor(f),w=f-i;return Math.round((C[i][2]+(C[i+1][2]-C[i][2])*w)*3.28084)}

/* test hook: lets a headless check read the live state without touching the UI */
window.__cotaState=function(){var o={st:CC.st,roles:CC.roles.map(function(r){return{id:r.id,label:r.label,source:r.source,evidence:r.evidence,full:r.full}}),glState:CC.glState,glMsg:CC.glMsg};
 var poses={};if(CC.geo)CC.roles.forEach(function(r){poses[r.id]=ctPose(r,CC.st.p,CC.st.mode)});o.poses=poses;
 o.car3d={};if(CTX&&CTX.gl)CC.roles.forEach(function(r){o.car3d[r.id]=CTX.gl.carState(r.id)});return o};
