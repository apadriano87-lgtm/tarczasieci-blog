/* Tarcza Sieci: przycisk „A+” (większy tekst), zapamiętany lokalnie – bez cookies. */
(function () {
  var root = document.documentElement, KEY = "ts-big-text";
  try { if (localStorage.getItem(KEY) === "1") root.classList.add("ts-big"); } catch (e) {}
  document.addEventListener("DOMContentLoaded", function () {
    var b = document.querySelector("[data-fontsize]");
    if (!b) return;
    b.setAttribute("aria-pressed", root.classList.contains("ts-big"));
    b.addEventListener("click", function () {
      var on = root.classList.toggle("ts-big");
      b.setAttribute("aria-pressed", on);
      try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) {}
    });
  });
})();
