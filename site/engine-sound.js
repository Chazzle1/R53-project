// W11 sound, built from engine events: each cylinder's exhaust pulse fires at its real crank angle, and the
// blower whines at six pulses per rotor turn (12.36 x crank speed). Balance is tuned to measurements of a stock R53.
const FIRE=[0,540,180,360],RAT=2.06;
class BQ{constructor(){this.z1=this.z2=0;this.set(1,0,0,0,0)}set(b0,b1,b2,a1,a2){this.b0=b0;this.b1=b1;this.b2=b2;this.a1=a1;this.a2=a2}
  run(x){const y=this.b0*x+this.z1;this.z1=this.b1*x-this.a1*y+this.z2;this.z2=this.b2*x-this.a2*y;return y}
  lp(f,q,sr){const w=2*Math.PI*Math.min(f,sr*.45)/sr,a=Math.sin(w)/2/q,c=Math.cos(w),n=1+a;this.set((1-c)/2/n,(1-c)/n,(1-c)/2/n,-2*c/n,(1-a)/n);return this}
  hp(f,q,sr){const w=2*Math.PI*f/sr,a=Math.sin(w)/2/q,c=Math.cos(w),n=1+a;this.set((1+c)/2/n,-(1+c)/n,(1+c)/2/n,-2*c/n,(1-a)/n);return this}
  bp(f,q,sr){const w=2*Math.PI*f/sr,a=Math.sin(w)/2/q,c=Math.cos(w),n=1+a;this.set(a/n,0,-a/n,-2*c/n,(1-a)/n);return this}
  pk(f,q,db,sr){const A=10**(db/40),w=2*Math.PI*f/sr,a=Math.sin(w)/2/q,c=Math.cos(w),n=1+a/A;this.set((1+a*A)/n,-2*c/n,(1-a*A)/n,-2*c/n,(1-a/A)/n);return this}}
export class W11Synth{
  constructor(sr){this.sr=sr;this.t={rpm:850,thr:0,load:.1,boost:0,cut:0,ex:1,bay:1};this.s={...this.t};this.ph=0;this.rot=0;
    this.cy=FIRE.map((f,i)=>({f,w:720,a:0,g:[1.06,.89,.95,1.02][i],in:0,pop:0,d:[1,.985,1.02,.99][i]}));
    this.f=Array.from({length:14},()=>new BQ());const f=this.f;
    f[0].hp(28,.7,sr);f[3].pk(92,1.1,3,sr);f[4].pk(365,.9,5,sr);f[5].bp(900,.6,sr);f[6].bp(205,1.6,sr);f[7].bp(3300,2.2,sr);f[8].bp(2600,.55,sr);f[9].hp(90,.7,sr);f[10].pk(150,1.4,-4,sr);
    this.dl=new Float32Array(4096);this.di=0;this.lpf=0;this.pop=0;this.tick=0;this.k=0;this.over=0;this.was=0;this.sd=22222}
  rnd(){this.sd=(this.sd*16807)%2147483647;return this.sd/2147483647*2-1}
  set(p){Object.assign(this.t,p)}
  ctl(){ // every 32 samples
    const s=this.s,t=this.t,e=1-Math.exp(-32/this.sr/.02);for(const k in t)s[k]+=(t[k]-s[k])*e;
    const n=s.rpm/1000,L=s.load;this.cut=190+L*430+Math.max(0,n-1.6)*(95+L*120);
    this.f[1].lp(this.cut,.75,this.sr);this.f[2].lp(this.cut*2.3+500,.6,this.sr);
    const lift=this.was-t.thr;if(lift>.35&&s.rpm>2800)this.over=1;if(t.thr>.3)this.over=0;this.was+=(t.thr-this.was)*.12;this.over*=Math.exp(-32/this.sr/.75)}
  run(oL,oR,N){
    const sr=this.sr,f=this.f,s=this.s;
    for(let i=0;i<N;i++){
      if(this.k--<=0){this.ctl();this.k=31}
      const dp=s.rpm*6/sr;this.ph=(this.ph+dp)%720;this.rot=(this.rot+s.rpm/60*RAT/sr)%1;
      let ex=0,inn=0,env=0;const idle=Math.max(0,1-(s.rpm-700)/1500),rise=11-5*s.load,fall=44-8*s.load;
      for(const c of this.cy){
        const w=(this.ph-c.f-132*c.d+1440)%720;
        if(w<c.w&&c.w-w>300){ // exhaust valve opens: new blowdown pulse
          let a=c.g*(1+this.rnd()*(.05+.16*idle));if(this.t.cut>.5&&this.rnd()>-.55)a*=.12;c.a=a;
          c.pop=this.over>.12&&this.rnd()>1-this.over*.62&&s.rpm>1900?(.8+Math.abs(this.rnd())*1.7)*Math.min(1,s.rpm/4200):0;this.tick=1}
        c.w=w;const p=c.a*(Math.exp(-w/fall)-Math.exp(-w/rise));ex+=p;env+=p;
        if(c.pop&&w<240){const q=Math.exp(-w/(26+s.rpm*.006))*c.pop;ex+=q*(1.1+.9*this.rnd());env+=q}
        const u=(this.ph-c.f-365+1440)%720;if(u<235)inn-=Math.sin(u/235*Math.PI)*c.g}
      const amp=.16+.84*s.load,nz=this.rnd();
      // exhaust: pulses, gas rush, pipe reflection, silencers
      let x=(ex-.62)*amp+f[5].run(nz)*env*(.05+.42*s.load)*(.3+s.rpm/7000);
      const D=sr*.0116,j=(this.di-(D|0)+4096)&4095;this.lpf+=(this.dl[j]-this.lpf)*.22;x-=this.lpf*.34;this.dl[this.di]=x;this.di=(this.di+1)&4095;
      x=f[0].run(x);x=f[2].run(f[1].run(x))*.86+x*.05*s.load*(s.rpm/7000)+nz*(.0009+.002*env*amp);x=f[10].run(f[4].run(f[3].run(x)));
      x=Math.tanh(x*(1.5+1.3*s.load))*.62;
      // engine bay: intake growl, blower, valve gear
      const g=f[6].run(inn*(.12+.9*s.thr))*.5+f[8].run(nz)*(.004+.05*s.load*(s.rpm/7000)**1.4);
      const r=this.rot*2*Math.PI,q=6*r,B=s.boost,sp=(s.rpm/6950),wa=(.035+.38*B)*Math.min(1,sp**1.35*1.15)*(1+.13*Math.sin(r)+.08*Math.sin(3*r+1));
      const wh=wa*(Math.sin(q)+.23*Math.sin(2*q+.6)+.16*Math.sin(3*q+1.9)+.05*Math.sin(6*q));
      this.tick*=Math.exp(-1/(sr*.0016));const m=f[7].run(this.tick*nz)*(.035+.07*sp);
      const bay=f[9].run(g)+wh+m,E=s.ex,Y=s.bay,o=x*E+bay*Y;
      const l=Math.tanh(o*.9);oL[i]=l;if(oR)oR[i]=Math.tanh((x*E*.96+bay*Y*1.03)*.9)}
  }}
