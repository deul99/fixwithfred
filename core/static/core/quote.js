(function () {
  const serviceSel = document.getElementById("service_type");
  const ikeaBox = document.getElementById("ikea_fields");
  if (!serviceSel || !ikeaBox) return;

  function refresh() {
    const val = serviceSel.value;
    if (val === "IKEA_INSTALL") {
      ikeaBox.classList.remove("hidden");
    } else {
      ikeaBox.classList.add("hidden");
      // 선택적으로 값 비우기 (원하면)
      // ikeaBox.querySelectorAll("input").forEach(i => i.value = "");
    }
  }

  serviceSel.addEventListener("change", refresh);
  refresh();
})();
