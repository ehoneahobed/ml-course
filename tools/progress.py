"""progress.py

Gives every long page a sense of where you are.

A step is two hours of work, not twenty-five minutes of reading, and the learner
is going back and forth between the page and their notebook the whole time. So
the pages stay whole and get a progress rail instead: a bar across the top, a
contents panel that says which part you are in, and a tick box per part that
survives closing the laptop.

The block is written between markers so this can be run again and again without
piling up copies. Run it after adding a page, and in CI with --check.

    python3 tools/progress.py
    python3 tools/progress.py --check
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = "--check" in sys.argv

# ticks: pages where the reader is doing work, not browsing
TICKS = ["bands/band-00/band-00.html", "bands/band-01/band-01.html",
         "bands/band-02/band-02.html", "bands/band-03/band-03.html",
         "bands/band-04/band-04.html", "bands/band-05/band-05.html",
         "bands/band-06/band-06.html", "setup.html"]
PLAIN = ["index.html"]

START, END = "<!--progress-->", "<!--/progress-->"

BLOCK = """<!--progress-->
<style>
  .rail{position:fixed;top:0;left:0;right:0;z-index:50;background:var(--ground);
    border-bottom:1px solid var(--rule);padding-top:env(safe-area-inset-top)}
  .rail-bar{height:3px;background:var(--accent);width:0%;transition:width .12s linear}
  .rail-in{max-width:720px;margin:0 auto;padding:7px 26px 8px;display:flex;gap:14px;
    align-items:baseline;justify-content:space-between;font-family:var(--mono);
    font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
  .rail-in .where{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .rail-in b{color:var(--ink);font-weight:600;letter-spacing:.06em}
  .rail-in .done{color:var(--accent);font-weight:600}
  .rail.finished .rail-bar{background:var(--good)}
  .rail.finished .done{color:var(--good)}
  body{padding-top:calc(34px + env(safe-area-inset-top, 0px))}

  .toc{border:1px solid var(--rule);border-radius:5px;background:var(--surface);
    margin:30px 0 0;overflow:hidden}
  .toc-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;
    padding:13px 18px;border-bottom:1px solid var(--rule);background:var(--code-bg);
    font-family:var(--mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;
    color:var(--muted)}
  .toc-head b{color:var(--accent);font-weight:600}
  .toc ol{list-style:none;margin:0;padding:0}
  .toc li{display:grid;grid-template-columns:26px 1fr auto;gap:12px;align-items:baseline;
    padding:10px 18px;border-top:1px solid var(--rule-soft);font-size:15.5px}
  .toc li:first-child{border-top:none}
  .toc li.here{background:var(--accent-soft)}
  .toc input{margin:0;width:22px;height:22px;accent-color:var(--accent);cursor:pointer;
    align-self:center;flex-shrink:0}
  .toc a{color:var(--ink);text-decoration:none}
  .toc a:hover{color:var(--accent)}
  .toc a:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:2px}
  .toc li.ticked a{color:var(--muted);text-decoration:line-through}
  .toc .lab{font-family:var(--mono);font-size:10.5px;letter-spacing:.1em;
    text-transform:uppercase;color:var(--muted);white-space:nowrap}
  .toc.plain li{grid-template-columns:1fr auto}

  .nextpart{display:block;margin:30px 0 0;padding:13px 0 0;border-top:1px solid var(--rule-soft);
    font-family:var(--display);font-weight:600;font-size:15px;color:var(--accent);
    text-decoration:none}
  .nextpart:hover{opacity:.75}
  .nextpart span{font-family:var(--mono);font-size:10.5px;letter-spacing:.12em;
    text-transform:uppercase;color:var(--muted);display:block;font-weight:500;margin-bottom:2px}
  @media (max-width:600px){
    .rail-in{padding:7px max(16px, env(safe-area-inset-right) + 8px) 8px max(16px, env(safe-area-inset-left) + 8px)}
    .rail-in .wide{display:none}
    .toc li{grid-template-columns:28px 1fr;gap:10px;padding:12px 14px;align-items:center}
    .toc.plain li{grid-template-columns:1fr}
    .toc .lab{display:none}
    .toc-head{padding:12px 14px;flex-wrap:wrap}
    .nextpart{padding:16px 0 0;min-height:44px}
  }
</style>
<script>
(function () {
  var TICKS = %TICKS%;

  // Browsers block storage for pages opened straight off the disk, and in some
  // private windows. Ticks that silently forget are worse than no ticks, so the
  // boxes are only offered where they will actually be remembered.
  var CAN_STORE = (function () {
    // A page opened straight off the disk gets its own throwaway origin in some
    // browsers: setItem succeeds and the value is gone by the next load. The
    // probe below cannot tell the difference, so rule that case out by name.
    if (location.protocol === "file:") return false;
    try {
      localStorage.setItem("ladder:probe", "1");
      localStorage.removeItem("ladder:probe");
      return true;
    } catch (e) { return false; }
  })();

  function store(key, value) {
    if (!CAN_STORE) return;
    try { if (value === null) localStorage.removeItem(key); else localStorage.setItem(key, value); }
    catch (e) { /* nothing to do; the page still works */ }
  }
  function read(key) {
    if (!CAN_STORE) return null;
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  var parts = [].slice.call(document.querySelectorAll("section.part"))
    .filter(function (s) { return s.querySelector(".part-head h2"); });
  var exit = document.querySelector(".exit");
  if (exit) parts.push(exit);
  if (parts.length < 3) return;

  var key = "ladder:" + location.pathname + ":";
  var wrap = document.querySelector(".wrap");
  var mast = document.querySelector(".mast");
  if (!wrap || !mast) return;

  // the bar across the top
  var rail = document.createElement("div");
  rail.className = "rail";
  rail.innerHTML = '<div class="rail-bar"></div><div class="rail-in">' +
    '<span class="where">&nbsp;</span><span class="done wide"></span></div>';
  document.body.insertBefore(rail, document.body.firstChild);
  var bar = rail.querySelector(".rail-bar");
  var where = rail.querySelector(".where");
  var doneOut = rail.querySelector(".done");

  // the contents panel
  var toc = document.createElement("div");
  toc.className = "toc" + (TICKS ? "" : " plain");
  var list = document.createElement("ol");
  var total = parts.length;

  // "Part 4 of 10" must count the numbered parts, not every section on the page.
  var numbered = parts.filter(function (part) {
    var line = part.querySelector(".part-line span");
    return line && /^Part \\d+$/.test(line.textContent.trim());
  }).length;

  parts.forEach(function (part, i) {
    if (!part.id) part.id = "part-" + i;
    var head = part.querySelector(".part-head h2") || part.querySelector("h2");
    var line = part.querySelector(".part-line span");
    var label = line ? line.textContent.trim() : (part === exit ? "Finish" : "");
    if (/^Part \\d+$/.test(label)) {
      label = label + " of " + numbered;
      line.textContent = label;
    }

    var li = document.createElement("li");
    var box = "";
    if (TICKS && CAN_STORE) {
      box = '<input type="checkbox" aria-label="Mark this part done" data-i="' + i + '">';
    }
    li.innerHTML = box + '<a href="#' + part.id + '">' +
      (head ? head.textContent.trim() : "Section") + '</a>' +
      '<span class="lab">' + label + '</span>';
    list.appendChild(li);
  });

  if (TICKS && !CAN_STORE) toc.className += " plain";
  toc.innerHTML = '<div class="toc-head"><span>' +
    (TICKS ? "What is in this step" : "What is on this page") +
    '</span><b class="count"></b></div>';
  toc.appendChild(list);
  mast.insertAdjacentElement("afterend", toc);

  var rows = [].slice.call(list.children);
  var count = toc.querySelector(".count");

  function paint() {
    var done = 0;
    rows.forEach(function (row, i) {
      var on = TICKS && read(key + i) === "1";
      row.classList.toggle("ticked", !!on);
      var box = row.querySelector("input");
      if (box) box.checked = !!on;
      if (on) done++;
    });
    if (TICKS && CAN_STORE) {
      count.textContent = done + " of " + total + " ticked";
      doneOut.textContent = done + " of " + total + " ticked";
      rail.classList.toggle("finished", done === total);
      if (done === total) doneOut.textContent = "All parts ticked";
    } else if (TICKS) {
      count.textContent = total + " parts";
      doneOut.textContent = "Open on the web to tick parts off";
    } else {
      count.textContent = total + " sections";
    }
  }

  list.addEventListener("change", function (e) {
    var box = e.target.closest("input[type=checkbox]");
    if (!box) return;
    store(key + box.dataset.i, box.checked ? "1" : null);
    paint();
  });

  // a pointer at the foot of each part
  parts.forEach(function (part, i) {
    if (i + 1 >= parts.length) return;
    var next = parts[i + 1];
    var head = next.querySelector(".part-head h2") || next.querySelector("h2");
    if (!head) return;
    var a = document.createElement("a");
    a.className = "nextpart";
    a.href = "#" + next.id;
    a.innerHTML = "<span>Next</span>" + head.textContent.trim();
    part.appendChild(a);
  });

  function onScroll() {
    var top = window.scrollY || document.documentElement.scrollTop;
    var height = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = (height > 0 ? Math.min(100, (top / height) * 100) : 0) + "%";
    var current = 0;
    parts.forEach(function (part, i) {
      if (part.getBoundingClientRect().top <= 80) current = i;
    });
    rows.forEach(function (row, i) { row.classList.toggle("here", i === current); });
    var lab = rows[current].querySelector(".lab").textContent;
    var name = rows[current].querySelector("a").textContent;
    where.innerHTML = "<b>" + (lab ? lab + " &middot; " : "") + name + "</b>";
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  paint();
  onScroll();
})();
</script>
<!--/progress-->"""


def block_for(ticks):
    return BLOCK.replace("%TICKS%", "true" if ticks else "false")


def apply(rel, ticks):
    path = ROOT / rel
    s = path.read_text(encoding="utf-8")
    want = block_for(ticks)
    if START in s:
        s2 = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: want, s, flags=re.S)
    else:
        s2 = s.rstrip() + "\n\n" + want + "\n"
    if s2 == s:
        print(f"  [ok  ] {rel}")
        return True
    if CHECK:
        print(f"  [FAIL] {rel} has no progress rail, or an out of date one")
        return False
    path.write_text(s2, encoding="utf-8")
    print(f"  [wrote] {rel}")
    return True


targets = [(r, True) for r in TICKS] + [(r, False) for r in PLAIN]
if not targets:
    print("Nothing to do. That is a vacuous pass, so it fails.")
    sys.exit(1)

ok = [apply(rel, ticks) for rel, ticks in targets]
print(f"\n{sum(ok)} of {len(ok)} pages have the current progress rail.")
sys.exit(0 if all(ok) else 1)
