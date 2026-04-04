// ============================================================
//  Space Shooter — game.js
// ============================================================

const canvas  = document.getElementById('canvas');
const ctx     = canvas.getContext('2d');
const overlay = document.getElementById('overlay');
const startBtn = document.getElementById('startBtn');
const scoreEl  = document.getElementById('scoreDisplay');
const levelEl  = document.getElementById('levelDisplay');
const livesEl  = document.getElementById('livesDisplay');
const finalScoreEl = document.getElementById('finalScore');

const W = 480, H = 640;
canvas.width  = W;
canvas.height = H;
document.getElementById('gameContainer').style.width = W + 'px';

// ─── Responsive scaling ───────────────────────────────────────
function scaleGame() {
  const container = document.getElementById('gameContainer');
  const scaleX = window.innerWidth  / W;
  const scaleY = window.innerHeight / (H + 160); // 160px for touch controls
  const scale  = Math.min(scaleX, scaleY, 1);
  container.style.transform = `scale(${scale})`;
  // center vertically
  const offsetY = Math.max(0, (window.innerHeight - (H + 160) * scale) / 2);
  container.style.marginTop = offsetY + 'px';
}
scaleGame();
window.addEventListener('resize', scaleGame);

// ─── Audio ───────────────────────────────────────────────────
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

function playTone(freq, type, duration, vol = 0.3) {
  const osc  = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.connect(gain);
  gain.connect(audioCtx.destination);
  osc.type = type;
  osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
  osc.frequency.exponentialRampToValueAtTime(freq * 0.5, audioCtx.currentTime + duration);
  gain.gain.setValueAtTime(vol, audioCtx.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
  osc.start();
  osc.stop(audioCtx.currentTime + duration);
}

const sfx = {
  shoot:    () => playTone(800, 'square', 0.08, 0.2),
  charge:   () => playTone(300, 'sawtooth', 0.5, 0.3),
  hit:      () => playTone(200, 'sawtooth', 0.15, 0.25),
  explode:  () => playTone(80,  'sawtooth', 0.4, 0.4),
  levelUp:  () => { playTone(523, 'sine', 0.2, 0.3); setTimeout(() => playTone(659, 'sine', 0.2, 0.3), 150); setTimeout(() => playTone(784, 'sine', 0.3, 0.5), 300); },
  playerHit:() => playTone(150, 'square', 0.3, 0.5),
  gameover: () => {
    playTone(200, 'sawtooth', 0.3, 0.5);
    setTimeout(() => playTone(150, 'sawtooth', 0.4, 0.5), 200);
    setTimeout(() => playTone(100, 'sawtooth', 2.0, 0.6), 500);
  },
};

// ─── State ───────────────────────────────────────────────────
let state;

function initState() {
  return {
    running: false,
    player: {
      x: W / 2, y: H - 60,
      w: 30, h: 36,
      speed: 5,
      hp: 3,
      invincible: 0,
      chargeTime: 0,
    },
    bullets: [],
    enemyBullets: [],
    enemies: [],
    particles: [],
    shockwaves: [],
    hitFlash: 0,
    stars: Array.from({ length: 80 }, () => ({
      x: Math.random() * W,
      y: Math.random() * H,
      speed: 0.5 + Math.random() * 2,
      size: Math.random() < 0.3 ? 2 : 1,
      brightness: 0.3 + Math.random() * 0.7,
    })),
    score: 0,
    level: 1,
    frameCount: 0,
    spawnTimer: 0,
    spawnInterval: 90,
    shootTimer: 0,
    keys: {},
    gameOver: false,
    gameOverTimer: 0,
  };
}

state = initState();

// ─── Input ───────────────────────────────────────────────────
window.addEventListener('keydown', e => {
  state.keys[e.code] = true;
  if (e.code === 'Space') e.preventDefault();
});
window.addEventListener('keyup', e => { state.keys[e.code] = false; });

// ─── Touch Input ─────────────────────────────────────────────
const stickArea  = document.getElementById('stickArea');
const stickKnob  = document.getElementById('stickKnob');
const shootArea  = document.getElementById('shootArea');
const chargeRing = document.getElementById('chargeRing');

const STICK_MAX = 40; // px, knob max offset
const touch = {
  stickId: null, stickOriginX: 0, stickOriginY: 0, dx: 0, dy: 0,
  shootId: null, shootStart: 0,
};

function getAreaPos(e, el) {
  const rect = el.getBoundingClientRect();
  return { x: e.clientX - rect.left - rect.width / 2,
           y: e.clientY - rect.top  - rect.height / 2 };
}

stickArea.addEventListener('touchstart', e => {
  e.preventDefault();
  const t = e.changedTouches[0];
  touch.stickId = t.identifier;
  const pos = getAreaPos(t, stickArea);
  touch.stickOriginX = pos.x; touch.stickOriginY = pos.y;
  touch.dx = 0; touch.dy = 0;
}, { passive: false });

stickArea.addEventListener('touchmove', e => {
  e.preventDefault();
  for (const t of e.changedTouches) {
    if (t.identifier !== touch.stickId) continue;
    const pos = getAreaPos(t, stickArea);
    const rawX = pos.x - touch.stickOriginX;
    const rawY = pos.y - touch.stickOriginY;
    const dist = Math.sqrt(rawX * rawX + rawY * rawY);
    const clamp = Math.min(dist, STICK_MAX);
    touch.dx = dist > 0 ? (rawX / dist) * clamp / STICK_MAX : 0;
    touch.dy = dist > 0 ? (rawY / dist) * clamp / STICK_MAX : 0;
    // knob visual
    const kx = (rawX / Math.max(dist, 1)) * Math.min(dist, STICK_MAX);
    const ky = (rawY / Math.max(dist, 1)) * Math.min(dist, STICK_MAX);
    stickKnob.style.transform = `translate(calc(-50% + ${kx}px), calc(-50% + ${ky}px))`;
  }
}, { passive: false });

function stickEnd(e) {
  e.preventDefault();
  for (const t of e.changedTouches) {
    if (t.identifier === touch.stickId) {
      touch.stickId = null; touch.dx = 0; touch.dy = 0;
      stickKnob.style.transform = 'translate(-50%, -50%)';
    }
  }
}
stickArea.addEventListener('touchend',    stickEnd, { passive: false });
stickArea.addEventListener('touchcancel', stickEnd, { passive: false });

shootArea.addEventListener('touchstart', e => {
  e.preventDefault();
  if (touch.shootId !== null) return;
  touch.shootId = e.changedTouches[0].identifier;
  touch.shootStart = performance.now();
  state.keys['_touchCharge'] = true;
}, { passive: false });

function shootEnd(e) {
  e.preventDefault();
  for (const t of e.changedTouches) {
    if (t.identifier !== touch.shootId) continue;
    touch.shootId = null;
    state.keys['_touchCharge'] = false;
    chargeRing.style.background = 'transparent';
  }
}
shootArea.addEventListener('touchend',    shootEnd, { passive: false });
shootArea.addEventListener('touchcancel', shootEnd, { passive: false });

startBtn.addEventListener('click', () => {
  audioCtx.resume();
  state = initState();
  state.running = true;
  overlay.style.display = 'none';
  requestAnimationFrame(loop);
});

// ─── Helpers ─────────────────────────────────────────────────
function rand(min, max) { return min + Math.random() * (max - min); }

function collide(a, b) {
  return a.x - a.w/2 < b.x + b.w/2 &&
         a.x + a.w/2 > b.x - b.w/2 &&
         a.y - a.h/2 < b.y + b.h/2 &&
         a.y + a.h/2 > b.y - b.h/2;
}

function spawnParticles(x, y, color, count = 12) {
  for (let i = 0; i < count; i++) {
    const angle = rand(0, Math.PI * 2);
    const speed = rand(1, 5);
    state.particles.push({
      x, y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      life: 1, decay: rand(0.02, 0.06),
      size: rand(2, 5),
      color,
    });
  }
}

function spawnPlayerHitEffect(x, y) {
  // 多色パーティクル大量放出
  const colors = ['#0ff', '#fff', '#08f', '#ff0', '#f8f'];
  for (let i = 0; i < 50; i++) {
    const angle = rand(0, Math.PI * 2);
    const speed = rand(2, 10);
    state.particles.push({
      x, y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      life: 1, decay: rand(0.015, 0.04),
      size: rand(3, 8),
      color: colors[Math.floor(Math.random() * colors.length)],
    });
  }
  // 細かい火花
  for (let i = 0; i < 30; i++) {
    const angle = rand(0, Math.PI * 2);
    const speed = rand(5, 16);
    state.particles.push({
      x, y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      life: 1, decay: rand(0.04, 0.1),
      size: rand(1, 3),
      color: '#fff',
    });
  }
  // 衝撃波リング × 3
  state.shockwaves.push({ x, y, r: 0, maxR: 80,  life: 1, color: '#0ff' });
  state.shockwaves.push({ x, y, r: 0, maxR: 120, life: 1, color: '#fff' });
  state.shockwaves.push({ x, y, r: 0, maxR: 50,  life: 1, color: '#08f' });
  // 画面フラッシュ
  state.hitFlash = 12;
}

// ─── Enemy definitions ───────────────────────────────────────
const ENEMY_TYPES = [
  { // basic
    w: 28, h: 28, hp: 1, score: 100, speed: 1.5, color: '#f44', shootRate: 0,
    draw(x, y, t) {
      ctx.save(); ctx.translate(x, y);
      ctx.fillStyle = '#f44';
      ctx.beginPath();
      ctx.moveTo(0, 14); ctx.lineTo(-14, -10); ctx.lineTo(-6, -6);
      ctx.lineTo(0, -14); ctx.lineTo(6, -6); ctx.lineTo(14, -10);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#ff8';
      ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI*2); ctx.fill();
      ctx.restore();
    },
    move(e) { e.y += e.speed; e.x += Math.sin(e.y * 0.03 + e.phase) * 1.5; },
  },
  { // zigzag
    w: 32, h: 24, hp: 2, score: 200, speed: 2, color: '#f80', shootRate: 0.003,
    draw(x, y, t) {
      ctx.save(); ctx.translate(x, y);
      ctx.fillStyle = '#f80';
      ctx.beginPath();
      ctx.moveTo(0, 12); ctx.lineTo(-16, -4); ctx.lineTo(-8, -12);
      ctx.lineTo(0, -6); ctx.lineTo(8, -12); ctx.lineTo(16, -4);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#ff0';
      ctx.beginPath(); ctx.arc(0, -2, 5, 0, Math.PI*2); ctx.fill();
      ctx.restore();
    },
    move(e) {
      e.y += e.speed * 0.6;
      e.x += e.dir * e.speed * 1.8;
      if (e.x > W - 30 || e.x < 30) e.dir *= -1;
    },
  },
  { // tank
    w: 40, h: 36, hp: 5, score: 400, speed: 0.8, color: '#a0f', shootRate: 0.008,
    draw(x, y, t) {
      ctx.save(); ctx.translate(x, y);
      ctx.fillStyle = '#a0f';
      ctx.beginPath();
      ctx.moveTo(0, 18); ctx.lineTo(-20, 4); ctx.lineTo(-18, -18);
      ctx.lineTo(0, -10); ctx.lineTo(18, -18); ctx.lineTo(20, 4);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#c8f';
      ctx.beginPath(); ctx.arc(0, -2, 8, 0, Math.PI*2); ctx.fill();
      // pulsing core
      ctx.fillStyle = `rgba(255,255,255,${0.5 + Math.sin(t * 0.05) * 0.5})`;
      ctx.beginPath(); ctx.arc(0, -2, 4, 0, Math.PI*2); ctx.fill();
      ctx.restore();
    },
    move(e) { e.y += e.speed; },
  },
];

function spawnEnemy() {
  const lvl   = state.level;
  let pool = [0];
  if (lvl >= 3) pool.push(1);
  if (lvl >= 5) pool.push(2);
  // weight toward harder enemies at higher levels
  const typeIdx = pool[Math.floor(Math.random() * pool.length)];
  const tpl = ENEMY_TYPES[typeIdx];
  state.enemies.push({
    ...tpl,
    x: rand(tpl.w, W - tpl.w),
    y: -tpl.h,
    hp: tpl.hp,
    maxHp: tpl.hp,
    phase: Math.random() * Math.PI * 2,
    dir: Math.random() < 0.5 ? 1 : -1,
    typeIdx,
  });
}

// ─── Drawing helpers ─────────────────────────────────────────
function drawPlayer(p, t) {
  if (p.invincible > 0 && Math.floor(t / 4) % 2 === 0) return;
  ctx.save();
  ctx.translate(p.x, p.y);

  // engine glow
  const grd = ctx.createRadialGradient(0, 20, 2, 0, 20, 16);
  grd.addColorStop(0, 'rgba(0,200,255,0.9)');
  grd.addColorStop(1, 'rgba(0,0,255,0)');
  ctx.fillStyle = grd;
  ctx.beginPath(); ctx.ellipse(0, 22, 10, 14, 0, 0, Math.PI*2); ctx.fill();

  // thruster flame
  ctx.fillStyle = `rgba(0,${150 + Math.sin(t*0.3)*50},255,0.7)`;
  ctx.beginPath();
  ctx.moveTo(-8, 18); ctx.lineTo(0, 28 + Math.sin(t*0.5)*4); ctx.lineTo(8, 18);
  ctx.closePath(); ctx.fill();

  // ship body
  ctx.fillStyle = '#0af';
  ctx.beginPath();
  ctx.moveTo(0, -18);
  ctx.lineTo(-14, 10); ctx.lineTo(-6, 6);
  ctx.lineTo(0, 18);
  ctx.lineTo(6, 6); ctx.lineTo(14, 10);
  ctx.closePath(); ctx.fill();

  // cockpit
  ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.ellipse(0, -4, 5, 7, 0, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = 'rgba(100,200,255,0.8)';
  ctx.beginPath(); ctx.ellipse(0, -4, 3, 5, 0, 0, Math.PI*2); ctx.fill();

  // charge indicator
  if (p.chargeTime > 0) {
    const r = (p.chargeTime / 60) * 20;
    ctx.strokeStyle = `rgba(255,255,0,${p.chargeTime / 60})`;
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI*2); ctx.stroke();
  }

  ctx.restore();
}

function drawBullet(b) {
  ctx.save();
  if (b.charged) {
    ctx.fillStyle = '#ff0';
    ctx.shadowBlur = 12; ctx.shadowColor = '#ff0';
    ctx.beginPath(); ctx.arc(b.x, b.y, 7, 0, Math.PI*2); ctx.fill();
  } else {
    ctx.fillStyle = '#0ff';
    ctx.shadowBlur = 8; ctx.shadowColor = '#0ff';
    ctx.fillRect(b.x - 2, b.y - 7, 4, 14);
  }
  ctx.restore();
}

function drawEnemyBullet(b) {
  ctx.save();
  ctx.fillStyle = '#f44';
  ctx.shadowBlur = 8; ctx.shadowColor = '#f44';
  ctx.beginPath(); ctx.arc(b.x, b.y, 4, 0, Math.PI*2); ctx.fill();
  ctx.restore();
}

function drawHpBar(e) {
  if (e.maxHp <= 1) return;
  const bw = e.w + 4, bh = 4;
  const bx = e.x - bw/2, by = e.y + e.h/2 + 4;
  ctx.fillStyle = '#400';
  ctx.fillRect(bx, by, bw, bh);
  ctx.fillStyle = '#f44';
  ctx.fillRect(bx, by, bw * (e.hp / e.maxHp), bh);
}

// ─── Update ──────────────────────────────────────────────────
function update() {
  const s = state;
  const p = s.player;
  const t = s.frameCount;
  s.frameCount++;
  s.spawnTimer++;
  s.shootTimer++;

  // stars
  for (const star of s.stars) {
    star.y += star.speed;
    if (star.y > H) { star.y = 0; star.x = Math.random() * W; }
  }

  // level progression (every 30 seconds = 1800 frames at 60fps)
  const newLevel = 1 + Math.floor(s.frameCount / 1800);
  if (newLevel > s.level) {
    s.level = newLevel;
    s.spawnInterval = Math.max(50, 90 - (s.level - 1) * 6);
    sfx.levelUp();
  }

  // spawn enemies
  if (s.spawnTimer >= s.spawnInterval) {
    s.spawnTimer = 0;
    spawnEnemy();
    if (s.level >= 6) spawnEnemy(); // dual spawn
  }

  // player movement (keyboard + touch stick)
  if (s.keys['ArrowLeft']  || s.keys['KeyA']) p.x -= p.speed;
  if (s.keys['ArrowRight'] || s.keys['KeyD']) p.x += p.speed;
  if (s.keys['ArrowUp']    || s.keys['KeyW']) p.y -= p.speed;
  if (s.keys['ArrowDown']  || s.keys['KeyS']) p.y += p.speed;
  p.x += touch.dx * p.speed;
  p.y += touch.dy * p.speed;
  p.x = Math.max(p.w/2, Math.min(W - p.w/2, p.x));
  p.y = Math.max(p.h/2, Math.min(H - p.h/2, p.y));

  // shooting (keyboard + touch)
  // タッチ射撃ボタン長押し → チャージ、離す → 発射
  const touchCharge = s.keys['_touchCharge'];
  if (s.keys['ShiftLeft'] || s.keys['ShiftRight'] || touchCharge) {
    p.chargeTime = Math.min(p.chargeTime + 1, 60);
    // チャージリングのビジュアル更新
    const pct = p.chargeTime / 60;
    chargeRing.style.background =
      `conic-gradient(rgba(255,220,0,0.7) ${pct*360}deg, transparent 0deg)`;
  } else if (p.chargeTime > 0) {
    const charged = p.chargeTime >= 30;
    s.bullets.push({ x: p.x, y: p.y - 20, speed: charged ? 12 : 10, charged, w: charged ? 14 : 4, h: charged ? 14 : 14 });
    if (charged) sfx.charge(); else sfx.shoot();
    p.chargeTime = 0;
    chargeRing.style.background = 'transparent';
  }
  if ((s.keys['Space'] || s.keys['KeyZ']) && s.shootTimer >= 12) {
    s.shootTimer = 0;
    s.bullets.push({ x: p.x - 8, y: p.y - 14, speed: 10, charged: false, w: 4, h: 14 });
    s.bullets.push({ x: p.x + 8, y: p.y - 14, speed: 10, charged: false, w: 4, h: 14 });
    sfx.shoot();
  }

  // move bullets
  s.bullets = s.bullets.filter(b => {
    b.y -= b.speed;
    return b.y > -20;
  });

  // move enemy bullets
  s.enemyBullets = s.enemyBullets.filter(b => {
    b.x += b.vx; b.y += b.vy;
    return b.y < H + 20 && b.x > -20 && b.x < W + 20;
  });

  // move enemies
  s.enemies = s.enemies.filter(e => {
    ENEMY_TYPES[e.typeIdx].move(e);

    // enemy shooting
    if (e.shootRate > 0 && Math.random() < e.shootRate) {
      const dx = p.x - e.x, dy = p.y - e.y;
      const dist = Math.sqrt(dx*dx + dy*dy);
      s.enemyBullets.push({ x: e.x, y: e.y + e.h/2, vx: (dx/dist)*3, vy: (dy/dist)*3, w: 8, h: 8 });
    }

    // bullet-enemy collision
    s.bullets = s.bullets.filter(b => {
      if (collide(b, e)) {
        e.hp -= b.charged ? 3 : 1;
        spawnParticles(b.x, b.y, '#ff0', 5);
        sfx.hit();
        return false;
      }
      return true;
    });

    if (e.hp <= 0) {
      spawnParticles(e.x, e.y, ENEMY_TYPES[e.typeIdx].color, 20);
      sfx.explode();
      s.score += e.score * s.level;
      return false;
    }

    // player-enemy collision
    if (p.invincible === 0 && collide(p, e)) {
      p.hp--;
      p.invincible = 120;
      sfx.playerHit();
      spawnPlayerHitEffect(p.x, p.y);
    }

    return e.y < H + 50;
  });

  // enemy bullet-player collision
  if (p.invincible === 0) {
    s.enemyBullets = s.enemyBullets.filter(b => {
      if (collide(b, p)) {
        p.hp--;
        p.invincible = 120;
        sfx.playerHit();
        spawnPlayerHitEffect(p.x, p.y);
        return false;
      }
      return true;
    });
  }

  if (p.invincible > 0) p.invincible--;

  // particles
  s.particles = s.particles.filter(pt => {
    pt.x += pt.vx; pt.y += pt.vy;
    pt.vx *= 0.95; pt.vy *= 0.95;
    pt.life -= pt.decay;
    return pt.life > 0;
  });

  // shockwaves
  s.shockwaves = s.shockwaves.filter(sw => {
    sw.r += (sw.maxR - sw.r) * 0.15 + 2;
    sw.life -= 0.05;
    return sw.life > 0;
  });

  // hit flash
  if (s.hitFlash > 0) s.hitFlash--;

  // update UI
  scoreEl.textContent = s.score;
  levelEl.textContent = s.level;
  livesEl.textContent = '♥'.repeat(Math.max(0, p.hp));

  // game over
  if (p.hp <= 0 && !s.gameOver) {
    s.running = false;
    s.gameOver = true;
    s.gameOverTimer = 0;
    sfx.gameover();
  }
}

// ─── Draw ────────────────────────────────────────────────────
function draw() {
  const s = state;
  const t = s.frameCount;

  // background
  ctx.fillStyle = '#000010';
  ctx.fillRect(0, 0, W, H);

  // stars
  for (const star of s.stars) {
    ctx.fillStyle = `rgba(255,255,255,${star.brightness})`;
    ctx.fillRect(star.x, star.y, star.size, star.size);
  }

  // nebula effect
  const ng = ctx.createRadialGradient(W*0.3, H*0.4, 0, W*0.3, H*0.4, 200);
  ng.addColorStop(0, 'rgba(20,0,40,0.15)');
  ng.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = ng;
  ctx.fillRect(0, 0, W, H);

  // bullets
  for (const b of s.bullets) drawBullet(b);
  for (const b of s.enemyBullets) drawEnemyBullet(b);

  // enemies
  for (const e of s.enemies) {
    ENEMY_TYPES[e.typeIdx].draw(e.x, e.y, t);
    drawHpBar(e);
  }

  // player
  drawPlayer(s.player, t);

  // particles
  for (const pt of s.particles) {
    ctx.save();
    ctx.globalAlpha = pt.life;
    ctx.fillStyle = pt.color;
    ctx.shadowBlur = 6; ctx.shadowColor = pt.color;
    ctx.beginPath();
    ctx.arc(pt.x, pt.y, pt.size * pt.life, 0, Math.PI*2);
    ctx.fill();
    ctx.restore();
  }

  // shockwave rings
  for (const sw of s.shockwaves) {
    ctx.save();
    ctx.globalAlpha = sw.life * 0.8;
    ctx.strokeStyle = sw.color;
    ctx.shadowBlur = 20; ctx.shadowColor = sw.color;
    ctx.lineWidth = 3 * sw.life;
    ctx.beginPath(); ctx.arc(sw.x, sw.y, sw.r, 0, Math.PI*2); ctx.stroke();
    ctx.restore();
  }

  // hit flash overlay
  if (s.hitFlash > 0) {
    ctx.save();
    ctx.globalAlpha = (s.hitFlash / 12) * 0.45;
    ctx.fillStyle = '#0ff';
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  // score pop-up effect (brief flash on level up)
  if (t % 300 === 0 && t > 0) {
    ctx.fillStyle = 'rgba(0,255,255,0.08)';
    ctx.fillRect(0, 0, W, H);
  }
}

// ─── Game Over animation loop ─────────────────────────────────
const GAMEOVER_DURATION = 180; // 3 seconds at 60fps

function gameOverLoop() {
  const s = state;
  s.gameOverTimer++;
  const t = s.gameOverTimer;

  // 爆発パーティクルを連続生成
  const px = s.player.x, py = s.player.y;
  if (t < GAMEOVER_DURATION - 30) {
    const burst = t < 60 ? 8 : 4;
    for (let i = 0; i < burst; i++) {
      const angle = rand(0, Math.PI * 2);
      const speed = rand(3, 14);
      const colors = ['#f44', '#f80', '#ff0', '#fff', '#f08'];
      s.particles.push({
        x: px + rand(-20, 20),
        y: py + rand(-20, 20),
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        life: 1, decay: rand(0.01, 0.04),
        size: rand(3, 10),
        color: colors[Math.floor(Math.random() * colors.length)],
      });
    }
    // 衝撃波を間欠的に出す
    if (t % 20 === 0) {
      const r = rand(40, 100);
      s.shockwaves.push({ x: px + rand(-30,30), y: py + rand(-30,30), r: 0, maxR: r, life: 1, color: '#f44' });
    }
    // 画面赤フラッシュ
    if (t < 40) s.hitFlash = 2;
  }

  // パーティクル・shockwave 更新
  s.particles = s.particles.filter(pt => {
    pt.x += pt.vx; pt.y += pt.vy;
    pt.vx *= 0.95; pt.vy *= 0.95;
    pt.life -= pt.decay;
    return pt.life > 0;
  });
  s.shockwaves = s.shockwaves.filter(sw => {
    sw.r += (sw.maxR - sw.r) * 0.15 + 2;
    sw.life -= 0.05;
    return sw.life > 0;
  });
  if (s.hitFlash > 0) s.hitFlash--;

  // 描画
  drawGameOverFrame(s, t);

  if (t < GAMEOVER_DURATION) {
    requestAnimationFrame(gameOverLoop);
  } else {
    // 演出終了 → オーバーレイ表示
    finalScoreEl.textContent = `SCORE: ${s.score}`;
    document.querySelector('#overlay h1').textContent = 'GAME OVER';
    document.querySelector('#overlay p').textContent = 'お疲れさまでした！';
    startBtn.textContent = 'RETRY';
    overlay.style.display = 'flex';
  }
}

function drawGameOverFrame(s, t) {
  // 通常の draw を流用
  draw();

  // 赤フラッシュオーバーレイ
  if (s.hitFlash > 0) {
    ctx.save();
    ctx.globalAlpha = (s.hitFlash / 12) * 0.5;
    ctx.fillStyle = '#f00';
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  // 中央に "GAME OVER" テキストをフェードイン
  if (t > 60) {
    const alpha = Math.min(1, (t - 60) / 60);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.font = 'bold 52px "Courier New"';
    ctx.textAlign = 'center';
    ctx.shadowBlur = 30; ctx.shadowColor = '#f44';
    ctx.fillStyle = '#f44';
    ctx.fillText('GAME OVER', W / 2, H / 2);
    ctx.shadowBlur = 0;
    ctx.font = '20px "Courier New"';
    ctx.fillStyle = '#ff0';
    ctx.fillText(`SCORE: ${s.score}`, W / 2, H / 2 + 44);
    ctx.restore();
  }
}

// ─── Loop ────────────────────────────────────────────────────
function loop() {
  if (!state.running) return;
  update();
  draw();
  if (state.gameOver) {
    requestAnimationFrame(gameOverLoop);
    return;
  }
  requestAnimationFrame(loop);
}
