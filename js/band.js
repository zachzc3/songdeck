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
  const hat=path("M31 33L39 13Q42 9 53 13L76 8Q83 6 86 30Z",ink)+path("M38 22L84 17 86 25 36 30Z",red)+path("M22 33Q53 24 94 24L96 30 24 39Z",ink);
  const bow=path("M60 88L46 81Q41 91 46 98L60 92 75 98Q79 90 75 81Z",red)+dot(60,90,5,gold,2);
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
    path("M18 44L25 32Q55 8 76 32L81 74Q95 79 91 53L80 46 108 38Q118 98 82 100Q38 104 35 67L35 39Z",gold)+path("M80 45L110 36","none",6)+path("M89 83Q103 77 101 58","none",4,white)+dot(44,78,4,white,2)+dot(54,87,4,white,2)+hat,
    // Brass – trumpet with three pistons
    box(18,50,76,39,15,"#e69b23")+box(12,44,84,12,6,gold)+path("M71 40Q89 40 100 24V84Q87 68 71 68Z",gold)+box(97,21,10,66,5,"#ffe887")+
      path("M42 40V22M58 40V22M74 40V22","none",7)+box(35,17,14,6,2,white)+box(51,17,14,6,2,white)+box(67,17,14,6,2,white)+box(29,33,56,49,13,"#ffd659")+star(94,12),
    // Viola – scroll, carved waist and necktie
    path("M55 42V11H65V42Z","#83465e")+dot(60,11,8,"#d37a40")+path("M47 17h26M47 25h26","none",5)+
      path("M60 34C23 17 16 51 36 61C8 89 42 106 60 97C78 106 112 89 84 61C104 51 97 17 60 34Z","#eb8955")+
      path("M37 42q-6 4-3 9M84 73q10 11-2 16","none",4,"#ffd4a0")+bow,
    // Bass – padded headphones, backwards cap
    dot(60,58,36,"#8786fb")+path("M20 62Q18 10 60 10Q102 10 100 62","none",9)+
      box(13,48,18,36,8,"#57eede")+box(89,48,18,36,8,"#57eede")+
      path("M25 37Q25 5 61 7Q84 7 92 33L108 39Q113 45 94 45L26 40Z","#4d64dd")+path("M47 39Q48 19 70 28L75 41Z","#83ffdc")+dot(59,7,4,red,2),
    // Buck – banjo, cowboy hat
    neck+dot(57,64,37,"#b86a36")+dot(57,64,31,"#ffde98",2)+
      path("M20 22Q39 40 43 15Q43 6 56 13Q68 4 75 14L79 26 93 21Q91 44 56 42Q19 42 20 22Z","#b56931")+
      path("M40 27Q58 32 78 26","none",5,"#ffbe37")+star(58,29)+box(46,84,22,5,2,ink),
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
  function expression(i,mood){
    const happy=mood==="happy"||mood==="win", sad=mood==="sad";
    const x=i===8?57:i===4?57:60, y=[58,53,45,56,54,49,52,57,58,49,46,56][i];
    const eye=happy?path("M-7 1Q0-11 7 1","none",4):dot(0,0,7,white,2.5)+dot(1,1,4,ink,0)+dot(2,-1,1.5,white,0);
    const shades=i===0&&!happy&&!sad;
    const eyes=shades?path("M-25-6H25L22 4Q13 14 5 5L2-2H-2L-5 5Q-14 14-22 4Z",ink)+path("M-17 2l5-5M10 2l5-5","none",2,white):
      [-1,1].map(k=>`<g transform="translate(${k*(i===11?17:12)} 0)">${eye}</g>`).join("");
    const mouth=sad?path("M-8 17Q0 7 8 17","none",4)+path("M-18-8L-8-13M8-13L18-8") :
      path(happy?"M-12 7Q0 10 12 7Q10 22 0 22Q-10 22-12 7Z":"M-9 10H9Q7 20 0 20Q-7 20-9 10Z",ink,2)+path("M-5 17Q0 13 5 17Q0 21-5 17Z","#ff838d",0);
    return `<g transform="translate(${x} ${y})">${eyes+mouth}</g>`;
  }
  function crown(i){
    // Align the brim with each instrument, inside the character's victory tilt.
    const [x,y]=[[54,40],[60,16],[60,22],[60,26],[58,14],[58,23],[60,19],[59,11],[57,17],[59,32],[60,17],[60,29]][i];
    return `<g class="crown" transform="translate(${x} ${y})">`+
      path("M-21 0L-26-23 -12-13 0-30 12-13 26-23 21 0Z",gold)+
      box(-22,-6,44,8,3,"#ffdf65")+dot(0,-12,4,red,2)+dot(-15,-10,2.5,red,1)+dot(15,-10,2.5,red,1)+"</g>";
  }
  function draw(i,mood){
    const win=mood==="win", happy=mood==="happy", sad=mood==="sad";
    const arms=[0,1].map(k=>{
      const up=win||(happy&&k===1), y=up?31:sad?88:72;
      return `<g transform="${k?"translate(120 0) scale(-1 1)":""}">${path("M34 65Q10 69 10 "+y,"none",5)+dot(10,y,8,white)+dot(16,y-4,4,white,2)}</g>`;
    }).join("");
    const shoes=path("M48 88L44 107M72 89L78 107","none",6)+box(27,102,24,11,6,ink)+box(71,102,24,11,6,ink)+path("M31 110h16M75 110h16","none",2,white);
    return `<svg class="band ${mood||""}" viewBox="${win?"0 -24 120 144":"0 0 120 120"}" role="img" aria-label="${names[i]}" stroke="${ink}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"><ellipse cx="60" cy="113" rx="43" ry="5" stroke="none" fill="#26143030"/><g transform="rotate(${win?-8:sad?6:0} 60 65)">${shoes+arms+bodies[i]+expression(i,mood)+(win?crown(i):"")}</g>${win?star(15,13)+star(105,92):""}</svg>`;
  }
  return {names,colors,draw};
})();
