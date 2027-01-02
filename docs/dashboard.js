
document.documentElement.classList.add("js");
document.querySelectorAll("select[data-view-group]").forEach(function (select) {
  var name = select.getAttribute("data-view-group");
  function apply() {
    document.querySelectorAll('.view[data-view-group="' + name + '"]').forEach(function (view) {
      view.hidden = view.getAttribute("data-view") !== select.value;
    });
  }
  select.addEventListener("change", apply);
  apply();
});
var jump = document.getElementById("breakdown-jump");
if (jump) {
  jump.addEventListener("change", function () {
    if (jump.value) window.location.href = jump.value;
  });
}
var shade = document.getElementById("shade-last-month");
var panel = document.getElementById("overview-panel-chart");
if (shade && panel) {
  var image = panel.querySelector("img");
  var caption = panel.querySelector("figcaption");
  shade.addEventListener("change", function () {
    if (shade.checked) {
      image.src = "charts/overview-twelve-month-bars-panels-shaded.png";
      image.alt = "Twelve-month inflation by breakdown, with last month shaded";
      caption.textContent = panel.getAttribute("data-shaded-caption");
    } else {
      image.src = "charts/overview-twelve-month-bars-panels.png";
      image.alt = "Twelve-month inflation by breakdown";
      caption.textContent = panel.getAttribute("data-plain-caption");
    }
  });
}
