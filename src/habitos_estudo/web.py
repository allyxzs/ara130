"""UI do ARA 130: escuro verde-azulado, vidro, neon ciano.
Calendário de constância como herói; montar rotina e ver revisões.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 130 · Hábitos de Estudo</title>
<style>
  * { box-sizing: border-box; margin: 0; }
  body { background: #04181c; color: #e6fbff; font-family: "Segoe UI", system-ui, sans-serif;
         min-height: 100vh; padding: 28px; background-image:
         radial-gradient(720px 430px at 12% -10%, rgba(34,211,238,.18), transparent 60%),
         radial-gradient(620px 420px at 98% 112%, rgba(45,212,191,.14), transparent 60%); }
  header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px; }
  h1 { font-size: 30px; } h1 b { color: #22d3ee; }
  .sub { color: #8fc7cf; margin-top: 4px; font-size: 14px; }
  .pilulas { display: flex; gap: 8px; }
  .pilula { border: 1px solid rgba(34,211,238,.4); background: rgba(255,255,255,.04); color: #d9f7fd;
            padding: 9px 18px; border-radius: 999px; font-size: 14px; }
  .pilula.ativa { background: #22d3ee; color: #04222a; font-weight: 700;
                  box-shadow: 0 0 24px rgba(34,211,238,.45); }
  main { display: grid; grid-template-columns: 1.15fr 1fr; gap: 22px; margin-top: 24px; }
  @media (max-width: 920px) { main { grid-template-columns: 1fr; } }
  .cartao { background: rgba(255,255,255,.045); border: 1px solid rgba(34,211,238,.2);
            border-radius: 26px; padding: 24px; backdrop-filter: blur(14px);
            box-shadow: 0 18px 50px rgba(0,0,0,.5); }
  h2 { font-size: 17px; margin-bottom: 14px; }
  .grade { display: grid; grid-template-columns: 44px repeat(5, 1fr); gap: 8px; align-items: center; }
  .grade .dia { color: #8fc7cf; font-size: 13px; text-align: right; padding-right: 4px; }
  .celula { height: 40px; border-radius: 11px; background: rgba(34,211,238,.08);
            border: 1px solid rgba(34,211,238,.12); }
  .celula.ativa { background: linear-gradient(135deg, #22d3ee, #2dd4bf);
                  box-shadow: 0 0 16px rgba(34,211,238,.5); }
  .numeros { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 20px; }
  .numero { font-size: 42px; font-weight: 800; color: #22d3ee; }
  .rotulo { color: #8fc7cf; font-size: 12px; text-transform: uppercase; letter-spacing: 1.5px; }
  form { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  label { font-size: 13px; color: #8fc7cf; display: grid; gap: 5px; }
  input, select { background: rgba(255,255,255,.06); border: 1px solid rgba(34,211,238,.3);
                  color: #e6fbff; border-radius: 12px; padding: 10px 12px; font-size: 15px; }
  button.acao { background: #22d3ee; color: #04222a; border: 0; font-weight: 700;
                padding: 12px 24px; border-radius: 999px; cursor: pointer; font-size: 15px; }
  ul { list-style: none; display: grid; gap: 7px; margin-top: 12px; }
  li { background: rgba(255,255,255,.04); border-radius: 12px; padding: 9px 13px; font-size: 14px;
       display: flex; justify-content: space-between; gap: 10px; }
  .alerta { color: #fda4af; }
  footer { color: #5d8a91; font-size: 13px; margin-top: 22px; }
</style>
</head>
<body>
<header>
  <div>
    <h1>ARA 130 · <b>Hábitos de Estudo</b></h1>
    <p class="sub">Rotina semanal, revisão espaçada e constância — tudo local.</p>
  </div>
  <nav class="pilulas">
    <span class="pilula ativa">constância</span>
    <span class="pilula">rotina</span>
    <span class="pilula">revisões</span>
  </nav>
</header>
<main>
  <section class="cartao">
    <h2>Calendário de constância · últimas 5 semanas</h2>
    <div class="grade" id="grade"></div>
    <div class="numeros">
      <div><div class="numero" id="sequencia">—</div><div class="rotulo">dias de sequência</div></div>
      <div><div class="numero" id="melhor">—</div><div class="rotulo">melhor sequência</div></div>
      <div><div class="numero" id="carga">—</div><div class="rotulo">min / semana</div></div>
    </div>
  </section>
  <div style="display:grid;gap:22px;align-content:start">
    <section class="cartao">
      <h2>Montar rotina semanal</h2>
      <form id="formulario">
        <label>Dia
          <select id="dia">
            <option value="seg">segunda</option><option value="ter">terça</option>
            <option value="qua">quarta</option><option value="qui">quinta</option>
            <option value="sex">sexta</option><option value="sab">sábado</option>
            <option value="dom">domingo</option>
          </select>
        </label>
        <label>Matéria <input id="materia" value="Matemática" required></label>
        <label>Início <input id="inicio" type="time" value="19:00" required></label>
        <label>Duração (min) <input id="duracao" type="number" value="50" min="5" max="720" required></label>
        <button class="acao" type="submit">Adicionar bloco</button>
      </form>
      <ul id="blocos"></ul>
      <p id="conflitos" class="alerta" style="margin-top:10px"></p>
    </section>
    <section class="cartao">
      <h2>Revisões espaçadas agendadas</h2>
      <ul id="revisoes"></ul>
    </section>
  </div>
</main>
<footer>ARA 130 roda só em 127.0.0.1:1300 — nenhum dado sai desta máquina.</footer>
<script>
  var blocos = [];
  var DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"];
  function desenharGrade(grade) {
    var el = document.getElementById("grade"); el.innerHTML = "";
    grade.forEach(function (linha, i) {
      var rotulo = document.createElement("div");
      rotulo.className = "dia"; rotulo.textContent = DIAS[i]; el.appendChild(rotulo);
      linha.forEach(function (ativo) {
        var c = document.createElement("div");
        c.className = "celula" + (ativo ? " ativa" : ""); el.appendChild(c);
      });
    });
  }
  function atualizar() {
    var lista = document.getElementById("blocos"); lista.innerHTML = "";
    blocos.forEach(function (b) {
      var li = document.createElement("li");
      li.innerHTML = "<span>" + b.dia + " · " + b.materia + "</span><span>" +
                     b.inicio + " · " + b.duracaoMin + " min</span>";
      lista.appendChild(li);
    });
    if (!blocos.length) return;
    fetch("/api/planejar", { method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ dataInicio: "2026-12-14", blocos: blocos }) })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d.ok) { document.getElementById("conflitos").textContent = d.erro; return; }
        document.getElementById("carga").textContent = d.rotina.cargaSemanalMin;
        document.getElementById("conflitos").textContent = d.rotina.conflitos.length
          ? "⚠ " + d.rotina.conflitos.map(function (c) { return c.dia + ": " + c.descricao; }).join("; ")
          : "";
        var rev = document.getElementById("revisoes"); rev.innerHTML = "";
        d.rotina.revisoes.slice(0, 8).forEach(function (r) {
          var li = document.createElement("li");
          li.innerHTML = "<span>" + r.materia + "</span><span>" + r.revisao +
                         " (+" + r.intervaloDias + "d)</span>";
          rev.appendChild(li);
        });
      });
  }
  document.getElementById("formulario").addEventListener("submit", function (e) {
    e.preventDefault();
    blocos.push({
      dia: document.getElementById("dia").value,
      materia: document.getElementById("materia").value,
      inicio: document.getElementById("inicio").value,
      duracaoMin: Number(document.getElementById("duracao").value)
    });
    atualizar();
  });
  fetch("/api/demo").then(function (r) { return r.json(); }).then(function (d) {
    desenharGrade(d.constancia.grade);
    document.getElementById("sequencia").textContent = d.constancia.sequenciaAtual;
    document.getElementById("melhor").textContent = d.constancia.melhorSequencia;
    blocos = d.rotina.blocos;
    atualizar();
  });
</script>
</body>
</html>
"""


def pagina_html() -> str:
    return PAGINA
