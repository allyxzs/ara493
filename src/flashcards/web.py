"""Página do varal: cartões pendurados com pregadores de madeira.

HTML/CSS/JS desenhados à mão, fontes do sistema, zero CDN, offline.
Os dados da demo são injetados pelo servidor; estudar e adicionar
cartões acontece só no navegador (nada é enviado a lugar nenhum).
"""
from __future__ import annotations

import json

from .core import analisar_demo

_PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 493 · Flashcards — o varal de estudo</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; color: #33302a;
    font-family: Georgia, "Times New Roman", serif;
    background:
      repeating-linear-gradient(0deg, transparent 0 118px, rgba(122,106,83,.10) 118px 120px),
      linear-gradient(180deg, #f3ead8 0%, #efe3cb 55%, #e7d8ba 100%);
    min-height: 100vh;
  }
  header { padding: 26px 5vw 4px; display: flex; flex-wrap: wrap;
           align-items: baseline; gap: 8px 22px; }
  h1 { margin: 0; font-size: clamp(28px, 4.6vw, 44px); font-weight: 600;
       letter-spacing: .5px; }
  h1 .num { color: #a44a32; }
  .slogan { font-style: italic; color: #6b6455; font-size: 18px; }
  .placa {
    margin-left: auto; background: #fffdf6; border: 1px solid #d8c9a6;
    border-radius: 4px; padding: 8px 14px; font-size: 14px;
    box-shadow: 0 2px 0 rgba(122,106,83,.25); transform: rotate(.6deg);
  }
  .placa b { color: #a44a32; }
  nav { padding: 14px 5vw 0; display: flex; flex-wrap: wrap; gap: 10px;
        align-items: center; }
  nav .rotulo { font-size: 13px; letter-spacing: 2px; text-transform: uppercase;
                color: #6b6455; margin-right: 2px; }
  .pregador-btn {
    font: inherit; font-size: 15px; cursor: pointer; border: 0;
    background: linear-gradient(180deg, #dcb078, #c99a5c);
    color: #4a3419; padding: 7px 16px 9px; border-radius: 3px 3px 9px 9px;
    box-shadow: inset 0 -3px 0 rgba(74,52,25,.35), 0 2px 3px rgba(0,0,0,.18);
  }
  .pregador-btn[aria-pressed="true"] {
    background: linear-gradient(180deg, #b4552f, #96431f); color: #fdf3e3;
  }
  .pregador-btn:focus-visible, button:focus-visible, input:focus-visible {
    outline: 3px solid #38618c; outline-offset: 2px;
  }
  main { padding: 6px 3vw 30px; }
  .fileira { position: relative; margin-top: 26px; }
  .corda { display: block; width: 100%; height: 34px; }
  .cartoes {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(205px, 1fr));
    gap: 8px 26px; padding: 0 2vw;
  }
  .pendurado { perspective: 900px; padding-top: 14px; }
  .cartao {
    position: relative; width: 100%; height: 168px; cursor: pointer;
    transform-style: preserve-3d; transition: transform .55s ease;
    transform-origin: 50% -14px;
  }
  .pendurado:nth-child(3n+1) .cartao { transform: rotate(-1.6deg); }
  .pendurado:nth-child(3n+2) .cartao { transform: rotate(1.1deg); }
  .pendurado:nth-child(3n)   .cartao { transform: rotate(-.6deg); }
  .cartao.virado { transform: rotateY(180deg); }
  .cartao:hover { animation: balanco 1.6s ease-in-out infinite; }
  .cartao.virado:hover { animation: none; }
  @keyframes balanco {
    0%,100% { rotate: -1.4deg; } 50% { rotate: 1.4deg; }
  }
  .face {
    position: absolute; inset: 0; backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    background:
      repeating-linear-gradient(0deg, transparent 0 25px, rgba(56,97,140,.16) 25px 26px),
      #fffdf6;
    border: 1px solid #ddd2b8; border-radius: 3px;
    box-shadow: 0 7px 12px rgba(74,58,32,.22);
    padding: 30px 14px 12px; display: flex; flex-direction: column;
  }
  .face.verso { transform: rotateY(180deg);
    background:
      repeating-linear-gradient(0deg, transparent 0 25px, rgba(164,74,50,.15) 25px 26px),
      #fdf6e9; }
  .face .faixa { position: absolute; top: 0; left: 0; right: 0; height: 12px;
                 border-radius: 3px 3px 0 0; }
  .face .baralho { font-size: 11px; letter-spacing: 2px; text-transform: uppercase;
                   color: #8a7d63; margin-bottom: 5px; }
  .face .texto { font-size: 16.5px; line-height: 26px; }
  .face .rodape { margin-top: auto; font-size: 12.5px; color: #8a7d63;
                  display: flex; justify-content: space-between; }
  .face .rodape .vencido { color: #a44a32; font-weight: bold; }
  .pregadores { position: absolute; top: -16px; left: 0; right: 0; z-index: 3;
                display: flex; justify-content: space-between; padding: 0 26px;
                pointer-events: none; }
  .notas { display: none; gap: 6px; margin-top: 10px; justify-content: center;
           flex-wrap: wrap; }
  .pendurado.revelado .notas { display: flex; }
  .notas button {
    font: inherit; font-size: 13.5px; cursor: pointer; border: 1px solid #c9b98f;
    background: #fffdf6; border-radius: 20px; padding: 4px 11px;
  }
  .notas button:hover { background: #f3e5c3; }
  .notas .dica { width: 100%; text-align: center; font-size: 12.5px;
                 color: #6b6455; font-style: italic; }
  section.baixo { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
                  gap: 26px; padding: 34px 2vw 8px; }
  .cesto, .caderno {
    background: #fffdf6; border: 1px solid #ddd2b8; border-radius: 4px;
    box-shadow: 0 5px 10px rgba(74,58,32,.16); padding: 18px 20px;
  }
  .cesto { transform: rotate(-.5deg); }
  .caderno { transform: rotate(.4deg);
    background: repeating-linear-gradient(0deg, #fffdf6 0 27px, rgba(56,97,140,.14) 27px 28px); }
  h2 { margin: 0 0 10px; font-size: 20px; font-weight: 600; }
  .cesto table { width: 100%; border-collapse: collapse; font-size: 15px; }
  .cesto td { padding: 4px 2px; border-bottom: 1px dotted #c9b98f; }
  .cesto td:last-child { text-align: right; font-variant-numeric: tabular-nums; }
  .caderno label { display: block; font-size: 13px; letter-spacing: 1.5px;
                   text-transform: uppercase; color: #6b6455; margin-top: 10px; }
  .caderno input {
    width: 100%; font: inherit; font-size: 16px; border: 0; background: transparent;
    border-bottom: 1px solid #c9b98f; padding: 3px 2px; color: #33302a;
  }
  .caderno .acoes { margin-top: 16px; display: flex; gap: 10px; flex-wrap: wrap; }
  footer { padding: 10px 5vw 34px; color: #6b6455; font-size: 14px;
           font-style: italic; }
  .oculto { display: none !important; }
</style>
</head>
<body>
<header>
  <h1><span class="num">ARA 493</span> Flashcards</h1>
  <span class="slogan">Pendure hoje, lembre amanhã.</span>
  <div class="placa" id="placa"></div>
</header>
<nav aria-label="Filtrar por baralho">
  <span class="rotulo">Baralho</span>
  <span id="filtros"></span>
</nav>
<main>
  <div class="fileira">
    <svg class="corda" viewBox="0 0 1200 34" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0,4 Q600,44 1200,4" fill="none" stroke="#7a6a53" stroke-width="2.5"/>
    </svg>
    <div class="cartoes" id="cartoes"></div>
  </div>
  <section class="baixo">
    <div class="cesto">
      <h2>O cesto de hoje</h2>
      <table id="stats"></table>
    </div>
    <div class="caderno">
      <h2>Pendurar um cartão novo</h2>
      <label for="nova-frente">Frente (pergunta)</label>
      <input id="nova-frente" maxlength="140" placeholder="Ex.: Git: desfazer o último commit mantendo o trabalho?">
      <label for="novo-verso">Verso (resposta)</label>
      <input id="novo-verso" maxlength="140" placeholder="git reset --soft HEAD~1">
      <label for="novo-baralho">Baralho</label>
      <input id="novo-baralho" maxlength="40" placeholder="Git">
      <div class="acoes">
        <button class="pregador-btn" id="pendurar" type="button">Pendurar no varal</button>
        <button class="pregador-btn" id="exportar" type="button">Exportar TSV</button>
      </div>
    </div>
  </section>
</main>
<footer>Varal local em 127.0.0.1:4930 — clique num cartão para virar, dê a nota
e o SM-2 marca o próximo dia. Nada sai desta máquina.</footer>

<script>
"use strict";
const DADOS = __DADOS__;
const REF = DADOS.estatisticas.referencia;
let cartoes = DADOS.cartoes.map(c => ({...c}));
let filtro = "todos";
const CORES = {Git:"#c8553d", Python:"#2a7f62", HTTP:"#38618c"};
const corDe = b => CORES[b] || "#d9a441";
const pregador = `<svg width="16" height="34" viewBox="0 0 16 34" aria-hidden="true">
  <rect x="2" y="0" width="5" height="32" rx="2" fill="#dcb078" stroke="#8a6238"/>
  <rect x="9" y="0" width="5" height="32" rx="2" fill="#c99a5c" stroke="#8a6238"/>
  <rect x="1" y="13" width="14" height="4" rx="2" fill="#8a8f94"/></svg>`;
const esc = s => s.replace(/[&<>"']/g, m =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]));

function revisarSM2(c, q) {  // espelho do core.py
  let rep, intervalo, lapsos = c.lapsos;
  if (q < 3) { rep = 0; intervalo = 1; if (c.historico.length) lapsos++; }
  else {
    intervalo = c.repeticoes === 0 ? 1
      : c.repeticoes === 1 ? 6
      : Math.max(1, Math.round(c.intervalo * c.facilidade));
    rep = c.repeticoes + 1;
  }
  const ef = Math.max(1.3, c.facilidade + 0.1 - (5-q)*(0.08 + (5-q)*0.02));
  const venc = new Date(REF + "T12:00:00");
  venc.setDate(venc.getDate() + intervalo);
  return {...c, repeticoes: rep, intervalo, lapsos,
          facilidade: Math.round(ef*100)/100,
          vencimento: venc.toISOString().slice(0,10),
          historico: [...c.historico, q]};
}

function desenhar() {
  const vencidos = cartoes.filter(c => !c.vencimento || c.vencimento <= REF);
  const revisoes = cartoes.reduce((n,c) => n + c.historico.length, 0);
  const acertos = cartoes.reduce((n,c) =>
    n + c.historico.filter(q => q >= 3).length, 0);
  const ret = revisoes ? (100*acertos/revisoes).toFixed(1).replace(".",",") : "—";
  document.getElementById("placa").innerHTML =
    `na fila <b>${vencidos.length}</b> de ${cartoes.length} · retenção <b>${ret}%</b>`;
  const baralhos = ["todos", ...new Set(cartoes.map(c => c.baralho))];
  document.getElementById("filtros").innerHTML = baralhos.map(b =>
    `<button type="button" class="pregador-btn" data-baralho="${esc(b)}"
       aria-pressed="${filtro===b}">${esc(b)}</button>`).join(" ");
  document.querySelectorAll("#filtros button").forEach(btn =>
    btn.addEventListener("click", () => { filtro = btn.dataset.baralho; desenhar(); }));

  const visiveis = cartoes.filter(c => filtro === "todos" || c.baralho === filtro);
  document.getElementById("cartoes").innerHTML = visiveis.map(c => {
    const naFila = !c.vencimento || c.vencimento <= REF;
    return `<div class="pendurado" data-id="${esc(c.id)}">
      <div class="cartao" tabindex="0" role="button"
           aria-label="Cartão ${esc(c.id)}: clique para virar">
        <div class="pregadores">${pregador}${pregador}</div>
        <div class="face frente">
          <div class="faixa" style="background:${corDe(c.baralho)}"></div>
          <div class="baralho">${esc(c.baralho)} · ${esc(c.id)}</div>
          <div class="texto">${esc(c.frente)}</div>
          <div class="rodape"><span>clique para virar</span>
            <span class="${naFila ? "vencido" : ""}">${naFila ? "na fila" : "volta " + c.vencimento.slice(5).replace("-","/")}</span></div>
        </div>
        <div class="face verso">
          <div class="faixa" style="background:${corDe(c.baralho)}"></div>
          <div class="baralho">resposta</div>
          <div class="texto">${esc(c.verso)}</div>
          <div class="rodape"><span>EF ${c.facilidade.toFixed(2).replace(".",",")}</span>
            <span>intervalo ${c.intervalo}d</span></div>
        </div>
      </div>
      <div class="notas"><span class="dica">como foi lembrar?</span>
        ${[0,1,2,3,4,5].map(q =>
          `<button type="button" data-nota="${q}">${q}</button>`).join("")}
      </div>
    </div>`;
  }).join("");

  document.querySelectorAll(".pendurado").forEach(el => {
    const cartao = el.querySelector(".cartao");
    const virar = () => {
      cartao.classList.toggle("virado");
      el.classList.toggle("revelado", cartao.classList.contains("virado"));
    };
    cartao.addEventListener("click", virar);
    cartao.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); virar(); }
    });
    el.querySelectorAll("[data-nota]").forEach(btn =>
      btn.addEventListener("click", () => {
        const i = cartoes.findIndex(c => c.id === el.dataset.id);
        cartoes[i] = revisarSM2(cartoes[i], Number(btn.dataset.nota));
        desenhar();
      }));
  });

  const maduros = cartoes.filter(c => c.intervalo >= 21).length;
  const novos = cartoes.filter(c => !c.historico.length).length;
  const lapsos = cartoes.reduce((n,c) => n + c.lapsos, 0);
  document.getElementById("stats").innerHTML = [
    ["Cartões no varal", cartoes.length],
    ["Na fila (referência " + REF + ")", vencidos.length],
    ["Novos / maduros (≥21d)", novos + " / " + maduros],
    ["Revisões registradas", revisoes],
    ["Retenção (nota ≥ 3)", ret + "%"],
    ["Lapsos acumulados", lapsos],
  ].map(([k,v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join("");
}

document.getElementById("pendurar").addEventListener("click", () => {
  const frente = document.getElementById("nova-frente").value.trim();
  const verso = document.getElementById("novo-verso").value.trim();
  const baralho = document.getElementById("novo-baralho").value.trim() || "geral";
  if (!frente || !verso) { alert("Preencha frente e verso para pendurar."); return; }
  cartoes.push({id: "c" + String(cartoes.length + 1).padStart(2,"0"),
    frente, verso, baralho, tags: [], repeticoes: 0, facilidade: 2.5,
    intervalo: 0, vencimento: REF, lapsos: 0, historico: []});
  document.getElementById("nova-frente").value = "";
  document.getElementById("novo-verso").value = "";
  desenhar();
});

document.getElementById("exportar").addEventListener("click", () => {
  const tsv = cartoes.map(c =>
    [c.frente, c.verso, c.baralho, c.tags.join(",")].join("\\t")).join("\\n") + "\\n";
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([tsv], {type: "text/tab-separated-values"}));
  a.download = "baralho.tsv";
  a.click();
  URL.revokeObjectURL(a.href);
});

desenhar();
</script>
</body>
</html>
"""


def pagina() -> str:
    dados = json.dumps(analisar_demo(), ensure_ascii=False)
    return _PAGINA.replace("__DADOS__", dados)
