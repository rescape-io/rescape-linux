// Everything here is extra: without it the page shows every screenshot in turn. Shared with the docs pages.
(function () {
  var root = document.documentElement;

  var theme = document.getElementById("theme");
  theme.hidden = false;
  theme.addEventListener("click", function () {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch (e) { /* storage is blocked */ }
  });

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

  // One line between light and dark, shared by every screenshot.
  var sliders = Array.prototype.slice.call(document.querySelectorAll(".moods input"));
  function split(value) {
    root.style.setProperty("--split", value + "%");
    sliders.forEach(function (slider) {
      slider.value = value;
      slider.setAttribute("aria-valuetext", value + "% light, " + (100 - value) + "% dark");
    });
  }
  sliders.forEach(function (slider) {
    slider.hidden = false;
    slider.addEventListener("input", function () { split(Number(slider.value)); });
  });
  if (sliders.length) split(50);

  // The keyboard above the list of shortcuts. A pair is [label, width]; keys named in the list become buttons.
  var board = document.getElementById("board");
  if (board) {
    var rows = Array.prototype.slice.call(document.querySelectorAll("[data-key]"));
    var press = function (name) {
      rows.forEach(function (row) { row.classList.toggle("down", row.dataset.key === name); });
      Array.prototype.forEach.call(board.querySelectorAll("[data-cap]"), function (cap) {
        cap.classList.toggle("down", cap.dataset.cap === name || (cap.dataset.cap === "Super" && !!name && name !== "Print"));
      });
    };
    [
      ["Esc", 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, "-", "=", ["Back", 1.6], ["Print", 1.4]],
      [["Tab", 1.6], "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "[", "]", ["\\", 2.4]],
      [["Caps", 1.9], "A", "S", "D", "F", "G", "H", "J", "K", "L", ";", "'", ["Enter", 3.1]],
      [["Shift", 2.5], "Z", "X", "C", "V", "B", "N", "M", ",", ".", "/", ["Shift", 3.5]],
      [["Ctrl", 1.6], ["Super", 1.6], ["Alt", 1.6], ["Space", 6.8], ["Alt", 1.6], ["Ctrl", 1.6], "Fn"]
    ].forEach(function (keys) {
      var line = board.appendChild(document.createElement("div"));
      keys.forEach(function (key) {
        var name = String(Array.isArray(key) ? key[0] : key);
        var row = rows.filter(function (item) { return item.dataset.key === name; })[0];
        var cap = line.appendChild(document.createElement(row ? "button" : "span"));
        cap.textContent = name;
        cap.style.flexGrow = Array.isArray(key) ? key[1] : 1;
        if (row || name === "Super") cap.dataset.cap = name;
        if (!row) { cap.setAttribute("aria-hidden", "true"); return; }
        cap.type = "button";
        cap.setAttribute("aria-label", name + ": " + row.querySelector("dt").textContent);
        ["mouseenter", "focus", "click"].forEach(function (type) {
          cap.addEventListener(type, function () { press(name); });
        });
        if (name === "T") cap.addEventListener("click", function () { theme.click(); });
      });
    });
    rows.forEach(function (row) { row.addEventListener("mouseenter", function () { press(row.dataset.key); }); });
    board.hidden = false;
    press("Space");
  }

  var clock = document.getElementById("clock");
  if (clock) {
    var tick = function () {
      var now = new Date();
      clock.textContent = ("0" + now.getHours()).slice(-2) + ":" + ("0" + now.getMinutes()).slice(-2);
      setTimeout(tick, 60000 - now.getTime() % 60000);
    };
    tick();
    clock.hidden = false;
  }

  // Mark the section being read on the taskbar.
  if (window.IntersectionObserver) {
    var links = Array.prototype.slice.call(document.querySelectorAll(".taskbar nav a"));
    var watch = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (link) {
          if (link.hash === "#" + entry.target.id) link.setAttribute("aria-current", "true");
          else link.removeAttribute("aria-current");
        });
      });
    }, { rootMargin: "-45% 0px -55% 0px" });
    links.forEach(function (link) { watch.observe(document.getElementById(link.hash.slice(1))); });
  }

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
