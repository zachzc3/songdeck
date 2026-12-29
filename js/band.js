// These slots follow the saved ICONS order. Artwork is built only from local constants.
window.TrackBand = (function(){
  "use strict";
  const ink="#221932", white="#fffdf1", gold="#ffcb42", red="#ff5545";
  const names=["Riff","Echo","Keys","Boom","Jazzy","Brass","Viola","Bass","Buck","Retro","Disco","Cassie"];
  const colors=["#ff795d","#59c9fc","#70dfa1","#ba93ff","#ffc448","#ff89b4","#58dbcd","#8faaff","#ecad76","#cae965","#f0a0eb","#ff997d"];
  const path=(d,f="none",w=3,s=ink)=>`<path d="${d}" fill="${f}" stroke="${s}" stroke-width="${w}"/>`;
  const dot=(x,y,r,f,w=3)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" stroke-width="${w}"/>`;
  const box=(x,y,w,h,r,f)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}"/>`;
  const star=(x,y)=>path(`M${x} ${y-8}l2 6 6 2-6 2-2 6-2-6-6-2 6-2z`,white,1.5);
  const neck=path("M65 58L88 19 87 12 103 4 108 13 101 25 96 25 76 66Z","#bd714d")+
    path("M82 31l9 5m-14 4 9 5m-14 4 9 5M89 15l-6-4m19 10 6 3",white,2);
  const fedora=path("M31 33L39 13Q42 9 53 13L76 8Q83 6 86 30Z",ink)+path("M38 22L84 17 86 25 36 30Z",red)+path("M22 33Q53 24 94 24L96 30 24 39Z",ink);
  const bow=path("M60 88L46 81Q41 91 46 98L60 92 75 98Q79 90 75 81Z",red)+dot(60,90,5,gold,2);
  const cap=path("M25 37Q25 5 61 7Q84 7 92 33L108 39Q113 45 94 45L26 40Z","#4d64dd")+path("M47 39Q48 19 70 28L75 41Z","#83ffdc")+dot(59,7,4,red,2);
  const cowboy=path("M20 22Q39 40 43 15Q43 6 56 13Q68 4 75 14L79 26 93 21Q91 44 56 42Q19 42 20 22Z","#b56931")+
      path("M40 27Q58 32 78 26","none",5,"#ffbe37")+star(58,29);
  const defaults={4:fedora,6:dot(60,11,8,"#d37a40"),7:cap,8:cowboy};
  const bodies=[
    // Riff – double-cut electric guitar
    neck+path("M36 29Q44 45 59 41L75 31Q68 49 96 37Q101 50 87 60Q105 92 68 99Q17 104 23 72Q26 61 34 58Q22 42 36 29Z",red)+path("M34 75Q29 90 49 91M40 43l5 3","none",4,white)+box(47,84,26,6,2,ink)+dot(83,82,4,gold,2),
    // Echo – chrome stage microphone
    box(52,73,16,31,5,"#637ca3")+box(29,12,62,78,27,"#93e3ff")+path("M44 19h32M39 26h42M36 33h48M60 13v19M47 15v17M73 15v17","none",3,"#344269")+box(25,37,70,44,18,"#56baff")+path("M19 52v15Q19 94 50 94H70Q101 94 101 67V52","none",6)+star(95,21),
    // Keys – upright piano
    box(20,23,80,71,9,"#23c993")+box(16,19,88,10,4,ink)+box(19,70,82,19,2,white)+
      path("M30 71v17m12 0V71m12 0v17m12 0V71m12 0v17m12 0V71","none",1.8)+path("M30 72v7m12-7v7m24-7v7m12-7v7m12-7v7","none",6)+bow,
    // Boom – snare and crossed sticks
    path("M27 6l72 48M94 5L22 53","none",6)+path("M27 6l72 48M94 5L22 53","none",3,gold)+dot(27,7,5,gold)+dot(94,7,5,gold)+
      path("M21 34H99V87Q60 101 21 87Z","#a179ff")+path("M22 43L33 84 43 43M78 43L88 84 98 43","none",3,white)+
      path("M18 27Q60 16 102 27V38Q60 49 18 38Z",gold)+path("M18 27Q60 15 102 27Q60 40 18 27Z",white)+path("M18 81Q60 93 102 81V90Q60 102 18 90Z",gold),
    // Jazzy – curved sax and fedora
    path("M18 44L25 32Q55 8 76 32L81 74Q95 79 91 53L80 46 108 38Q118 98 82 100Q38 104 35 67L35 39Z",gold)+path("M80 45L110 36","none",6)+path("M89 83Q103 77 101 58","none",4,white)+dot(44,78,4,white,2)+dot(54,87,4,white,2),
    // Brass – trumpet with three pistons
    box(18,50,76,39,15,"#e69b23")+box(12,44,84,12,6,gold)+path("M71 40Q89 40 100 24V84Q87 68 71 68Z",gold)+box(97,21,10,66,5,"#ffe887")+
      path("M42 40V22M58 40V22M74 40V22","none",7)+box(35,17,14,6,2,white)+box(51,17,14,6,2,white)+box(67,17,14,6,2,white)+box(29,33,56,49,13,"#ffd659")+star(94,12),
    // Viola – scroll, carved waist and necktie
    path("M55 42V11H65V42Z","#83465e")+path("M47 17h26M47 25h26","none",5)+
      path("M60 34C23 17 16 51 36 61C8 89 42 106 60 97C78 106 112 89 84 61C104 51 97 17 60 34Z","#eb8955")+
      path("M37 42q-6 4-3 9M84 73q10 11-2 16","none",4,"#ffd4a0")+bow,
    // Bass – padded headphones, backwards cap
    dot(60,58,36,"#8786fb")+path("M20 62Q18 10 60 10Q102 10 100 62","none",9)+
      box(13,48,18,36,8,"#57eede")+box(89,48,18,36,8,"#57eede"),
    // Buck – banjo, cowboy hat
    neck+dot(57,64,37,"#b86a36")+dot(57,64,31,"#ffde98",2)+
      box(46,84,22,5,2,ink),
    // Retro – tabletop radio
    path("M32 35L78 7","none",4)+dot(78,7,4,red,2)+box(19,29,82,67,12,"#a7ce46")+box(26,36,68,41,9,"#fff1b2")+
      dot(33,86,6,white,2)+dot(86,86,6,white,2)+path("M46 84h26M46 89h26","none",2)+box(76,22,14,7,2,red),
    // Disco – iridescent disc
    dot(60,56,43,"#e3b5ff")+path("M60 56L23 39Q29 24 44 19Z M60 56L96 75Q88 90 74 94Z","#8efcf5",0)+
      path("M60 56L26 32 34 24Z M60 56L94 80 85 88Z",white,0)+path("M60 56L85 23 96 36Z M60 56L35 88 25 77Z","#ffe49b",0)+
      dot(60,56,21,"#ffa3da",2)+dot(60,56,7,white,2)+star(23,20)+star(97,28)+star(83,94),
    // Cassie – two reels and a striped label
    box(15,26,90,67,9,"#ff7469")+box(22,34,76,43,5,"#ffde7b")+path("M24 40h72","none",5,"#48d9d0")+
      box(28,45,64,22,11,ink)+dot(43,56,10,white,1)+dot(77,56,10,white,1)+
      path("M31 93L36 80H84L89 93Z","#ffc3b7")+dot(43,87,3,ink,0)+dot(77,87,3,ink,0)
  ];
  // Accessories. One each for the head, face and neck; a look is a list like "tophat shades chain".
  // Hats use [x, y, scale, tilt], necklaces use [x, y, half width]. An accessory with no spot, or named in skip, isn't offered to that character.
  const slots={tophat:"head",party:"head",beanie:"head",shades:"face",hearts:"face",stars:"face",scarf:"neck",bow:"neck",chain:"neck"};
  // Local coordinates before the character pose. Each row follows names order.
  const heads={
    tophat:[[45,38,.65,-8],[60,23,.86,0],[60,23,.84,0],[60,27,.74,0],[54,23,.78,5],[58,16,.62,0],[60,19,.67,0],[60,17,.78,3],[55,30,.82,-5],[48,30,.82,-3],[61,25,.92,6],[60,28,.89,0]],
    party:[[45,38,.85,-9],[60,21,.86,0],[60,22,.87,0],[60,26,.8,0],[54,22,.87,4],[58,16,.65,0],[60,18,.78,0],[60,14,.74,0],[56,29,.93,-5],[47,30,.94,-6],[61,24,1,8],[60,27,.94,0]],
    beanie:[[48,39,.78,-9],[60,24,.96,0],[60,24,.94,0],[60,28,.83,0],[54,25,.91,5],[58,16,.67,0],[60,20,.7,0],[60,18,.86,2],[56,31,.95,-5],[48,31,.92,-3],[61,26,1,5],[60,29,.98,0]]
  };
  const chains=[[55,72,26],[60,74,32],[60,70,32],[60,72,34],[57,77,20],[57,75,26],[60,72,25],[60,78,30],[57,75,28],[60,76,36],[60,76,34],[60,74,38]];
  const skip={0:["shades"],7:["chain","bow"],11:["shades"]};     // Riff has shades already, Cassie's would vanish on the tape, and Bass's arms hide a chain or bow tie
  const fits=(i,k)=>!!slots[k]&&!(slots[k]==="head"&&!heads[k][i])&&!(skip[i]||[]).includes(k);
  // What a character really wears: known, suits it, and only one a slot
  function wearing(i,look){
    const on={};
    String(look||"").split(" ").forEach(k=>{ if(fits(i,k)) on[slots[k]]=k; });
    return on;
  }
  const hats={
    tophat:path("M-15 0L-17-30Q0-35 17-30L15 0Z","#3b3054")+path("M-11-26L-10-15","none",3,"#8673aa")+path("M-16-10Q0-6 16-10L15-2H-15Z",red,2)+path("M-25-4Q0 1 25-4Q28 3 21 4Q0 8-21 4Q-28 3-25-4Z","#3b3054"),
    party:path("M-17 2L1-25 17 2Q0 8-17 2Z","#ff70b8")+path("M-11-6L9-12M-14 1L14-3","none",3.5,"#ffe16b")+path("M-17 2L1-25 17 2Q0 8-17 2Z")+dot(1,-26,4.5,"#6fe3ff",2.5),
    beanie:path("M-24-1Q-25-24 0-24Q25-24 24-1Z","#38b6a5")+path("M-10-22Q-14-12-12-4M10-22Q14-12 12-4M0-24V-4","none",2,"#1f7d74")+box(-27,-6,54,11,5,"#ffe8b8")+dot(0,-25,5,"#ffe8b8",2.5)
  };
  const heart=path("M0 10C-13 2-13-9-6-9Q-1-9 0-4Q1-9 6-9C13-9 13 2 0 10Z","#ff4f8b",2.8)+path("M-7-4q1-2 3-2","none",2,white);
  const lens=path("M-11-7H11Q12 9 0 9T-11-7Z",ink)+path("M-5 2l5-5","none",2,white);
  const starLens=path("M0-11L3.3-4 11-3 5.4 2.4 6.8 10 0 6.4-6.8 10-5.4 2.4-11-3-3.3-4Z",gold,2.6)+path("M-4-2l3-3","none",2,white);
  const eyeGap=i=>i===11?17:12;
  function eyewear(i,k){
    const gap=eyeGap(i);
    return [-1,1].map(d=>`<g transform="translate(${d*gap} 0)">${k==="hearts"?heart:k==="stars"?starLens:lens}</g>`).join("")+
      (k!=="shades"?path(`M${3-gap} -4H${gap-3}`,"none",3):path(`M${-gap-13} -7H${gap+13}`,"none",4));
  }
  function neckwear(i,k){
    const [x,y,w]=chains[i];
    const wrap=(art,width,offset)=>`<g transform="translate(${x} ${y+offset}) scale(${width} 1) translate(-60 -81)">${art}</g>`;
    if(k==="bow") return wrap(path("M60 81L44 73V90L60 84L76 90V73Z",gold)+dot(60,82,4,gold,2),Math.min(1,w/24),8);
    if(k==="scarf") return wrap(path("M36 76Q60 85 84 76L82 85L73 87L84 100L72 103L62 88Q48 89 38 85Z",red),w/30,6);
    const d=`M${x-w} ${y}Q${x} ${y+24} ${x+w} ${y}`;
    return path(d,"none",8)+path(d,"none",4,gold)+dot(x,y+16,8,gold,2.5)+path(`M${x-1.5} ${y+18.5}V${y+11.5}L${x+4} ${y+13.5}`,"none",2)+dot(x-3,y+18.5,2,ink,0);
  }
  function expression(i,mood,face){
    const joy=mood==="happy"||mood==="win", sad=mood==="sad";
    const x=i===8||i===4?57:60, y=[58,53,45,56,54,49,52,57,56,50,46,56][i];
    const pair=fn=>[-1,1].map(k=>`<g transform="translate(${k*eyeGap(i)} 0)">${fn(k)}</g>`).join("");
    function eye(k){
      if(i===0 || face) return "";
      if(i===10 && !sad) return path("M0-11L3-4 11-3 5 2 7 10 0 6-7 10-5 2-11-3-3-4Z",gold,2.3);
      if(joy || (!sad && (i===5 || (i===1 && k===1)))) return path("M-6 2Q0-9 6 2","none",3.8);
      if(!sad && (i===4 || i===7)){
        return path("M-8-2H8C8 10-8 10-8-2Z",white,2.4)+dot(i===4?-2:2,1,3.5,ink,0)+path("M-8-2H8");
      }
      if(sad) return dot(0,0,i===2||i===9?5.5:7.5,white,2)+dot(-1,3,i===2||i===9?2.6:3.6,ink,0)+dot(.3,1.8,1.2,white,0)+
        (i===2||i===9?"":path(k<0?"M-9-1L8-7V-10H-9Z":"M9-1L-8-7V-10H9Z",ink,0));     // heavy lids, looking down
      const r=i===3?(k<0?10:7):i===2||i===9?5:7;
      const pupil=i===3?k*2:i===11?-3:i===8?2:1;
      return dot(0,0,r,white,2)+dot(pupil,0,i===3?2.8:4,ink,0)+dot(pupil+1,-1,1.3,white,0);
    }
    const glasses=face?eyewear(i,face):i===0?path("M-25-6H25L22 4Q13 14 5 5L2-2H-2L-5 5Q-14 14-22 4Z",ink)+path("M-17 2l5-5M10 2l5-5","none",2,white):
      i===2||i===9?pair(()=>i===2?dot(0,0,10,"#effeff"):box(-10,-8,20,16,3,"#e7faff"))+path("M-2 0H2"):"";
    const brows=sad?path("M-22-8L-7-16M7-16L22-8","none",4):
      i===2?path("M-20-12Q-16-18-7-14"):
      i===6?path("M-17-4l-5-4m7 2-3-6M17-4l5-4m-7 2 3-6"):
      i===9?path("M-21-12L-5-11M5-11L21-12","none",5):
      i===7?path("M-19-9l13 3m12 0 13-3"):"";
    const smile=path("M-8 12Q0 20 8 12");
    const grin=path("M-14 9Q0 12 14 9C12 24-12 24-14 9Z",white,2.5);
    const sing=path("M-11 9H11Q10 21 0 21Q-10 21-11 9Z",ink,2)+path("M-6 18Q0 12 6 18Q0 22-6 18Z","#ff838d",0);
    const mouths=[
      path("M-9 13Q3 18 12 9M10 9l4 1"), sing, path("M-6 14Q0 18 6 13"),
      path("M-11 10L12 7Q12 21 0 21Q-8 21-11 10Z",ink)+path("M0 14L10 12Q16 24 7 24Q2 24 0 14Z","#ff6685",2),
      path("M-7 10Q-3 16 9 10"),grin,smile,path("M-8 13L6 12"),grin,smile,sing,
      path("M-10 11Q3 12 12 7Q6 22-10 11Z",white,2)
    ];
    const tears=sad?[-1,1].map(k=>path("M"+k*(i===11?24:20)+" 6q-5 8 0 10 5-2 0-10Z","#6fd3ff",1.8)).join(""):"";
    const mouth=sad?path(i===10?"M-9 24Q0 14 9 24":"M-10 20Q0 8 10 20","none",4,i===11?white:ink):
      joy && ![3,5,8].includes(i)?(i===2||i===9?grin:sing):mouths[i];
    const accent=i===8&&sad?path("M0 7C-9 2-17 8-23 23Q-10 21 0 13Q10 21 23 23C17 8 9 2 0 7Z","#71331f",2):i===8?path("M0 9C-10 1-14 18-24 7Q-20 23 0 14Q20 23 24 7C14 18 10 1 0 9Z","#71331f",2):
      i===11?pair(()=>dot(-3,12,1.5,ink,0)+dot(2,10,1.3,ink,0)+dot(4,14,1.4,ink,0)):
      i===6?pair(k=>path("M"+(k*5-3)+" 10h6","none",4,"#ff696e")):"";
    return `<g transform="translate(${x} ${y})">${glasses}<g class="eyes">${pair(eye)}</g>${brows+mouth+accent+tears}</g>`;
  }
  function crown(i){
    // Align the brim with each instrument, inside the character's victory tilt.
    const [x,y]=[[54,40],[60,16],[60,22],[60,26],[54,23],[58,23],[60,19],[59,11],[55,30],[59,32],[60,17],[60,29]][i];
    return `<g class="crown" transform="translate(${x} ${y})">`+
      path("M-21 0L-26-23 -12-13 0-30 12-13 26-23 21 0Z",gold)+
      box(-22,-6,44,8,3,"#ffdf65")+dot(0,-12,4,red,2)+dot(-15,-10,2.5,red,1)+dot(15,-10,2.5,red,1)+"</g>";
  }
  // Left and right hand height, body lean, left and right shoe angles.
  const poses=[
    [37,83,-4,-9,6],[40,66,5,0,-14],[78,51,0,0,0],[30,29,0,22,-22],
    [83,71,-9,-6,4],[47,46,4,0,-8],[66,86,-5,4,-3],[74,74,3,0,0],
    [28,84,0,0,8],[75,44,3,-5,0],[29,88,8,-16,-8],[76,49,-5,0,10]
  ];
  function glove(x,y){
    return dot(x,y,8,white)+dot(x+5,y-4,4,white,2);
  }
  function draw(i,mood,outfit){
    const win=mood==="win", happy=mood==="happy", sad=mood==="sad", idle=!mood;
    const pose=poses[i], jump=idle&&i===3, folded=idle&&i===7;
    const arms=folded?"":[0,1].map(k=>{
      const y=win?18+(i*7+k*13)%23:happy&&k===1?21+i*2:sad?79+(i*3+k*5)%15:pose[k];
      const tip=i===8&&!k&&!sad, horns=i===0&&!k&&!sad;
      const x=tip?26:11;
      const fingers=horns?path("M5 36L3 21Q5 17 8 21L11 31 15 19Q19 17 19 21L18 37Z",white,2.6):
        i===10&&!k&&!sad?box(7,y-20,7,21,3,white):"";
      const arm=path("M36 64Q"+(tip?"1 61":"10 67")+" "+x+" "+y,"none",5);
      return `<g transform="${k?"translate(120 0) scale(-1 1)":""}">${arm+fingers+glove(x,y)}</g>`;
    }).join("");
    const crossed=folded?path("M22 71Q32 98 77 83M98 71Q94 93 45 80","none",8)+glove(78,82)+glove(42,80):"";
    const shoes=[0,1].map(k=>{
      const x=k?83:39, y=jump?100:107;
      return path("M"+(k?72:48)+" 88L"+x+" "+y,"none",6)+
        `<g transform="translate(${x} ${y}) rotate(${pose[k+3]})"><g class="${k?"toe":""}">${box(-12,-5,24,11,6,ink)+path("M-8 3h16","none",2,white)}</g></g>`;
    }).join("");
    const on=wearing(i,outfit), hat=on.head&&!win?heads[on.head][i]:null;     // the winner's crown goes where the hat was
    const body=(on.neck?bodies[i].replace(bow,""):bodies[i])+
      (hat||win?"":defaults[i]||"")+expression(i,mood,on.face)+(on.neck?neckwear(i,on.neck):"")+
      (hat?`<g transform="translate(${hat[0]} ${hat[1]}) rotate(${hat[3]}) scale(${hat[2]})">${hats[on.head]}</g>`:"")+crossed+(win?crown(i):"");
    const tilt=win?(i%2?1:-1)*(5+i):sad?4+i:pose[2];
    const top=hat?(sad?23:18):sad?11:6;
    const size=win?"-8 -32 136 156":`-6 -${top} 132 ${124+top}`;
    return `<svg class="band ${mood||""}" viewBox="${size}" role="img" aria-label="${names[i]}" style="--phase:${-i*0.73}s;--beat:${1.8+i%4*.23}s" stroke="${ink}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"><ellipse cx="60" cy="114" rx="${jump?31:43}" ry="5" stroke="none" fill="#26143030"/><g transform="translate(0 ${jump?-5:0})">${shoes}<g transform="rotate(${tilt} 60 65)"><g class="sway">${arms+body}</g></g></g>${win?star(15,13)+star(105,92):""}</svg>`;
  }
  return {names,colors,draw,slots,fits};
})();
