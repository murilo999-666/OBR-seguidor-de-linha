// Visualizador 3D do robô montado (GLB gerado pelo CAD), com a montagem passo a passo.
// O JSON de peças diz, para cada peça, os nós do GLB, o passo da montagem e o vetor
// da vista explodida. Se o WebGL ou o módulo falhar, a imagem estática continua na tela.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const convertidas = new WeakSet();
function linearizarCores(geo) {
  const cor = geo.getAttribute("color");
  if (!cor || convertidas.has(geo)) return;
  convertidas.add(geo);
  const n = cor.count, k = cor.itemSize, dados = new Float32Array(n * k);
  const lin = (v) => (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4));
  for (let i = 0; i < n; i++) {
    dados[i * k] = lin(cor.getX(i));
    dados[i * k + 1] = lin(cor.getY(i));
    dados[i * k + 2] = lin(cor.getZ(i));
    if (k === 4) dados[i * k + 3] = cor.getW(i);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(dados, k));
}

export async function iniciarRobo(raiz, op) {
  const palco = raiz.querySelector(".palco");
  const info = raiz.querySelector("[data-info]");
  const slPasso = raiz.querySelector("[data-acao=passo]");
  const slExpl = raiz.querySelector("[data-acao=explodir]");
  const btGiro = raiz.querySelector("[data-acao=girar]");

  const [gltf, man] = await Promise.all([
    new GLTFLoader().loadAsync(op.glb),
    fetch(op.pecas).then((r) => r.json()),
  ]);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  palco.replaceChildren(renderer.domElement);

  const cena = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 2, 1, 10000);
  const controles = new OrbitControls(camera, renderer.domElement);
  controles.enableDamping = true;
  controles.autoRotate = true;
  controles.autoRotateSpeed = 1.1;
  cena.add(new THREE.HemisphereLight(0xffffff, 0x8a8a80, 1.0));
  const sol = new THREE.DirectionalLight(0xffffff, 1.5);
  sol.position.set(300, 500, 400);
  const sol2 = new THREE.DirectionalLight(0xffffff, 0.55);
  sol2.position.set(-300, 200, -300);
  cena.add(sol, sol2);

  // o CAD usa Z para cima; o three.js, Y
  const modelo = gltf.scene;
  const grupo = new THREE.Group();
  grupo.rotation.x = -Math.PI / 2;
  grupo.add(modelo);
  cena.add(grupo);

  // o GLB não traz normais: sem flatShading a peça sai preta
  const cinza = new THREE.MeshStandardMaterial({ color: 0xc8c8c3, roughness: 0.75, metalness: 0, flatShading: true,
                                                 transparent: true, opacity: 0.45, depthWrite: false });
  const porNome = new Map();
  modelo.traverse((o) => {
    if (o.name) porNome.set(o.name, o);
    if (o.isMesh) {
      // o CAD grava a cor de cada vértice (COLOR_0) em sRGB (#2a78d6), mas o glTF trata
      // COLOR_0 como linear: sem converter, tudo sai clareado
      linearizarCores(o.geometry);
      // sem material no glTF vem o padrão (metal): PLA e placas são foscos
      o.material.metalness = 0;
      o.material.roughness = 0.6;
      o.userData.mat = o.material;
    }
  });
  const itens = man.itens.map((it) => {
    const objs = (it.nos || []).map((n) => porNome.get(n)).filter(Boolean);
    objs.forEach((o) => { o.userData.base = o.position.clone(); });
    return { ...it, objs };
  });
  const etapas = Object.keys(man.etapas).map(Number).sort((a, b) => a - b);
  slPasso.max = String(etapas.length);

  let passo = 0, expl = 0;
  function aplicar() {
    for (const it of itens) {
      const visivel = passo === 0 || it.etapa <= passo;
      const nova = passo === 0 || it.etapa === passo;
      const e = it.explode || [0, 0, 0];
      for (const o of it.objs) {
        o.visible = visivel;
        o.position.set(o.userData.base.x + e[0] * expl, o.userData.base.y + e[1] * expl, o.userData.base.z + e[2] * expl);
        o.traverse((m) => { if (m.isMesh) m.material = nova ? m.userData.mat : cinza; });
      }
    }
    info.textContent = passo === 0
      ? `${man.robo} · robô completo (use "Passo" para montar)`
      : `Passo ${passo} de ${etapas.length}: ${man.etapas[String(passo)]}`;
  }

  // enquadra o robô inteiro uma vez; os passos não mexem na câmera
  const caixa = new THREE.Box3().setFromObject(grupo);
  const centro = caixa.getCenter(new THREE.Vector3());
  const tam = caixa.getSize(new THREE.Vector3()).length();
  controles.target.copy(centro);
  function enquadrar() {
    const vfov = camera.fov * Math.PI / 180;
    const hfov = 2 * Math.atan(Math.tan(vfov / 2) * camera.aspect);
    const dist = (tam / 2) / Math.tan(Math.min(vfov, hfov) / 2) * 0.85;
    const dir = new THREE.Vector3(0.9, 0.75, -1.1).normalize();   // -Z do three.js = frente do robô (+Y do CAD)
    camera.position.copy(centro).addScaledVector(dir, dist);
    camera.near = dist / 50; camera.far = dist * 20;
    camera.updateProjectionMatrix();
    controles.update();
  }
  let larguraAnterior = 0;
  function redimensionar() {
    const w = palco.clientWidth, h = palco.clientHeight || 480;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (Math.abs(w - larguraAnterior) > 40) enquadrar();   // só quando a largura muda de verdade
    larguraAnterior = w;
  }
  new ResizeObserver(redimensionar).observe(palco);

  slPasso.addEventListener("input", () => { passo = +slPasso.value; aplicar(); });
  slExpl.addEventListener("input", () => { expl = +slExpl.value; aplicar(); });
  btGiro.addEventListener("click", () => {
    controles.autoRotate = !controles.autoRotate;
    btGiro.classList.toggle("ativo", controles.autoRotate);
  });
  renderer.domElement.addEventListener("pointerdown", () => {
    controles.autoRotate = false;
    btGiro.classList.remove("ativo");
  });

  redimensionar();
  aplicar();
  (function laco() {
    requestAnimationFrame(laco);
    controles.update();
    renderer.render(cena, camera);
  })();
}
