// ui.js — what the generator's pages ask of the shell's Bootstrap and feather.
//
// The pages render inside whatever application shell the product draws,
// and that shell brings Bootstrap's JavaScript as window.bootstrap and the
// feather icons as window.feather.
//
// - Bootstrap starts no tooltip or popover by itself: the previous shell's
//   script did it for every page, so the generator never had to. Now the
//   generator starts its own, once the page is parsed and again on every
//   step the wizard swaps in (wizard-spa.js), and getOrCreateInstance keeps
//   a shell that starts them too from starting any twice.
// - A shell draws the <i data-feather> icons it finds once the page is
//   parsed, not those of a step swapped in later, so drawIcons() does that
//   for them. Markup a script writes takes its icons from icon(), as SVG.

(function () {
    "use strict";

    const SELECTOR = '[data-bs-toggle="tooltip"], [data-bs-toggle="popover"]';

    function each(root, callback) {
        const bootstrap = window.bootstrap;
        if (!bootstrap || !root) return;
        root.querySelectorAll(SELECTOR).forEach((el) => {
            const kind = el.getAttribute("data-bs-toggle") === "popover" ? bootstrap.Popover : bootstrap.Tooltip;
            if (kind) callback(kind, el);
        });
    }

    // Tooltips and popovers asked for with data-bs-toggle inside root.
    function startTooltips(root) {
        each(root, (kind, el) => kind.getOrCreateInstance(el));
    }

    // Before root leaves the page, so a tooltip open at that moment does not
    // stay behind on top of the step that replaces it.
    function disposeTooltips(root) {
        each(root, (kind, el) => {
            const instance = kind.getInstance(el);
            if (instance) instance.dispose();
        });
    }

    // Every <i data-feather> not drawn yet. feather drops the attribute from
    // the SVG it leaves, so drawing twice changes nothing.
    function drawIcons() {
        if (window.feather) window.feather.replace();
    }

    // A feather icon as SVG markup, for HTML a script writes, or "" when the
    // shell has no feather (the label next to it still says what it does).
    function icon(name, className) {
        const glyph = window.feather && window.feather.icons[name];
        if (!glyph) return "";
        return glyph.toSvg({ class: className || "", "aria-hidden": "true" });
    }

    window.generatorUi = { startTooltips, disposeTooltips, drawIcons, icon };

    function start() {
        drawIcons();
        startTooltips(document);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start);
    } else {
        start();
    }
})();
