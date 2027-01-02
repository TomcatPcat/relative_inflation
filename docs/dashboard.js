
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
var gap = document.getElementById("minus-all-households");
var panel = document.getElementById("overview-panel-chart");
if (shade && gap && panel) {
  var image = panel.querySelector("img");
  var caption = panel.querySelector("figcaption");
  function applyOverviewChart() {
    var last = shade.checked;
    var minus = gap.checked;
    if (minus && last) {
      image.src = "charts/overview-twelve-month-bars-panels-gap-shaded.png";
      image.alt = "Twelve-month gap versus all households, with last month shaded";
      caption.textContent = panel.getAttribute("data-gap-shaded-caption");
    } else if (minus) {
      image.src = "charts/overview-twelve-month-bars-panels-gap.png";
      image.alt = "Twelve-month gap versus all households by breakdown";
      caption.textContent = panel.getAttribute("data-gap-caption");
    } else if (last) {
      image.src = "charts/overview-twelve-month-bars-panels-shaded.png";
      image.alt = "Twelve-month inflation by breakdown, with last month shaded";
      caption.textContent = panel.getAttribute("data-shaded-caption");
    } else {
      image.src = "charts/overview-twelve-month-bars-panels.png";
      image.alt = "Twelve-month inflation by breakdown";
      caption.textContent = panel.getAttribute("data-plain-caption");
    }
  }
  shade.addEventListener("change", applyOverviewChart);
  gap.addEventListener("change", applyOverviewChart);
}
