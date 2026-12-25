(function () {
  "use strict";

  var PDF = "Computer-Repair-Field-Guide-Bench-Reference.pdf";
  var PAGES = window.GUIDE_PAGES || {};
  var topics = (window.GUIDE_TOPICS || []).map(function (entry, index) {
    var code = String(entry.code || "");
    return {
      id: "topic-" + index,
      code: code,
      name: String(entry.name || ""),
      meaning: String(entry.meaning || ""),
      fix: "",
      fixIntro: "",
      steps: [],
      refs: [],
      commands: Array.isArray(entry.commands) ? entry.commands.map(String) : [],
      page: Number(entry.page) || 1,
      section: String(entry.section || "Guide topic"),
      fixLabel: "",
      hexInts: [],
      numericTokens: [],
      haystack: (code + " " + entry.name + " " + entry.meaning + " " + (entry.keywords || "")).toLowerCase()
    };
  });
  var entries = topics.concat((window.ERROR_CODES || []).map(function (entry, index) {
    var code = String(entry.code || "");
    var hexInts = [];
    var hexPattern = /0x([0-9a-f]+)/gi;
    var hexMatch;
    while ((hexMatch = hexPattern.exec(code)) !== null) {
      hexInts.push(parseInt(hexMatch[1], 16));
    }
    return {
      id: index,
      code: code,
      name: String(entry.name || ""),
      meaning: String(entry.meaning || ""),
      fix: String(entry.fix || ""),
      fixIntro: String(entry.fixIntro || ""),
      steps: Array.isArray(entry.steps) ? entry.steps.map(String) : [],
      refs: Array.isArray(entry.refs) ? entry.refs.map(function (ref) {
        return {
          page: Number(ref.page) || 1,
          key: String(ref.key || ""),
          label: String(ref.label || ("Page " + ref.page))
        };
      }) : [],
      page: Number(entry.page) || 1,
      section: String(entry.section || "Error codes"),
      fixLabel: String(entry.fixLabel || "Fix in order"),
      hexInts: hexInts,
      numericTokens: numericTokens(code),
      haystack: (code + " " + entry.name + " " + entry.meaning + " " + entry.fix + " " +
        (Array.isArray(entry.steps) ? entry.steps.join(" ") : "") + " " +
        (Array.isArray(entry.refs) ? entry.refs.map(function (ref) { return ref.label || ""; }).join(" ") : "")).toLowerCase()
    };
  }));

  var input = document.getElementById("code-search");
  var form = document.getElementById("search-form");
  var clearButton = document.getElementById("clear-button");
  var resultsEl = document.getElementById("results");
  var summaryEl = document.getElementById("result-summary");
  var fallbackEl = document.getElementById("fallback");
  var frame = document.getElementById("pdf-frame");
  var viewerEmpty = document.getElementById("viewer-empty");
  var viewerStatus = document.getElementById("viewer-status");
  var viewerLink = document.getElementById("viewer-link");
  var viewer = document.getElementById("viewer");

  var matches = [];
  var openedSignature = "";
  var autoTimer = null;

  function numericTokens(code) {
    var m = code.match(/^Code\s+(\d+)$/i);
    if (m) { return [Number(m[1])]; }
    if (/^\d+$/.test(code)) { return [Number(code)]; }
    if (/^\d/.test(code) && /[/,]/.test(code)) {
      return code.split(/[/,]/).map(function (part) {
        return Number(part.trim());
      }).filter(function (n) { return !isNaN(n); });
    }
    return [];
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }

  function pageOf(key) {
    var n = Number(PAGES[key]);
    return n > 0 ? n : 1;
  }

  function normalizeInput(raw) {
    var text = String(raw || "").trim();
    var hadCodePrefix = /^code\b/i.test(text);
    var token = text.replace(/^(?:stop(?:\s*code)?|bug\s*check|error(?:\s*code)?|code)\s*[:#=-]?\s*/i, "");
    token = token.trim().replace(/^["'`]+|["'`]+$/g, "");
    return { raw: text, token: token, hadCodePrefix: hadCodePrefix };
  }

  function parseQuery(raw) {
    var norm = normalizeInput(raw);
    var compact = norm.token.replace(/\s+/g, "");
    var parsed = {
      raw: norm.raw,
      token: norm.token,
      compact: compact,
      lower: norm.token.toLowerCase(),
      kind: "text",
      hexInt: null,
      number: null,
      hadCodePrefix: norm.hadCodePrefix
    };
    if (/^0x[0-9a-f]+$/i.test(compact)) {
      parsed.kind = "hex";
      parsed.hexInt = parseInt(compact, 16);
    } else if (/^\d+$/.test(compact)) {
      parsed.kind = "number";
      parsed.number = Number(compact);
    } else if (/^[0-9a-f]+$/i.test(compact) && (/[a-f]/i.test(compact) || compact.length >= 4)) {
      parsed.kind = "hex";
      parsed.hexInt = parseInt(compact, 16);
    }
    return parsed;
  }

  function findMatches(raw) {
    var parsed = parseQuery(raw);
    if (!parsed.token) { return { parsed: parsed, items: [], partial: false }; }

    var direct = [];
    if (parsed.kind === "hex") {
      entries.forEach(function (e) {
        if (e.hexInts.indexOf(parsed.hexInt) !== -1) {
          direct.push({ entry: e, tier: 0 });
        }
      });
    } else if (parsed.kind === "number") {
      entries.forEach(function (e) {
        if (e.numericTokens.indexOf(parsed.number) !== -1) {
          direct.push({ entry: e, tier: 0 });
        } else if (!parsed.hadCodePrefix && e.hexInts.indexOf(parsed.number) !== -1) {
          direct.push({ entry: e, tier: 1 });
        }
      });
    } else {
      entries.forEach(function (e) {
        var codeLower = e.code.toLowerCase();
        var nameLower = e.name.toLowerCase();
        if (codeLower === parsed.lower || nameLower === parsed.lower) {
          direct.push({ entry: e, tier: 0 });
        } else if (!parsed.hadCodePrefix && e.haystack.indexOf(parsed.lower) !== -1) {
          direct.push({ entry: e, tier: 2 });
        }
      });
    }

    direct.sort(function (a, b) {
      return a.tier - b.tier || a.entry.page - b.entry.page || a.entry.id - b.entry.id;
    });
    if (direct.length) { return { parsed: parsed, items: direct, partial: false }; }

    // No exact code: show close code matches (prefix, or name/meaning text).
    var partial = [];
    var needle = parsed.lower;
    if (parsed.kind === "hex") {
      var noPrefix = parsed.compact.replace(/^0x/i, "").toLowerCase();
      entries.forEach(function (e) {
        var codeNoPrefix = e.code.replace(/^0x/i, "").toLowerCase();
        if (parsed.compact.length >= 4 && (codeNoPrefix.indexOf(noPrefix) !== -1 || codeNoPrefix.indexOf(noPrefix.replace(/^0+/, "")) !== -1)) {
          partial.push({ entry: e, tier: 3 });
        }
      });
    } else if (parsed.token.length >= 2) {
      entries.forEach(function (e) {
        if (e.haystack.indexOf(needle) !== -1) {
          partial.push({ entry: e, tier: 3 });
        }
      });
    }
    partial.sort(function (a, b) {
      return a.entry.page - b.entry.page || a.entry.id - b.entry.id;
    });
    return { parsed: parsed, items: partial.slice(0, 40), partial: true };
  }

  function familyHint(parsed) {
    var compact = parsed.compact || "";
    var upper = compact.toUpperCase().replace(/^0X/, "");
    if (upper.indexOf("0X") === 0) { upper = upper.slice(2); }
    function has(prefix) { return upper.indexOf(prefix) === 0; }
    var decode = pageOf("decode_any_code");
    if (has("C1900101")) {
      var feature = pageOf("wu_feature");
      return { text: "0xC1900101 is a feature-update rollback. The extended code names the setup phase. Read setuperr.log and SetupDiag, then follow page " + feature + ".", page: feature, label: "Feature update rollback" };
    }
    if (has("C004")) {
      var activation = pageOf("net_tls_codes");
      return { text: "A 0xC004... code is a Windows activation or licence error, not a hardware fault. Use the activation table on page " + activation + ".", page: activation, label: "Activation errors" };
    }
    if (has("C000") || has("100000")) {
      var boot = pageOf("boot_errors");
      return { text: "A boot or NTSTATUS code. Match the exact hex value in the boot tables on page " + boot + ", or decode it with the six-step method on page " + decode + ".", page: boot, label: "Boot error codes" };
    }
    if (has("800F")) {
      var store = pageOf("wu_codes2");
      return { text: "A 0x800F... code is a component-store or servicing failure. Read CBS.log and use the update tables on page " + store + ".", page: store, label: "Update codes" };
    }
    if (has("8024") || has("802A")) {
      var agent = pageOf("wu_codes3");
      return { text: "A 0x8024... or 0x802A... code is a Windows Update agent or server error. Use the update tables on page " + agent + ".", page: agent, label: "Update codes" };
    }
    if (has("80072")) {
      var network = pageOf("wu_codes3");
      return { text: "A 0x80072... code is a WinHTTP, TLS, proxy, or network-path error. Check the network update table on page " + network + ".", page: network, label: "Update codes" };
    }
    if (has("8007")) {
      var win32 = pageOf("win32_codes");
      return { text: "A 0x8007... code is a Win32 error. Match the low word in the Windows/NTSTATUS table starting on page " + win32 + ", or run certutil -error <code> from page " + decode + ".", page: win32, label: "Win32 and NTSTATUS codes" };
    }
    if (has("800B")) {
      var cert = pageOf("win32_codes");
      return { text: "A 0x800B... code is a certificate or clock error. Check the certificate rows in the error vault starting on page " + cert + ".", page: cert, label: "Certificate errors" };
    }
    return { text: "This guide does not list that exact code. Identify its source first, then use the six-step decode method on page " + decode + " and the family tables in Chapter 7.", page: decode, label: "Decode any error code" };
  }

  function renderEmptyState() {
    summaryEl.textContent = "Start typing an error code. Results show the exact code, meaning, and fix.";
    resultsEl.innerHTML = "";
    fallbackEl.hidden = true;
  }

  function renderResults(raw) {
    var found = findMatches(raw);
    matches = found.items;

    if (!raw.trim()) {
      renderEmptyState();
      clearAutoOpen();
      return;
    }

    if (!matches.length) {
      summaryEl.textContent = "No exact match for \"" + raw.trim() + "\".";
      resultsEl.innerHTML = "";
      var hint = familyHint(found.parsed);
      fallbackEl.hidden = false;
      fallbackEl.innerHTML =
        "<strong>Code not in the quick index</strong>" +
        "<p>" + escapeHtml(hint.text) + "</p>" +
        '<a href="#" data-page="' + hint.page + '" data-label="' + escapeHtml(hint.label) + '" class="fallback-link">Open guide page ' + hint.page + "</a>";
      clearAutoOpen();
      return;
    }

    fallbackEl.hidden = true;
    if (found.partial) {
      summaryEl.textContent = "No exact match. Showing " + matches.length + " close match" + (matches.length === 1 ? "" : "es") + " for \"" + raw.trim() + "\".";
    } else if (matches.length === 1) {
      summaryEl.textContent = "Exact match: 1 result.";
    } else {
      summaryEl.textContent = matches.length + " matches. Pick the context that matches your screen.";
    }

    resultsEl.innerHTML = matches.map(function (item, index) {
      var e = item.entry;
      var meaning = e.meaning ? (
        '<p class="result-meaning"><span class="result-label">What it means</span>' + escapeHtml(e.meaning) + "</p>"
      ) : "";
      var name = e.name ? '<div class="result-name">' + escapeHtml(e.name) + "</div>" : "";
      var fix = "";
      if (e.steps && e.steps.length) {
        fix = '<div class="result-fix"><span class="result-label">Fix step by step</span>' +
          (e.fixIntro ? '<p class="result-fix-intro">' + escapeHtml(e.fixIntro) + "</p>" : "") +
          '<ol class="result-steps">' + e.steps.map(function (step) {
            return "<li>" + escapeHtml(step) + "</li>";
          }).join("") + "</ol></div>";
      } else if (e.fix) {
        fix = '<p class="result-fix"><span class="result-label">' + escapeHtml(e.fixLabel) + "</span>" + escapeHtml(e.fix) + "</p>";
      }
      var refs = e.refs && e.refs.length ? (
        '<div class="result-refs"><span class="result-label">Guide references</span>' +
          e.refs.map(function (ref) {
            return '<a class="result-ref" href="' + PDF + "#page=" + ref.page + '" data-page="' + ref.page +
              '" data-label="' + escapeHtml(ref.label) + '" target="_blank" rel="noopener">Page ' +
              ref.page + " - " + escapeHtml(ref.label) + "</a>";
          }).join("") +
        "</div>"
      ) : "";
      var commands = e.commands && e.commands.length ? (
        '<div class="result-commands"><span class="result-label">Commands to run</span>' +
          e.commands.map(function (line) {
            var isRem = /^rem\b/i.test(line);
            return '<code' + (isRem ? ' class="cmd-note"' : "") + ">" + escapeHtml(line) + "</code>";
          }).join("") +
        "</div>"
      ) : "";
      return (
        '<article class="result" data-index="' + index + '">' +
          '<button type="button" class="result-body" data-index="' + index + '">' +
            '<div class="result-top">' +
              '<span class="result-code">' + escapeHtml(e.code) + "</span>" +
              '<span class="result-page">Page ' + e.page + "</span>" +
            "</div>" +
            name +
            '<div class="result-section">' + escapeHtml(e.section) + "</div>" +
            meaning +
            fix +
            commands +
          "</button>" +
          '<div class="result-footer">' +
            refs +
            '<a class="result-open" href="' + PDF + "#page=" + e.page + '" data-index="' + index + '" target="_blank" rel="noopener">Open guide page ' + e.page + " in a new tab</a>" +
          "</div>" +
        "</article>"
      );
    }).join("");

    // Open the first exact match automatically; partial results wait for a click.
    clearAutoOpen();
    if (!found.partial) {
      autoTimer = window.setTimeout(function () {
        if (input.value.trim() === raw.trim() && matches.length) {
          openResult(0, false);
        }
      }, 300);
    }
  }

  function clearAutoOpen() {
    if (autoTimer !== null) {
      window.clearTimeout(autoTimer);
      autoTimer = null;
    }
  }

  function openResult(index, userAction) {
    if (index < 0 || index >= matches.length) { return; }
    var e = matches[index].entry;
    var signature = e.page + "|" + e.code + "|" + index;
    if (signature !== openedSignature) {
      openedSignature = signature;
      frame.src = PDF + "#page=" + e.page + "&view=FitH";
      viewerEmpty.classList.add("hidden");
    }
    var detail = e.name ? " - " + e.name : "";
    viewerStatus.textContent = "Page " + e.page + " - " + e.section + detail;
    viewerLink.href = PDF + "#page=" + e.page;
    viewerLink.textContent = "Open page " + e.page + " in new tab";

    var cards = resultsEl.querySelectorAll(".result");
    for (var i = 0; i < cards.length; i++) {
      cards[i].classList.toggle("selected", Number(cards[i].getAttribute("data-index")) === index);
    }

    var raw = input.value.trim();
    var hash = "#code=" + encodeURIComponent(raw) + "&page=" + e.page;
    if (window.location.hash !== hash) {
      window.history.replaceState(null, "", hash);
    }
    if (userAction && window.matchMedia && window.matchMedia("(max-width: 980px)").matches && viewer) {
      viewer.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function openPage(page, label) {
    var n = Number(page) || 1;
    var signature = n + "|page";
    if (signature !== openedSignature) {
      openedSignature = signature;
      frame.src = PDF + "#page=" + n + "&view=FitH";
      viewerEmpty.classList.add("hidden");
    }
    viewerStatus.textContent = label ? ("Page " + n + " - " + label) : ("Page " + n + " - Guide PDF");
    viewerLink.href = PDF + "#page=" + n;
    viewerLink.textContent = "Open page " + n + " in new tab";
    if (window.matchMedia && window.matchMedia("(max-width: 980px)").matches && viewer) {
      viewer.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    clearAutoOpen();
    var raw = input.value.trim();
    if (!raw) { input.focus(); return; }
    renderResults(raw);
    if (matches.length) {
      openResult(0, true);
    } else {
      var parsed = parseQuery(raw);
      var hint = familyHint(parsed);
      openPage(hint.page, hint.label);
    }
  });

  input.addEventListener("input", function () {
    clearAutoOpen();
    renderResults(input.value);
  });

  clearButton.addEventListener("click", function () {
    clearAutoOpen();
    input.value = "";
    renderResults("");
    openedSignature = "";
    frame.src = "about:blank";
    viewerEmpty.classList.remove("hidden");
    viewerStatus.textContent = "Choose a result to open the guide on that page.";
    viewerLink.href = PDF;
    viewerLink.textContent = "Open in new tab";
    window.history.replaceState(null, "", window.location.pathname + window.location.search);
    input.focus();
  });

  resultsEl.addEventListener("click", function (event) {
    var ref = event.target.closest(".result-ref");
    if (ref) {
      if (event.ctrlKey || event.metaKey || event.shiftKey) { return; }
      event.preventDefault();
      openPage(Number(ref.getAttribute("data-page")), ref.getAttribute("data-label"));
      return;
    }
    var link = event.target.closest(".result-open");
    if (link) {
      var idx = Number(link.getAttribute("data-index"));
      if (idx >= 0 && idx < matches.length) {
        openResult(idx, false);
      }
      return; // Let the new-tab link open the PDF.
    }
    var body = event.target.closest(".result-body");
    if (body) {
      clearAutoOpen();
      openResult(Number(body.getAttribute("data-index")), true);
    }
  });

  fallbackEl.addEventListener("click", function (event) {
    var link = event.target.closest(".fallback-link");
    if (!link) { return; }
    event.preventDefault();
    openPage(Number(link.getAttribute("data-page")), link.getAttribute("data-label"));
  });

  document.querySelectorAll(".chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      input.value = chip.getAttribute("data-code") || "";
      renderResults(input.value);
      input.focus();
    });
  });

  document.querySelectorAll(".quick-links a").forEach(function (link) {
    var page = Number(PAGES[link.getAttribute("data-key")]);
    if (page > 0) {
      link.setAttribute("data-page", page);
      link.href = PDF + "#page=" + page;
    }
    link.addEventListener("click", function (event) {
      if (!(page > 0)) { return; }
      event.preventDefault();
      openPage(page, link.textContent);
    });
  });

  function loadFromLocation() {
    var params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
    if (!params.get("code")) {
      params = new URLSearchParams(window.location.search);
    }
    var code = params.get("code");
    if (code) {
      input.value = code;
      renderResults(code);
      var page = Number(params.get("page"));
      if (page) {
        for (var i = 0; i < matches.length; i++) {
          if (matches[i].entry.page === page) {
            clearAutoOpen();
            openResult(i, false);
            return;
          }
        }
        clearAutoOpen();
        openPage(page, "Guide PDF");
      }
    } else {
      renderEmptyState();
    }
  }

  loadFromLocation();
})();
