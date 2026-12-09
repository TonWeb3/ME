// 2D finishing shared by all four styles: opening hook punch-in, whip-pan transitions, mood grading, flashback look, word-synced captions, and title cards.
window.FX2D={
  MOOD_TINT:{night:['#09143266','#6688ff22'],dusk:['#2b163a55','#ff8c4228'],sunset:['#3b181244','#ffaa4433'],morning:['#1b2e3a28','#ffe8a828'],magic:['#1f104555','#c87aff35'],day:['#00000024','#fff2cc1a']},
  filter(s){return s.flashback?'sepia(.85) contrast(.96) brightness(1.03) saturate(.8)':''},
  zoom(s,u,first=false){
    const tz=s.transition=='zoom'&&u<.5?1+.35*Math.pow(1-u/.5,2):1;
    const hz=first&&u<.38?1+.12*Math.pow(1-u/.38,2):1;
    return tz*hz;
  },
  // draws through fn with opening hook punch-in, zoom-in, and horizontal whip-pan motion-blur transitions applied
  draw(g,W,H,s,u,fn,first=false){
    const z=this.zoom(s,u,first);
    const whip=!first&&s.transition=='whip'&&u<.28?Math.pow(1-u/.28,2.2):0;
    if(z==1&&!whip)return fn();
    g.save();
    if(whip){
      const prev=g.filter&&g.filter!='none'?g.filter+' ':'';
      g.filter=`${prev}blur(${(whip*16*(Math.min(W,H)/720)).toFixed(1)}px)`;
      g.translate(whip*W*.42,0);
    }
    const zz=z*(1+whip*.08);
    g.translate(W/2,H/2);g.scale(zz,zz);g.translate(-W/2,-H/2);
    fn();
    g.restore();
  },
  moodGrade(g,W,H,s){
    const[edge,glow]=this.MOOD_TINT[s.mood]||this.MOOD_TINT.day;
    const vg=g.createRadialGradient(W/2,H*.46,Math.min(W,H)*.32,W/2,H*.5,Math.max(W,H)*.74);
    vg.addColorStop(0,'#0000');vg.addColorStop(1,edge);g.fillStyle=vg;g.fillRect(0,0,W,H);
    const gl=g.createRadialGradient(W*.5,H*.24,0,W*.5,H*.24,Math.max(W,H)*.62);
    gl.addColorStop(0,glow);gl.addColorStop(1,'#0000');g.fillStyle=gl;g.fillRect(0,0,W,H);
  },
  captions(g,W,H,s,u,cfg,comic=false){
    const c=cfg||{enabled:true,style:'highlight',position:'bottom'};
    if(c.enabled===false||c.style=='off')return;
    const cues=s.cues||[];
    const cue=[...cues].reverse().find(q=>u>=q.start&&u<=q.end+.12);
    if(!cue||!cue.text||!cue.text.trim())return;
    let words=cue.words;
    if(!words||!words.length){
      const raw=cue.text.trim().split(/\s+/),span=Math.max(.05,cue.end-cue.start);
      words=raw.map((w,i)=>({w,s:cue.start+span*i/raw.length,e:cue.start+span*(i+1)/raw.length}));
    }
    let ai=0;for(let i=0;i<words.length;i++)if(u>=words[i].s)ai=i;
    const sc=Math.min(W,H)/720,land=W>H;
    const y=c.position=='top'?H*.15:c.position=='middle'?H*.52:H*(land?.86:.74);
    const italic=comic?'italic ':'';
    const fontFam=comic?'"Comic Neue","Comic Sans MS",Montserrat,Arial,sans-serif':'Montserrat,Arial,sans-serif';
    const hiCol=cue.speaker?'#9ff0ff':'#ffe27a';
    const maxW=W*.88;
    g.save();g.textAlign='center';g.lineJoin='round';g.strokeStyle='#111';
    if(c.style=='word'){
      const txt=comic?words[ai].w.toUpperCase():words[ai].w;
      const pop=Math.max(0,1-(u-words[ai].s)/.12);
      let px=Math.round((comic?58:66)*sc*(1+pop*.12));
      do{g.font=`${italic}800 ${px}px ${fontFam}`;px-=2}while(g.measureText(txt).width>maxW&&px>22*sc);
      g.lineWidth=Math.max(6,px*.18);g.fillStyle=cue.speaker?hiCol:'#fff';
      g.strokeText(txt,W/2,y,maxW);g.fillText(txt,W/2,y,maxW);
    }else{
      const size=c.style=='phrase'?(comic?7:5):4;
      const start=ai-ai%size,chunk=words.slice(start,start+size);
      const toks=chunk.map(x=>comic?x.w.toUpperCase():x.w);
      if(c.style=='phrase'){
        // Split 5+ words cleanly into 2 balanced lines (classic comic / storytelling subtitle look)
        let lines=[toks.join(' ')];
        if(toks.length>=5){const h=Math.ceil(toks.length/2);lines=[toks.slice(0,h).join(' '),toks.slice(h).join(' ')]}
        let px=Math.round((comic?42:46)*sc);
        do{g.font=`${italic}800 ${px}px ${fontFam}`;px-=2}while(lines.some(l=>g.measureText(l).width>maxW)&&px>20*sc);
        g.lineWidth=Math.max(5,px*.21);
        g.fillStyle=cue.speaker?hiCol:comic?'#fff':'#ffd23a';
        const lh=px*1.22,y0=y-(lines.length-1)*lh*.5;
        lines.forEach((l,i)=>{g.strokeText(l,W/2,y0+i*lh,maxW);g.fillText(l,W/2,y0+i*lh,maxW)});
      }else{
        const full=toks.join(' ');
        let px=Math.round((comic?44:48)*sc);
        do{g.font=`${italic}800 ${px}px ${fontFam}`;px-=2}while(g.measureText(full).width>maxW&&px>20*sc);
        g.lineWidth=Math.max(5,px*.2);
        const spW=g.measureText(' ').width,widths=toks.map(t=>g.measureText(t).width);
        const totalW=widths.reduce((a,b)=>a+b,0)+spW*Math.max(0,toks.length-1);
        let x=(W-totalW)/2;g.textAlign='left';
        toks.forEach((tok,k)=>{
          const active=(start+k)===ai;
          g.fillStyle=active?hiCol:'#fff';
          g.strokeText(tok,x,y);g.fillText(tok,x,y);
          x+=widths[k]+spW;
        });
      }
    }
    g.restore();
  },
  reaction(g,W,H,s,u,pos=null){
    const r=s.reaction;if(!r||r=='none'||u<.12||u>2.4)return;
    const sc=Math.min(W,H)/720,t=u-.12;
    const pop=t<.22?1+Math.sin(t/.22*Math.PI)*.28:1;
    const fade=u>2.0?Math.max(0,(2.4-u)/.4):Math.min(1,t/.1);
    const x=pos?Math.max(W*.14,Math.min(W*.86,pos[0])):W*.68;
    const y=(pos?Math.max(H*.14,Math.min(H*.72,pos[1])):H*.26)+Math.sin(u*8)*5*sc;
    g.save();g.globalAlpha=fade;g.translate(x,y);g.scale(pop*sc,pop*sc);
    g.lineJoin='round';g.lineCap='round';
    if(r=='alert'||r=='question'){
      const sym=r=='alert'?'!':'?',col=r=='alert'?'#ff4455':'#55d8ff';
      g.font='900 72px Montserrat,Arial,sans-serif';g.textAlign='center';g.textBaseline='middle';
      g.lineWidth=14;g.strokeStyle='#111';g.strokeText(sym,0,0);g.fillStyle=col;g.fillText(sym,0,0);
    }else if(r=='sweat'){
      g.fillStyle='#68c8ff';g.strokeStyle='#111';g.lineWidth=6;
      g.beginPath();g.moveTo(0,-34);g.bezierCurveTo(22,-4,24,22,0,28);g.bezierCurveTo(-24,22,-22,-4,0,-34);g.fill();g.stroke();
      g.fillStyle='#fff';g.beginPath();g.arc(-6,2,5,0,7);g.fill();
    }else if(r=='anger'){
      g.strokeStyle='#111';g.lineWidth=13;
      const cross=()=>{for(const[a,b]of[[1,1],[-1,1],[1,-1],[-1,-1]]){g.beginPath();g.moveTo(a*8,b*26);g.quadraticCurveTo(a*8,b*8,a*26,b*8);g.stroke()}};
      cross();g.strokeStyle='#ff3b4a';g.lineWidth=6;cross();
    }else if(r=='heart'){
      g.fillStyle='#ff5c8a';g.strokeStyle='#111';g.lineWidth=6;
      g.beginPath();g.moveTo(0,22);g.bezierCurveTo(-34,-2,-28,-32,0,-12);g.bezierCurveTo(28,-32,34,-2,0,22);g.fill();g.stroke();
    }
    g.restore();
  },
  after(g,W,H,s,u,first){
    if(s.flashback){const v=g.createRadialGradient(W/2,H/2,H*.18,W/2,H/2,H*.7);v.addColorStop(0,'#0000');v.addColorStop(1,'#2a1a0a99');g.fillStyle=v;g.fillRect(0,0,W,H)}
    const tr=first?'cut':s.transition,p=Math.min(1,u/.5);
    if(tr=='fade'&&u<.5){g.fillStyle=`rgba(0,0,0,${1-p})`;g.fillRect(0,0,W,H)}
    else if(tr=='flash'&&u<.35){g.fillStyle=`rgba(255,255,255,${1-u/.35})`;g.fillRect(0,0,W,H)}
    else if(tr=='wipe'&&u<.5){g.fillStyle='#000';const q=p*p*(3-2*p);g.fillRect(W*q,0,W*(1-q),H)}
    const T=(s.title_card||'').trim();
    if(T&&u<1.9){const a=Math.min(1,u/.15,(1.9-u)/.4)*.92;g.fillStyle=`rgba(8,8,12,${Math.max(0,a)})`;g.fillRect(0,0,W,H);
      const al=Math.max(0,Math.min(1,u/.2,(1.9-u)/.4));g.globalAlpha=al;g.fillStyle='#fff';g.textAlign='center';g.lineJoin='round';
      const sc=Math.min(W,H)/720;let px=Math.round(70*sc);const words=T.split(' ');let lines=[T];do{g.font=`800 ${px}px Montserrat, Arial, sans-serif`;px-=2;if(g.measureText(T).width>W*.82&&words.length>1){const h=Math.ceil(words.length/2);lines=[words.slice(0,h).join(' '),words.slice(h).join(' ')]}else lines=[T]}while(lines.some(l=>g.measureText(l).width>W*.85)&&px>24*sc);
      const y0=H*.46-(lines.length-1)*px*.6;lines.forEach((l,i)=>g.fillText(l,W/2,y0+i*px*1.2));g.fillRect(W/2-60*sc,y0+lines.length*px*1.2-px*.3,120*sc,4*sc);g.globalAlpha=1}
  }
};
