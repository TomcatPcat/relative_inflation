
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
