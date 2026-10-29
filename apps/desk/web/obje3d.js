/* DESK 2.0 OBJECT · real 3D (owner 19 Oct: "its geometry is broken, it could be designed better").
   Vercel's one object on stage + a Valorant character: a clean long octahedral stone (metal, polished),
   a thin bone edge line, a red rim light from behind, a red marker in orbit, a thin wire from the top. */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
window.obje3d = function(canvas, ayar = {}){
  const r = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true});
  r.setPixelRatio(Math.min(2, devicePixelRatio||1));
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  const sahne = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r); sahne.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  const kam = new THREE.PerspectiveCamera(30, 1, .1, 100); kam.position.set(0, .35, ayar.uzak || 8); kam.lookAt(0, -.1, 0);
  const grup = new THREE.Group(); sahne.add(grup);
  // stone: long octahedron, flat faces (the sharp Valorant line)
  const geo = new THREE.OctahedronGeometry(1, 0); geo.scale(.86, 1.32, .86);
  const tas = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({color:0x2B3B4A, metalness:.78, roughness:.26, clearcoat:1, clearcoatRoughness:.1, flatShading:true, envMapIntensity:1.6}));
  tas.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo), new THREE.LineBasicMaterial({color:0xECE8E1, transparent:true, opacity:.32})));
  grup.add(tas);
  // orbit + red marker
  const yorunge = new THREE.Group(); yorunge.rotation.z = .3; yorunge.rotation.x = .12;
  if(ayar.halka !== false){
    const h = new THREE.Mesh(new THREE.TorusGeometry(1.6, .006, 6, 220), new THREE.MeshBasicMaterial({color:0xECE8E1, transparent:true, opacity:.32}));
    h.rotation.x = Math.PI/2; yorunge.add(h);
    const isaret = new THREE.Mesh(new THREE.BoxGeometry(.1,.1,.1), new THREE.MeshBasicMaterial({color:0xFF4655}));
    isaret.position.set(1.6, 0, 0); yorunge.add(isaret);
    grup.add(yorunge);
  }
  // wire (the hanging object of Vercel): up from the top of the stone
  if(ayar.ip !== false){
    const ip = new THREE.Mesh(new THREE.CylinderGeometry(.007, .007, 8, 6), new THREE.MeshBasicMaterial({color:0x7E8A8F}));
    ip.position.y = 1.32 + 4; grup.add(ip);
  }
  // ground glow
  const zc = document.createElement('canvas'); zc.width = zc.height = 128;
  const zg = zc.getContext('2d'), gr = zg.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,70,85,.42)'); gr.addColorStop(.5,'rgba(255,70,85,.1)'); gr.addColorStop(1,'rgba(255,70,85,0)');
  zg.fillStyle = gr; zg.fillRect(0,0,128,128);
  const zemin = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 4.4), new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(zc), transparent:true, depthWrite:false, blending:THREE.AdditiveBlending}));
  zemin.rotation.x = -Math.PI/2; zemin.position.y = -2.15; if(ayar.zemin !== false) sahne.add(zemin);
  // lights: top-left key (bone), red rim from behind, a weak red fill from below
  const anahtar = new THREE.DirectionalLight(0xFFF6EC, 2.4); anahtar.position.set(-3, 4.5, 4); sahne.add(anahtar);
  const kenar = new THREE.PointLight(0xFF4655, 34, 14, 2); kenar.position.set(2.8, .2, -2.6); sahne.add(kenar);
  const dolgu = new THREE.PointLight(0xFF4655, 5, 10, 2); dolgu.position.set(-3.2, -3.2, 2.6); sahne.add(dolgu);
  let fx = 0, fy = 0;
  canvas.addEventListener('pointermove', e => { const b = canvas.getBoundingClientRect(); fx = (e.clientX-b.left)/b.width-.5; fy = (e.clientY-b.top)/b.height-.5; });
  const azalt = matchMedia('(prefers-reduced-motion: reduce)').matches, hiz = ayar.hiz || 1, t0 = performance.now();
  function boyut(){ const w = canvas.clientWidth||canvas.width, h = canvas.clientHeight||canvas.height; if(canvas.width !== Math.round(w*r.getPixelRatio())){ r.setSize(w, h, false); kam.aspect = w/h; kam.updateProjectionMatrix(); } }
  function kare(){
    if(!canvas.isConnected){ r.dispose(); r.forceContextLoss(); pm.dispose(); return; } // memory is released when the page changes
    boyut();
    const t = azalt ? 1.2 : (performance.now()-t0)/1000;
    tas.rotation.y = t*.32*hiz + fx*.9; tas.rotation.x = fy*.25;
    yorunge.rotation.y = -t*.55*hiz;
    grup.position.y = azalt ? 0 : Math.sin(t*.8)*.06;
    grup.rotation.z = azalt ? 0 : Math.sin(t*.6)*.015;
    r.render(sahne, kam); requestAnimationFrame(kare);
  }
  requestAnimationFrame(kare);
};
dispatchEvent(new Event('obje3d-hazir'));
