/* Tema claro/escuro (lembra a escolha neste navegador). */
(function () {
  "use strict";
  const btn = document.getElementById("tema");
  if (!btn) return;
  function aplicar(t) {
    if (t) document.documentElement.setAttribute("data-theme", t);
    const escuro = document.documentElement.getAttribute("data-theme") === "dark" ||
      (!document.documentElement.hasAttribute("data-theme") && matchMedia("(prefers-color-scheme: dark)").matches);
    btn.textContent = escuro ? "☀ Claro" : "☾ Escuro";
  }
  try { const t = localStorage.getItem("tema"); if (t) aplicar(t); } catch (e) { /* sem armazenamento */ }
  aplicar();
  btn.addEventListener("click", () => {
    const novo = btn.textContent.includes("Claro") ? "light" : "dark";
    aplicar(novo);
    try { localStorage.setItem("tema", novo); } catch (e) { /* ok */ }
  });
})();
