// Everything here is extra: without it the page shows every screenshot in turn.
(function () {
  var root = document.documentElement;

  var theme = document.getElementById("theme");
  theme.hidden = false;
  theme.addEventListener("click", function () {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch (e) { /* storage is blocked */ }
  });

  // The desktop you can try: a stack of screenshots, with buttons laid over their icons.
  var say = document.getElementById("say");
  var chips = document.querySelector(".chips");
  if (chips) {
    var spots = document.querySelectorAll(".spot");
    var show = function (name) {
      Array.prototype.forEach.call(document.querySelectorAll(".view"), function (view) {
        view.toggleAttribute("data-off", view.dataset.view !== name);
      });
      Array.prototype.forEach.call(spots, function (spot) {
        spot.hidden = spot.dataset.on.split(" ").indexOf(name) < 0;
      });
      Array.prototype.forEach.call(chips.querySelectorAll("[data-say]"), function (chip) {
        var on = chip.dataset.go === name;
        chip.setAttribute("aria-pressed", String(on));
        if (on) say.textContent = chip.dataset.say;
      });
    };
    Array.prototype.forEach.call(document.querySelectorAll("[data-go]"), function (button) {
      button.addEventListener("click", function () {
        if (button.dataset.go === "theme") theme.click();
        else show(button.dataset.go);
      });
    });
    chips.hidden = false;
    show("menu");
  }

  // Each set of tabs: the screenshots, and the instructions for your operating system.
  var os = /Win/.test(navigator.userAgent) ? "tab-windows" : /Mac/.test(navigator.userAgent) ? "tab-mac" : "tab-linux";
  Array.prototype.forEach.call(document.querySelectorAll('[role="tablist"]'), function (list) {
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    function select(tab) {
      tabs.forEach(function (other) {
        var on = other === tab;
        other.setAttribute("aria-selected", String(on));
        other.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(other.getAttribute("aria-controls"));
        panel.hidden = !on;
        panel.setAttribute("role", "tabpanel");
        panel.setAttribute("aria-labelledby", other.id);
      });
    }
    list.hidden = false;
    select(tabs.filter(function (tab) { return tab.id === os; })[0] || tabs[0]);
    list.addEventListener("click", function (event) {
      var tab = event.target.closest('[role="tab"]');
      if (tab) select(tab);
    });
    list.addEventListener("keydown", function (event) {
      var step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (!step) return;
      var tab = tabs[(tabs.indexOf(document.activeElement) + step + tabs.length) % tabs.length];
      select(tab);
      tab.focus();
      event.preventDefault();
    });
  });

  if (navigator.clipboard) {
    Array.prototype.forEach.call(document.querySelectorAll("[data-copy]"), function (copy) {
      copy.hidden = false;
      copy.addEventListener("click", function () {
        navigator.clipboard.writeText(document.getElementById(copy.dataset.copy).textContent).then(function () {
          copy.textContent = "Copied";
          setTimeout(function () { copy.textContent = "Copy"; }, 2000);
        });
      });
    });
  }
})();
