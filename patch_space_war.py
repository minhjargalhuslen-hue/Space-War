#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Space War - хуучин index.html дээр бүх шинэчлэлтийг шууд нэмэх скрипт.

Ажиллуулах:
    python patch_space_war.py            (index.html-ийг засна)
    python patch_space_war.py ner.html   (өөр нэртэй файлыг засна)

Хуучин файлын хуулбарыг "<нэр>.bak" нэрээр хадгална.
"""
import sys, shutil

PATH = sys.argv[1] if len(sys.argv) > 1 else "index.html"

EDITS = []  # (хуучин, шинэ)

# 1. Дайснуудын өнгө (level бүрт өөр)
EDITS.append((r'''function drawImg(n,x,y){
  const im=IMG[n],b=BOX[n]''', r'''const TINT={};
function enemyImg(lv){
  if(lv<=1)return IMG.enemy;
  if(TINT[lv])return TINT[lv];
  const im=IMG.enemy,c=document.createElement("canvas");c.width=im.width;c.height=im.height;
  const g=c.getContext("2d");g.drawImage(im,0,0);
  g.globalCompositeOperation="source-atop";
  g.fillStyle="hsla("+((lv*67)%360)+",90%,55%,0.6)";g.fillRect(0,0,c.width,c.height);
  return TINT[lv]=c;
}
function drawImg(n,x,y,img){
  const im=img||IMG[n],b=BOX[n]'''))

# 2. Boost-ын тодорхойлолт
EDITS.append((r'''let player,bullets,ebullets,enemies,coins,boss,''', r'''const BOOST=[{n:"+1 Амь",c:"#ff6ea0",l:"+"},{n:"Хурдан буудалт",c:"#4aa8ff",l:">>"},{n:"Гурвалсан сум",c:"#b06cff",l:"3"},{n:"Бамбай",c:"#4ade80",l:"O"}];
let boosts=[],toast={t:0,text:"",c:"#fff"};
let player,bullets,ebullets,enemies,coins,boss,'''))

# 3. Тоглогчийн анхны төлөв
EDITS.append((r'''player={x:W/2,y:H-90,hp:5,inv:0};''',
              r'''player={x:W/2,y:H-90,hp:5,inv:0,rapid:0,triple:0,shield:0};boosts=[];toast.t=0;'''))

# 4. Boost-ын хугацаа, буудах хурд
EDITS.append((r'''const rate=keys.Space?110:160;''', r'''player.rapid=Math.max(0,player.rapid-dt);player.shield=Math.max(0,player.shield-dt);player.triple=Math.max(0,player.triple-dt);toast.t=Math.max(0,toast.t-dt);
  const rate=(keys.Space?110:160)*(player.rapid>0?0.5:1);'''))

# 5. Гурвалсан салаалсан сум
EDITS.append((r'''bullets.push([player.x-12,player.y-20],[player.x+12,player.y-20]);''',
              r'''if(player.triple>0)bullets.push([player.x-10,player.y-20,player.y-20,-4],[player.x,player.y-26,player.y-26,0],[player.x+10,player.y-20,player.y-20,4]);
    else bullets.push([player.x-12,player.y-20,player.y-20,0],[player.x+12,player.y-20,player.y-20,0]);'''))

# 6. Сумны хөдөлгөөн (хажуу тийш салаалах)
EDITS.append((r'''for(const b of bullets)b[1]-=12;''', r'''const bsp=12;
  for(const b of bullets){b[2]=b[1];b[1]-=bsp;b[0]+=b[3]||0;}'''))

# 7. Дэлгэцээс гарсан сумыг устгах
EDITS.append((r'''bullets=bullets.filter(b=>b[1]>-20);''',
              r'''bullets=bullets.filter(b=>b[1]>-20&&b[0]>-20&&b[0]<W+20);'''))

# 8. Дайсан үүсэх үеийн level
EDITS.append((r'''hp:2+Math.floor(level/2),shoot:rnd(800,2000)});''',
              r'''hp:2+Math.floor(level/2),lv:level,shoot:rnd(800,2000)});'''))

# 9-10. Мөргөлдөөн шалгах (хурдан сум алгасахгүй)
EDITS.append((r'''if(Math.abs(b[0]-e.x)<24&&Math.abs(b[1]-e.y)<20){e.hp--;return false;}''',
              r'''if(Math.abs(b[0]-e.x)<24&&e.y>b[1]-20&&e.y<b[2]+20){e.hp--;return false;}'''))
EDITS.append((r'''if(boss&&dist(b[0],b[1],boss.x,boss.y)<60){boss.hp--;return false;}''',
              r'''if(boss&&Math.abs(b[0]-boss.x)<60&&boss.y>b[1]-60&&boss.y<b[2]+60){boss.hp--;return false;}'''))

# 11. Зоос унах магадлал 50%
EDITS.append((r'''if(Math.random()<0.6)coins.push([e.x,e.y]);''', r'''if(Math.random()<0.5)coins.push([e.x,e.y]);'''))

# 12. Дайсан, боссын сумны хурд level бүрт x1.2
EDITS.append((r'''for(const b of ebullets){b[0]+=b[2];b[1]+=b[3];}''',
              r'''const em=Math.min(3,Math.pow(1.2,level-1));
  for(const b of ebullets){b[0]+=b[2]*em;b[1]+=b[3]*em;}'''))

# 13. Бамбайтай үед гэмтэхгүй
EDITS.append((r'''if(player.inv<=0){
    const hit''', r'''if(player.inv<=0&&player.shield<=0){
    const hit'''))

# 14. 5 зоос бүрт boost, boost түүх (stack)
EDITS.append((r'''if(d<25){coinCount++;return false;}
    return c[1]<=H+20;
  });''', r'''if(d<25){coinCount++;if(coinCount%5===0)boosts.push({x:rnd(40,W-40),y:-20,type:rnd(0,3)});return false;}
    return c[1]<=H+20;
  });

  boosts=boosts.filter(o=>{
    o.y+=2.5;
    if(dist(o.x,o.y,player.x,player.y)<32){
      const B=BOOST[o.type];
      if(o.type===0)player.hp=Math.min(8,player.hp+1);
      else if(o.type===1)player.rapid=Math.min(30000,player.rapid+8000);
      else if(o.type===2)player.triple=Math.min(30000,player.triple+8000);
      else player.shield=Math.min(30000,player.shield+5000);
      toast={t:1800,text:B.n,c:B.c};
      return false;
    }
    return o.y<H+20;
  });'''))

# 15. Салаалсан сумыг эргүүлж зурах
EDITS.append((r'''for(const b of bullets)drawImg("bullet",b[0],b[1]);''', r'''for(const b of bullets){
    if(b[3]){ctx.save();ctx.translate(b[0],b[1]);ctx.rotate(Math.atan2(b[3],12));drawImg("bullet",0,0);ctx.restore();}
    else drawImg("bullet",b[0],b[1]);
  }'''))

# 16. Өнгөтэй дайсан зурах
EDITS.append((r'''for(const e of enemies)drawImg("enemy",e.x,e.y);''',
              r'''for(const e of enemies)drawImg("enemy",e.x,e.y,enemyImg(e.lv));'''))

# 17. Boost бөмбөлөг, бамбайн цэнхэр бөмбөрцөг
EDITS.append((r'''if(!over&&!(player.inv>0&&Math.floor(gt/80)%2))drawImg("player",player.x,player.y);''',
              r'''for(const o of boosts){
    const B=BOOST[o.type];
    ctx.save();ctx.shadowColor=B.c;ctx.shadowBlur=16;
    ctx.fillStyle=B.c;ctx.beginPath();ctx.arc(o.x,o.y,13,0,7);ctx.fill();
    ctx.restore();
    ctx.strokeStyle="#fff";ctx.lineWidth=2;ctx.beginPath();ctx.arc(o.x,o.y,13,0,7);ctx.stroke();
    ctx.fillStyle="#fff";ctx.font="bold 14px Consolas,monospace";ctx.textAlign="center";ctx.fillText(B.l,o.x,o.y+5);
  }
  if(!over&&!(player.inv>0&&Math.floor(gt/80)%2))drawImg("player",player.x,player.y);
  if(!over&&player.shield>0&&!(player.shield<1500&&Math.floor(gt/120)%2)){
    const g=ctx.createRadialGradient(player.x,player.y,20,player.x,player.y,46);
    g.addColorStop(0,"rgba(74,168,255,0)");g.addColorStop(1,"rgba(74,168,255,0.35)");
    ctx.save();ctx.shadowColor="#4aa8ff";ctx.shadowBlur=14;
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(player.x,player.y,46,0,7);ctx.fill();
    ctx.strokeStyle="#7cc4ff";ctx.lineWidth=3;ctx.beginPath();ctx.arc(player.x,player.y,46,0,7);ctx.stroke();
    ctx.restore();
  }'''))

# 18. Boost-ын үлдсэн хугацаа (HUD)
EDITS.append((r'''ctx.fillStyle="#9fb0c0";ctx.fillText("Дээд: "+Math.max(best,score),10,106);''',
              r'''ctx.fillStyle="#9fb0c0";ctx.fillText("Дээд: "+Math.max(best,score),10,106);
  ctx.font="16px Consolas,monospace";
  let by=130;
  if(player.rapid>0){ctx.fillStyle=BOOST[1].c;ctx.fillText(BOOST[1].n+" "+Math.ceil(player.rapid/1000)+"с",10,by);by+=22;}
  if(player.triple>0){ctx.fillStyle=BOOST[2].c;ctx.fillText(BOOST[2].n+" "+Math.ceil(player.triple/1000)+"с",10,by);by+=22;}
  if(player.shield>0){ctx.fillStyle=BOOST[3].c;ctx.fillText(BOOST[3].n+" "+Math.ceil(player.shield/1000)+"с",10,by);by+=22;}
  ctx.font="22px Consolas,monospace";'''))

# 19. Авсан boost-ын нэр (дэлгэцийн голд)
EDITS.append((r'''ctx.textAlign="center";
  if(paused)''', r'''ctx.textAlign="center";
  if(toast.t>0){ctx.fillStyle=toast.c;ctx.font="bold 26px Consolas,monospace";ctx.fillText(toast.text,W/2,H/2-120);}
  if(paused)'''))

# 20. Өөрчлөлтийн жагсаалт (тайлбар)
EDITS.append(("<script>\n", r'''<script>
/*
  Өөрчлөлтийн жагсаалт:
  * Level-ээр өсөх дайсан болон боссын сумны хурд (×1.2) болон дайснуудын өнгө
  * Зоос унах магадлал 50%
  * 5 зоос бүрт унах boost бөмбөлөг (амь, хурдан буудалт, салаалсан гурвалсан сум, бамбай)
  * Нэг төрлийн boost stack хийгдэх
  * Бамбайн цэнхэр бөмбөрцөг ба boost-уудын хугацааны харагдац
*/
'''))


def main():
    with open(PATH, encoding="utf-8", newline="") as f:
        raw = f.read()
    crlf = "\r\n" in raw
    s = raw.replace("\r\n", "\n")

    if "const BOOST=" in s:
        print("Энэ файл аль хэдийн шинэчлэгдсэн байна. Өөрчлөх зүйл алга.")
        return

    problems = []
    for i, (old, new) in enumerate(EDITS, 1):
        n = s.count(old)
        if n != 1:
            problems.append((i, n))
            continue
        s = s.replace(old, new, 1)

    if problems:
        print("АЛДАА: дараах засваруудын хуучин хэсгийг файлаас олсонгүй (эсвэл олон удаа олдлоо):")
        for i, n in problems:
            print("  - засвар #%d (олдсон тоо: %d)" % (i, n))
        print("Файл өөрчлөгдөөгүй. Энэ файл миний өгсөн анхны хувилбараас өөр байж магадгүй.")
        sys.exit(1)

    shutil.copyfile(PATH, PATH + ".bak")
    if crlf:
        s = s.replace("\n", "\r\n")
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("Амжилттай! %d засвар хийгдлээ. Хуучин файл: %s.bak" % (len(EDITS), PATH))


if __name__ == "__main__":
    main()
