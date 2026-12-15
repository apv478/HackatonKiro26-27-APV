// Mejora progresiva: la aplicación funciona sin este script.
document.addEventListener("DOMContentLoaded", () => {
  // Botones «Imprimir o guardar como PDF» del certificado.
  document.querySelectorAll("[data-print]").forEach((button) => {
    button.hidden = false;
    button.addEventListener("click", () => window.print());
  });

  // Lleva el foco al resumen de errores para que se anuncie al lector de pantalla.
  const summary = document.querySelector(".error-summary");
  if (summary) summary.focus();
});
